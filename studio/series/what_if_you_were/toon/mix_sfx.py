"""Mix the voice with code-made SFX: soft whoosh on every cut, pop on key beats. No music samples."""
import json, sys, numpy as np, soundfile as sf
sys.path.insert(0, '.')
import ep02_toi as E
vo, sr = sf.read(E.VO)
if vo.ndim > 1: vo = vo.mean(1)
out = np.zeros(int((E.DUR + 1.0) * sr)); out[:len(vo)] += vo
rng = np.random.default_rng(7)
def whoosh(t, a=0.10, d=0.35):
    n = int(d * sr); x = rng.standard_normal(n)
    # band-limited sweep: moving-average lowpass with a changing window
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    y = np.convolve(x, np.ones(24) / 24, 'same') - np.convolve(x, np.ones(160) / 160, 'same')
    i = int(t * sr); out[i:i + n] += (y * env * a * 6)[:len(out) - i]
def pop(t, f=900, a=0.18):
    n = int(0.08 * sr); tt = np.arange(n) / sr
    y = np.sin(2 * np.pi * (f + 900 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 45)
    i = int(t * sr); out[i:i + n] += (y * a)[:len(out) - i]
for a, b in E.timeline()[1:]:
    whoosh(max(0, a - 0.15))
for t in (1.8, 13.3, 16.36, 38.26 + 1.6, 86.48 + 86.48 * 0, 141.2 + 1.0, 196.42):
    pop(t)
out /= max(1.0, np.abs(out).max() / 0.95)
sf.write(sys.argv[1], out, sr)
