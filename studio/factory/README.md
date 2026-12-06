# Video factory

Turns the scripts in `videos.json` into finished videos: voiceover, animated scenes, burned-in captions.

1. `tts.py` — voiceover per video (Gemini TTS: Charon for AI Nobody Told You, Puck for Money Leaks) and word timings (Groq Whisper).
2. `template.html` — the animated design: hook text, settings path, toggle switch, lists, math, price tag, call to action, word-by-word captions.
3. `render.js` — draws every frame with Playwright and encodes it with ffmpeg (1080×1920 Shorts, 1920×1080 long versions).
4. `build_all.sh WORK_DIR OUT_DIR` — builds everything and stitches the two weekly long videos.

To add a video: add an entry to `videos.json` (each scene = one spoken sentence + one visual), then run `build_all.sh`.
Blender scene for the 3D subscription short: `blender/leak_scene.py`.
