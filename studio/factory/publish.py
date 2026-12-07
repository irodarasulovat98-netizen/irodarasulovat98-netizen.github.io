"""Put finished videos into the GitHub repo and keep studio/videos/manifest.json up to date.

Nothing here talks to YouTube or Instagram: it only copies MP4s into the repo, commits and pushes.

  python3 publish.py add --kind short|long|instagram --channel ai|money_leaks|instagram FILE [--id ID]
                         [--title T] [--description D | --description-file F]
  python3 publish.py push            # commit the added files + manifest, push, print URLs
  python3 publish.py check           # repo size + file-size report, changes nothing

Rules it enforces:
  * files are copied byte for byte (original quality, never re-encoded);
  * an existing video is never overwritten or deleted: the same content is skipped,
    different content under a taken name gets a new name (_v2, _v3, ...);
  * a file of 100 MB or more is refused (GitHub rejects it); use GitHub Releases or Git LFS;
  * only the new videos and the manifest are committed, after a scan for credentials.
"""
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SLUG = "irodarasulovat98-netizen/irodarasulovat98-netizen.github.io"
VIDEOS = os.path.join(REPO, "studio", "videos")
MANIFEST = os.path.join(VIDEOS, "manifest.json")
PENDING = os.path.join(VIDEOS, ".pending.json")  # files added but not pushed yet (not committed)
HARD_LIMIT = 100 * 1000 * 1000   # GitHub refuses files of 100 MB or more
WARN_LIMIT = 50 * 1000 * 1000    # GitHub warns above 50 MB
REPO_WARN = 1 * 1000 ** 3        # GitHub recommends repositories stay under 1 GB
CHANNELS = {"ai": "AI Nobody Told You", "money_leaks": "Money Leaks", "instagram": "Instagram @leyla_luxehomes"}
FOOTER = {"ai": ("Menu names can differ by app version — look for the closest match.",
                 "#AI #ChatGPT #privacy #techtips"),
          "money_leaks": ("Educational only, not personal financial advice.",
                          "#personalfinance #moneytips #budgeting #savemoney")}
SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gho_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}"
                    r"|AIza[0-9A-Za-z_-]{30,}|gsk_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}"
                    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|\"(refresh_token|access_token|client_secret)\"\s*:)")


def git(*a, check=True):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, check=check).stdout.strip()


def branch():
    return git("rev-parse", "--abbrev-ref", "HEAD")


def load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default


def save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def probe(path):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                                  capture_output=True, text=True, check=True).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), {})
    w, h = v.get("width", 0), v.get("height", 0)
    num, den = (v.get("avg_frame_rate", "0/1").split("/") + ["1"])[:2]
    return {"duration_seconds": round(float(d["format"]["duration"]), 2),
            "format": {"container": "mp4", "width": w, "height": h,
                       "orientation": "vertical" if h > w else "horizontal" if w > h else "square",
                       "fps": round(int(num) / int(den or 1), 2) if int(den or 1) else None,
                       "video_codec": v.get("codec_name"), "audio_codec": a.get("codec_name"),
                       "bitrate_kbps": round(int(d["format"].get("bit_rate", 0)) / 1000),
                       "size_bytes": os.path.getsize(path)}}


def factory_meta(kind, vid):
    """Title + description for videos made by the factory (videos.json / longs.json)."""
    specs = {v["id"]: v for v in json.load(open(os.path.join(HERE, "videos.json")))}
    longs = {v["id"]: v for v in load(os.path.join(HERE, "longs.json"), [])}
    if vid in specs and kind == "short":
        v = specs[vid]; ch = "ai" if v["channel"] == "ai" else "money_leaks"
        body = " ".join(s["say"] for s in v["scenes"])
        return ch, v["title"], f"{v['title']}\n\n{body}\n\n{FOOTER[ch][0]}\n\n{FOOTER[ch][1]} #Shorts"
    if vid in longs:
        v = longs[vid]; ch = "ai" if v["channel"] == "ai" else "money_leaks"
        parts = "\n".join(f"{i + 1}. {specs[p]['title']}" for i, p in enumerate(v["parts"]) if p in specs)
        return ch, v["title"], f"{v['title']}\n\nIn this video:\n{parts}\n\n{FOOTER[ch][0]}\n\n{FOOTER[ch][1]}"
    return None, None, None


def raw_url(rel, ref):
    return f"https://github.com/{SLUG}/raw/{ref}/{rel}"


def cmd_add(a):
    src = os.path.abspath(a.file)
    if not src.lower().endswith(".mp4") or not os.path.isfile(src):
        sys.exit(f"not an MP4 file: {src}")
    size = os.path.getsize(src)
    if size >= HARD_LIMIT:
        sys.exit(f"REFUSED {os.path.basename(src)}: {size / 1e6:.1f} MB. GitHub rejects files of 100 MB or more.\n"
                 "Do not compress it silently. Put it in a GitHub Release (assets up to 2 GB, outside the repo size)\n"
                 "or track *.mp4 with Git LFS (counts against the LFS storage/bandwidth quota).")
    if size > WARN_LIMIT:
        print(f"WARNING {os.path.basename(src)}: {size / 1e6:.1f} MB is over GitHub's 50 MB warning size.")
    vid = a.id or os.path.splitext(os.path.basename(src))[0]
    vid = re.sub(r"[^a-z0-9_-]+", "_", vid.lower()).strip("_")
    ch, title, desc = factory_meta(a.kind, vid)
    ch = a.channel or ch
    if a.kind == "instagram":
        ch = "instagram"
    if ch not in CHANNELS:
        sys.exit("give --channel ai, money_leaks or instagram")
    title = a.title or title or vid.replace("_", " ")
    if a.description_file:
        desc = open(a.description_file).read().strip()
    desc = a.description or desc or ""
    folder = "instagram" if a.kind == "instagram" else os.path.join("shorts" if a.kind == "short" else "long", ch)
    dest_dir = os.path.join(VIDEOS, folder)
    os.makedirs(dest_dir, exist_ok=True)
    digest = sha256(src)
    manifest = load(MANIFEST, {"videos": []})
    pending = load(PENDING, [])
    known = {e["sha256"]: e["path"] for e in manifest["videos"] + pending}
    if digest in known:
        print(f"skip (same file already in the repo): {known[digest]}")
        return
    same_id = [e["path"] for e in manifest["videos"] + pending if e.get("id") == vid and e["kind"] == a.kind]
    if same_id and not a.new_version:
        print(f"skip ({a.kind} {vid} already in the repo: {same_id[-1]}; use --new-version to add another version)")
        return
    name, n = vid, 1
    while os.path.exists(os.path.join(dest_dir, name + ".mp4")):  # never overwrite
        n += 1; name = f"{vid}_v{n}"
    dest = os.path.join(dest_dir, name + ".mp4")
    shutil.copyfile(src, dest)  # byte-for-byte copy: original quality
    if sha256(dest) != digest:
        os.remove(dest); sys.exit("copy check failed")
    rel = os.path.relpath(dest, REPO)
    entry = {"id": vid, "filename": name + ".mp4", "path": rel, "channel": CHANNELS[ch], "channel_key": ch, "kind": a.kind,
             "title": title, "description": desc, **probe(dest),
             "upload_date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "sha256": digest}
    pending.append(entry)
    save(PENDING, pending)
    print(f"added {rel} ({entry['format']['size_bytes'] / 1e6:.1f} MB, {entry['duration_seconds']} s)")


def cmd_push(a):
    pending = load(PENDING, [])
    if not pending:
        print("nothing new to upload"); return
    manifest = load(MANIFEST, {"videos": []})
    br = branch()
    for e in pending:
        e["raw_url"] = raw_url(e["path"], br)
    manifest.update({"repository": SLUG, "branch": br,
                     "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    manifest["videos"] = manifest["videos"] + pending
    save(MANIFEST, manifest)
    paths = [e["path"] for e in pending] + [os.path.relpath(MANIFEST, REPO)]
    for p in paths:  # a video already tracked by git is never replaced
        if p.endswith(".mp4") and git("ls-files", "--", p):
            sys.exit(f"refusing: {p} is already tracked")
    leaked = SECRET.search(open(MANIFEST).read())
    if leaked:
        sys.exit("refusing: manifest contains something that looks like a credential")
    git("add", "--", *paths)
    staged = git("diff", "--cached", "--name-only").splitlines()
    extra = set(staged) - set(paths)
    if extra:
        sys.exit(f"refusing: other staged files would be committed too: {sorted(extra)}")
    msg = f"Videos: add {len(pending)} file(s) + manifest\n\n" + "\n".join(e["path"] for e in pending)
    trailer = os.environ.get("COMMIT_TRAILER", "")
    git("commit", "-q", "-m", msg + ("\n\n" + trailer if trailer else ""))
    sha = git("rev-parse", "HEAD")
    if not a.no_push:
        for i in range(4):
            r = subprocess.run(["git", "-C", REPO, "push", "-q", "-u", "origin", br], capture_output=True, text=True)
            if r.returncode == 0:
                break
            print("push failed, retrying:", r.stderr.strip()[:200]); __import__("time").sleep(2 ** (i + 1))
        else:
            sys.exit("push failed; commit is local only: " + sha)
    os.remove(PENDING)
    print(f"\nCommit: https://github.com/{SLUG}/commit/{sha}")
    for e in pending:
        print(f"{e['path']}\n  branch link: {e['raw_url']}\n  pinned link: {raw_url(e['path'], sha)}")
    print(f"Manifest: {raw_url(os.path.relpath(MANIFEST, REPO), br)}")
    cmd_check(a)


def cmd_check(a):
    pack = 0
    for line in git("count-objects", "-v").splitlines():
        k, _, v = line.partition(": ")
        if k in ("size", "size-pack"):
            pack += int(v) * 1024
    vids = [os.path.join(dp, f) for dp, _, fs in os.walk(VIDEOS) for f in fs if f.endswith(".mp4")]
    big = max(vids, key=os.path.getsize, default=None)
    print(f"Repository (local .git): {pack / 1e6:.0f} MB. Videos in working tree: {len(vids)}, "
          f"{sum(map(os.path.getsize, vids)) / 1e6:.0f} MB; largest {os.path.getsize(big) / 1e6:.1f} MB" if big else "")
    if pack > REPO_WARN:
        print("WARNING: over 1 GB. GitHub recommends repositories under 1 GB (strongly under 5 GB). "
              "Move new videos to GitHub Releases or Git LFS.")


p = argparse.ArgumentParser()
sp = p.add_subparsers(dest="cmd", required=True)
ad = sp.add_parser("add")
ad.add_argument("file")
ad.add_argument("--kind", required=True, choices=["short", "long", "instagram"])
ad.add_argument("--channel", choices=list(CHANNELS))
ad.add_argument("--new-version", action="store_true")
ad.add_argument("--id"); ad.add_argument("--title"); ad.add_argument("--description"); ad.add_argument("--description-file")
pu = sp.add_parser("push"); pu.add_argument("--no-push", action="store_true")
sp.add_parser("check")
hs = sp.add_parser("has"); hs.add_argument("kind"); hs.add_argument("id")


def cmd_has(a):  # exit 0 if this video is already in the repo (manifest or pending)
    es = load(MANIFEST, {"videos": []})["videos"] + load(PENDING, [])
    sys.exit(0 if any(e.get("id") == a.id and e["kind"] == a.kind for e in es) else 1)


a = p.parse_args()
{"add": cmd_add, "push": cmd_push, "check": cmd_check, "has": cmd_has}[a.cmd](a)
