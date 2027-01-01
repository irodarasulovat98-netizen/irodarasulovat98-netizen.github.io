"""TOI-style 2D toon engine in code (pycairo).
Bright flat colours, one shade band + highlight, thick dark outlines.
All drawing is in 1920x1080 design units; characters use local units
(feet at 0, up is negative y)."""
import math
import cairo

OUT = (0.11, 0.11, 0.19)
LW = 6.0


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def darker(c, k=0.78):
    return tuple(x * k for x in c)


def lighter(c, k=0.35):
    return tuple(x + (1 - x) * k for x in c)


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def track(keys):
    """keys: [(t, value), ...] with eased segments."""
    def f(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (a, va), (b, vb) in zip(keys, keys[1:]):
            if t <= b:
                u = ease((t - a) / (b - a)) if b > a else 1
                if isinstance(va, tuple):
                    return tuple(x + (y - x) * u for x, y in zip(va, vb))
                return va + (vb - va) * u
        return keys[-1][1]
    return f


# ---------------------------------------------------------------- shapes ----
def ellipse_path(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()


def rrect_path(ctx, x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h / 2))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def outline(ctx, lw=LW):
    ctx.set_source_rgb(*OUT); ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()


def toon_fill(ctx, path_fn, col, lw=LW, shade=True, hi=True, shade_dir=(0.22, 0.26)):
    """path_fn(ctx, dx, dy, k) draws the shape (offset/scale for the shade trick)."""
    ctx.new_path(); path_fn(ctx, 0, 0, 1.0)
    if shade:
        ctx.set_source_rgb(*darker(col)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        ctx.new_path(); path_fn(ctx, -shade_dir[0], -shade_dir[1], 1.0)
        ctx.set_source_rgb(*col); ctx.fill()
        if hi:
            ctx.new_path(); path_fn(ctx, -0.42, -0.5, 0.28)
            ctx.set_source_rgba(1, 1, 1, 0.55); ctx.fill()
        ctx.restore()
        ctx.new_path(); path_fn(ctx, 0, 0, 1.0)
    else:
        ctx.set_source_rgb(*col); ctx.fill_preserve()
    if lw:
        outline(ctx, lw)
    else:
        ctx.new_path()


def t_ellipse(ctx, cx, cy, rx, ry, col, lw=LW, shade=True, hi=True):
    def p(c, dx, dy, k):
        ellipse_path(c, cx + dx * rx, cy + dy * ry, rx * k, ry * k)
    toon_fill(ctx, p, col, lw, shade, hi)


def t_rrect(ctx, x, y, w, h, r, col, lw=LW, shade=True, hi=True):
    def p(c, dx, dy, k):
        cx, cy = x + w / 2 + dx * w / 2, y + h / 2 + dy * h / 2
        rrect_path(c, cx - w * k / 2, cy - h * k / 2, w * k, h * k, r * k)
    toon_fill(ctx, p, col, lw, shade, hi)


def t_poly(ctx, pts, col, lw=LW):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill_preserve(); outline(ctx, lw)


def limb(ctx, pts, width, col, lw=LW):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(width + 2 * lw); ctx.stroke_preserve()
    ctx.set_source_rgb(*col); ctx.set_line_width(width); ctx.stroke_preserve()
    ctx.set_source_rgba(*darker(col, 0.85), 0.9); ctx.set_line_width(width * 0.35)
    ctx.save(); ctx.translate(width * 0.18, width * 0.12); ctx.restore(); ctx.new_path()


def heart_path(ctx, cx, cy, s):
    ctx.move_to(cx, cy + s * 0.9)
    ctx.curve_to(cx - s * 1.6, cy - s * 0.1, cx - s * 0.8, cy - s * 1.3, cx, cy - s * 0.45)
    ctx.curve_to(cx + s * 0.8, cy - s * 1.3, cx + s * 1.6, cy - s * 0.1, cx, cy + s * 0.9)
    ctx.close_path()


def text(ctx, s, x, y, size, col=(1, 1, 1), stroke=True, align='c', font='Sans'):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    ox = {'c': ext.width / 2 + ext.x_bearing, 'l': ext.x_bearing, 'r': ext.width + ext.x_bearing}[align]
    ctx.new_path(); ctx.move_to(x - ox, y + size * 0.35); ctx.text_path(s)
    if stroke:
        ctx.set_source_rgb(*OUT); ctx.set_line_width(size * 0.14); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgb(*col); ctx.fill()


def glow(ctx, cx, cy, r, col, a=0.35, steps=4):
    for i in range(steps, 0, -1):
        ellipse_path(ctx, cx, cy, r * (1 + i * 0.12), r * (1 + i * 0.12))
        ctx.set_source_rgba(*col, a / steps); ctx.fill()


def _arm(ctx, sx, sy, side, sh, el, l1, l2):
    a = math.radians(sh) * side
    ex, ey = sx + math.sin(a) * l1, sy + math.cos(a) * l1
    b = a + math.radians(el) * side
    hx, hy = ex + math.sin(b) * l2, ey + math.cos(b) * l2
    return (ex, ey), (hx, hy), b


# ---------------------------------------------------------------- robot -----
WHITE = rgb('f6f7fb'); ORANGE = rgb('ff8a2a'); DARK = rgb('2a2d3a'); GREY = rgb('aab4c8')
SCREEN = rgb('0b1020'); LED = rgb('5cff8f')


def robot(ctx, x, y, s, p=None):
    """Design-4 hero. p keys: tilt, turn, armL/armR (shoulder, elbow), hop, squash,
    lean, eye, blink, mouth, happy, sad, love, heart, blush, sweat, look, legs."""
    p = p or {}
    g = lambda k, d: p.get(k, d)
    ctx.save()
    ctx.translate(x, y - g('hop', 0) * s)
    ctx.rotate(math.radians(g('lean', 0)))
    sq = g('squash', 1.0)
    ctx.scale(s / 100 / math.sqrt(sq), s / 100 * sq)
    heartc = g('heart', LED)
    # legs
    lw = LW * 100 / s * 0.9
    for side in (-1, 1):
        kick = g('legs', 0) * side
        hx, hy = side * 7, -20
        fx, fy = side * 8 + kick * 3, -4 - max(0, kick) * 3
        limb(ctx, [(hx, hy), (fx, fy)], 9, WHITE, lw)
        t_ellipse(ctx, side * 7.6 + kick * 1.5, -11, 4.2, 3.2, ORANGE, lw, hi=False)
        t_rrect(ctx, fx - 7, fy - 4, 14, 8, 4, WHITE, lw)
        t_rrect(ctx, fx - 7.3, fy + 2.2, 14.6, 2.6, 1.3, ORANGE, lw * 0.8, shade=False)
    # torso
    t_rrect(ctx, -15, -46, 30, 28, 11, WHITE, lw)
    ctx.set_source_rgb(*DARK)
    ctx.rectangle(-14.5, -27, 29, 3.4); ctx.fill()
    for side in (-1, 1):
        ctx.new_path(); ctx.move_to(side * 11, -46); ctx.line_to(side * 12.5, -26)
        ctx.set_line_width(2.6); ctx.stroke()
    t_ellipse(ctx, 0, -46, 9.5, 3.2, ORANGE, lw, hi=False)
    # heart core
    ctx.new_path(); heart_path(ctx, 0, -37, 6.2); ctx.set_source_rgb(*ORANGE); ctx.fill_preserve(); outline(ctx, lw * 0.8)
    glow(ctx, 0, -37.5, 3.5, heartc, 0.5 * g('heartglow', 1.0))
    ctx.new_path(); heart_path(ctx, 0, -37, 4.3); ctx.set_source_rgb(*heartc); ctx.fill()
    ellipse_path(ctx, -1.6, -39, 1.2, 0.8); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    def arms(raised):
      for side, key in ((-1, 'armL'), (1, 'armR')):
        sh, el = g(key, (8, 10))
        if (sh > 70) != raised:
            continue
        sx, sy = side * 15.5, -41
        (ex, ey), (hx, hy), b = _arm(ctx, sx, sy, side, sh, el, 11, 10)
        limb(ctx, [(sx, sy), (ex, ey), (hx, hy)], 7, WHITE, lw)
        cx, cy = ex + (hx - ex) * 0.25, ey + (hy - ey) * 0.25
        t_ellipse(ctx, cx, cy, 4.6, 4.6, ORANGE, lw * 0.8, hi=False)
        t_ellipse(ctx, sx, sy, 5.2, 5.2, ORANGE, lw)
        # hand
        hx2, hy2 = hx + math.sin(b) * 2.5, hy + math.cos(b) * 2.5
        for fo in (-0.5, 0.0, 0.5):
            ang = b + fo
            limb(ctx, [(hx2, hy2), (hx2 + math.sin(ang) * 4.5, hy2 + math.cos(ang) * 4.5)], 2.2, DARK, lw * 0.6)
        t_ellipse(ctx, hx2, hy2, 3.9, 3.9, DARK, lw * 0.8, hi=False)
    arms(False)
    # head
    ctx.save()
    ctx.translate(0, -50); ctx.rotate(math.radians(g('tilt', 0))); ctx.translate(0, 50)
    ctx.set_source_rgb(*DARK); ctx.rectangle(-5, -52, 10, 6); ctx.fill()
    turn = g('turn', 0)
    hc = (0, -76)
    for side in (-1, 1):   # ears
        k = 1 + 0.25 * turn * side
        ex = hc[0] + side * (29.5 - 1.5 * turn * side)
        t_rrect(ctx, ex - 4.5 * k, hc[1] - 11, 9 * k, 22, 4, ORANGE, lw, hi=False)
        t_rrect(ctx, ex - 2.2 * k + side * 1.0, hc[1] - 7.5, 4.4 * k, 15, 2, WHITE, lw * 0.7, shade=False)
    t_ellipse(ctx, hc[0], hc[1], 31, 30, WHITE, lw)
    # top plate
    ox = turn * 3
    t_rrect(ctx, ox - 12, hc[1] - 29.5, 24, 8, 3.5, ORANGE, lw * 0.9, hi=False)
    # bezel and screen
    t_rrect(ctx, ox - 24.5, hc[1] - 17, 49, 35, 14, GREY, lw * 0.9, shade=False)
    sx0, sy0, sw, shh = ox - 21.5, hc[1] - 14.5, 43, 30
    rrect_path(ctx, sx0, sy0, sw, shh, 12)
    gr = cairo.LinearGradient(0, sy0, 0, sy0 + shh)
    gr.add_color_stop_rgb(0, 0.09, 0.12, 0.2); gr.add_color_stop_rgb(1, *SCREEN)
    ctx.set_source(gr); ctx.fill_preserve(); outline(ctx, lw * 0.6)
    ctx.save(); rrect_path(ctx, sx0, sy0, sw, shh, 12); ctx.clip()
    face(ctx, ox + turn * 5 + g('look', (0, 0))[0], hc[1] + 1 + g('look', (0, 0))[1], p)
    # gloss
    ellipse_path(ctx, sx0 + 10, sy0 + 5, 7, 3.2); ctx.set_source_rgba(1, 1, 1, 0.22); ctx.fill()
    ellipse_path(ctx, sx0 + 4.5, sy0 + 10, 1.6, 2.4); ctx.set_source_rgba(1, 1, 1, 0.22); ctx.fill()
    ctx.restore()
    if g('sweat', 0) > 0:
        sw_ = g('sweat', 0)
        dy = (sw_ % 1.0) * 10
        ctx.new_path(); ctx.move_to(27, hc[1] - 14 + dy)
        ctx.curve_to(31, hc[1] - 7 + dy, 31, hc[1] - 3 + dy, 27, hc[1] - 3 + dy)
        ctx.curve_to(23, hc[1] - 3 + dy, 23, hc[1] - 7 + dy, 27, hc[1] - 14 + dy)
        ctx.set_source_rgb(0.55, 0.85, 1); ctx.fill_preserve(); outline(ctx, lw * 0.6)
    ctx.restore()
    arms(True)
    ctx.restore()


def face(ctx, cx, cy, p):
    g = lambda k, d: p.get(k, d)
    eye, blink = g('eye', 1.0), g('blink', 1.0)
    col = LED
    for side in (-1, 1):
        ex, ey = cx + side * 10.5, cy - 4
        if g('love', 0):
            glow(ctx, ex, ey, 5, (1, 0.3, 0.5), 0.5)
            ctx.new_path(); heart_path(ctx, ex, ey, 6.5 * eye); ctx.set_source_rgb(1, 0.3, 0.5); ctx.fill()
            continue
        if g('happy', 0):
            glow(ctx, ex, ey, 4, col, 0.35)
            ctx.new_path(); ctx.arc(ex, ey + 3, 5.5 * eye, math.pi * 1.1, math.pi * 1.9)
            ctx.set_source_rgb(*col); ctx.set_line_width(2.6); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            continue
        rx, ry = 5.4 * eye, max(0.6, 6.6 * eye * blink)
        glow(ctx, ex, ey, rx, col, 0.4)
        rrect_path(ctx, ex - rx, ey - ry, 2 * rx, 2 * ry, min(rx, ry))
        ctx.set_source_rgb(*col); ctx.fill()
        if g('sad', 0):   # droopy lid
            ctx.new_path(); ctx.move_to(ex - rx - 1, ey - ry - 1 + (3 if side < 0 else 0) * 0)
            ctx.line_to(ex + rx + 1, ey - ry - 1)
            ctx.line_to(ex + rx + 1, ey - ry + (5 if side > 0 else 1) * g('sad', 0))
            ctx.line_to(ex - rx - 1, ey - ry + (1 if side > 0 else 5) * g('sad', 0))
            ctx.close_path(); ctx.set_source_rgb(*SCREEN); ctx.fill()
    if g('blush', 1):
        for side in (-1, 1):
            ellipse_path(ctx, cx + side * 16, cy + 4, 3.6, 1.9); ctx.set_source_rgba(1, 0.45, 0.35, 0.85); ctx.fill()
    m = g('mouth', 'smile')
    my = cy + 6
    ctx.set_source_rgb(*col); ctx.set_line_width(2.2); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path()
    if m == 'smile':
        ctx.arc(cx, my - 3, 4.5, math.pi * 0.2, math.pi * 0.8); ctx.stroke()
    elif m == 'grin':
        ctx.arc(cx, my - 1, 5.5, 0, math.pi); ctx.close_path(); ctx.fill()
    elif m == 'O':
        ellipse_path(ctx, cx, my, 2.8, 3.4); ctx.stroke()
    elif m == 'frown':
        ctx.arc(cx, my + 4, 4.2, math.pi * 1.2, math.pi * 1.8); ctx.stroke()
    elif m == 'flat':
        ctx.move_to(cx - 3.5, my); ctx.line_to(cx + 3.5, my); ctx.stroke()
    elif m == 'wavy':
        ctx.move_to(cx - 5, my)
        for i in range(1, 6):
            ctx.line_to(cx - 5 + i * 2, my + (1.2 if i % 2 else -1.2))
        ctx.stroke()
    elif m == 'talk':
        o = g('talk', 0.5)
        ellipse_path(ctx, cx, my, 3.5, 0.8 + 2.8 * o); ctx.fill()


# ---------------------------------------------------------------- humans ----
SKIN = [rgb('ffd2b0'), rgb('e8a97f'), rgb('a86a45')]


def human(ctx, x, y, s, spec, p=None):
    """spec: dict(skin, hair, haircol, shirt, pants, kid, glasses, shoes)
    p: tilt, armL/armR, walk, eyes ('open','wide','closed','happy','tired','tears'), mouth, look, hop, lean, blush"""
    p = p or {}
    g = lambda k, d: p.get(k, d)
    kid = spec.get('kid', 0)
    ctx.save()
    ctx.translate(x, y - g('hop', 0) * s)
    ctx.rotate(math.radians(g('lean', 0)))
    ctx.scale(s / 130, s / 130)
    lw = LW * 130 / s * 0.9
    skin = spec.get('skin', SKIN[0]); shirt = spec.get('shirt', rgb('4aa3ff')); pants = spec.get('pants', rgb('3b4a7a'))
    hip = -48 if not kid else -34
    legl = 46 if not kid else 32
    walk = g('walk', 0)
    for side in (-1, 1):
        sw = math.sin(walk) * 14 * side
        fx, fy = side * 7 + sw * 0.6, 0
        limb(ctx, [(side * 6, hip), (side * 6.5 + sw * 0.3, hip + legl * 0.5), (fx, fy - 4)], 10, pants, lw)
        t_ellipse(ctx, fx + side * 2, fy - 3, 7, 4, spec.get('shoes', rgb('2d2f3f')), lw, hi=False)
    # torso
    ty = hip - (40 if not kid else 30)
    if spec.get('dress'):
        t_poly(ctx, [(-11, ty), (11, ty), (17, hip + 8), (-17, hip + 8)], shirt, lw)
    else:
        t_rrect(ctx, -13, ty, 26, hip - ty + 6, 9, shirt, lw)
    # arms
    for side, key in ((-1, 'armL'), (1, 'armR')):
        sh, el = g(key, (10, 8))
        sx, sy = side * 11.5, ty + 7
        (ex, ey), (hx, hy), b = _arm(ctx, sx, sy, side, sh, el, 16 if not kid else 12, 15 if not kid else 11)
        limb(ctx, [(sx, sy), (ex, ey)], 8, shirt, lw)
        limb(ctx, [(ex, ey), (hx, hy)], 7, skin, lw)
        t_ellipse(ctx, hx, hy, 4.5, 4.5, skin, lw * 0.8, hi=False)
    # head
    hr = 17 if not kid else 19
    hy = ty - hr + 2
    ctx.save(); ctx.translate(0, ty); ctx.rotate(math.radians(g('tilt', 0))); ctx.translate(0, -ty)
    hair = spec.get('hair', 'short'); hc = spec.get('haircol', rgb('5a3a22'))
    if hair == 'pigtails':
        for side in (-1, 1):
            t_ellipse(ctx, side * (hr + 4), hy + 2, 7, 9, hc, lw)
    if hair == 'bun':
        t_ellipse(ctx, 3, hy - hr - 3, 8, 7, hc, lw)
    if hair in ('bob', 'long'):
        t_rrect(ctx, -hr - 3, hy - hr - 1, 2 * hr + 6, hr * (2.0 if hair == 'long' else 1.5), hr * 0.7, hc, lw, hi=False)
    t_ellipse(ctx, 0, hy, hr, hr * 1.02, skin, lw)
    # hair cap
    ctx.save(); ellipse_path(ctx, 0, hy, hr, hr * 1.02); ctx.clip()
    ctx.new_path(); ctx.move_to(-hr - 2, hy - 1)
    if hair == 'bald':
        pass
    else:
        ctx.curve_to(-hr, hy - hr * 1.6, hr, hy - hr * 1.6, hr + 2, hy - 1)
        ctx.curve_to(hr * 0.5, hy - hr * 0.55, -hr * 0.2, hy - hr * 0.8, -hr - 2, hy - 1)
        ctx.set_source_rgb(*hc); ctx.fill()
    ctx.restore()
    ellipse_path(ctx, 0, hy, hr, hr * 1.02); outline(ctx, lw)
    # face
    lx, ly = g('look', (0, 0))
    ex_ = g('eyes', 'open')
    for side in (-1, 1):
        ex, ey = side * 6.5 + lx * 0.6, hy + 1
        if ex_ in ('closed', 'happy'):
            ctx.new_path()
            if ex_ == 'happy':
                ctx.arc(ex, ey + 2, 3.2, math.pi * 1.1, math.pi * 1.9)
            else:
                ctx.arc(ex, ey - 1, 3.2, math.pi * 0.15, math.pi * 0.85)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(1.8); ctx.stroke()
        else:
            r = 4.6 if ex_ == 'wide' else 3.8
            ellipse_path(ctx, ex, ey, r * 0.85, r); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); outline(ctx, 1.4)
            pr = 2.1 if ex_ != 'wide' else 1.5
            ellipse_path(ctx, ex + lx * 1.3, ey + ly * 1.3 + 0.4, pr, pr * 1.1); ctx.set_source_rgb(*OUT); ctx.fill()
            ellipse_path(ctx, ex + lx * 1.3 - 0.7, ey + ly * 1.3 - 0.5, 0.7, 0.7); ctx.set_source_rgb(1, 1, 1); ctx.fill()
            if ex_ == 'tired':
                ctx.new_path(); ctx.rectangle(ex - r, ey - r - 1, 2 * r, r * 0.9); ctx.set_source_rgb(*skin); ctx.fill()
                ctx.new_path(); ctx.move_to(ex - r, ey - r * 0.15); ctx.line_to(ex + r, ey - r * 0.15); ctx.set_source_rgb(*OUT); ctx.set_line_width(1.4); ctx.stroke()
        if ex_ == 'tears':
            ellipse_path(ctx, ex + side * 1.5, ey + 6 + (g('t', 0) * 20) % 6, 1.3, 2); ctx.set_source_rgb(0.5, 0.85, 1); ctx.fill()
    if spec.get('glasses'):
        for side in (-1, 1):
            ellipse_path(ctx, side * 6.5, hy + 1, 5.6, 5.6); ctx.set_source_rgba(0.8, 0.9, 1, 0.25); ctx.fill_preserve(); outline(ctx, 1.6)
        ctx.new_path(); ctx.move_to(-1, hy + 1); ctx.line_to(1, hy + 1); ctx.stroke()
    if g('blush', 1):
        for side in (-1, 1):
            ellipse_path(ctx, side * 10.5, hy + 6, 3, 1.6); ctx.set_source_rgba(1, 0.5, 0.5, 0.6); ctx.fill()
    m = g('mouth', 'smile'); my = hy + 8.5
    ctx.set_source_rgb(*OUT); ctx.set_line_width(1.8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path()
    if m == 'smile':
        ctx.arc(lx * 0.4, my - 2.5, 3.5, math.pi * 0.2, math.pi * 0.8); ctx.stroke()
    elif m in ('open', 'scream', 'O'):
        rr = {'open': (3, 3), 'scream': (4.6, 5.4), 'O': (2.2, 2.6)}[m]
        ellipse_path(ctx, lx * 0.4, my, *rr); ctx.set_source_rgb(0.55, 0.1, 0.15); ctx.fill_preserve(); outline(ctx, 1.4)
    elif m == 'frown':
        ctx.arc(lx * 0.4, my + 3, 3.2, math.pi * 1.2, math.pi * 1.8); ctx.stroke()
    elif m == 'flat':
        ctx.move_to(-3 + lx * 0.4, my); ctx.line_to(3 + lx * 0.4, my); ctx.stroke()
    elif m == 'grin':
        ctx.arc(lx * 0.4, my - 1, 4.2, 0, math.pi); ctx.close_path(); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); outline(ctx, 1.4)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- animals ---
GINGER = rgb('ff9a3c')


def cat(ctx, x, y, s, p=None):
    p = p or {}
    g = lambda k, d: p.get(k, d)
    ctx.save(); ctx.translate(x, y - g('hop', 0) * s); ctx.rotate(math.radians(g('rot', 0)))
    ctx.scale(s / 60 * (g('flip', 1)), s / 60)
    lw = LW * 60 / s * 0.9
    st = g('stretch', 0)
    ctx.new_path(); ctx.move_to(-14, -8)
    ctx.curve_to(-30, -10 - 10 * g('tailup', 1), -32, -30, -22 - 4 * math.sin(g('t', 0) * 3), -38)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(*OUT); ctx.set_line_width(7 + 2 * lw); ctx.stroke_preserve()
    ctx.set_source_rgb(*GINGER); ctx.set_line_width(7); ctx.stroke()
    t_ellipse(ctx, 0 + st * 6, -14, 17 + st * 10, 14 - st * 4, GINGER, lw)
    for side in (-1, 1):
        t_ellipse(ctx, side * 7 + st * 10 * side, -2, 4.5, 3, GINGER, lw, hi=False)
    hx, hy = 8 + st * 18, -32 + st * 10
    for side in (-1, 1):
        t_poly(ctx, [(hx + side * 11, hy - 4), (hx + side * 12, hy - 20), (hx + side * 3, hy - 11)], GINGER, lw)
    t_ellipse(ctx, hx, hy, 13.5, 12, GINGER, lw)
    e = g('eye', 1.0)
    for side in (-1, 1):
        ellipse_path(ctx, hx + side * 5, hy - 1, 3.6 * e, 4.4 * e); ctx.set_source_rgb(1, 1, 0.85); ctx.fill_preserve(); outline(ctx, 1.3)
        ellipse_path(ctx, hx + side * 5 + g('look', 0), hy - 0.5, 1.2 * e, 3.2 * e); ctx.set_source_rgb(*OUT); ctx.fill()
    ctx.new_path(); ctx.move_to(hx - 1.5, hy + 4); ctx.line_to(hx + 1.5, hy + 4); ctx.line_to(hx, hy + 5.5); ctx.close_path()
    ctx.set_source_rgb(1, 0.5, 0.6); ctx.fill()
    ctx.set_source_rgb(*OUT); ctx.set_line_width(0.9)
    for side in (-1, 1):
        for k in (-1, 1):
            ctx.new_path(); ctx.move_to(hx + side * 4, hy + 5 + k); ctx.line_to(hx + side * 14, hy + 4 + k * 3); ctx.stroke()
    ctx.restore()


def dog(ctx, x, y, s, p=None, col=rgb('f2c27a')):
    p = p or {}
    g = lambda k, d: p.get(k, d)
    ctx.save(); ctx.translate(x, y - g('hop', 0) * s); ctx.scale(s / 60 * g('flip', 1), s / 60)
    lw = LW * 60 / s * 0.9
    wag = math.sin(g('t', 0) * 18) * 0.5
    limb(ctx, [(-16, -16), (-24, -26 - wag * 8)], 5, col, lw)
    t_ellipse(ctx, -2, -14, 17, 11, col, lw)
    for sx in (-12, -4, 6, 12):
        limb(ctx, [(sx, -8), (sx, -1)], 5, col, lw)
    hx, hy = 14, -28
    for side in (-1, 1):
        t_ellipse(ctx, hx + side * 10, hy + 2 + 3 * g('ears', 0), 5, 9, darker(col, 0.7), lw, hi=False)
    t_ellipse(ctx, hx, hy, 12, 11, col, lw)
    t_ellipse(ctx, hx + 2, hy + 5, 6, 4.5, lighter(col, 0.5), lw * 0.7, shade=False)
    ellipse_path(ctx, hx + 2, hy + 2.5, 2.2, 1.6); ctx.set_source_rgb(*OUT); ctx.fill()
    for side in (-1, 1):
        ellipse_path(ctx, hx + side * 4.5, hy - 3, 2, 2.4); ctx.set_source_rgb(*OUT); ctx.fill()
        ellipse_path(ctx, hx + side * 4.5 - 0.6, hy - 3.7, 0.7, 0.7); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    if g('tongue', 0):
        t_ellipse(ctx, hx + 2, hy + 10, 2.5, 4, rgb('ff6b8a'), lw * 0.6, shade=False)
    ctx.restore()
