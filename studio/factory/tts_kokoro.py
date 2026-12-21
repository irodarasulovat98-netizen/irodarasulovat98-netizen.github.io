"""Fixed channel voices (Kokoro, local, free). Use this instead of tts.py for long-form videos.
  Money Leaks (ml) = af_heart, female, warm EQ, NO pitch shift.
  AI Nobody Told You (ai) = am_adam, male, expressive (per-line mood -> speed).
Usage: python3 tts_kokoro.py MODEL_DIR OUT_DIR VIDEO_ID
  MODEL_DIR holds kokoro-v1.0.onnx + voices-v1.0.bin (github.com/thewh1teagle/kokoro-onnx releases).
Writes OUT_DIR/ID.wav and OUT_DIR/ID.scenes.json (exact scene starts). Word timings: run tts.py's Groq whisper step."""
import json, re, subprocess, sys, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VOICE = {"ml": "af_heart", "ai": "am_adam"}
MOOD_SPEED = {"hook": 1.05, "q": 1.0, "reveal": 0.92, "nope": 1.0, "hype": 1.1, "calm": 0.9}
EQ = {"ml": "highpass=f=70,equalizer=f=220:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.5:g=-1.5,equalizer=f=9000:t=q:w=1:g=1,",
      "ai": "highpass=f=60,"}
SAY = [(r"\bAPR\b", "A.P.R."), (r"\bNFCC\b", "N.F.C.C."), (r"\bAI\b", "A.I.")]

md, out, vid = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
v = next(x for f in ("videos.json", "tutorials.json") if os.path.exists(os.path.join(here, f))
         for x in json.load(open(os.path.join(here, f))) if x["id"] == vid)
ch = v["channel"]
k = Kokoro(os.path.join(md, "kokoro-v1.0.onnx"), os.path.join(md, "voices-v1.0.bin"))
parts, starts, t = [], [], 0.0
for s in v["scenes"]:
    txt = s["say"]
    for a, b in SAY: txt = re.sub(a, b, txt)
    a, sr = k.create(txt, voice=VOICE[ch], speed=MOOD_SPEED.get(s.get("mood"), 1.0) if ch == "ai" else 1.0, lang="en-us")
    gap = np.zeros(int(sr * (0.55 if s["v"].get("type") == "chapter" else 0.3)), dtype=a.dtype)
    starts.append(round(t, 3)); parts += [a, gap]; t += (len(a) + len(gap)) / sr
os.makedirs(out, exist_ok=True)
raw = os.path.join(out, vid + ".raw.wav"); sf.write(raw, np.concatenate(parts), sr)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", EQ[ch] + "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-ar", "48000", "-ac", "1", os.path.join(out, vid + ".wav")], check=True)
os.remove(raw)
json.dump(starts, open(os.path.join(out, vid + ".scenes.json"), "w"))
print(vid, ch, VOICE[ch], round(t, 1), "s")
