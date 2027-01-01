"""Bright toy-diorama sets and props for the toon engine (1920x1080 units)."""
import math
import cairo
from toon import (rgb, darker, lighter, t_ellipse, t_rrect, t_poly, limb, ellipse_path, rrect_path,
                  outline, text, glow, heart_path, OUT, LW, robot, human, cat, dog)

W, H = 1920, 1080


def grad(ctx, top, bot, y0=0, y1=H, x0=0, x1=W):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()


def floor(ctx, y, col, line=True):
    grad(ctx, col, darker(col, 0.86), y, H)
    if line:
        ctx.new_path(); ctx.move_to(0, y); ctx.line_to(W, y); outline(ctx, LW)


def burst(ctx, c1, c2, t=0, cx=W / 2, cy=H / 2, n=18):
    ctx.set_source_rgb(*c1); ctx.paint()
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(t * 0.15)
    for i in range(n):
        a0 = i * 2 * math.pi / n
        ctx.new_path(); ctx.move_to(0, 0); ctx.arc(0, 0, 2400, a0, a0 + math.pi / n); ctx.close_path()
        ctx.set_source_rgb(*c2); ctx.fill()
    ctx.restore()
    g = cairo.RadialGradient(cx, cy, 50, cx, cy, 1100)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.35); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(g); ctx.paint()


def sparkle(ctx, x, y, r, col=(1, 1, 0.6)):
    ctx.new_path()
    for i in range(8):
        a = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.3
        ctx.line_to(x + math.cos(a) * rr, y + math.sin(a) * rr)
    ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill_preserve(); outline(ctx, 3)


def window(ctx, x, y, w, h, night=False):
    t_rrect(ctx, x - 14, y - 14, w + 28, h + 28, 14, rgb('ffffff'), shade=False)
    grad(ctx, rgb('1b2a6b') if night else rgb('7fd4ff'), rgb('3b3f9a') if night else rgb('d8f4ff'), y, y + h, x, x + w)
    if night:
        t_ellipse(ctx, x + w * 0.7, y + h * 0.3, 40, 40, rgb('fff3b0'), shade=False)
        for i in range(6):
            sparkle(ctx, x + 30 + i * w / 6, y + 30 + (i * 37) % (h * 0.5), 7, (1, 1, 0.8))
    else:
        t_ellipse(ctx, x + w * 0.25, y + h * 0.3, 44, 44, rgb('ffe14a'), shade=False)
        for cx in (0.6, 0.85):
            t_ellipse(ctx, x + w * cx, y + h * 0.55, 60, 26, rgb('ffffff'), LW * 0.6, shade=False)
    ctx.rectangle(x, y, w, h); outline(ctx)
    ctx.new_path(); ctx.move_to(x + w / 2, y); ctx.line_to(x + w / 2, y + h); ctx.move_to(x, y + h / 2); ctx.line_to(x + w, y + h / 2); outline(ctx, LW * 0.8)


def plant(ctx, x, y, s=1.0):
    for a in (-0.6, -0.2, 0.2, 0.6):
        ctx.save(); ctx.translate(x, y - 60 * s); ctx.rotate(a)
        t_ellipse(ctx, 0, -50 * s, 22 * s, 55 * s, rgb('3fcf6b'), hi=False); ctx.restore()
    t_rrect(ctx, x - 45 * s, y - 80 * s, 90 * s, 80 * s, 14 * s, rgb('ff7a59'))


def kitchen(ctx, t=0, wall=rgb('8fe3d0')):
    grad(ctx, lighter(wall, 0.2), wall, 0, 760)
    ctx.set_source_rgba(1, 1, 1, 0.18)
    for i in range(0, W, 120):
        ctx.rectangle(i, 0, 60, 760); ctx.fill()
    window(ctx, 760, 140, 420, 300)
    # fridge and counter
    t_rrect(ctx, 1500, 180, 300, 600, 30, rgb('f4f7ff'))
    ctx.new_path(); ctx.move_to(1500, 400); ctx.line_to(1800, 400); outline(ctx)
    t_rrect(ctx, 1525, 250, 16, 100, 8, rgb('c9d2e6'), shade=False); t_rrect(ctx, 1525, 430, 16, 120, 8, rgb('c9d2e6'), shade=False)
    t_rrect(ctx, 40, 470, 560, 300, 14, rgb('ffb45e'))
    t_rrect(ctx, 20, 440, 600, 44, 12, rgb('fff1d6'))
    for i in range(3):
        t_rrect(ctx, 70 + i * 180, 520, 150, 200, 12, rgb('ffa040'), LW * 0.7)
        t_ellipse(ctx, 145 + i * 180, 560, 14, 6, rgb('ffffff'), LW * 0.6, shade=False)
    plant(ctx, 520, 440, 0.8)
    floor(ctx, 760, rgb('ffcf6e'))
    for i in range(-2, 12):
        ctx.new_path(); ctx.move_to(i * 200, H); ctx.line_to(i * 200 + 300, 760); ctx.set_source_rgba(0, 0, 0, 0.06); ctx.set_line_width(4); ctx.stroke()


def table(ctx, x, y, w=700, col=rgb('ff7f50')):
    for lx in (x - w / 2 + 40, x + w / 2 - 60):
        t_rrect(ctx, lx, y, 24, 300, 10, darker(col, 0.8))
    t_rrect(ctx, x - w / 2, y - 30, w, 46, 18, col)


def mug(ctx, x, y, s=1.0, rot=0, col=rgb('ffffff')):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.new_path(); ctx.arc(34, -30, 16, -math.pi / 2, math.pi / 2); ctx.set_source_rgb(*OUT); ctx.set_line_width(14); ctx.stroke()
    ctx.new_path(); ctx.arc(34, -30, 16, -math.pi / 2, math.pi / 2); ctx.set_source_rgb(*col); ctx.set_line_width(6); ctx.stroke()
    t_rrect(ctx, -30, -64, 64, 64, 14, col)
    t_ellipse(ctx, 2, -62, 30, 7, rgb('8b4a22'), LW * 0.6, shade=False)
    ctx.restore()


def coffee_splash(ctx, x, y, u):
    """u 0..1: coffee flying out in an arc of blobs."""
    for i in range(9):
        k = i / 8
        px = x + (k - 0.5) * 260 * u + math.sin(i * 2.1) * 30
        py = y - 260 * u * (1 - k * 0.5) + 400 * u * u * (0.6 + k * 0.4)
        r = (26 - i * 1.6) * (1 - 0.3 * u)
        t_ellipse(ctx, px, py, r, r * 0.8, rgb('9a5628'), LW * 0.7, hi=True)


def phone(ctx, x, y, w, h, rot=0, draw_screen=None, glowc=rgb('7fd4ff'), t=0):
    """Phone; draw_screen(ctx, sw, sh) draws into the screen (origin top-left)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    glow(ctx, 0, 0, max(w, h) * 0.45, glowc, 0.25)
    t_rrect(ctx, -w / 2, -h / 2, w, h, w * 0.14, rgb('2b2f45'), hi=False)
    sx, sy, sw, sh = -w / 2 + w * 0.06, -h / 2 + w * 0.08, w * 0.88, h - w * 0.16
    ctx.save(); rrect_path(ctx, sx, sy, sw, sh, w * 0.08); ctx.clip()
    grad(ctx, rgb('6fd0ff'), rgb('3c7bff'), sy, sy + sh, sx, sx + sw)
    if draw_screen:
        ctx.translate(sx, sy); draw_screen(ctx, sw, sh)
    ctx.restore()
    rrect_path(ctx, sx, sy, sw, sh, w * 0.08); outline(ctx, LW * 0.7)
    t_rrect(ctx, -w * 0.12, -h / 2 + w * 0.025, w * 0.24, w * 0.03, w * 0.015, rgb('11131d'), 0, shade=False)
    ctx.restore()


def bed_room(ctx, t=0):
    grad(ctx, rgb('2a2f6b'), rgb('4b3f8f'), 0, 760)
    window(ctx, 200, 120, 360, 280, night=True)
    floor(ctx, 760, rgb('5a4a9a'))
    # lamp glow
    g = cairo.RadialGradient(1500, 650, 20, 1500, 650, 700)
    g.add_color_stop_rgba(0, 0.6, 0.85, 1, 0.35); g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0)
    ctx.set_source(g); ctx.paint()


def bed(ctx, x, y, w=1100):
    t_rrect(ctx, x - w / 2 - 30, y - 330, 60, 380, 20, rgb('c77dff'))
    t_rrect(ctx, x - w / 2, y - 120, w, 170, 30, rgb('ffffff'))
    t_rrect(ctx, x - w / 2 + 40, y - 170, 220, 90, 40, rgb('fff7e6'))


def blanket(ctx, x, y, w=1100):
    t_rrect(ctx, x - w / 2 + 240, y - 150, w - 240, 150, 40, rgb('ff7eb6'))
    for i in range(5):
        t_ellipse(ctx, x - w / 2 + 330 + i * 160, y - 80, 20, 20, rgb('ffd1e8'), LW * 0.6, shade=False)


def city(ctx, t=0):
    grad(ctx, rgb('2d1b69'), rgb('ff6fb5'), 0, H)
    cols = [rgb('ff5d8f'), rgb('5ad1ff'), rgb('ffd34e'), rgb('7cff8c'), rgb('b58cff'), rgb('ff9f43')]
    for i in range(14):
        x = i * 150 - 40; h = 320 + (i * 173) % 420
        c = cols[i % len(cols)]
        t_rrect(ctx, x, H - 140 - h, 130, h + 20, 14, c)
        for wy in range(int(H - 110 - h), H - 180, 60):
            for wx in (x + 22, x + 74):
                on = (int(wy / 60 + i + t * 2) % 3) != 0
                ctx.rectangle(wx, wy, 34, 30); ctx.set_source_rgba(1, 1, 0.75, 0.9 if on else 0.25); ctx.fill()
    for i in range(6):
        fx = (i * 330 + t * 60) % (W + 300) - 150; fy = 170 + (i * 97) % 300 + math.sin(t * 2 + i) * 20
        t_rrect(ctx, fx, fy, 150, 96, 16, rgb('ffffff'), LW * 0.8)
        t_rrect(ctx, fx + 12, fy + 12, 126, 72, 10, cols[i], LW * 0.5, shade=False)
    floor(ctx, H - 130, rgb('4a2f9a'))


DOOR_COLS = [rgb('ff5d5d'), rgb('4ecb71'), rgb('ff9f1c'), rgb('4da3ff'), rgb('c77dff')]


def door(ctx, x, y, w, h, col, icon=None, lock=False, t=0, label=None):
    t_rrect(ctx, x - w / 2 - 18, y - h - 18, w + 36, h + 18, 24, rgb('ffffff'), shade=False)
    t_rrect(ctx, x - w / 2, y - h, w, h, 20, col)
    t_ellipse(ctx, x + w * 0.32, y - h * 0.45, 10, 10, rgb('ffe14a'), LW * 0.6)
    cy = y - h * 0.68
    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if icon == 'search':
        ctx.new_path(); ctx.arc(x - 8, cy - 8, 32, 0, 2 * math.pi); ctx.stroke()
        ctx.new_path(); ctx.move_to(x + 16, cy + 16); ctx.line_to(x + 44, cy + 44); ctx.stroke()
    elif icon == 'map':
        ctx.new_path(); ctx.arc(x, cy - 12, 26, math.pi, 0); ctx.line_to(x, cy + 44); ctx.close_path(); ctx.fill()
        ellipse_path(ctx, x, cy - 12, 10, 10); ctx.set_source_rgb(*col); ctx.fill()
    elif icon == 'play':
        ctx.new_path(); ctx.move_to(x - 22, cy - 32); ctx.line_to(x + 34, cy); ctx.line_to(x - 22, cy + 32); ctx.close_path(); ctx.fill()
    elif icon == 'mail':
        ctx.new_path(); ctx.rectangle(x - 42, cy - 28, 84, 56); ctx.stroke()
        ctx.new_path(); ctx.move_to(x - 42, cy - 28); ctx.line_to(x, cy + 4); ctx.line_to(x + 42, cy - 28); ctx.stroke()
    if label:
        text(ctx, label, x, y - h - 60, 46, rgb('ffffff'))
    if lock:
        t_rrect(ctx, x - 50, y - h * 0.5 - 10, 100, 80, 14, rgb('ffd34e'))
        ctx.new_path(); ctx.arc(x, y - h * 0.5 - 10, 32, math.pi, 0); ctx.set_source_rgb(*OUT); ctx.set_line_width(16); ctx.stroke()
        ctx.new_path(); ctx.arc(x, y - h * 0.5 - 10, 32, math.pi, 0); ctx.set_source_rgb(0.8, 0.8, 0.85); ctx.set_line_width(8); ctx.stroke()
        on = int(t * 2) % 2
        t_ellipse(ctx, x - 20, y - h * 0.5 + 30, 11, 11, rgb('3dff7a') if on else rgb('1f6b3a'), LW * 0.5, shade=False)
        t_ellipse(ctx, x + 20, y - h * 0.5 + 30, 11, 11, rgb('ff4d4d') if not on else rgb('6b1f1f'), LW * 0.5, shade=False)


def hallway(ctx, t=0):
    grad(ctx, rgb('6a4cff'), rgb('b88cff'), 0, 800)
    ctx.set_source_rgba(1, 1, 1, 0.08)
    for i in range(12):
        ctx.rectangle(i * 170, 0, 85, 800); ctx.fill()
    floor(ctx, 800, rgb('ffcf4a'))
    for i in range(-4, 14):
        ctx.new_path(); ctx.move_to(i * 160, H); ctx.line_to(W / 2 + (i * 160 - W / 2) * 0.3, 800); ctx.set_source_rgba(0, 0, 0, 0.07); ctx.set_line_width(5); ctx.stroke()


def stage(ctx, t=0, vintage=False):
    grad(ctx, rgb('2b1b4a'), rgb('5b2a7a'), 0, H)
    for side in (-1, 1):
        for k in range(5):
            x = W / 2 + side * (760 + k * 40)
            t_rrect(ctx, x - 90, -40, 180, H - 160, 60, rgb('e0245e') if k % 2 == 0 else rgb('c01d4f'), LW * 0.8, hi=False)
    t_rrect(ctx, -20, 850, W + 40, 260, 20, rgb('b5651d'))
    g = cairo.RadialGradient(W / 2, 800, 30, W / 2, 800, 700)
    g.add_color_stop_rgba(0, 1, 1, 0.8, 0.45); g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
    ctx.set_source(g); ctx.paint()
    if vintage:
        ctx.set_source_rgba(1, 0.85, 0.5, 0.25); ctx.paint()


def big_screen(ctx, x, y, w, h, draw=None):
    t_rrect(ctx, x - w / 2 - 20, y - h / 2 - 20, w + 40, h + 40, 24, rgb('2b2f45'), hi=False)
    ctx.save(); rrect_path(ctx, x - w / 2, y - h / 2, w, h, 12); ctx.clip()
    grad(ctx, rgb('0b1440'), rgb('1d2f7a'), y - h / 2, y + h / 2, x - w / 2, x + w / 2)
    if draw:
        ctx.translate(x - w / 2, y - h / 2); draw(ctx, w, h)
    ctx.restore()


def telescope(ctx, x, y, s, col=rgb('e8ecff')):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    limb(ctx, [(0, 0), (-40, 110)], 10, rgb('8892b0')); limb(ctx, [(0, 0), (40, 110)], 10, rgb('8892b0'))
    ctx.rotate(-0.5)
    t_rrect(ctx, -90, -34, 190, 68, 20, col)
    t_rrect(ctx, 90, -44, 40, 88, 14, rgb('ffd34e'))
    ctx.restore()


def planet(ctx, x, y, r, col=rgb('ff9f43')):
    t_ellipse(ctx, x, y, r, r, col)
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.3)
    ellipse_path(ctx, 0, 0, r * 1.8, r * 0.45); ctx.set_source_rgb(*OUT); ctx.set_line_width(14); ctx.stroke()
    ellipse_path(ctx, 0, 0, r * 1.8, r * 0.45); ctx.set_source_rgb(1, 0.85, 0.5); ctx.set_line_width(7); ctx.stroke()
    ctx.restore()


def envelope(ctx, x, y, s, rot=0, col=rgb('ffffff'), pic=None):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    t_rrect(ctx, -60, -40, 120, 80, 10, col)
    ctx.new_path(); ctx.move_to(-60, -40); ctx.line_to(0, 8); ctx.line_to(60, -40); outline(ctx, LW * 0.8)
    if pic == 'heart':
        ctx.new_path(); heart_path(ctx, 0, 14, 12); ctx.set_source_rgb(1, 0.3, 0.45); ctx.fill_preserve(); outline(ctx, 3)
    ctx.restore()


def balloon(ctx, x, y, r, col, t=0):
    ctx.new_path(); ctx.move_to(x, y + r * 1.2)
    ctx.curve_to(x + 14, y + r * 2, x - 14, y + r * 2.6, x + 4 * math.sin(t * 3), y + r * 3.4)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(3); ctx.stroke()
    t_ellipse(ctx, x, y, r, r * 1.2, col)


def cake(ctx, x, y, s):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_rrect(ctx, -90, -70, 180, 70, 16, rgb('ff8fc7'))
    t_rrect(ctx, -70, -130, 140, 64, 16, rgb('fff1f8'))
    for i in (-40, 0, 40):
        t_rrect(ctx, i - 6, -175, 12, 46, 5, rgb('5ad1ff'), LW * 0.6, shade=False)
        t_ellipse(ctx, i, -186, 8, 12, rgb('ffd34e'), LW * 0.5, shade=False)
    ctx.restore()


def qmark(ctx, x, y, s, rot=0, col=rgb('ffd34e')):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    text(ctx, '?', 0, 0, 90 * s, col); ctx.restore()


def living_room(ctx, t=0, wall=rgb('ffc2d6')):
    grad(ctx, lighter(wall, 0.15), wall, 0, 780)
    for i in range(8):
        t_ellipse(ctx, 120 + i * 240, 120 + (i % 2) * 60, 18, 18, rgb('ffffff'), 0, shade=False)
    window(ctx, 1250, 120, 380, 280)
    t_rrect(ctx, 150, 520, 760, 250, 60, rgb('6c8cff'))
    t_rrect(ctx, 110, 470, 120, 300, 50, rgb('5a78f0')); t_rrect(ctx, 830, 470, 120, 300, 50, rgb('5a78f0'))
    t_rrect(ctx, 220, 430, 320, 160, 50, rgb('7fa0ff')); t_rrect(ctx, 520, 430, 320, 160, 50, rgb('7fa0ff'))
    floor(ctx, 770, rgb('ffd98a'))
    for i, c in enumerate([rgb('ff5d5d'), rgb('4ecb71'), rgb('4da3ff')]):
        t_rrect(ctx, 1100 + i * 90, 960 - i * 8, 70, 70, 10, c, LW * 0.8)


def laptop(ctx, x, y, s, draw=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_rrect(ctx, -170, -230, 340, 220, 18, rgb('c9d2e6'), hi=False)
    ctx.save(); rrect_path(ctx, -150, -212, 300, 184, 10); ctx.clip()
    grad(ctx, rgb('6fd0ff'), rgb('3c7bff'), -212, -28, -150, 150)
    if draw:
        ctx.translate(-150, -212); draw(ctx, 300, 184)
    ctx.restore()
    t_poly(ctx, [(-200, -10), (200, -10), (230, 14), (-230, 14)], rgb('aab4c8'))
    ctx.restore()


def office(ctx, t=0):
    grad(ctx, rgb('bfe9ff'), rgb('8fd3ff'), 0, 760)
    window(ctx, 200, 110, 520, 260); window(ctx, 1200, 110, 520, 260)
    floor(ctx, 760, rgb('c9b8ff'))


def desk(ctx, x, y, w=420):
    t_rrect(ctx, x - w / 2, y - 24, w, 36, 12, rgb('ffb45e'))
    for lx in (x - w / 2 + 20, x + w / 2 - 40):
        t_rrect(ctx, lx, y + 10, 20, 150, 8, rgb('e0903a'), LW * 0.8)


def monitor(ctx, x, y, s, t=0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_rrect(ctx, -12, -40, 24, 44, 6, rgb('8892b0'))
    t_rrect(ctx, -130, -190, 260, 160, 14, rgb('2b2f45'), hi=False)
    ctx.save(); rrect_path(ctx, -116, -178, 232, 136, 8); ctx.clip()
    grad(ctx, rgb('ffffff'), rgb('e8f1ff'), -178, -42, -116, 116)
    for i in range(4):
        yy = -165 + ((i * 36 - t * 40) % 150)
        t_rrect(ctx, -100 + (i % 2) * 60, yy, 140, 24, 12, rgb('7fd4ff') if i % 2 else rgb('ffd34e'), 3, shade=False)
    ctx.restore()
    ctx.restore()


def toggle(ctx, x, y, s, on, label=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_rrect(ctx, -110, -55, 220, 110, 55, rgb('4ecb71') if on > 0.5 else rgb('c9d2e6'), hi=False)
    t_ellipse(ctx, -55 + 110 * on, 0, 44, 44, rgb('ffffff'))
    ctx.restore()
    if label:
        text(ctx, label, x, y - 110 * s, 44 * s, rgb('ffffff'))


def shield(ctx, x, y, s, t=0):
    glow(ctx, x, y, 120 * s, rgb('7fffb0'), 0.4)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_poly(ctx, [(0, -120), (100, -80), (90, 30), (0, 120), (-90, 30), (-100, -80)], rgb('4ecb71'))
    ctx.new_path(); ctx.move_to(-40, 0); ctx.line_to(-8, 34); ctx.line_to(50, -36)
    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(20); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()


def gift(ctx, x, y, s, open_u=0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_rrect(ctx, -120, -200, 240, 200, 16, rgb('ff5d8f'))
    t_rrect(ctx, -20, -200, 40, 200, 6, rgb('ffd34e'), LW * 0.7, shade=False)
    ctx.save(); ctx.translate(-130 - 60 * open_u, -250 - 120 * open_u); ctx.rotate(-0.6 * open_u)
    t_rrect(ctx, 0, 0, 260, 60, 14, rgb('ff3d7a'))
    t_ellipse(ctx, 100, -10, 40, 26, rgb('ffd34e')); t_ellipse(ctx, 160, -10, 40, 26, rgb('ffd34e'))
    ctx.restore()
    ctx.restore()


def portal(ctx, x, y, r, t):
    for i in range(7):
        rr = r * (1 - i * 0.13)
        ctx.save(); ctx.translate(x, y); ctx.rotate(t * (1.5 + i * 0.4) * (1 if i % 2 else -1))
        ellipse_path(ctx, 0, 0, rr, rr * 1.25)
        c = (0.85 + 0.15 * math.sin(i), 0.88, 1.0)
        ctx.set_source_rgb(*(c if i % 2 == 0 else (0.7, 0.75, 0.9))); ctx.fill_preserve(); outline(ctx, 4)
        ctx.restore()
    glow(ctx, x, y, r * 0.5, (1, 1, 1), 0.6)


def calendar(ctx, x, y, s, label):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_rrect(ctx, -180, -200, 360, 400, 24, rgb('ffffff'))
    t_rrect(ctx, -180, -200, 360, 110, 24, rgb('ff5d5d'), hi=False)
    ctx.restore()
    text(ctx, label, x, y + 30 * s, 120 * s, rgb('2b2f45'), stroke=False)


def bubble(ctx, x, y, w, h, col=rgb('ffffff'), tail=-1, txt=None, size=40):
    t_rrect(ctx, x - w / 2, y - h / 2, w, h, min(h / 2, 40), col, shade=False)
    ctx.new_path(); ctx.move_to(x + tail * w * 0.2, y + h / 2 - 3); ctx.line_to(x + tail * w * 0.32, y + h / 2 + 36); ctx.line_to(x + tail * w * 0.05, y + h / 2 - 3)
    ctx.set_source_rgb(*col); ctx.fill_preserve(); outline(ctx)
    ctx.new_path(); ctx.rectangle(x + tail * w * 0.05 - (0 if tail > 0 else w * 0.15) + 3, y + h / 2 - 8, w * 0.15 - 6, 10); ctx.set_source_rgb(*col); ctx.fill()
    if txt:
        text(ctx, txt, x, y, size, rgb('2b2f45'), stroke=False)


def caption(ctx, s, y=930, size=72, col=rgb('ffe14a')):
    text(ctx, s, W / 2, y, size, col)
