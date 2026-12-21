#!/usr/bin/env python3
"""Give videos a look that has never been used before.

  python3 look_pick.py ID [ID ...]     assign + record a new look for each video (writes videos.json)
  python3 look_pick.py --stats         how many looks are used / left

A look = palette x headline font x background pattern x caption style x motion x layout.
Families: ai -> whiteboard ("wb"), ml -> paper cut-out ("paper"); --fam mix|wb|paper overrides.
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

# ---- style families chosen by the owner on 21 Dec 2026 ----
# AI channel -> whiteboard drawing ("wb"), Money Leaks -> paper cut-out ("paper").
# A family look = family palette x hand/paper font x texture x caption x motion x layout.
FAM_OF = {"ai": "wb", "ml": "paper"}
W = lambda **k: {**dict(good="#15803d", bad="#dc2626", line="rgba(0,0,0,.25)", sub="#444", onacc="#fff", tape="#f3e6b3", tapefg="#222", card="#ffffff", cardfg="#111"), **k}
FAMS = {
 "wb": dict(
  palettes={
   "classic": W(board="#fbfbf8", ink="#1a1a1a", acc="#d62828", pat="rgba(0,0,0,.06)", patop="1"),
   "warm":    W(board="#fff8ec", ink="#1d2b53", acc="#f26b1d", pat="rgba(120,80,0,.07)", patop="1"),
   "cool":    W(board="#f3f6f9", ink="#123b2b", acc="#1f6feb", pat="rgba(0,40,80,.07)", patop="1"),
   "grape":   W(board="#fcfcff", ink="#222", acc="#7c3aed", pat="rgba(80,0,160,.07)", patop="1"),
   "cocoa":   W(board="#fbf6ef", ink="#4a2c17", acc="#0f8b8d", pat="rgba(74,44,23,.07)", patop="1"),
   "chalk":   W(board="radial-gradient(circle at 50% 40%,#2f4a3a 0,#1d3127 70%,#14231b 100%)", ink="#f4f1e8", acc="#ffd166", pat="rgba(255,255,255,.05)", patop="1", sub="#d8d3c4", line="rgba(255,255,255,.3)", good="#7ee2a8", bad="#ff8a80", onacc="#14231b", card="#f4f1e8", cardfg="#14231b"),
   "ink":     W(board="#ffffff", ink="#0b1f44", acc="#e11d48", pat="rgba(0,0,0,.05)", patop="1"),
   "olive":   W(board="#fafaf0", ink="#2d2a1f", acc="#ca8a04", pat="rgba(60,60,0,.07)", patop="1"),
  },
  fonts=["Caveat", "PermanentMarker", "PatrickHand", "Kalam", "GochiHand", "ShantellSans"],
  bfont={"Caveat": "PatrickHand", "PermanentMarker": "PatrickHand", "PatrickHand": "PatrickHand", "Kalam": "Kalam", "GochiHand": "GochiHand", "ShantellSans": "ShantellSans"},
  bgps=["plain", "smudge", "grid", "dots", "lines"], caps=["ink", "under", "tape", "box"], anims=["draw", "drop", "sketch"]),
 "paper": dict(
  palettes={
   "kraft":   W(board="#c8a26b", fg="#2b1a0b", ink="#2b1a0b", acc="#d62828", card="#fdf6e3", cardfg="#2b1a0b", pat="rgba(80,50,10,.18)", patop="1"),
   "coral":   W(board="#ff8f70", fg="#3a0d06", ink="#3a0d06", acc="#1d3557", card="#fff4ea", cardfg="#3a0d06", pat="rgba(255,255,255,.18)", patop="1"),
   "mint":    W(board="#8fd3b6", fg="#0b3d2e", ink="#0b3d2e", acc="#e85d04", card="#fbfff7", cardfg="#0b3d2e", pat="rgba(0,60,40,.14)", patop="1"),
   "navy":    W(board="#1f3a68", fg="#fdf6e3", ink="#fdf6e3", acc="#ffb703", card="#fdf6e3", cardfg="#13213d", pat="rgba(255,255,255,.08)", patop="1", onacc="#13213d"),
   "mustard": W(board="#f2b134", fg="#2a1a00", ink="#2a1a00", acc="#2a6f97", card="#fffaf0", cardfg="#2a1a00", pat="rgba(120,70,0,.16)", patop="1"),
   "sky":     W(board="#9ccfe8", fg="#0b2840", ink="#0b2840", acc="#e63946", card="#ffffff", cardfg="#0b2840", pat="rgba(255,255,255,.25)", patop="1"),
   "lilac":   W(board="#c3b1e1", fg="#2a1446", ink="#2a1446", acc="#0f9d58", card="#fffdf7", cardfg="#2a1446", pat="rgba(255,255,255,.2)", patop="1"),
   "forest":  W(board="#2f5d3a", fg="#fdf6e3", ink="#fdf6e3", acc="#f4a261", card="#fdf6e3", cardfg="#1e3a25", pat="rgba(0,0,0,.18)", patop="1", onacc="#1e3a25"),
  },
  fonts=["BowlbyOne", "Fredoka", "RubikMonoOne", "ShantellSans", "Kalam"],
  bfont={"BowlbyOne": "Fredoka", "Fredoka": "Fredoka", "RubikMonoOne": "Fredoka", "ShantellSans": "ShantellSans", "Kalam": "Kalam"},
  bgps=["fiber", "grain", "corrugated", "confetti", "plain"], caps=["sticker", "tape", "label", "outline"], anims=["slide", "fall", "flip"]),
}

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


def pick(vid, used, fam="mix"):
    rnd = random.Random(vid)
    if fam != "mix":
        F = FAMS[fam]
        dims = (F["palettes"], F["fonts"], F["bgps"], F["caps"], F["anims"], LAYS)
        used = [u for u in used if u.get("fam", "mix") == fam]
    else:
        dims = (PALETTES, FONTS, PATTERNS, CAPS, ANIMS, LAYS)
        used = [u for u in used if u.get("fam", "mix") == "mix"]
    combos = set(key(u) for u in used)
    pairs = set((u["palette"], u["font"]) for u in used)
    all_pairs = len(dims[0]) * len(dims[1])
    last = used[-1] if used else None
    cands = []
    for c in itertools.product(*dims):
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
    args = sys.argv[1:]
    famarg = None
    if args[:1] == ["--fam"]:
        famarg, args = args[1], args[2:]
    if args == ["--stats"]:
        for fam in ["mix"] + list(FAMS):
            if fam == "mix":
                dims = (PALETTES, FONTS, PATTERNS, CAPS, ANIMS, LAYS)
            else:
                F = FAMS[fam]; dims = (F["palettes"], F["fonts"], F["bgps"], F["caps"], F["anims"], LAYS)
            total = 1
            for d in dims: total *= len(d)
            us = [u for u in used if u.get("fam", "mix") == fam]
            print(f"{fam}: used {len(us)} of {total} looks")
        return
    videos = json.load(open(VIDEOS))
    byid = {v["id"]: v for v in videos}
    done = {u["video"] for u in used}
    for vid in args:
        v = byid[vid]
        fam = famarg or FAM_OF.get(v["channel"], "mix")
        c = pick(vid + "|" + str(len(used)), used, fam)
        if fam == "mix":
            v["look"] = dict(c, palette=dict(PALETTES[c["palette"]], name=c["palette"]))
        else:
            F = FAMS[fam]
            v["look"] = dict(c, fam=fam, bfont=F["bfont"][c["font"]], palette=dict(F["palettes"][c["palette"]], name=c["palette"]))
        used.append(dict(c, fam=fam, video=vid, channel=v["channel"], rerender=vid in done))
        print(vid, fam, " ".join(f"{k}={c[k]}" for k in KEYS))
    json.dump(videos, open(VIDEOS, "w"), ensure_ascii=False, indent=1)
    json.dump(used, open(USED, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
