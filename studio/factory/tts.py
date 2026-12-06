"""Voiceover + word timings for every video in videos.json.
Gemini TTS (voice per channel) -> WAV, Groq Whisper -> word timestamps.
Usage: python3 tts.py OUT_DIR [video_id ...]
Skips videos that already have a .wav and .words.json in OUT_DIR."""
import json, sys, os, base64, subprocess, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
ONLY = set(sys.argv[2:])
VOICE = {"ai": "Charon", "ml": "Puck"}
STYLE = {
    "ai": "Read this like a calm, confident tech YouTuber revealing a secret to a friend. Clear, natural, medium-fast pace:",
    "ml": "Read this like a friendly, punchy personal-finance YouTuber talking to a friend. Energetic but natural, quick pace:",
}
MODELS = ["gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview", "gemini-3.8-flash-tts"]
os.makedirs(OUT, exist_ok=True)


def post(url, body, headers):
    r = urllib.request.Request(url, data=body, headers=headers)
    return json.load(urllib.request.urlopen(r, timeout=300))


def tts(text, ch, wav):
    body = json.dumps({"contents": [{"parts": [{"text": f"{STYLE[ch]} {text}"}]}],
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
    r = subprocess.run(["curl", "-s", "https://api.groq.com/openai/v1/audio/transcriptions",
                        "-H", "Authorization: Bearer proxy-injected", "-F", f"file=@{wav}",
                        "-F", "model=whisper-large-v3-turbo", "-F", "response_format=verbose_json",
                        "-F", "timestamp_granularities[]=word"], capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    json.dump({"text": d["text"], "words": d["words"]}, open(out, "w"))


for v in json.load(open(os.path.join(HERE, "videos.json"))):
    if ONLY and v["id"] not in ONLY:
        continue
    wav = os.path.join(OUT, v["id"] + ".wav")
    wj = os.path.join(OUT, v["id"] + ".words.json")
    if os.path.exists(wav) and os.path.exists(wj):
        print("skip", v["id"]); continue
    text = " ".join(s["say"] for s in v["scenes"])
    try:
        m = tts(text, v["channel"], wav)
        words(wav, wj)
        print("ok", v["id"], m, flush=True)
    except Exception as e:
        print("FAIL", v["id"], e, flush=True)
    time.sleep(2)
