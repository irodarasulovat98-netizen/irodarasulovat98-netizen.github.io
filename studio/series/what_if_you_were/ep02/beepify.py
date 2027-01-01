"""Replace spoken beep/boop/peep with robot tones (see beepify.md).
usage: python3 beepify.py vo_fast.wav words.json out.wav"""
import json, sys, re
import numpy as np, soundfile as sf

def tone(kind, sr):
    if kind == 'boop':
        n = int(0.16 * sr); t = np.arange(n) / sr
        f = np.linspace(700, 420, n)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.5
    else:
        parts = []
        for fr in (1320, 1760):
            n = int(0.09 * sr); t = np.arange(n) / sr
            parts.append(np.tanh(3 * np.sin(2 * np.pi * fr * t)) * 0.8)
            parts.append(np.zeros(int(0.02 * sr)))
        s = np.concatenate(parts)
    env = np.minimum(1, np.minimum(np.arange(len(s)), np.arange(len(s))[::-1]) / (0.005 * sr))
    return s * env * 0.32

def main(wav, words, out):
    a, sr = sf.read(wav)
    if a.ndim > 1: a = a.mean(1)
    ws = json.load(open(words))['words']
    n = 0
    for w in ws:
        k = re.sub(r'[^a-z]', '', w['word'].lower())
        if k not in ('beep', 'boop', 'peep', 'beeps'): continue
        s0, s1 = int((w['start'] - 0.02) * sr), int((w['end'] + 0.04) * sr)
        a[s0:s1] = 0
        tn = tone('boop' if k == 'boop' else 'beep', sr)
        a[s0:s0 + len(tn)] += tn[:max(0, len(a) - s0)]
        n += 1
    sf.write(out, a, sr)
    print('replaced', n)

if __name__ == '__main__':
    main(*sys.argv[1:4])
