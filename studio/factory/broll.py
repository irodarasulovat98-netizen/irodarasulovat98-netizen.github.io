"""Stock b-roll from Mixkit (free license, commercial use incl. YouTube allowed; clips are only
used inside our edited videos, never redistributed on their own).
  python3 broll.py search "laptop woman"        -> id<TAB>title lines
  python3 broll.py get ID OUT_DIR               -> OUT_DIR/ID.mp4 (1080p, falls back to 720p)
"""
import re, sys, os, html, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) studio-factory"}


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()


def search(q):
    slug = re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")
    h = fetch(f"https://mixkit.co/free-stock-video/{slug}/").decode("utf8", "replace")
    out, seen = [], set()
    for m in re.finditer(r'item-id-value="(\d+)"', h):
        i = m.group(1)
        if i in seen:
            continue
        seen.add(i)
        seg = h[m.start():m.start() + 4000]
        t = (re.search(r'overlay-link"[^>]*>\s*([^<]+?)\s*<', seg)
             or re.search(r'class="item-grid-card__title"[^>]*>\s*([^<]+)<', seg)
             or re.search(r'alt="([^"]+)"', seg) or re.search(r'title="([^"]+)"', seg))
        out.append((i, html.unescape(t.group(1).strip()) if t else "?"))
    return out


def get(i, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, f"{i}.mp4")
    if os.path.exists(dst):
        return dst
    for q in ("1080", "720"):
        try:
            data = fetch(f"https://assets.mixkit.co/videos/{i}/{i}-{q}.mp4")
            open(dst, "wb").write(data)
            return dst
        except Exception:  # noqa
            continue
    raise RuntimeError(f"no download for {i}")


if __name__ == "__main__":
    if sys.argv[1] == "search":
        for i, t in search(" ".join(sys.argv[2:])):
            print(f"{i}\t{t}")
    elif sys.argv[1] == "get":
        print(get(sys.argv[2], sys.argv[3]))
