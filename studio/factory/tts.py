"""Voiceover + word timings for every video in videos.json.
Gemini TTS (voice per channel) -> WAV, Groq Whisper -> word timestamps.
Usage: python3 tts.py OUT_DIR [video_id ...]
Skips videos that already have a .wav and .words.json in OUT_DIR."""
import json, sys, os, base64, subprocess, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[2] if sys.argv[1] == "--strip" else sys.argv[1]
ONLY = set(sys.argv[2:]) if sys.argv[1] != "--strip" else set()
# NOTE: fixed channel voices are Kokoro (ml=af_heart, ai=am_adam) via tts_kokoro.py; Gemini voices below are fallback only.
VOICE = {"ai": "Charon", "ml": "Puck"}
STYLE = {
    "ai": "Read this like a calm, confident tech YouTuber revealing a secret to a friend. Clear, natural, medium-fast pace:",
    "ml": "Read this like a friendly, punchy personal-finance YouTuber talking to a friend. Energetic but natural, quick pace:",
    "ai_tutorial": "Read this like a patient, friendly tech teacher walking a viewer through their screen step by step. Warm, clear, unhurried pace with natural pauses:",
    "ml_tutorial": "Read this like a warm, down-to-earth personal-finance teacher guiding a friend through a spreadsheet step by step. Clear, relaxed, unhurried pace with natural pauses:",
}
MODELS = ["gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview", "gemini-3.8-flash-tts"]
os.makedirs(OUT, exist_ok=True)


def post(url, body, headers):
    r = urllib.request.Request(url, data=body, headers=headers)
    return json.load(urllib.request.urlopen(r, timeout=300))


def tts(text, ch, wav, style=None):
    body = json.dumps({"contents": [{"parts": [{"text": f"{STYLE[style or ch]} {text}"}]}],
                       "generationConfig": {"responseModalities": ["AUDIO"],
                                            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE[ch]}}}}}).encode()
    last = None
    for m in MODELS:
        try:
            d = post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", body,
                     {"Content-Type": "application/json", "x-goog-api-key": "proxy-injected"})
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            open(wav + ".pcm", "wb").write(pcm)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", wav + ".pcm",
                            "-af", "silenceremove=start_periods=1:start_threshold=-50dB,apad=pad_dur=0.6", wav], check=True)
            os.remove(wav + ".pcm")
            return m
        except urllib.error.HTTPError as e:
            last = f"{m}: {e.code} {e.read()[:120]!r}"
        except Exception as e:  # noqa
            last = f"{m}: {e}"
    raise RuntimeError(last)


def words(wav, out):
    mp3 = wav[:-4] + ".asr.mp3"  # smaller upload (Groq limit 25 MB) for long voiceovers
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "64k", mp3], check=True)
    r = subprocess.run(["curl", "-s", "https://api.groq.com/openai/v1/audio/transcriptions",
                        "-H", "Authorization: Bearer proxy-injected", "-F", f"file=@{mp3}",
                        "-F", "model=whisper-large-v3-turbo", "-F", "response_format=verbose_json",
                        "-F", "timestamp_granularities[]=word"], capture_output=True, text=True, check=True)
    os.remove(mp3)
    d = json.loads(r.stdout)
    json.dump({"text": d["text"], "words": d["words"]}, open(out, "w"))


def strip_leaks(wav, wj):
    """Gemini TTS sometimes reads the style instruction aloud at the start of a chunk.
    Find 'Read this like ... pauses/pace:' in the word timings, cut it out of the WAV, re-time the words."""
    ws = json.load(open(wj))["words"]
    norm = lambda x: "".join(c for c in x.lower() if c.isalnum())
    cuts, i = [], 0
    while i < len(ws) - 2:
        if norm(ws[i]["word"]) == "read" and norm(ws[i + 1]["word"]) == "this" and norm(ws[i + 2]["word"]) == "like":
            j = i + 3
            while j < min(len(ws), i + 45) and not any(k in norm(ws[j]["word"]) for k in ("pauses", "pace")):
                j += 1
            if j < len(ws) and norm(ws[j]["word"]) == "pace" and j + 1 < len(ws) and "pauses" in norm(ws[min(j + 3, len(ws) - 1)]["word"]):
                j = min(j + 3, len(ws) - 1)
            cuts.append((max(0, ws[i]["start"] - 0.05), ws[j]["end"] + 0.12)); i = j + 1
        else:
            i += 1
    if not cuts:
        return 0
    keep, t = [], 0.0
    for a, b in cuts:
        keep.append(f"between(t,{t:.3f},{a:.3f})"); t = b
    keep.append(f"gte(t,{t:.3f})")
    tmp = wav + ".cut.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", f"aselect='{'+'.join(keep)}',asetpts=N/SR/TB", tmp], check=True)
    os.replace(tmp, wav)
    words(wav, wj)
    return len(cuts)


if len(sys.argv) > 2 and sys.argv[1] == "--strip":  # python3 tts.py --strip OUT_DIR ID...
    for vid in sys.argv[3:]:
        print("stripped", vid, strip_leaks(os.path.join(sys.argv[2], vid + ".wav"), os.path.join(sys.argv[2], vid + ".words.json")))
    sys.exit(0)

ALL = json.load(open(os.path.join(HERE, "videos.json")))
if os.path.exists(os.path.join(HERE, "tutorials.json")):
    ALL += json.load(open(os.path.join(HERE, "tutorials.json")))
for v in ALL:
    if ONLY and v["id"] not in ONLY:
        continue
    wav = os.path.join(OUT, v["id"] + ".wav")
    wj = os.path.join(OUT, v["id"] + ".words.json")
    if os.path.exists(wav) and os.path.exists(wj):
        print("skip", v["id"]); continue
    style = v["channel"] + "_tutorial" if v.get("format") == "tutorial" else None
    chunks, cur = [], ""
    for sc in v["scenes"]:  # long videos: voice in chunks of ~1800 chars, then join
        if cur and len(cur) + len(sc["say"]) > 1800:
            chunks.append(cur); cur = ""
        cur = (cur + " " + sc["say"]).strip()
    chunks.append(cur)
    try:
        if len(chunks) == 1:
            m = tts(chunks[0], v["channel"], wav, style)
        else:
            parts = []
            for i, c in enumerate(chunks):
                pw = f"{wav}.part{i}.wav"; m = tts(c, v["channel"], pw, style); parts.append(pw); time.sleep(2)
            lst = wav + ".txt"
            open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", wav], check=True)
            for x in parts + [lst]:
                os.remove(x)
        words(wav, wj)
        n = strip_leaks(wav, wj)
        print("ok", v["id"], m, f"(removed {n} spoken style prompts)" if n else "", flush=True)
    except Exception as e:
        print("FAIL", v["id"], e, flush=True)
    time.sleep(2)
