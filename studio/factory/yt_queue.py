#!/usr/bin/env python3
"""Upload "todo" items of a queue file through yt_api.py (direct YouTube Data API).

  python3 yt_queue.py <channel> <queue.json> [max]

Goes through todo items in publish_at order. A future publish_at uploads private + scheduled;
a past one uploads public now. Stops at the first error (e.g. quota or daily upload limit)
and records it on the item, which stays "todo". Never touches items that have a youtube_id.
"""
import json, os, subprocess, sys, tempfile, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
ch, qpath = sys.argv[1], sys.argv[2]
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 999

d = json.load(open(qpath))
items = d["items"] if "items" in d else d["queue"]
todo = sorted((x for x in items if x.get("status") == "todo" and not x.get("youtube_id")), key=lambda x: x.get("publish_at", ""))
now = dt.datetime.now(dt.timezone.utc)
done = 0
# Duplicate guard (studio/YOUTUBE_POLICY.md): never upload a video whose title or description already exists on the channel.
sys.path.insert(0, HERE)
from yt_audit import existing_signatures, norm_title, desc_key
seen_t, seen_d = existing_signatures(ch)
for x in todo[:cap]:
    if norm_title(x["title"]) in seen_t or (desc_key(x.get("description")) and desc_key(x.get("description")) in seen_d):
        x.update(status="skipped_duplicate", note="already on channel (duplicate guard)")
        json.dump(d, open(qpath, "w"), ensure_ascii=False, indent=2)
        print("SKIP duplicate", x["title"], flush=True)
        continue
    pa = x.get("publish_at")
    future = pa and dt.datetime.fromisoformat(pa) > now + dt.timedelta(minutes=20)
    meta = {"title": x["title"], "description": x.get("description", ""),
            "tags": x.get("tags") or ["ai", "chatgpt", "ai privacy", "ai tips"],
            "categoryId": x.get("category_id", "28"), "publishAt": pa if future else None}
    fd, mp = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as f:
        json.dump(meta, f)
    args = [sys.executable, os.path.join(HERE, "yt_api.py"), "upload", ch, x["video_url"], mp]
    if x.get("thumbnail_url"):
        args.append(x["thumbnail_url"])
    r = subprocess.run(args, capture_output=True, text=True)
    os.remove(mp)
    vid = next((l.split()[1] for l in r.stdout.splitlines() if l.startswith("VIDEO ")), None)
    if not vid:
        x["last_error"] = (r.stderr or r.stdout).strip()[-400:]
        json.dump(d, open(qpath, "w"), ensure_ascii=False, indent=2)
        print("STOP", x["title"], "|", x["last_error"], flush=True)
        break
    x.update(status="scheduled" if future else "published", youtube_id=vid, uploaded_via="yt_api",
             uploaded_at=now.date().isoformat())
    x.pop("last_error", None)
    json.dump(d, open(qpath, "w"), ensure_ascii=False, indent=2)
    seen_t.add(norm_title(x["title"])); seen_d.add(desc_key(x.get("description")))
    done += 1
    print("OK", vid, x["status"], pa if future else "now", x["title"], flush=True)
print("DONE", done, "left", sum(1 for y in items if y.get("status") == "todo"), flush=True)
