"""Puppet animation of the original hero (design 4), TOI-style bright colours.
usage: python3 animate.py OUTDIR [W H]   -> OUTDIR/f0000.png ...
The acting is keyed in frames (24 fps); the face is redrawn on the screen."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
RIG = json.load(open(os.path.join(HERE, 'rig.json')))
L = {n: Image.open(os.path.join(HERE, 'layers', n + '.png')).convert('RGBA') for n in ['head_blank', 'body', 'armL', 'armR']}
SW, SH = RIG['size']
PAD = (260, 160)                 # layer space -> character canvas
CW, CH = SW + 2 * PAD[0], SH + PAD[1] + 20

def track(keys):
    def f(t):
        if t <= keys[0][0]: return keys[0][1]
        for (a, va), (b, vb) in zip(keys, keys[1:]):
            if t <= b:
                u = (t - a) / (b - a); u = u * u * (3 - 2 * u)
                return va + (vb - va) * u
        return keys[-1][1]
    return f

# ---- performance ----------------------------------------------------------
LAST = 131
tYaw = track([(0, -1), (16, -1), (22, 0.15), (26, 0), (131, 0)])          # face turn (fake 3D)
tTilt = track([(0, 0), (16, 3), (22, -6), (30, 8), (40, 5), (52, -6), (60, 6), (68, -6), (76, 5), (82, 0), (131, 3)])
tNod = track([(0, 0), (18, 6), (23, -10), (30, -4), (44, 0), (84, 8), (92, -8), (104, 6), (112, 0), (131, 0)])
tBlink = track([(0, 1), (8, 1), (10, .05), (12, 1), (64, 1), (66, .05), (68, 1), (126, 1), (128, .05), (130, 1), (131, 1)])
tEye = track([(0, .9), (20, .9), (24, 1.4), (36, 1.3), (44, 1), (131, 1)])
tWow = track([(0, 0), (21, 0), (24, 1), (36, 1), (42, 0), (131, 0)])
tHappy = track([(0, 0), (44, 0), (48, 1), (78, 1), (82, 0), (100, 0), (104, 1), (131, 1)])
tArmR = track([(0, 4), (20, 4), (24, 40), (34, 18), (42, 4), (48, 118), (78, 118), (84, 10), (88, 0), (94, 128), (104, 118), (110, 124), (131, 124)])
tArmL = track([(0, 4), (20, 4), (24, 40), (34, 18), (42, 4), (84, 10), (88, 0), (94, 128), (104, 118), (110, 124), (131, 124)])
tWave = track([(0, 0), (48, 0), (52, 1), (74, 1), (78, 0), (131, 0)])
tHop = track([(0, 0), (18, 0), (21, -14), (25, 40), (28, 0), (30, -8), (33, 0), (80, 0), (85, -26), (87, -28), (92, 150), (95, 165), (98, 110), (101, -24), (104, 4), (107, 0), (131, 0)])
tLean = track([(0, 0), (20, 0), (25, -6), (32, 2), (40, 0), (131, 0)])

# ---- TOI-like bright set ---------------------------------------------------
def background(W, H):
    bg = Image.new('RGB', (W, H))
    top, bot = np.array([40, 170, 255]), np.array([120, 230, 255])
    g = np.linspace(0, 1, H)[:, None]
    arr = (top * (1 - g) + bot * g).astype(np.uint8)
    bg = Image.fromarray(np.repeat(arr[:, None, :], W, axis=1).reshape(H, W, 3))
    d = ImageDraw.Draw(bg)
    fy = int(H * 0.74)
    d.rectangle([0, fy, W, H], fill=(255, 196, 40))
    d.line([0, fy, W, fy], fill=(30, 30, 50), width=max(3, H // 180))
    ow = max(3, H // 200)
    def blob(box, col):
        d.ellipse(box, fill=col, outline=(30, 30, 50), width=ow)
    # toy props with dark outlines
    blob([W * .06, fy - H * .16, W * .06 + H * .2, fy + H * .04], (255, 70, 90))
    blob([W * .82, fy - H * .1, W * .82 + H * .14, fy + H * .04], (80, 220, 120))
    d.rounded_rectangle([W * .16, fy - H * .12, W * .16 + H * .16, fy + H * .04], radius=H // 60, fill=(170, 90, 255), outline=(30, 30, 50), width=ow)
    for i, (x, y, c) in enumerate([(.12, .16, (255, 90, 160)), (.78, .12, (255, 220, 40)), (.9, .26, (255, 120, 60))]):
        cx, cy, r = W * x, H * y, H * .055
        d.line([cx, cy + r * 1.2, cx + 6, cy + r * 4], fill=(30, 30, 50), width=2)
        d.ellipse([cx - r, cy - r * 1.2, cx + r, cy + r * 1.2], fill=c, outline=(30, 30, 50), width=ow)
        d.ellipse([cx - r * .5, cy - r * .8, cx - r * .15, cy - r * .3], fill=(255, 255, 255))
    return bg, fy

# ---- face on the screen ------------------------------------------------------
GREEN = (90, 245, 130)
def face_layer(yaw, eye, blink, wow, happy):
    lay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    dx = yaw * 38
    rx0, ry0 = RIG['eyeR']
    for (ex, ey) in RIG['eyes']:
        ex += dx * (1.15 if ex < SW / 2 else 0.85)
        if happy > 0.5:
            r = 30 * eye
            d.arc([ex - r, ey - r + 8, ex + r, ey + r + 8], 200, 340, fill=GREEN, width=11)
        else:
            rx, ry = rx0 * eye * (1 - 0.18 * abs(yaw)), max(3, ry0 * eye * blink)
            d.rounded_rectangle([ex - rx, ey - ry, ex + rx, ey + ry], radius=min(rx, ry), fill=GREEN)
    for (bx, by) in RIG['blush']:
        bx += dx
        d.ellipse([bx - 24, by - 11, bx + 24, by + 11], fill=(245, 120, 100, 210))
    mx, my = RIG['smile'][0] + dx, RIG['smile'][1]
    if wow > 0.5:
        d.ellipse([mx - 13, my - 14, mx + 13, my + 18], outline=GREEN, width=7)
    else:
        d.arc([mx - 24, my - 30, mx + 24, my + 10], 25, 155, fill=GREEN, width=8)
    # LED dot grid + glow, clipped to the screen
    a = np.asarray(lay).astype(np.float32)
    yy, xx = np.mgrid[:SH, :SW]
    grid = 0.82 + 0.18 * ((xx % 4 < 3) & (yy % 4 < 3))
    a[..., :3] *= grid[..., None]
    lay = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    glow = lay.filter(ImageFilter.GaussianBlur(9))
    out = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(lay)
    return out

def rot(img, ang, pivot):
    return img.rotate(ang, resample=Image.BICUBIC, center=pivot)

def frame(t, W, H, bg, fy):
    yaw, tilt, nod = tYaw(t), tTilt(t), tNod(t)
    wave = tWave(t) * math.sin((t - 48) * 0.6)
    hop, lean = tHop(t), tLean(t)
    ch = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    off = PAD
    def put(img, dxy=(0, 0)):
        ch.alpha_composite(img, (off[0] + int(dxy[0]), off[1] + int(dxy[1])))
    ch_body = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    put(L['body'])
    sL = RIG['shoulderL']; sR = RIG['shoulderR']
    aR = tArmR(t) + 22 * wave
    put(rot(L['armL'], -tArmL(t), tuple(sL)))
    put(rot(L['armR'], aR, tuple(sR)))
    head = L['head_blank'].copy()
    head.alpha_composite(face_layer(yaw, tEye(t), tBlink(t), tWow(t), tHappy(t)))
    put(rot(head, -tilt, tuple(RIG['neck'])), (yaw * 6, nod))
    # squash & stretch around the feet, lean, hop
    sq = 1 + (hop / 300 if hop < 0 else min(0.06, hop / 2000))
    feet = (off[0] + SW / 2, off[1] + RIG['feet_y'])
    nw, nh = int(CW / sq ** 0.5), int(CH * sq)
    chs = ch.resize((nw, nh), Image.LANCZOS)
    chs = chs.rotate(-lean, resample=Image.BICUBIC, center=(feet[0] * nw / CW, feet[1] * nh / CH))
    scale = H * 0.92 / SH
    chs = chs.resize((int(nw * scale), int(nh * scale)), Image.LANCZOS)
    fx, fyy = feet[0] * nw / CW * scale, feet[1] * nh / CH * scale
    img = bg.copy().convert('RGBA')
    gx, gy = W * 0.5, fy + H * 0.11
    # floor shadow shrinks as he leaves the ground
    sh = max(0.35, 1 - max(0, hop) / 260)
    shl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shl).ellipse([gx - H * .17 * sh, gy - H * .022 * sh, gx + H * .17 * sh, gy + H * .022 * sh], fill=(120, 80, 0, 110))
    img.alpha_composite(shl.filter(ImageFilter.GaussianBlur(4)))
    img.alpha_composite(chs, (int(gx - fx), int(gy - fyy - max(0, hop) * scale)))
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 1280; H = int(sys.argv[3]) if len(sys.argv) > 3 else 720
    frames = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(LAST + 1)
    os.makedirs(out, exist_ok=True)
    bg, fy = background(W, H)
    for t in frames:
        frame(t, W, H, bg, fy).save(os.path.join(out, 'f%04d.png' % t))
