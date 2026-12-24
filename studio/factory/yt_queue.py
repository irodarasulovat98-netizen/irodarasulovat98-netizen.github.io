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

import random
MIN_GAP_H = 20
def channel_times(ch):
    import yt_api as y
    H = {"Authorization": "Bearer " + y.access(ch)}
    s, _, b = y.call("https://www.googleapis.com/youtube/v3/search?part=id&forMine=true&type=video&maxResults=50&order=date", headers=H)
    ids = [i["id"]["videoId"] for i in json.loads(b).get("items", [])]
    out = []
    if ids:
        s, _, b = y.call("https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id=" + ",".join(ids), headers=H)
        for it in json.loads(b).get("items", []):
            t = it["status"].get("publishAt") or it["snippet"]["publishedAt"]
            out.append(dt.datetime.fromisoformat(t.replace("Z", "+00:00")))
    return out
taken = channel_times(ch)
now_uploads = 0
def spread_time(pa, taken):
    """Return an ISO time that is not on :00/:30, not a copy of another video's minute, and >= MIN_GAP_H from all others."""
    global now_uploads
    t = dt.datetime.fromisoformat(pa) if pa else now
    if t <= now + dt.timedelta(minutes=20):
        if now_uploads >= 1 or any(abs((now - o).total_seconds()) < MIN_GAP_H * 3600 for o in taken):
            # move it into the future instead of uploading several at once
            t = now + dt.timedelta(hours=MIN_GAP_H)
        else:
            now_uploads += 1
            return now.isoformat()
    if t.minute in (0, 30) or t.second:
        t = t.replace(minute=random.choice([m for m in range(3, 57) if m not in (29, 30, 31)]), second=0, microsecond=0)
    while any(abs((t - o).total_seconds()) < MIN_GAP_H * 3600 for o in taken):
        t = t + dt.timedelta(hours=random.choice([22, 23, 25, 26]), minutes=random.randint(-40, 40))
    return t.isoformat()
for x in todo[:cap]:
    if norm_title(x["title"]) in seen_t or (desc_key(x.get("description")) and desc_key(x.get("description")) in seen_d):
        x.update(status="skipped_duplicate", note="already on channel (duplicate guard)")
        json.dump(d, open(qpath, "w"), ensure_ascii=False, indent=2)
        print("SKIP duplicate", x["title"], flush=True)
        continue
    pa = x.get("publish_at")
    # Timing rule (YOUTUBE_POLICY.md, owner 2026-12-24): never two videos at the same time, no fixed clock slot.
    # Every video gets its own day-time with random minutes, at least MIN_GAP_H hours from any other video on the channel.
    pa = spread_time(pa, taken)
    if pa is None:
        print("STOP: only one publish-now upload per run (no batch uploads)", flush=True)
        break
    taken.append(dt.datetime.fromisoformat(pa))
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
