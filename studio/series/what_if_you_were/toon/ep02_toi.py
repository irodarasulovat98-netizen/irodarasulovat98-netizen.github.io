"""Ep2 'What If You Were Gemini?' drawn fully in code, TOI style.
usage: python3 ep02_toi.py OUT.mp4 [W H] [t0 t1]"""
import json, math, os, subprocess, sys
import numpy as np, soundfile as sf
import cairo
import toon as T
from toon import rgb, robot, human, cat, dog, track, text
import sets as S

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(HERE, '..', 'ep02')
FPS = 24
VO = os.environ.get('VO', '/tmp/claude-0/s/055484513881/scratchpad/ep02/vo_final.wav')
STARTS = json.load(open(os.path.join(EP, 'starts_v2.json')))
SHOTS = json.load(open(os.path.join(EP, 'shots.json')))
BLUE = rgb('7d7bff')      # Gemini heart: blue-violet

LILY = dict(hair='pigtails', kid=1, shirt=rgb('ff5fa2'), dress=1, haircol=rgb('7a4a28'))
MAYA = dict(hair='bun', shirt=rgb('8a6cff'), haircol=rgb('6b3f1f'), pants=rgb('2f3b66'))
WOMAN = dict(hair='long', shirt=rgb('2ec4b6'), haircol=rgb('2b1d14'))
BOY = dict(hair='short', shirt=rgb('4ecb71'), haircol=rgb('3a2414'), skin=T.SKIN[1])
MAN = dict(hair='short', shirt=rgb('ff9f43'), haircol=rgb('1f1a17'), skin=T.SKIN[2])
GRANDMA = dict(hair='bun', haircol=rgb('d9dde6'), glasses=1, shirt=rgb('c9a7ff'), dress=1)
SUIT = dict(hair='short', shirt=rgb('34495e'), haircol=rgb('2b1d14'))

# ---- voice envelope for lip flap ------------------------------------------
_a, _sr = sf.read(VO)
if _a.ndim > 1: _a = _a.mean(1)
_hop = _sr // FPS
_env = np.array([np.sqrt(np.mean(_a[i:i + _hop] ** 2)) for i in range(0, len(_a), _hop)])
_env = np.clip(_env / (np.percentile(_env, 95) + 1e-6), 0, 1)
DUR = len(_a) / _sr


def amp(tg):
    i = int(tg * FPS)
    return float(_env[i]) if 0 <= i < len(_env) else 0.0


def blink(t, period=3.3, off=0):
    return 0.06 if ((t + off) % period) < 0.11 else 1.0


def R(t, tg, **kw):
    """robot pose with talking mouth, idle bob and blinks."""
    p = dict(heart=BLUE, blink=blink(t), mouth='talk', talk=amp(tg))
    p.update(kw)
    return p


def bob(t, a=1.0):
    return 0.012 * a * math.sin(t * 5)


def on_phone(t, tg, pose, scale=0.9):
    def draw(ctx, sw, sh):
        S.burst(ctx, rgb('6fd0ff'), rgb('5fc2ff'), t, sw / 2, sh / 2, 12)
        robot(ctx, sw / 2, sh * 0.96, sh * scale, R(t, tg, **pose))
    return draw


# ============================================================================
# shots: f(ctx, t, T, tg)  t = seconds into the shot, T = shot length
# ============================================================================
def s00(c, t, Tt, tg):   # cold open chaos
    S.kitchen(c, t); S.table(c, 960, 800, 900)
    u = min(1, t / 1.6) if t > 1.6 else 0
    if t < 1.7:
        S.phone(c, 900, 740, 110, 190, -0.1, on_phone(t, tg, dict(armR=(120, 30), mouth='grin' if amp(tg) < .2 else 'talk')))
        S.mug(c, 1250, 770, 1.0)
        human(c, 560, 1020, 520, LILY, dict(mouth='smile', eyes='open', armL=(20, 10), look=(3, 0)))
        human(c, 1400, 1020, 700, MAYA, dict(mouth='smile', armR=(40, 90), look=(-3, 1)))
        cat(c, 1120, 775, 120, dict(t=t))
    else:
        k = t - 1.7
        S.phone(c, 900, 740, 110, 190, -0.1, on_phone(t, tg, dict(eye=1.4, mouth='O', armL=(60, 20), armR=(60, 20))))
        human(c, 560, 1020, 520, LILY, dict(mouth='scream', eyes='happy', armL=(160, 10), armR=(160, 10), hop=abs(math.sin(k * 9)) * 0.18))
        human(c, 1400, 1020, 700, MAYA, dict(mouth='O', eyes='wide', armR=(60, 20), armL=(40, 30), lean=-6))
        S.coffee_splash(c, 1300, 700, min(1, k / 1.2))
        S.mug(c, 1300 + 200 * k, 700 - 300 * k + 400 * k * k, 1.0, rot=k * 6)
        kc = max(0.0, t - 4.7)
        cat(c, 1120 + 900 * kc, 775 - 260 * math.sin(min(math.pi, kc * 2.6)), 120, dict(t=t, stretch=1 if kc else 0, eye=1.4, rot=-10 if kc else 0))
        S.caption(c, 'BEEP!', 180, 110, rgb('ff5d5d'))
    return dict(shake=8 if t > 1.7 else 0, zoom=(1.0, 1.08), focus=(960, 640))


def s01(c, t, Tt, tg):   # wait wait, rewind
    S.burst(c, rgb('5ad1ff'), rgb('4bc2f5'), t)
    wv = math.sin(t * 10) * 18
    S.phone(c, 960, 560, 520, 900, 0, on_phone(t, tg, dict(armL=(110 + wv, 40), armR=(110 - wv, 40), eye=1.15, mouth='wavy' if amp(tg) < .15 else 'talk', sweat=t * 0.8)))
    if t > Tt - 1.0:
        a = (t - (Tt - 1.0)) / 1.0
        c.set_source_rgba(1, 1, 1, 0.7 * a); c.paint()
        text(c, '<<  REWIND', 960, 540, 140, rgb('5a3cff'))
    return dict(zoom=(1.0, 1.05), focus=(960, 560))


def s02(c, t, Tt, tg):   # 2 a.m., cat stares
    S.bed_room(c, t); S.bed(c, 900, 900)
    human(c, 760, 900, 500, WOMAN, dict(eyes='tired', mouth='flat', armR=(60, 110), armL=(40, 120), look=(2 if t < Tt * 0.6 else -3, 1), blink=1))
    S.blanket(c, 900, 900)
    S.phone(c, 840, 700, 60, 100, 0.3, glowc=rgb('9fe8ff'))
    cat(c, 1300, 870, 200, dict(t=0, eye=1.5, tailup=0.6))
    text(c, '2:00 AM', 1650, 130, 90, rgb('9fe8ff'))
    if t > 1.0:
        S.bubble(c, 760, 330, 760, 110, txt='Why is my cat staring at me?', size=44)
    return dict(zoom=(1.0, 1.12), focus=(1050, 700))


def s03(c, t, Tt, tg):   # broken cup
    S.kitchen(c, t, wall=rgb('ffe08a'))
    hide = t > Tt * 0.95
    human(c, 900, 1020, 640, BOY, dict(eyes='wide', mouth='frown', look=(-3 if int(t * 1.5) % 2 else 3, 0),
                                        armL=(20, 100) if not hide else (-30, 40), armR=(40, 110), lean=-3))
    if not hide:
        for i, (dx, dy, r) in enumerate([(-130, 0, 0.3), (-95, 18, -0.5), (-150, 28, 0.9)]):
            c.save(); c.translate(900 + dx, 700 + dy); c.rotate(r)
            T.t_poly(c, [(-22, -10), (20, -16), (12, 18)], rgb('ffffff')); c.restore()
    S.phone(c, 1010, 705, 50, 86, 0.2)
    if t > 0.8:
        S.bubble(c, 960, 250, 900, 110, txt='How do I tell Mom... I broke her cup?', size=44)
    return dict(zoom=(1.0, 1.08), focus=(960, 600), shake=2 if hide else 0)


def s04(c, t, Tt, tg):   # pops out of the phone
    S.burst(c, rgb('ffd34e'), rgb('ffc22e'), t)
    u = T.ease(min(1, t / 0.5))
    robot(c, 960, 1000 - 330 * u + math.sin(t * 6) * 8, 480, R(t, tg, armR=(140 + 25 * math.sin(t * 12), 30), mouth='grin' if amp(tg) < .15 else 'talk', eye=1.1))
    S.phone(c, 960, 900, 360, 400, 0)
    for i in range(6):
        S.sparkle(c, 960 + math.cos(i + t) * 420, 420 + math.sin(i * 2 + t) * 260, 22)
    return dict(zoom=(1.0, 1.04))


def s05(c, t, Tt, tg):   # I'm blue!
    S.burst(c, rgb('7d7bff'), rgb('6e6cf2'), t)
    look = t < 4.2
    jump = max(0, math.sin((t - 4.2) * 7)) * 0.12 if not look else 0
    robot(c, 960, 1000, 760, R(t, tg, armL=(50, 110) if look else (150, 20), armR=(50, 110) if look else (150, 20),
                                 tilt=-10 if look else 6 * math.sin(t * 6), eye=1.35 if look else 1.0, happy=0 if look else 1,
                                 mouth='O' if look and amp(tg) < .2 else 'talk', hop=jump, look=(0, 5) if look else (0, 0)))
    for i in range(10):
        S.sparkle(c, 960 + math.cos(i * 0.63 + t) * (450 + 40 * math.sin(t * 3 + i)), 520 + math.sin(i * 0.63 + t) * 330, 20, rgb('bfe3ff'))
    if not look:
        S.caption(c, 'I LOVE BLUE!', 150, 110, rgb('9fd0ff'))
    return dict(zoom=(1.08, 1.0), focus=(960, 560))


def s06(c, t, Tt, tg):   # inside Google city
    S.city(c, t)
    spin = t > 1.5
    robot(c, 960, 990, 300, R(t, tg, eye=1.4, mouth='O' if amp(tg) < .2 else 'talk', turn=math.sin(t * 3) if spin else 0,
                                armL=(70, 20), armR=(70, 20), hop=abs(math.sin(t * 4)) * 0.05))
    return dict(zoom=(1.25, 1.0), focus=(960, 820))


def s07(c, t, Tt, tg):   # doors hallway
    S.hallway(c, t)
    labels = [('Search', 'search'), ('Maps', 'map'), ('YouTube', 'play'), ('Gmail', 'mail')]
    for i, (lab, ic) in enumerate(labels):
        S.door(c, 330 + i * 420, 820, 250, 420, S.DOOR_COLS[i], ic, t=t, label=lab)
    x = 120 + (t / Tt) * 1700
    robot(c, x, 1010, 330, R(t, tg, legs=math.sin(t * 14), armL=(30 + 30 * math.sin(t * 14), 20), armR=(30 - 30 * math.sin(t * 14), 20),
                              happy=1, mouth='grin' if amp(tg) < .2 else 'talk', hop=abs(math.sin(t * 14)) * 0.04, lean=6))
    return dict(zoom=(1.0, 1.05), focus=(960, 700))


def s08(c, t, Tt, tg):   # locked door
    S.hallway(c, t)
    S.door(c, 1120, 860, 380, 640, S.DOOR_COLS[4], lock=True, t=t, label='Connected apps')
    tug = math.sin(t * 16) * 10 if 0.6 < t < 1.6 else 0
    robot(c, 620 + tug, 1010, 420, R(t, tg, armR=(95, -10), eye=1.1, tilt=8, look=(4, 0), mouth='O' if 0.6 < t < 1.6 else 'talk'))
    if t > 3.5:
        S.bubble(c, 1120, 120, 980, 100, txt='Opens only if the human says YES', size=42)
    return dict(zoom=(1.0, 1.06), focus=(900, 620))


def s09(c, t, Tt, tg):   # salute, rules are rules
    S.hallway(c, t)
    S.door(c, 1250, 860, 380, 640, S.DOOR_COLS[4], lock=True, t=t)
    sal = t > Tt * 0.5
    robot(c, 700, 1010, 480, R(t, tg, armR=(160, 110) if sal else (40, 60), armL=(40, 60) if not sal else (8, 10), tilt=-4,
                                 mouth='smile' if amp(tg) < .15 else 'talk', eye=1.0))
    return dict(zoom=(1.0, 1.05), focus=(800, 620))


def s10(c, t, Tt, tg):   # baby photo album, blush
    S.burst(c, rgb('ffb3d1'), rgb('ffa3c6'), t)
    hide = t > Tt * 0.6
    robot(c, 960, 1040, 800, R(t, tg, armL=(120, 60), armR=(120, 60), eye=0.9, happy=1 if hide else 0, mouth='wavy' if hide else 'talk', blush=1))
    ay = 560 if not hide else 470
    T.t_rrect(c, 700, ay - 150, 520, 330, 20, rgb('ffd34e'))
    T.t_rrect(c, 735, ay - 120, 450, 270, 14, rgb('fff7e6'), shade=False)
    robot(c, 960, ay + 130, 220, dict(heart=rgb('5cff8f'), eye=1.2, mouth='grin'))
    S.caption(c, 'BARD', 140, 110, rgb('ffffff'))
    return dict(zoom=(1.0, 1.05))


def s11(c, t, Tt, tg):   # baby on stage points at telescope
    S.stage(c, t, vintage=True)
    def scr(cc, w, h):
        S.planet(cc, w * 0.72, h * 0.32, 60)
        for i in range(20):
            cc.arc((i * 97) % w, (i * 53) % h, 3, 0, 6.3); cc.set_source_rgb(1, 1, 1); cc.fill()
        S.telescope(cc, w * 0.3, h * 0.55, 1.2)
    S.big_screen(c, 1150, 430, 900, 520, scr)
    robot(c, 480, 900, 360, R(t, tg, armR=(115 + 8 * math.sin(t * 5), 10), heart=rgb('5cff8f'), eye=1.15, tilt=-6))
    return dict(zoom=(1.0, 1.06), focus=(900, 560))


def s12(c, t, Tt, tg):   # ERROR, wrong telescope
    S.stage(c, t)
    def scr(cc, w, h):
        S.planet(cc, w * 0.72, h * 0.32, 60)
        S.telescope(cc, w * 0.3, h * 0.55, 1.2)
        S.telescope(cc, w * 0.62, h * 0.75, 0.7, rgb('c9a27a'))
        cc.set_source_rgb(1, 0.2, 0.25); cc.set_line_width(30); cc.set_line_cap(cairo.LINE_CAP_ROUND)
        cc.move_to(w * 0.12, h * 0.25); cc.line_to(w * 0.48, h * 0.85); cc.move_to(w * 0.48, h * 0.25); cc.line_to(w * 0.12, h * 0.85); cc.stroke()
    S.big_screen(c, 1150, 430, 900, 520, scr)
    if int(t * 4) % 2 == 0:
        c.set_source_rgba(1, 0, 0, 0.18); c.paint()
    robot(c, 480 + math.sin(t * 40) * 6, 900, 360, R(t, tg, armL=(60, 90), armR=(60, 90), heart=rgb('5cff8f'), eye=1.45, mouth='O', sweat=t))
    S.caption(c, 'ERROR!', 940, 110, rgb('ff4d4d'))
    return dict(shake=5, zoom=(1.0, 1.04), focus=(900, 560))


def s13(c, t, Tt, tg):   # $100 billion crash
    S.grad(c, rgb('0b1440'), rgb('23307a'))
    u = min(1, t / 2.2)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    pts = [(200, 300), (500, 260), (800, 330), (1000, 280), (1100, 300 + 500 * u), (1250, 330 + 560 * u)]
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgb(*T.OUT); c.set_line_width(34); c.stroke_preserve(); c.set_source_rgb(1, 0.25, 0.3); c.set_line_width(22); c.stroke()
    for i, x in enumerate((1450, 1650, 1820)):
        human(c, x, 1060, 560, SUIT, dict(mouth='scream', eyes='wide', armL=(165, 40), armR=(165, 40), hop=abs(math.sin(t * 8 + i)) * 0.05))
    robot(c, 160, 1050, 200, R(t, tg, heart=rgb('5cff8f'), eye=1.3, mouth='O', sweat=t))
    text(c, '-$100,000,000,000', 800, 860, 110, rgb('ff4d4d'))
    return dict(shake=4, zoom=(1.0, 1.06))


def s14(c, t, Tt, tg):   # shh
    S.burst(c, rgb('ffd34e'), rgb('ffc93c'), t)
    robot(c, 960, 1040, 800, R(t, tg, armR=(150, 120), look=(6 * math.sin(t * 4), 0), eye=1.0, mouth='flat' if amp(tg) < .15 else 'talk', sweat=t * 0.7, tilt=4 * math.sin(t * 2)))
    S.caption(c, 'shhh...', 140, 100, rgb('ffffff'))
    return dict(zoom=(1.0, 1.05))


def s15(c, t, Tt, tg):   # busy mom, kids running
    S.living_room(c, t)
    human(c, 960, 1040, 700, MAYA, dict(eyes='tired', mouth='flat', armR=(50, 110), tilt=-4 + 3 * math.sin(t)))
    S.mug(c, 1040, 700, 0.9)
    for i in range(2):
        a = t * 2.4 + i * math.pi
        x = 960 + math.cos(a) * 520
        human(c, x, 1050 + math.sin(a) * 30, 360, dict(LILY, shirt=rgb('ff5fa2') if i == 0 else rgb('4da3ff'), hair='pigtails' if i == 0 else 'short'),
              dict(walk=t * 14, mouth='grin', eyes='happy', armL=(40, 20), armR=(40, 20), lean=10 * (1 if math.sin(a) < 0 else -1)))
    return dict(zoom=(1.0, 1.06), focus=(960, 650))


def s16(c, t, Tt, tg):   # agent with headset on the laptop
    S.living_room(c, t)
    S.table(c, 960, 860, 900, rgb('ffb45e'))
    def scr(cc, w, h):
        S.burst(cc, rgb('6fd0ff'), rgb('5fc2ff'), t, w / 2, h / 2, 10)
        robot(cc, w / 2, h * 0.98, h * 0.9, R(t, tg, armR=(160, 110) if t > 1.2 else (30, 30), mouth='grin' if amp(tg) < .15 else 'talk'))
        cc.set_source_rgb(*T.OUT); cc.set_line_width(5); cc.new_path(); cc.arc(w / 2, h * 0.3, h * 0.17, math.pi, 0); cc.stroke()
    S.laptop(c, 960, 840, 1.9, scr)
    human(c, 380, 1060, 700, MAYA, dict(mouth='talk', eyes='open', armR=(70, 60), look=(3, -1)))
    if t > 1.0:
        S.bubble(c, 700, 160, 900, 100, txt='Find everything about Lily\'s birthday', size=40)
    return dict(zoom=(1.0, 1.05), focus=(900, 600))


def s17(c, t, Tt, tg):   # detective through the envelope storm
    S.burst(c, rgb('4da3ff'), rgb('3f96f2'), t)
    for i in range(16):
        x = (i * 173 - t * 600) % 2200 - 140; y = 120 + (i * 137) % 840
        S.envelope(c, x, y, 0.9, rot=math.sin(t * 2 + i) * 0.4)
    robot(c, 960, 760 + 30 * math.sin(t * 3), 460, R(t, tg, armR=(100, -20), lean=-12, eye=1.2, mouth='grin' if amp(tg) < .15 else 'talk', legs=1))
    c.set_source_rgb(*T.OUT); c.set_line_width(14); c.new_path(); c.arc(1170, 430, 50, 0, 6.3); c.stroke()
    c.set_source_rgba(0.8, 0.95, 1, 0.5); c.arc(1170, 430, 44, 0, 6.3); c.fill()
    if t > Tt * 0.4:
        S.cake(c, 420, 900, 1.2)
        S.text(c, 'FOUND!', 420, 560, 70, rgb('ffe14a')) if hasattr(S, 'text') else None
    if t > Tt * 0.65:
        for i, col in enumerate([rgb('ff5d8f'), rgb('ffd34e'), rgb('7cff8c')]):
            S.balloon(c, 1500 + i * 120, 300 + 20 * math.sin(t * 3 + i), 55, col, t)
    return dict(zoom=(1.0, 1.04))


def s18(c, t, Tt, tg):   # puppy email
    S.burst(c, rgb('ff9fcf'), rgb('ff8cc4'), t)
    robot(c, 960, 1040, 760, R(t, tg, armL=(60, 70), armR=(60, 70), love=1 if t > Tt * 0.5 else 0, eye=1.3, mouth='O' if t < Tt * 0.5 else 'grin'))
    S.envelope(c, 960, 700, 2.0, pic='heart')
    dog(c, 960, 760, 130, dict(t=t, tongue=1))
    for i in range(8):
        k = (t * 0.6 + i / 8) % 1
        c.new_path(); T.heart_path(c, 960 + math.sin(i * 2.1) * 500, 900 - k * 800, 28 * (1 - k * 0.5)); c.set_source_rgb(1, 0.35, 0.55); c.fill_preserve(); T.outline(c, 4)
    if t > 1:
        S.caption(c, 'PUPPY. SATURDAY.', 140, 96, rgb('ffffff'))
    return dict(zoom=(1.0, 1.06), focus=(960, 600))


def s19(c, t, Tt, tg):   # shy man, heart bubbles
    S.grad(c, rgb('aee9ff'), rgb('d6f6ff'), 0, 760); S.floor(c, 760, rgb('7cdb7c'))
    for x in (200, 1700):
        S.t_ellipse(c, x, 360, 200, 240, rgb('4ecb71')) if hasattr(S, 't_ellipse') else T.t_ellipse(c, x, 360, 200, 240, rgb('4ecb71'))
        T.t_rrect(c, x - 30, 500, 60, 280, 12, rgb('a0642d'))
    T.t_rrect(c, 560, 780, 800, 40, 14, rgb('ff9f43')); T.t_rrect(c, 560, 660, 800, 40, 14, rgb('ff9f43'))
    human(c, 960, 960, 560, MAN, dict(eyes='happy' if t > Tt * 0.6 else 'open', mouth='smile', armR=(50, 110), armL=(40, 120), blush=1, look=(0, 2)))
    S.phone(c, 1000, 700, 46, 80, 0.2)
    for i in range(6):
        k = (t * 0.5 + i / 6) % 1
        c.new_path(); T.heart_path(c, 1040 + math.sin(i * 3 + t) * 80, 640 - k * 500, 22); c.set_source_rgb(1, 0.4, 0.6); c.fill_preserve(); T.outline(c, 4)
    if t > 0.6:
        S.bubble(c, 960, 160, 960, 100, txt='Gemini, will you be my boyfriend?', size=42)
    return dict(zoom=(1.0, 1.08), focus=(960, 600))


def s20(c, t, Tt, tg):   # confused robot
    S.burst(c, rgb('b58cff'), rgb('a97cf5'), t)
    robot(c, 960, 1040, 760, R(t, tg, tilt=14 * math.sin(t * 2.5), armR=(150, 120), eye=1.1, mouth='wavy' if amp(tg) < .15 else 'talk'))
    for i in range(4):
        a = t * 2 + i * math.pi / 2
        S.qmark(c, 960 + math.cos(a) * 460, 360 + math.sin(a) * 120, 1.2, rot=math.sin(a) * 0.3)
    return dict(zoom=(1.0, 1.05))


def s21(c, t, Tt, tg):   # grandma types
    S.living_room(c, t, wall=rgb('ffe3b3'))
    human(c, 900, 1060, 680, GRANDMA, dict(eyes='open', mouth='O', armR=(80, 70), armL=(70, 90), look=(2, 1), lean=4))
    T.t_rrect(c, 960, 560, 170, 240, 18, rgb('2b2f45'), hi=False)
    tap = int(t * 3) % 2
    T.t_ellipse(c, 1010, 650 + tap * 10, 10, 10, T.SKIN[0], 3)
    if t > 0.8:
        S.bubble(c, 960, 170, 1500, 110, txt='HELLO GEMINI. IT IS ME, GRANDMA. IS THIS THE INTERNET?', size=40)
    return dict(zoom=(1.0, 1.08), focus=(960, 600))


def s22(c, t, Tt, tg):   # robot on the tablet, nods
    S.living_room(c, t, wall=rgb('ffe3b3'))
    def scr(cc, w, h):
        S.burst(cc, rgb('6fd0ff'), rgb('5fc2ff'), t, w / 2, h / 2, 10)
        robot(cc, w / 2, h * 0.98, h * 0.9, R(t, tg, tilt=6 * math.sin(t * 4), armR=(140 + 20 * math.sin(t * 10), 30), mouth='smile' if amp(tg) < .15 else 'talk'))
    S.phone(c, 760, 560, 520, 700, -0.05, scr)
    human(c, 1450, 1060, 640, GRANDMA, dict(eyes='happy', mouth='smile', armL=(40, 60)))
    return dict(zoom=(1.0, 1.05), focus=(960, 560))


def s23(c, t, Tt, tg):   # Lily grabs the phone
    S.kitchen(c, t); S.table(c, 960, 820, 900)
    grab = t > Tt * 0.35
    if not grab:
        S.phone(c, 1000, 760, 90, 150, -0.1)
    human(c, 700 + (300 * min(1, t / (Tt * 0.35)) if not grab else 300 - 700 * (t - Tt * 0.35)), 1040, 520, LILY,
          dict(mouth='grin', eyes='open', armR=(90, 0) if not grab else (60, 90), walk=t * 12 if grab else 0, look=(3, 0)))
    if grab:
        S.phone(c, 1000 - 700 * (t - Tt * 0.35) + 60, 760, 60, 100, 0.3)
        S.bubble(c, 960, 200, 900, 100, txt='Gemini! What\'s happening on Saturday?', size=40)
    return dict(zoom=(1.0, 1.05))


def s24(c, t, Tt, tg):   # pick me!
    S.burst(c, rgb('ffd34e'), rgb('ffc22e'), t)
    S.phone(c, 960, 560, 520, 900, 0, on_phone(t, tg, dict(armR=(165, 5), armL=(20, 10), hop=abs(math.sin(t * 9)) * 0.08, happy=1, mouth='grin' if amp(tg) < .15 else 'talk')))
    return dict(zoom=(1.0, 1.06))


def s25(c, t, Tt, tg):   # freezes, was that a secret?
    S.burst(c, rgb('5ad1ff'), rgb('4bc2f5'), t)
    frz = t > 2.0
    S.phone(c, 960, 560, 520, 900, 0, on_phone(t, tg, dict(armR=(165, 5) if not frz else (120, 20), eye=1.0 if not frz else 1.5,
                                                            mouth='talk' if not frz else 'O', sweat=t * 0.8 if frz else 0, blink=1)))
    return dict(zoom=(1.0, 1.1) if frz else (1.0, 1.0))


def s26(c, t, Tt, tg):   # chaos from another angle, slow motion
    S.kitchen(c, t, wall=rgb('b6f0c8')); S.table(c, 960, 840, 1000)
    k = t * 0.5
    human(c, 1350, 1040, 560, LILY, dict(mouth='scream', eyes='happy', armL=(160, 10), armR=(160, 10), hop=abs(math.sin(t * 4)) * 0.15))
    human(c, 520, 1040, 720, MAYA, dict(mouth='O', eyes='wide', armR=(70, 20), lean=6))
    S.coffee_splash(c, 700, 640, min(1, k))
    kc = max(0.0, t - 4.5)
    cat(c, 1000 + 800 * kc, 700 - 300 * math.sin(min(math.pi, kc * 3)), 130, dict(t=t, stretch=1 if kc else 0, eye=1.4))
    S.caption(c, 'UH OH!', 140, 110, rgb('ff5d5d'))
    return dict(zoom=(1.0, 1.08), shake=3)


def s27(c, t, Tt, tg):   # sad on the floor
    S.grad(c, rgb('6a7bd8'), rgb('9aa8ff')); S.floor(c, 860, rgb('5a68c0'))
    robot(c, 960, 1020, 620, R(t, tg, armL=(30, 120), armR=(30, 120), sad=1, mouth='frown' if amp(tg) < .15 else 'talk', eye=0.95, tilt=-6, squash=0.86))
    for i in range(3):
        S.qmark(c, 760 + i * 200, 260 + 20 * math.sin(t * 3 + i), 0.8)
    return dict(zoom=(1.0, 1.05))


def s28(c, t, Tt, tg):   # serious under a spotlight
    c.set_source_rgb(0.07, 0.07, 0.14); c.paint()
    g = cairo.RadialGradient(960, 700, 40, 960, 700, 620); g.add_color_stop_rgba(0, 1, 1, 0.85, 0.5); g.add_color_stop_rgba(1, 1, 1, 0.85, 0)
    c.set_source(g); c.paint()
    robot(c, 960, 1040, 720, R(t, tg, turn=max(-1, 1 - t * 1.4), mouth='flat' if amp(tg) < .15 else 'talk', eye=0.95))
    return dict(zoom=(1.0, 1.12), focus=(960, 520))


def s29(c, t, Tt, tg):   # reviewers office
    S.office(c, t)
    for i, (x, sp) in enumerate([(380, BOY), (960, WOMAN), (1540, MAN)]):
        S.desk(c, x, 800, 460)
        S.monitor(c, x, 780, 1.2, t + i)
        human(c, x, 1060, 480, sp, dict(eyes='open', mouth='flat' if i != 1 else 'smile', look=(0, -2), armL=(40, 80), armR=(40, 80)))
    S.mug(c, 1130, 790, 0.7)
    return dict(zoom=(1.0, 1.06))


def s30(c, t, Tt, tg):   # 3 years
    S.burst(c, rgb('ff9f43'), rgb('ff9230'), t)
    yr = min(3, int(max(0.0, t - 2.6) * 3.5))
    S.calendar(c, 620, 560, 1.4, f'{yr} YEARS' if yr else 'DAY 1')
    for i in range(4):
        k = (t * 1.3 + i * 0.25) % 1
        c.save(); c.translate(620 + k * 700, 300 - k * 300); c.rotate(k * 3)
        T.t_rrect(c, -90, -100, 180, 200, 14, rgb('ffffff')); c.restore()
    T.t_rrect(c, 1180, 330, 460, 420, 30, rgb('dff6ff'), shade=False)
    c.set_source_rgba(1, 1, 1, 0.4); c.rectangle(1200, 350, 80, 380); c.fill()
    S.bubble(c, 1410, 560, 300, 140, txt='chat', size=60)
    S.caption(c, 'UP TO 3 YEARS', 940, 100, rgb('ffffff'))
    return dict(zoom=(1.0, 1.05))


def s31(c, t, Tt, tg):   # puppy grows
    S.burst(c, rgb('7cff8c'), rgb('6ef27f'), t)
    g = 100 + 420 * T.ease(t / Tt)
    dog(c, 1200, 1000, g, dict(t=t, tongue=1))
    robot(c, 520, 1000, 420, R(t, tg, eye=1.4, mouth='O' if amp(tg) < .2 else 'talk', look=(5, -4), armL=(60, 60), armR=(60, 60), sweat=t))
    return dict(zoom=(1.0, 1.04))


def s32(c, t, Tt, tg):   # whisper
    S.burst(c, rgb('b58cff'), rgb('a97cf5'), t)
    robot(c, 960, 1040, 800, R(t, tg, armR=(150, 125), armL=(70, 80), look=(7 * math.sin(t * 3), 0), eye=0.9, mouth='talk', tilt=-8))
    S.phone(c, 700, 720, 110, 190, -0.3)
    return dict(zoom=(1.08, 1.12), focus=(960, 480))


def s33(c, t, Tt, tg):   # Maya opens settings
    S.living_room(c, t)
    human(c, 560, 1040, 700, MAYA, dict(eyes='open', mouth='smile', armR=(70, 90), look=(2, 2)))
    S.phone(c, 640, 690, 60, 100, 0.1)
    robot(c, 1250, 1010, 420, R(t, tg, armR=(110, 0), eye=1.0, happy=1 if t > Tt * 0.6 else 0))
    S.toggle(c, 1500, 360, 1.0, T.ease((t - Tt * 0.4) / 0.4) if t > Tt * 0.4 else 0, label='Keep Activity')
    S.toggle(c, 1000, 280, 0.8, 1 - (T.ease((t - Tt * 0.6) / 0.4) if t > Tt * 0.6 else 0), label='Apps')
    return dict(zoom=(1.0, 1.05))


def s34(c, t, Tt, tg):   # switch off + shield
    S.burst(c, rgb('4da3ff'), rgb('3f96f2'), t)
    off = T.ease(min(1, t / 0.8))
    S.toggle(c, 620, 540, 1.8, 1 - off, label='Keep Activity: OFF' if off > 0.5 else 'Keep Activity')
    robot(c, 1120, 1020, 520, R(t, tg, armR=(120, 20), happy=1))
    if off > 0.9:
        S.shield(c, 1550, 480, 1.3, t)
    return dict(zoom=(1.0, 1.05))


def s35(c, t, Tt, tg):   # Saturday, puppy comes home
    S.living_room(c, t, wall=rgb('ffd6e6'))
    u = T.ease(min(1, t / 0.8))
    S.gift(c, 960, 1000, 1.3, u)
    dog(c, 980, 880 - 200 * u, 180, dict(t=t, tongue=1, hop=0))
    human(c, 560, 1060, 520, LILY, dict(eyes='tears' if t > 1 else 'wide', mouth='grin', armL=(120, 30), armR=(120, 30), t=t))
    human(c, 1450, 1060, 720, MAYA, dict(eyes='happy', mouth='smile'))
    S.caption(c, 'SATURDAY', 140, 110, rgb('ffffff'))
    return dict(zoom=(1.0, 1.05))


def s36(c, t, Tt, tg):   # lick, I have a friend
    S.burst(c, rgb('ffd34e'), rgb('ffc22e'), t)
    S.phone(c, 760, 560, 520, 900, 0, on_phone(t, tg, dict(happy=1, mouth='grin' if amp(tg) < .15 else 'talk', tilt=8 * math.sin(t * 5), heartglow=1.5)))
    dog(c, 1380, 1000, 420, dict(t=t, tongue=1, flip=-1, hop=abs(math.sin(t * 5)) * 0.04))
    for i in range(5):
        k = (t * 0.6 + i / 5) % 1
        c.new_path(); T.heart_path(c, 760 + math.sin(i * 2) * 200, 500 - k * 400, 26); c.set_source_rgb(1, 0.35, 0.55); c.fill_preserve(); T.outline(c, 4)
    return dict(zoom=(1.0, 1.06))


def s37(c, t, Tt, tg):   # tomorrow: portal
    c.set_source_rgb(0.12, 0.12, 0.25); c.paint()
    S.portal(c, 1300, 520, 330, t)
    robot(c, 600, 1010 - abs(math.sin(t * 6)) * 60, 520, R(t, tg, armL=(150, 20), armR=(150, 20), eye=1.3, mouth='grin' if amp(tg) < .15 else 'talk'))
    return dict(zoom=(1.0, 1.06))


def s38(c, t, Tt, tg):   # crowd arguing
    S.grad(c, rgb('ff8f6b'), rgb('ffcf6e'))
    specs = [BOY, WOMAN, MAN, SUIT, GRANDMA, MAYA]
    for row in range(2):
        for i in range(9):
            x = 110 + i * 215 + row * 100; y = 700 + row * 330
            sp = specs[(i + row) % len(specs)]
            w = math.sin(t * 10 + i + row)
            human(c, x, y, 300, sp, dict(mouth='scream' if w > 0 else 'open', eyes='wide', armL=(120 + 30 * w, 30), armR=(120 - 30 * w, 30)))
            if (i + row) % 3 == 0:
                S.bubble(c, x, y - 360 - 20 * w, 140, 70)
    robot(c, 960, 1060, 420, R(t, tg, eye=1.3, mouth='O' if amp(tg) < .2 else 'talk', sweat=t))
    return dict(shake=2, zoom=(1.0, 1.05))


def s39(c, t, Tt, tg):   # gulp, swirl, what if you were Grok?
    c.set_source_rgb(0.1, 0.1, 0.2); c.paint()
    for i in range(18):
        a = t * (1.2 + t * 0.15) + i * 0.35
        r = 300 + i * 22
        S.bubble(c, 960 + math.cos(a) * r, 560 + math.sin(a) * r * 0.55, 120, 60)
    robot(c, 960, 1020, 620, R(t, tg, heart=rgb('e8ecff'), heartglow=1.6, sweat=t, eye=1.2, mouth='wavy' if amp(tg) < .15 else 'talk', armL=(40, 90), armR=(40, 90)))
    if t > Tt - 3.2:
        S.caption(c, 'NEXT: GROK', 120, 110, rgb('ffffff'))
    return dict(zoom=(1.0, 1.1), focus=(960, 560))


def s40(c, t, Tt, tg):   # like + subscribe
    S.burst(c, rgb('ff5d5d'), rgb('ff4f4f'), t)
    robot(c, 760, 1040, 720, R(t, tg, armR=(150 + 20 * math.sin(t * 10), 20), armL=(70, 100), happy=1, mouth='grin' if amp(tg) < .15 else 'talk'))
    T.t_rrect(c, 1180, 360, 520, 150, 40, rgb('ff2d2d'))
    text(c, 'SUBSCRIBE', 1440, 435, 80, rgb('ffffff'))
    ring = math.sin(t * 14) * 0.3
    c.save(); c.translate(1440, 700); c.rotate(ring)
    T.t_poly(c, [(-70, 40), (-60, -40), (0, -90), (60, -40), (70, 40)], rgb('ffd34e')); T.t_ellipse(c, 0, 56, 18, 14, rgb('ffd34e'))
    c.restore()
    return dict(zoom=(1.0, 1.04))


FUNCS = [globals()['s%02d' % i] for i in range(41)]


def timeline():
    st = [STARTS[s['lines'][0]] for s in SHOTS]
    st[0] = 0.0
    en = st[1:] + [DUR + 0.8]
    return list(zip(st, en))


# ---- TOI-style shot grammar ---------------------------------------------
# Each shot is cut into camera set-ups: (fraction, zoom, focus, opts)
# opts: to=(x,y) / zto=z  -> camera moves (pan, track, crane) during the set-up
#       rot=deg           -> dutch / low-high angle tilt
#       fg='ots_hair:<hex>' | 'ots_robot' | 'pov' | 'pov_kid' -> foreground layer
#       whip=1            -> whip-pan smear into the set-up
W0 = (0, 1.0, (960, 540), {})
def C(f, z, p, **o): return (f, z, p, o)
HAIR = {'woman': '2b1d14:2ec4b6:', 'maya': '6b3f1f:8a6cff:1', 'grandma': 'd9dde6:c9a7ff:1', 'man': '1f1a17:ff9f43:'}
# Cut times are SECONDS into the shot, placed on the spoken word (whisper timings,
# ep02/words_v2.json). The word that triggers each set-up is in the comment.
CUTS = {
 0: [C(0, 1.1, (900, 640), zto=1.6, to=(900, 700)),            # On Saturday...
     C(0.9, 3.2, (900, 735)),                                   # pup
     C(1.8, 5.0, (900, 725), rot=-7, whip=1),                   # Beep
     C(2.6, 2.4, (560, 720), rot=6, zto=2.7),                   # Lily screams
     C(3.8, 2.2, (1300, 560), to=(1300, 700)),                  # Coffee flies
     C(4.7, 2.3, (1120, 760), to=(1750, 700)),                  # The cat runs
     C(5.8, 1.0, (960, 540))],                                  # Uh-oh
 1: [C(0, 1.25, (960, 560), fg='pov'),                           # Wait wait wait
     C(0.8, 2.2, (960, 335), fg='pov'),                         # Let me explain
     C(1.6, 1.0, (960, 540), fg='pov')],                        # From the beginning
 2: [C(0, 2.4, (1560, 200), to=(1500, 240)),                    # it's 2 a.m.
     C(1.2, 2.4, (760, 505), rot=3),                            # You can't sleep
     C(2.3, 3.5, (840, 690)),                                   # you type
     C(3.1, 2.4, (1250, 700), fg='ots_hair:' + HAIR['woman']),  # why is my cat
     C(3.9, 4.0, (1327, 763), zto=4.6)],                        # staring at me
 3: [C(0, 2.4, (900, 514), zto=2.7),                            # how do I tell mom
     C(1.9, 3.0, (790, 710), rot=-8)],                          # broke her favorite cup
 4: [C(0, 1.4, (960, 700), rot=5, zto=1.1, to=(960, 540)),      # Beep (pops out)
     C(0.9, 2.0, (960, 330), fg='pov'),                         # Hi, that's me
     C(2.5, 1.0, (960, 540))],                                  # I read all of that
 5: [C(0, 1.0, (960, 540)),                                     # And today
     C(0.9, 1.6, (960, 440), zto=2.2),                          # I woke up as Gemini
     C(2.7, 2.6, (960, 690), to=(960, 640)),                    # Whoa, I'm blue
     C(4.3, 1.0, (960, 540), rot=-4),                           # I love blue (jump)
     C(5.4, 2.2, (960, 422), rot=6),                            # Is blue my color?
     C(6.1, 3.2, (960, 422))],                                  # Blue is my color
 6: [C(0, 3.0, (960, 762)),                                     # Wait, where am I?
     C(1.5, 2.6, (960, 762), zto=1.0, to=(960, 540))],          # Whoa (crane out)
 7: [C(0, 2.0, (330, 560)),                                     # Search
     C(1.1, 2.0, (750, 560)),                                   # Maps
     C(2.2, 2.0, (1170, 560)),                                  # YouTube
     C(3.0, 2.0, (1590, 560)),                                  # Gmail
     C(3.9, 1.0, (960, 540)),                                   # so many doors
     C(4.7, 2.2, (1278, 760), to=(1820, 760))],                 # I want to open all of them
 8: [C(0, 2.2, (620, 691)),                                     # Ooh
     C(1.3, 2.0, (1050, 560), fg='ots_robot'),                  # this door says
     C(2.2, 2.6, (1120, 190)),                                  # connected apps
     C(3.5, 3.0, (1120, 540)),                                  # opens only if
     C(4.5, 1.1, (960, 500))],                                  # the human says yes
 9: [C(0, 2.2, (700, 645), rot=-4),                             # Hmm
     C(1.6, 2.4, (1250, 540)),                                  # read your emails
     C(3.5, 2.2, (700, 645)),                                   # let me
     C(4.3, 1.0, (960, 540)),                                   # Okay, rules are rules
     C(5.1, 2.0, (700, 645), rot=4),                            # rules
     C(6.2, 3.2, (700, 645))],                                  # Boop
 10: [C(0, 1.0, (960, 540), zto=1.2),                           # Can I tell you
      C(1.7, 2.4, (960, 560), fg='ots_robot'),                  # When I was a baby
      C(3.2, 1.2, (960, 500), rot=-5)],                         # my name was Bard
 11: [C(0, 1.0, (960, 540), zto=1.15),                          # On my very first day
      C(2.4, 2.4, (480, 626)),                                  # first ad
      C(4.0, 2.4, (970, 456), fg='ots_robot'),                  # famous telescope
      C(6.0, 2.8, (1348, 336), zto=2.0)],                       # planet far, far away
 12: [C(0, 2.8, (480, 626), rot=10, whip=1),                    # Error
      C(1.2, 1.0, (960, 540)),                                  # error
      C(1.9, 2.2, (970, 456), rot=-6),                          # it didn't
      C(2.7, 3.0, (1258, 560)),                                 # different telescope
      C(4.3, 1.0, (960, 540))],                                 # years earlier
 13: [C(0, 1.6, (400, 300), to=(1150, 720)),                    # And that day... lost
      C(2.3, 2.0, (800, 860)),                                  # $100 billion
      C(4.6, 2.4, (1650, 618), rot=8),                          # Billion!
      C(5.5, 3.0, (160, 898))],                                 # with a B
 14: [C(0, 3.0, (960, 432), rot=-6),                            # Oops
      C(1.3, 2.2, (960, 432), rot=4),                           # biggest oops ever
      C(2.5, 1.3, (960, 540))],                                 # please don't tell anyone
 15: [C(0, 1.0, (960, 540), zto=1.1),                           # Then I met Maya
      C(1.7, 2.6, (960, 487)),                                  # busy mom
      C(2.7, 1.0, (960, 540)),                                  # two kids
      C(3.6, 4.0, (960, 480)),                                  # zero sleep
      C(4.6, 3.0, (1040, 660), rot=-6)],                        # a lot of coffee
 16: [C(0, 1.9, (1030, 620), fg='ots_hair:' + HAIR['maya']),    # She connects her Gmail
      C(2.1, 2.4, (380, 507)),                                  # and says
      C(2.7, 2.4, (960, 612)),                                  # Gemini
      C(4.4, 1.0, (960, 540))],                                 # Lily's birthday
 17: [C(0, 2.2, (960, 410), rot=-8),                            # A mission
      C(1.4, 1.0, (960, 540)),                                  # missions
      C(2.3, 1.6, (600, 400), to=(900, 500)),                   # Searching
      C(2.8, 2.4, (420, 780)),                                  # Cake order... Found
      C(4.6, 2.2, (1620, 360)),                                 # Balloons
      C(5.2, 1.0, (960, 540), rot=5)],                          # Found
 18: [C(0, 2.2, (960, 462)),                                    # oh my circuits
      C(2.5, 2.6, (960, 700)),                                  # a secret email
      C(4.3, 3.6, (960, 720)),                                  # Puppy
      C(4.8, 1.0, (960, 540)),                                  # Pick up on Saturday
      C(6.6, 2.4, (960, 462)),                                  # A puppy!
      C(8.3, 3.4, (960, 450))],                                 # Wow
 19: [C(0, 3.2, (1000, 700), rot=7),                            # a new message pops up
      C(2.1, 1.0, (960, 540)),                                  # Gemini, will you be
      C(3.4, 2.4, (960, 518))],                                 # boyfriend?
 20: [C(0, 2.0, (960, 460), rot=-8),                            # Hmm, boyfriend
      C(2.3, 3.0, (960, 440)),                                  # I am a robot
      C(3.1, 2.0, (960, 460), rot=8),                           # also a robot?
      C(5.3, 1.2, (960, 540)),                                  # I am confused
      C(6.3, 3.4, (960, 440))],                                 # Beep
 21: [C(0, 1.0, (960, 540)),                                    # a grandma types
      C(1.9, 3.2, (1010, 650), rot=-6),                         # capital letters
      C(3.4, 2.4, (900, 523)),                                  # Hello Gemini, it is me
      C(5.6, 1.0, (960, 540))],                                 # is this the internet?
 22: [C(0, 1.75, (740, 500), fg='ots_hair:' + HAIR['grandma']), # yes, Grandma
      C(1.8, 2.2, (760, 422)),                                  # kind of the internet
      C(3.4, 2.4, (1450, 554)),                                 # Good. Tell my grandson
      C(5.5, 3.2, (760, 422), rot=5),                           # Beep
      C(5.9, 1.0, (960, 540))],                                 # I'll do my best
 23: [C(0, 1.0, (960, 540)),                                    # next morning
      C(1.4, 2.4, (910, 718)),                                  # six-year-old Lily
      C(2.0, 3.2, (1000, 760), rot=-6),                         # grabs Mom's phone
      C(3.1, 1.3, (900, 600), to=(500, 600))],                  # what's happening on Saturday
 24: [C(0, 1.3, (960, 540), fg='pov_kid'),                      # I know this
      C(0.9, 2.0, (960, 335), fg='pov_kid', rot=-5),            # I know this one
      C(1.7, 2.4, (1000, 260))],                                # Pick me
 25: [C(0, 1.3, (960, 540), fg='pov_kid'),                      # Saturday, you get a pup
      C(2.0, 4.2, (960, 325), whip=1),                          # Beep
      C(2.3, 2.4, (960, 335), zto=2.9),                         # Wait, was that
      C(3.5, 4.2, (960, 325), rot=4)],                          # a secret?
 26: [C(0, 1.0, (960, 540), zto=1.1),                           # the moment you saw at the start
      C(2.5, 2.4, (1350, 693), rot=-8),                         # Lily screams
      C(3.6, 2.6, (760, 560), zto=3.0),                         # Coffee flies
      C(4.5, 2.2, (1000, 720), to=(1700, 650)),                 # The cat is gone
      C(5.7, 1.0, (960, 540))],                                 # Uh-oh
 27: [C(0, 1.2, (960, 540), zto=1.0),                           # it was a surprise
      C(1.7, 2.2, (960, 620)),                                  # what's in front of me
      C(3.2, 3.0, (960, 600))],                                 # what's a secret
 28: [C(0, 1.0, (960, 540), zto=1.3),                           # here's what
      C(1.1, 2.4, (960, 493), zto=2.8)],                        # Maya didn't know
 29: [C(0, 1.0, (960, 540), to=(1100, 540)),                    # To make me smarter
      C(1.8, 2.6, (960, 648)),                                  # some chats
      C(3.6, 2.0, (960, 640), fg='ots_hair:' + HAIR['man']),    # connected emails and files
      C(5.6, 2.4, (1540, 681), rot=5)],                         # real human reviewers
 30: [C(0, 2.2, (1410, 540)),                                   # if a chat is picked
      C(2.8, 1.6, (620, 560), rot=-5),                          # kept for up to three years
      C(4.4, 1.0, (960, 540))],                                 # even if you delete it
 31: [C(0, 2.4, (520, 681)),                                    # Three years!
      C(2.3, 1.6, (900, 760), to=(1200, 600), zto=1.2),         # the puppy is a big
      C(4.0, 1.0, (960, 540))],                                 # big dog
 32: [C(0, 1.2, (960, 540), rot=-4),                            # Google itself says
      C(2.1, 2.8, (960, 432), rot=4),                           # don't type anything private
      C(4.5, 4.0, (960, 420))],                                 # a reviewer to see
 33: [C(0, 1.0, (960, 540)),
      C(0.8, 2.2, (620, 660), fg='ots_robot'),                  # Maya opens settings
      C(2.4, 2.4, (1500, 360), rot=-5),                         # checks Keep Activity
      C(4.1, 2.4, (1000, 280)),                                 # disconnects the apps
      C(5.6, 1.0, (960, 540))],                                 # she doesn't need
 34: [C(0, 2.0, (620, 540)),                                    # Keep Activity off
      C(1.6, 2.2, (1120, 625)),                                 # won't train me
      C(3.4, 2.2, (1550, 480)),                                 # checked for safety
      C(5.2, 1.0, (960, 540))],                                 # short time
 35: [C(0, 1.0, (960, 540), zto=1.1),                           # Saturday
      C(1.3, 2.6, (980, 680), rot=5),                           # the puppy comes home
      C(2.5, 2.4, (560, 738), rot=-4),                          # Lily already knew
      C(4.8, 3.6, (560, 730))],                                 # cried happy tears
 36: [C(0, 1.0, (960, 540)),
      C(0.7, 2.4, (1282, 804), rot=-5),                         # the puppy licked my screen
      C(3.0, 2.4, (760, 335), rot=6),                           # I think I have a friend
      C(5.6, 1.0, (960, 540))],                                 # Beep, happy beep
 37: [C(0, 2.2, (600, 615), rot=-4),                            # what happens tomorrow?
      C(2.5, 1.0, (900, 560), zto=1.4, to=(1300, 520))],        # This is big
 38: [C(0, 1.0, (960, 540)),                                    # I wake up in a place
      C(1.7, 1.6, (300, 500), to=(1600, 500)),                  # millions of people argue
      C(3.9, 2.6, (960, 741), rot=-7)],                         # every day, about everything
 39: [C(0, 2.4, (960, 549)),                                    # I learn from all of it
      C(2.8, 3.6, (960, 540), rot=-6),                          # uh-oh
      C(4.1, 1.0, (960, 540), zto=1.2),                         # what could possibly go wrong
      C(7.0, 1.0, (960, 540)),                                  # what if you were
      C(8.4, 4.0, (960, 791))],                                 # Grok
 40: [C(0, 1.0, (960, 540)),
      C(0.7, 2.2, (760, 493)),                                  # if I made you smile
      C(1.6, 1.0, (960, 540)),                                  # smash that like
      C(3.1, 2.4, (1440, 435)),                                 # subscribe
      C(5.8, 2.6, (1440, 700)),                                 # boop
      C(6.5, 1.0, (960, 540))],                                 # see you tomorrow
}

def cut_at(i, t, Tt):
    cs = CUTS.get(i)
    if not cs:
        return None
    k = max(j for j, cd in enumerate(cs) if cd[0] <= t)
    a = cs[k][0]; b = min(cs[k + 1][0] if k + 1 < len(cs) else Tt, Tt)
    v = T.ease((t - a) / max(b - a, 1e-3))
    f, z0, p0, o = cs[k]
    z1 = o.get('zto', z0 * 1.05)
    p1 = o.get('to', p0)
    z = z0 + (z1 - z0) * v
    fx = p0[0] + (p1[0] - p0[0]) * v; fy = p0[1] + (p1[1] - p0[1]) * v
    rot = o.get('rot', 0)
    zc = z * (1 + abs(math.sin(math.radians(rot))) * 0.9)   # cover corners when tilted
    fx = min(max(fx, 960 / zc), 1920 - 960 / zc)
    fy = min(max(fy, 540 / zc), 1080 - 540 / zc)
    whip = o.get('whip', 0) and (t - a) < 0.14
    return zc, fx, fy, rot, o.get('fg'), (t - a) if whip else None


def fg_layer(c, kind, t):
    """Foreground elements in screen space: they put the viewer inside the scene."""
    if not kind:
        return
    if kind.startswith('ots_hair'):
        _, hx, shirt, bun = (kind.split(':') + ['', '', ''])[:4]
        hair = rgb(hx); shirt = rgb(shirt) if shirt else rgb('7a6cff')
        c.save(); c.translate(-40 + 6 * math.sin(t * 1.3), 10 * math.sin(t * 0.9))
        T.t_rrect(c, -260, 860, 980, 520, 230, shirt, T.LW * 1.6)             # shoulder
        T.t_ellipse(c, 560, 770, 46, 70, T.SKIN[0], T.LW * 1.4, hi=False)   # ear
        T.t_ellipse(c, 250, 740, 330, 350, hair, T.LW * 1.6)                  # back of head
        if bun:
            T.t_ellipse(c, 260, 360, 120, 105, hair, T.LW * 1.6)
        c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(14)
        for k in range(3):
            c.new_path(); c.arc(250, 760, 230 - k * 60, math.pi * 1.15, math.pi * 1.55); c.stroke()
        c.restore()
    elif kind == 'ots_robot':
        c.save(); c.translate(6 * math.sin(t * 1.3), 0)
        T.t_ellipse(c, 230, 880, 360, 350, T.WHITE, T.LW * 1.6)
        T.t_rrect(c, 555, 740, 80, 230, 34, T.ORANGE, T.LW * 1.6, hi=False)
        T.t_rrect(c, 110, 515, 240, 80, 34, T.ORANGE, T.LW * 1.6, hi=False)
        c.restore()
    elif kind.startswith('pov'):
        skin = T.SKIN[0] if kind == 'pov' else rgb('ffc9a3')
        sway = 8 * math.sin(t * 1.7)
        for side in (-1, 1):
            x = 960 + side * 420; y = 1080 + 40 + sway
            c.save(); c.translate(x, y); c.rotate(side * -0.35)
            T.t_rrect(c, -110, -330, 220, 420, 90, skin)
            T.t_rrect(c, -side * 60 - 40, -400, 80, 190, 40, skin)   # thumb over the phone edge
            c.restore()


def whip_paint(c, pat, k):
    """Horizontal smear for a whip pan: several shifted, faded copies."""
    amt = (1 - k / 0.14) * 160
    for j in range(6):
        c.save(); c.translate(-amt * (j / 5 - 0.5), 0)
        c.set_source(pat); c.paint_with_alpha(0.28 if j else 1.0)
        c.restore()


def render_frame(tg, W, H, tl):
    for i, (a, b) in enumerate(tl):
        if a <= tg < b:
            break
    t, Tt = tg - a, b - a
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.scale(W / 1920, H / 1080)
    # draw into a group so the camera can move
    c.push_group()
    cam = FUNCS[i](c, t, Tt, tg) or {}
    pat = c.pop_group()
    z0, z1 = cam.get('zoom', (1.0, 1.04))
    z = z0 + (z1 - z0) * T.ease(t / max(Tt, 0.1))
    fx, fy = cam.get('focus', (960, 540))
    sh = cam.get('shake', 0)
    dx = math.sin(tg * 53) * sh + math.sin(tg * 31) * sh * 0.6
    dy = math.cos(tg * 47) * sh
    cc = cut_at(i, t, Tt)
    if cc:
        z, fx, fy, rot, fg, whip = cc
        c.save()
        c.translate(960 + dx, 540 + dy); c.rotate(math.radians(rot)); c.scale(z, z); c.translate(-fx, -fy)
        if whip is not None:
            whip_paint(c, pat, whip)
        else:
            c.set_source(pat); c.paint()
        c.restore()
        fg_layer(c, fg, tg)
    else:
        c.translate(fx + dx, fy + dy); c.scale(z, z); c.translate(-fx, -fy)
        c.set_source(pat); c.paint()
    return surf


def main():
    out = sys.argv[1]
    W = int(sys.argv[2]) if len(sys.argv) > 2 else 1920
    H = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
    t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0
    t1 = float(sys.argv[5]) if len(sys.argv) > 5 else DUR + 0.8
    tl = timeline()
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    for n in range(n0, n1):
        surf = render_frame(n / FPS, W, H, tl)
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    main()
