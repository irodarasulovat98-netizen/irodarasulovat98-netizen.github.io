#!/usr/bin/env python3
"""Give videos a look that has never been used before.

  python3 look_pick.py ID [ID ...]     assign + record a new look for each video (writes videos.json)
  python3 look_pick.py --stats         how many looks are used / left

A look = palette x headline font x background pattern x caption style x motion x layout.
Rules (owner, 20 Dec 2026: "no video style may ever repeat"):
  * the whole combination is never used twice, on either channel;
  * the palette+font pair is not reused until every pair has been used once;
  * a video differs from the previous video in EVERY part.
Used looks are kept in looks_used.json (committed), so the rule survives new sessions.
"""
import json, os, random, sys, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
USED = os.path.join(HERE, "looks_used.json")
VIDEOS = os.path.join(HERE, "videos.json")

D = "#ffffff"
PALETTES = {
    "navy":    dict(bg="radial-gradient(circle at 50% 38%,#0f3f82 0,#011c3f 48%,#000610 100%)", fg=D, sub="#d6deea", acc="#f5c400", card="#f4f5f8", cardfg="#111", line="rgba(255,255,255,.25)", ct="#6b7280", pat="#5aa0ff", patop=".13", onacc="#111"),
    "ember":   dict(bg="radial-gradient(circle at 50% 35%,#2a2420 0,#15110e 60%,#080605 100%)", fg=D, sub="#d9cfbd", acc="#ff3b30", card="#e8dcc2", cardfg="#111", line="#c9b993", ct="#8a1c1c", pat="#ffffff", patop=".07", onacc="#fff"),
    "ivory":   dict(bg="#f1ece2", fg="#141414", sub="#555", acc="#d62828", card="#ffffff", cardfg="#141414", line="#d8d2c6", ct="#d62828", pat="#ddd5c4", patop=".6", onacc="#fff", light=1),
    "matrix":  dict(bg="radial-gradient(circle at 50% 40%,#08160f 0,#030807 70%)", fg="#d8ffe8", sub="#8fd9ae", acc="#39ff88", card="#0b1611", cardfg="#d8ffe8", line="#1f3a2b", ct="#39ff88", pat="#39ff88", patop=".14", onacc="#04120a"),
    "violet":  dict(bg="linear-gradient(160deg,#1a0533 0,#3b0f6b 45%,#0b0220 100%)", fg=D, sub="#e2d4ff", acc="#00e5ff", card="rgba(255,255,255,.12)", cardfg="#fff", line="rgba(255,255,255,.18)", ct="#ff9ef0", pat="#ff4fd8", patop=".10", onacc="#05121a"),
    "teal":    dict(bg="radial-gradient(circle at 40% 30%,#00596b 0,#003b46 45%,#001417 100%)", fg=D, sub="#c8e6ea", acc="#ffb703", card="#fefae0", cardfg="#111", line="rgba(255,255,255,.22)", ct="#0b6e7f", pat="#8ee3ef", patop=".10", onacc="#111"),
    "sand":    dict(bg="linear-gradient(180deg,#f6e7c8 0,#ead3a2 100%)", fg="#2b1d0e", sub="#5b4630", acc="#1d4ed8", card="#ffffff", cardfg="#2b1d0e", line="#e3d2ad", ct="#1d4ed8", pat="#c9ad75", patop=".35", onacc="#fff", light=1),
    "crimson": dict(bg="radial-gradient(circle at 50% 30%,#5c0618 0,#3a0410 45%,#0d0003 100%)", fg=D, sub="#ffd9cc", acc="#ffd6a5", card="#fff1e6", cardfg="#1a0006", line="rgba(255,214,165,.3)", ct="#9d0208", pat="#ffd6a5", patop=".08", onacc="#1a0006"),
    "slate":   dict(bg="linear-gradient(200deg,#1e293b 0,#0f172a 100%)", fg="#f8fafc", sub="#cbd5e1", acc="#a3e635", card="#f8fafc", cardfg="#0f172a", line="rgba(255,255,255,.2)", ct="#4d7c0f", pat="#94a3b8", patop=".12", onacc="#0f172a"),
    "mint":    dict(bg="#e6f4ea", fg="#0b3d2e", sub="#2f5d4f", acc="#e85d04", card="#ffffff", cardfg="#0b3d2e", line="#cfe6d6", ct="#e85d04", pat="#9fd1b3", patop=".45", onacc="#fff", light=1),
}
FONTS = ["black", "mono", "serif", "italic", "light"]
PATTERNS = ["grid", "scan", "lines", "diag", "dots", "none"]
CAPS = ["outline", "box", "marker", "lower", "pill", "underline"]
ANIMS = ["pop", "rise", "fade", "stamp"]
LAYS = ["A", "B", "C", "D"]
KEYS = ["palette", "font", "bgp", "cap", "anim", "lay"]

# the five named looks used before this system existed, as their closest combinations
LEGACY = {
    "blueprint": dict(palette="navy", font="black", bgp="grid", cap="outline", anim="pop", lay="A"),
    "dossier": dict(palette="ember", font="black", bgp="scan", cap="box", anim="stamp", lay="B"),
    "paper": dict(palette="ivory", font="serif", bgp="lines", cap="marker", anim="rise", lay="C"),
    "terminal": dict(palette="matrix", font="mono", bgp="scan", cap="lower", anim="fade", lay="A"),
    "neon": dict(palette="violet", font="italic", bgp="diag", cap="pill", anim="rise", lay="D"),
}


def load_used():
    if os.path.exists(USED):
        return json.load(open(USED))
    # first run: every already-made video counts as using its look
    used = []
    for v in json.load(open(VIDEOS)):
        lk = v.get("look") or "blueprint"
        c = LEGACY[lk] if isinstance(lk, str) else {k: (lk["palette"]["name"] if k == "palette" else lk[k]) for k in KEYS}
        used.append(dict(c, video=v["id"], channel=v["channel"]))
    return used


def key(c):
    return tuple(c[k] for k in KEYS)


def pick(vid, used):
    rnd = random.Random(vid)
    combos = set(key(u) for u in used)
    pairs = set((u["palette"], u["font"]) for u in used)
    all_pairs = len(PALETTES) * len(FONTS)
    last = used[-1] if used else None
    cands = []
    for c in itertools.product(PALETTES, FONTS, PATTERNS, CAPS, ANIMS, LAYS):
        if c in combos:
            continue
        if len(pairs) < all_pairs and (c[0], c[1]) in pairs:
            continue
        if last and any(c[i] == last[k] for i, k in enumerate(KEYS)):
            continue
        cands.append(c)
    if not cands:
        sys.exit("no unused look left: add a palette or font to look_pick.py")
    return dict(zip(KEYS, rnd.choice(cands)))


def main():
    used = load_used()
    if sys.argv[1:] == ["--stats"]:
        total = len(PALETTES) * len(FONTS) * len(PATTERNS) * len(CAPS) * len(ANIMS) * len(LAYS)
        print(f"used {len(used)} of {total} looks; palette+font pairs used "
              f"{len(set((u['palette'], u['font']) for u in used))} of {len(PALETTES) * len(FONTS)}")
        return
    videos = json.load(open(VIDEOS))
    byid = {v["id"]: v for v in videos}
    done = {u["video"] for u in used}
    for vid in sys.argv[1:]:
        v = byid[vid]
        c = pick(vid + "|" + str(len(used)), used)
        v["look"] = dict(c, palette=dict(PALETTES[c["palette"]], name=c["palette"]))
        used.append(dict(c, video=vid, channel=v["channel"], rerender=vid in done))
        print(vid, " ".join(f"{k}={c[k]}" for k in KEYS))
    json.dump(videos, open(VIDEOS, "w"), ensure_ascii=False, indent=1)
    json.dump(used, open(USED, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
