# Video factory

Turns the scripts in `videos.json` into finished videos: voiceover, animated scenes, burned-in captions.

1. `tts.py` — voiceover per video (Gemini TTS: Charon for AI Nobody Told You, Puck for Money Leaks) and word timings (Groq Whisper).
2. `template.html` — the animated design: hook text, settings path, toggle switch, lists, math, price tag, call to action, word-by-word captions.
3. `render.js` — draws every frame with Playwright and encodes it with ffmpeg (1080×1920 Shorts, 1920×1080 long versions).
4. `build_all.sh WORK_DIR` — builds everything, stitches the weekly long videos (`longs.json`) and hands every finished MP4 to `publish.py`.
5. `publish.py` — copies each finished MP4 into the repo, updates `studio/videos/manifest.json`, commits only those files and pushes, then prints the commit URL and direct file URLs. It never posts to YouTube or Instagram.

## Where finished videos go

| Folder | What |
|---|---|
| `studio/videos/shorts/ai/` | AI Nobody Told You Shorts |
| `studio/videos/shorts/money_leaks/` | Money Leaks Shorts |
| `studio/videos/long/ai/` | AI Nobody Told You long videos |
| `studio/videos/long/money_leaks/` | Money Leaks long videos |
| `studio/videos/instagram/` | Instagram reels |
| `studio/videos/manifest.json` | filename, channel, title, description, duration, format, upload date, sha256, link for every video |

Rules `publish.py` enforces: byte-for-byte copies (original quality, never re-encoded); an existing video is never overwritten or deleted (same content is skipped, a new version of a taken name becomes `_v2`, `_v3`, ...); files of 100 MB or more are refused with a pointer to GitHub Releases / Git LFS instead of being compressed; only the new videos and the manifest are committed, after a credential scan.

Instagram reel (made outside the factory):
`python3 publish.py add --kind instagram reel.mp4 --id ig_2026-12-08_guess_price_bali --title "..." --description-file caption.txt && python3 publish.py push`

`python3 publish.py check` shows the repo size and the largest video.

The files directly in `studio/videos/shorts/` and `studio/videos/long/` are the first batch (6 Dec), kept where they were so old links keep working; the same files are also in the channel folders.

To add a video: add an entry to `videos.json` (each scene = one spoken sentence + one visual), then run `build_all.sh`. Long videos are listed in `longs.json`.
Blender scene for the 3D subscription short: `blender/leak_scene.py`.
