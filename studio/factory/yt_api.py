"""Direct YouTube Data API uploader (own Google Cloud project, 100 uploads/day).

The OAuth token lives OUTSIDE the repo (default ~/.yt_token_<channel>.json, chmod 600)
and is never printed or committed.

usage:
  python3 yt_api.py auth   <channel> <client_secret.json>   # device flow: prints a code for google.com/device
  python3 yt_api.py whoami <channel>                         # channel title + id the token belongs to
  python3 yt_api.py upload <channel> <video.mp4|https-url> <meta.json> [thumb.png|https-url]
meta.json: {"title","description","tags":[...],"categoryId":"28","publishAt":"2026-12-14T06:00:00+05:00"|null}
  with publishAt -> uploaded private and YouTube makes it public then; without -> public now.
"""
import json, os, sys, tempfile, time, urllib.error, urllib.parse, urllib.request

SCOPE = "https://www.googleapis.com/auth/youtube"


def tok_path(ch):
    return os.path.expanduser(os.environ.get("YT_TOKEN_DIR", "~")) + f"/.yt_token_{ch}.json"


def call(url, data=None, headers=None, method=None, form=False):
    body = urllib.parse.urlencode(data).encode() if form else data
    req = urllib.request.Request(url, data=body, headers=headers or {}, method=method or ("POST" if body is not None else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def auth(ch, secret):
    c = json.load(open(secret))
    c = c.get("installed") or c.get("web") or c
    cid, cs = c["client_id"], c["client_secret"]
    s, _, b = call("https://oauth2.googleapis.com/device/code", {"client_id": cid, "scope": SCOPE}, form=True)
    d = json.loads(b)
    if s != 200:
        sys.exit(f"device code error {s}: {d.get('error')} {d.get('error_description', '')}")
    print(f"OPEN {d['verification_url']}  CODE {d['user_code']}", flush=True)
    while True:
        time.sleep(d.get("interval", 5))
        s, _, b = call("https://oauth2.googleapis.com/token", {"client_id": cid, "client_secret": cs,
                       "device_code": d["device_code"], "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}, form=True)
        r = json.loads(b)
        if s == 200:
            r.update(client_id=cid, client_secret=cs)
            p = tok_path(ch)
            fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as f:
                json.dump(r, f)
            print("AUTH OK", flush=True)
            return
        if r.get("error") not in ("authorization_pending", "slow_down"):
            sys.exit(f"auth error: {r.get('error')}")


def access(ch):
    t = json.load(open(tok_path(ch)))
    s, _, b = call("https://oauth2.googleapis.com/token", {"client_id": t["client_id"], "client_secret": t["client_secret"],
                   "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}, form=True)
    if s != 200:
        sys.exit(f"token refresh failed ({s}): run auth again")
    return json.loads(b)["access_token"]


def whoami(ch):
    at = access(ch)
    s, _, b = call("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", headers={"Authorization": f"Bearer {at}"})
    for it in json.loads(b).get("items", []):
        print(it["id"], it["snippet"]["title"])


def local(path_or_url, suffix):
    if not path_or_url.startswith("http"):
        return path_or_url
    fd, p = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    urllib.request.urlretrieve(path_or_url, p)
    return p


def upload(ch, video, meta_path, thumb=None):
    at = access(ch)
    m = json.load(open(meta_path))
    body = {"snippet": {"title": m["title"][:100], "description": m.get("description", "")[:5000],
                        "tags": m.get("tags") or [], "categoryId": str(m.get("categoryId", "28"))},
            "status": {"selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    if m.get("publishAt"):
        body["status"].update(privacyStatus="private", publishAt=m["publishAt"])
    else:
        body["status"]["privacyStatus"] = "public"
    vp = local(video, ".mp4")
    size = os.path.getsize(vp)
    s, h, b = call("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                   json.dumps(body).encode(), {"Authorization": f"Bearer {at}", "Content-Type": "application/json; charset=UTF-8",
                   "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    if s != 200:
        sys.exit(f"init error {s}: {b[:400].decode(errors='replace')}")
    with open(vp, "rb") as f:
        s, _, b = call(h["Location"], f.read(), {"Authorization": f"Bearer {at}", "Content-Type": "video/mp4"}, method="PUT")
    if s not in (200, 201):
        sys.exit(f"upload error {s}: {b[:400].decode(errors='replace')}")
    v = json.loads(b)
    print("VIDEO", v["id"], v["status"].get("privacyStatus"), v["status"].get("publishAt", ""), flush=True)
    if thumb:
        tp = local(thumb, ".png")
        ct = "image/png" if tp.endswith(".png") else "image/jpeg"
        s, _, b = call(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={v['id']}",
                       open(tp, "rb").read(), {"Authorization": f"Bearer {at}", "Content-Type": ct})
        print("THUMB", s, "" if s == 200 else b[:200].decode(errors="replace"), flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "auth":
        auth(sys.argv[2], sys.argv[3])
    elif cmd == "whoami":
        whoami(sys.argv[2])
    elif cmd == "upload":
        upload(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
