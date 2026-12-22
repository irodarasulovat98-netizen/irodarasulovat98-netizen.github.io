#!/usr/bin/env python3
"""Monetization-risk audit of our YouTube channels (see studio/YOUTUBE_POLICY.md).

  python3 yt_audit.py [ml|ai ...] [--out report.md]

Read-only. It changes nothing on the channels, it only reports:
  * duplicates: same normalized title or same description start (public, scheduled or private)
  * batch uploads: 4+ videos published in the same minute (mass-production signal)
  * off-topic content that is public (e.g. DUDU KIDS on Money Leaks)
  * title-template overuse (the same phrase in many titles)
Exit code 1 if any HIGH finding exists.
Also provides existing_signatures(ch) for the pre-upload duplicate guard in yt_queue.py.
"""
import json, os, re, sys, importlib.util, collections

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("yt_api", os.path.join(HERE, "yt_api.py"))
y = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(y)

PHRASES = ["nobody told you", "nobody", "hidden", "secret", "you should", "nobody reads", "nobody uses"]


def norm_title(t):
    t = re.sub(r"#\w+", "", t.lower())
    return re.sub(r"[^a-z0-9$%]+", " ", t).strip()


def desc_key(d):
    return re.sub(r"\s+", " ", (d or "").strip().lower())[:120]


def fetch(ch):
    H = {"Authorization": "Bearer " + y.access(ch)}
    s, _, b = y.call("https://www.googleapis.com/youtube/v3/channels?part=contentDetails,statistics&mine=true", headers=H)
    c = json.loads(b)["items"][0]
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], ""
    while True:
        s, _, b = y.call("https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId="
                         + up + (f"&pageToken={tok}" if tok else ""), headers=H)
        d = json.loads(b)
        ids += [i["contentDetails"]["videoId"] for i in d["items"]]
        tok = d.get("nextPageToken")
        if not tok:
            break
    ids = list(dict.fromkeys(ids))  # the uploads playlist can list a video twice
    vids = []
    for k in range(0, len(ids), 50):
        s, _, b = y.call("https://www.googleapis.com/youtube/v3/videos?part=snippet,status,statistics,contentDetails&id="
                         + ",".join(ids[k:k + 50]), headers=H)
        for v in json.loads(b)["items"]:
            sn, st = v["snippet"], v["status"]
            vids.append(dict(id=v["id"], title=sn["title"], desc=sn.get("description", ""), pub=sn["publishedAt"][:16],
                             privacy=st["privacyStatus"], publishAt=st.get("publishAt"),
                             views=int(v["statistics"].get("viewCount", 0)), dur=v["contentDetails"]["duration"]))
    return c["statistics"], vids


def existing_signatures(ch):
    _, vids = fetch(ch)
    return {norm_title(v["title"]) for v in vids}, {desc_key(v["desc"]) for v in vids if desc_key(v["desc"])}


def live(v):
    return v["privacy"] == "public" or v.get("publishAt")


def audit(ch):
    stats, vids = fetch(ch)
    F = []
    # duplicates (union of title + description matches)
    parent = {v["id"]: v["id"] for v in vids}
    def find(a):
        while parent[a] != a:
            a = parent[a]
        return a
    for keyf in (lambda v: norm_title(v["title"]), lambda v: desc_key(v["desc"])):
        g = collections.defaultdict(list)
        for v in vids:
            if keyf(v):
                g[keyf(v)].append(v["id"])
        for L in g.values():
            for x in L[1:]:
                parent[find(x)] = find(L[0])
    groups = collections.defaultdict(list)
    for v in vids:
        groups[find(v["id"])].append(v)
    for L in groups.values():
        if len(L) > 1 and sum(1 for v in L if live(v)) > 1:
            L.sort(key=lambda v: v["pub"])
            F.append(("HIGH", "duplicate", f"'{L[0]['title'][:60]}': " + ", ".join(
                f"{v['id']}({v['privacy']}{', sched ' + v['publishAt'][:10] if v.get('publishAt') else ''}, {v['views']}v)" for v in L)
                + f" -> keep {L[0]['id']}"))
    # batch uploads
    per_min = collections.Counter((v.get("publishAt") or v["pub"])[:16] for v in vids if live(v))
    for m, n in per_min.items():
        if n >= 4:
            F.append(("MED", "batch-upload", f"{n} videos published at {m} UTC"))
    # off-topic public
    for v in vids:
        if ch == "ml" and "DUDU" in v["title"] and live(v):
            F.append(("HIGH", "off-topic", f"{v['id']} kids video is public on a finance channel: {v['title'][:60]}"))
    # title template overuse
    pub = [v for v in vids if live(v)]
    for p in PHRASES:
        n = sum(1 for v in pub if p in v["title"].lower())
        if pub and n / len(pub) > 0.25 and n >= 5:
            F.append(("MED", "title-template", f"'{p}' in {n}/{len(pub)} live titles"))
    return stats, len(vids), len(pub), F


def main():
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; del args[i:i + 2]
    chans = args or ["ml", "ai"]
    lines, high = [], False
    for ch in chans:
        stats, total, nlive, F = audit(ch)
        lines.append(f"## {ch}  (subs {stats.get('subscriberCount')}, views {stats.get('viewCount')}, videos {total}, live {nlive})")
        if not F:
            lines.append("- OK: no findings")
        for sev, kind, msg in F:
            high |= sev == "HIGH"
            lines.append(f"- **{sev}** {kind}: {msg}")
        lines.append("")
    rep = "\n".join(lines)
    print(rep)
    if out:
        open(out, "w").write(rep)
    sys.exit(1 if high else 0)


if __name__ == "__main__":
    main()
