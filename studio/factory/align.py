"""Exact scene timings: align the script words (tutorials.json or videos.json) to the Whisper words with difflib.
python3 align.py ID AUDIO_DIR  ->  AUDIO_DIR/ID.scenes.json  [t0 of every scene]"""
import json, re, sys, os, difflib

HERE = os.path.dirname(os.path.abspath(__file__))
vid, adir = sys.argv[1], sys.argv[2]
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}


def num_words(n):
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10 * 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], "hundred"] + (num_words(n % 100) if n % 100 else [])
    if n < 100000: return num_words(n // 1000) + ["thousand"] + (num_words(n % 1000) if n % 1000 else [])
    return [str(n)]


def toks(s):
    out = []
    for w in re.findall(r"[A-Za-z']+|\d[\d,]*", s):
        if w[0].isdigit():
            n = int(w.replace(",", "")); out += num_words(n)
        else:
            out.append(w.lower().replace("'", ""))
    return out


v = next(x for f in ("tutorials.json", "videos.json") for x in json.load(open(os.path.join(HERE, f))) if x["id"] == vid)
ws = json.load(open(os.path.join(adir, vid + ".words.json")))["words"]
S, owner = [], []
for i, sc in enumerate(v["scenes"]):
    t = toks(sc["say"]); S += t; owner += [i] * len(t)
T, ttime = [], []
for w in ws:
    for t in toks(w["word"]):
        T.append(t); ttime.append(w["start"])
m = difflib.SequenceMatcher(None, S, T, autojunk=False)
s2t = {}
for a, b, n in m.get_matching_blocks():
    for k in range(n): s2t[a + k] = b + k
starts, first = [], 0
for i in range(len(v["scenes"])):
    idx = [k for k in range(len(S)) if owner[k] == i]
    hit = next((k for k in idx if k in s2t), None)
    if hit is None:
        starts.append(None); continue
    # unmatched words before the first hit: back off ~0.33 s each
    starts.append(max(0.0, ttime[s2t[hit]] - 0.33 * (hit - idx[0])))
for i in range(len(starts)):  # fill gaps
    if starts[i] is None: starts[i] = starts[i - 1] + 2.0 if i else 0.0
starts[0] = 0.0
for i in range(1, len(starts)): starts[i] = max(starts[i], starts[i - 1] + 0.5)
json.dump([round(x, 3) for x in starts], open(os.path.join(adir, vid + ".scenes.json"), "w"))
print(vid, "matched", round(100 * len(s2t) / len(S)), "% of script words;", len(starts), "scenes")
