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

## Shorts script rule: "teaser" format (from 11 Dec 2026, new Shorts only)

Every NEW Short in `videos.json` follows this structure (already-made Shorts stay as they are). Source: `youtube/SIRLI_ARXIV_TAHLIL.md` in the studio repo, the mechanics only, never another channel's stories.

1. **0–3 s hook:** one specific, surprising, checked fact (a number, a setting, a date). No generic opener.
2. **Middle:** half the answer plus one vivid detail.
3. **Cliffhanger:** "How to turn it off, plus N more, is in the full video on my channel. Tap my name." The full answer MUST really be in an existing long video or tutorial: no fake teasers.
4. **CTA:** one comment question ("Which one surprised you? Tell me in the comments.") + Subscribe.
5. **Last 1–2 s:** end card with the channel name and "FULL VIDEO ↑".
6. Description: first line = the hook, then `Full video: <link to that long video>`, then sources.

Facts stay true and sourced (AI: official docs/help pages; Money Leaks: plain-spoken but correct). Split a topic into a numbered series (Part 1/2/3) when it is too big for one Short.

## Every video looks different (from 20 Dec 2026)

Approved extra look: **sketch** (hand-drawn colored pencil). Prompt, animation and rules: `styles/SKETCH_STYLE.md`; template: `styles/sketch_reel_template.html`.


YouTube's "inauthentic / mass-produced content" policy can remove monetization from channels whose videos
are all the same template. So:

- **Look:** each entry in `videos.json` sets `"look"`: `blueprint` (original blue grid), `dossier` (case-file, red,
  mono type, stamp animation), `paper` (light editorial, serif, highlighter captions), `terminal` (green console,
  mono, lowercase captions), `neon` (purple glass, italic, pill captions). Looks change background, fonts, colours,
  caption style and position, header and progress-bar position, entrance animation and caption chunk size.
  Never give two videos in a row the same look on one channel.
- **Structure:** don't repeat the same scene sequence (hook → quote → list → steps → cta) in every Short. Vary the
  order, the scene types and the length.
- **Substance matters most:** every script is its own researched idea with a checkable source. Visual variety alone
  does not satisfy the policy.
- Whisper can mishear words (e.g. "PINs" → "pens"): compare `*.words.json` with the script before rendering.

## Owner feedback: next tutorials (2026-12-21)
tut_ml02 was published as-is, but the owner said it missed the brief. Every next long video must:
- **Draw what is being said.** Each line gets its own illustration drawn on screen in sync with the words. Generic icons don't count. A scene shows the object or action the narrator names: a card being cut, a snowball growing, a bill shrinking.
- **Be interesting and mysterious.** Open loops ("there's one trick card companies hate; we'll get to it"), reveals, suspense pacing, darker/teaser moments. No flat lecture rhythm.
- **Use the fixed voices** in tts_kokoro.py: ML = af_heart, AI = am_adam with moods.
