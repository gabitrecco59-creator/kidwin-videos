"""Episodio 9: ¿Cuántas estrellas hay? — sin narración. 1080x1920, 30 fps, 44 s.
Chispa enciende 5 estrellas, contamos 1 a 5, y al unirlas forman una W (de Wini)."""
import math, sys
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, path_keys)
import anim3
import chars

FPS = 30
DUR = 44.0
STARS = [(200, 380), (350, 640), (540, 440), (730, 640), (880, 380)]
LIGHT_T = [7.0, 10.0, 13.0, 16.0, 19.0]
PAUSE = (21.0, 25.0)
LINES_T = (26.5, 30.0)
SLEEP0 = 34.0


def defs():
    return ('<defs><radialGradient id="glow"><stop offset="0" stop-color="#FFF6C8" stop-opacity="1"/>'
            '<stop offset="1" stop-color="#FFF6C8" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="lila3"><stop offset="0" stop-color="#E9D8FF" stop-opacity="0.95"/>'
            '<stop offset="1" stop-color="#E9D8FF" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="nsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141C3E"/>'
            '<stop offset="0.7" stop-color="#2B3A67"/><stop offset="1" stop-color="#4A5A8E"/></linearGradient></defs>')


def sky(t):
    o = [f'<rect width="{W}" height="{H}" fill="url(#nsky)"/>']
    for i in range(40):
        x = (i * 263) % 1040 + 20
        y = (i * 157) % 1050 + 40
        tw = 0.25 + 0.2 * math.sin(t * 1.5 + i * 1.7)
        o.append(f'<circle cx="{x}" cy="{y}" r="{1.5 + (i % 3) * 0.8:.1f}" fill="#FFFFFF" opacity="{tw:.2f}"/>')
    my = lerp(1150, 860, seg(t, SLEEP0 - 2.0, SLEEP0 + 3.0))
    o.append(f'<circle cx="160" cy="{my:.1f}" r="160" fill="url(#glow)" opacity="0.25"/>')
    o.append(f'<circle cx="160" cy="{my:.1f}" r="62" fill="#FFF3C4"/>')
    o.append(f'<circle cx="186" cy="{my - 18:.1f}" r="56" fill="#22305A"/>')
    return "".join(o)


def star_path(x, y, r):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{x + rr * math.cos(ang):.1f},{y + rr * math.sin(ang):.1f}")
    return "M" + " L".join(pts) + " Z"


def big_stars(t):
    o = []
    # constellation lines (W)
    lk = seg(t, *LINES_T)
    if lk > 0:
        segs = list(zip(STARS, STARS[1:]))
        total = len(segs)
        for i, (a, b) in enumerate(segs):
            k = clamp(lk * total - i)
            if k <= 0:
                continue
            x2, y2 = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
            o.append(f'<path d="M{a[0]} {a[1]} L{x2:.1f} {y2:.1f}" stroke="#FFE27A" stroke-width="10" stroke-linecap="round" opacity="0.85"/>')
    w_glow = seg(t, LINES_T[1], LINES_T[1] + 0.6) * (1 - seg(t, LINES_T[1] + 2.5, LINES_T[1] + 3.5))
    if w_glow > 0:
        o.append(f'<ellipse cx="540" cy="510" rx="420" ry="230" fill="url(#glow)" opacity="{0.5 * w_glow:.2f}"/>')
    for i, (x, y) in enumerate(STARS):
        lt = LIGHT_T[i]
        if t < lt - 0.1:
            o.append(f'<path d="{star_path(x, y, 26)}" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="6 8" opacity="0.35"/>')
            continue
        k = ease(clamp((t - lt + 0.1) / 0.5))
        pop = 1 + 0.5 * math.sin(math.pi * clamp((t - lt) / 0.6)) if t < lt + 0.6 else 1
        ph = (t - PAUSE[0]) - i * 0.7
        if 0 <= ph <= 0.5:
            pop += 0.45 * math.sin(math.pi * ph / 0.5)
        tw = 0.85 + 0.15 * math.sin(t * 3 + i)
        r = 48 * k * pop
        o.append(f'<circle cx="{x}" cy="{y}" r="{r * 2.4:.1f}" fill="url(#glow)" opacity="{0.8 * tw:.2f}"/>')
        o.append(f'<path d="{star_path(x, y, r)}" fill="#FFE27A" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
        if k > 0.9:
            o.append(f'<circle cx="{x - 9}" cy="{y - 4}" r="4" fill="{INK}"/><circle cx="{x + 9}" cy="{y - 4}" r="4" fill="{INK}"/>'
                     f'<path d="M{x - 7} {y + 8} Q{x} {y + 14} {x + 7} {y + 8}" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    return "".join(o)


def numbers(t):
    out = []
    fade = 1 - seg(t, LINES_T[0] - 0.5, LINES_T[0] + 0.3)
    for i in range(5):
        st = LIGHT_T[i] + 0.1
        k = seg(t, st, st + 0.6)
        if k <= 0 or fade <= 0:
            continue
        pop = 1 + 0.3 * math.sin(math.pi * clamp((t - st) / 0.6)) if t < st + 0.6 else 1
        ph = (t - PAUSE[0]) - i * 0.7
        if 0 <= ph <= 0.5:
            pop += 0.35 * math.sin(math.pi * ph / 0.5)
        if i == 4 and PAUSE[1] <= t <= PAUSE[1] + 1.2:
            pop += 0.5 * math.sin(math.pi * (t - PAUSE[1]) / 1.2)
        x, y = 160 + i * 190, 1800
        sc = 0.7 * pop
        out.append(f'<circle cx="{x}" cy="{y}" r="{85 * pop:.1f}" fill="url(#lila3)" opacity="{0.6 * fade:.2f}"/>')
        for col, w in (("#FFFFFF", 26), ("#9B6BE0", 14)):
            out.append(f'<path d="{anim3.DIGITS[i + 1]}" transform="translate({x},{y}) scale({sc:.3f})" stroke="{col}" '
                       f'stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" '
                       f'stroke-dasharray="420" stroke-dashoffset="{420 * (1 - k):.1f}" opacity="{fade:.2f}"/>')
    return "".join(out)


def hill(t):
    return (f'<ellipse cx="540" cy="1700" rx="900" ry="420" fill="#2F5A3E"/>'
            f'<ellipse cx="540" cy="1720" rx="780" ry="360" fill="#3B6B4A"/>'
            f'<rect x="0" y="1720" width="{W}" height="200" fill="#3B6B4A"/>'
            f'<g fill="#5E8F5E">' + "".join(f'<path d="M{x} 1400 l6 -22 l6 22 Z"/>' for x in range(120, 1000, 85)) + '</g>')


def wini(t):
    x = path_keys(t, [(0, -200), (2.8, -200), (5.0, 540)])
    walking = 2.8 <= t <= 5.0
    hop = abs(math.sin(t * 7)) * 16 if walking else 0.0
    for lt in LIGHT_T:
        if lt + 0.2 <= t <= lt + 0.9:
            hop = max(hop, 40 * math.sin(math.pi * (t - lt - 0.2) / 0.7))
    if LINES_T[1] <= t <= LINES_T[1] + 0.9:
        hop = max(hop, 60 * math.sin(math.pi * (t - LINES_T[1]) / 0.9))
    lie = seg(t, SLEEP0 + 1.0, SLEEP0 + 2.0)
    breathe = 4 * math.sin(t * 2.4)
    tgt = None
    for i, lt in enumerate(LIGHT_T):
        if lt - 1.2 <= t <= lt + 1.5:
            tgt = STARS[i]
    if PAUSE[0] <= t <= PAUSE[1]:
        lx, ly = 0, 0  # looks at the viewer
    elif tgt:
        lx, ly = (tgt[0] - 540) / 25, -16
    else:
        lx, ly = 0, -14
    blink = 1.0
    for bt in (6.0, 12.2, 18.0, 23.6, 31.5):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    yawn = seg(t, SLEEP0, SLEEP0 + 0.4) * (1 - seg(t, SLEEP0 + 1.1, SLEEP0 + 1.5))
    sleepy = seg(t, SLEEP0 + 1.5, SLEEP0 + 2.6)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    surprise = max([seg(t, lt, lt + 0.15) * (1 - seg(t, lt + 0.5, lt + 0.7)) for lt in LIGHT_T])
    happy = seg(t, 5.0, 5.5) * (1 - seg(t, SLEEP0 + 1.0, SLEEP0 + 1.5))
    arms = max([seg(t, lt + 0.15, lt + 0.35) * (1 - seg(t, lt + 0.9, lt + 1.2)) for lt in LIGHT_T] +
               [seg(t, LINES_T[1], LINES_T[1] + 0.3) * (1 - seg(t, LINES_T[1] + 1.5, LINES_T[1] + 1.9))])
    star_dim = 1 - 0.75 * seg(t, SLEEP0 + 3.0, SLEEP0 + 4.5)
    glow = 0.6 * (1 - star_dim) + seg(t, LINES_T[1], LINES_T[1] + 0.3) * (1 - seg(t, LINES_T[1] + 1.5, LINES_T[1] + 2.0))
    g = chars.wini(0, 0, 0.55, breathe=breathe, lx=lx, ly=ly, blink=blink, yawn=yawn, happy=happy,
                   surprise=surprise, glow=glow, star_dim=star_dim, arm_l=arms, arm_r=arms, wave=20 * math.sin(t * 9) * arms)
    rot = 0
    return f'<g transform="translate({x:.1f},{1560 - hop - 40 * lie:.1f}) rotate({rot:.1f})">{g}</g>'


def chispa(t):
    keys = [(3.0, 1150, 300), (5.5, 700, 1100)]
    for i, lt in enumerate(LIGHT_T):
        sx, sy = STARS[i]
        keys += [(lt - 0.5, sx, sy + 70), (lt + 1.0, sx, sy + 70)]
    keys += [(20.0, 860, 1050), (LINES_T[0], 860, 1050), (LINES_T[0] + 0.1, STARS[0][0], STARS[0][1] + 60)]
    for i in range(1, 5):
        keys.append((LINES_T[0] + i * (LINES_T[1] - LINES_T[0]) / 4, STARS[i][0], STARS[i][1] + 60))
    keys += [(32.0, 760, 1150), (SLEEP0 + 2.5, 640, 1250), (40.0, 640, 1250)]
    if t < keys[0][0]:
        return ""
    x = path_keys(t, [(a, b) for a, b, c in keys])
    y = path_keys(t, [(a, c) for a, b, c in keys]) + 8 * math.sin(t * 4)
    return chars.chispa(x, y, t, sleepy=seg(t, SLEEP0 + 3.0, SLEEP0 + 4.0) * 0.7)


def sparkles(t):
    out = []
    for i, lt in enumerate(LIGHT_T):
        k = (t - lt) / 1.0
        if 0 <= k <= 1:
            cx, cy = STARS[i]
            for j in range(8):
                ang = j * math.pi / 4
                r = 40 + 110 * k
                out.append(f'<circle cx="{cx + r * math.cos(ang):.1f}" cy="{cy + r * math.sin(ang):.1f}" r="6" fill="#FFF3A0" opacity="{1 - k:.2f}"/>')
    return "".join(out)


def zzz(t):
    out = []
    for i in range(3):
        t0 = SLEEP0 + 3.0 + i * 1.2
        if t < t0 or t > DUR - 2.0:
            continue
        k = ((t - t0) % 3.6) / 3.6
        out.append(f'<text x="{600 + 50 * k:.1f}" y="{1380 - 200 * k:.1f}" font-family="DejaVu Sans" font-weight="bold" '
                   f'font-size="{46 + 26 * k:.0f}" fill="#FFFFFF" opacity="{(1 - k) * 0.9:.2f}">Z</text>')
    return "".join(out)


def title(t):
    k = seg(t, 0.3, 1.0) * (1 - seg(t, 2.6, 3.4))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="880" width="900" height="300" rx="40" fill="#FFFFFF" opacity="0.92"/>'
            f'<text x="540" y="985" font-size="76" fill="{INK}">¿Cuántas estrellas</text>'
            f'<text x="540" y="1070" font-size="76" fill="{INK}">hay?</text>'
            f'<text x="540" y="1145" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), sky(t), big_stars(t), sparkles(t), hill(t), wini(t),
             f'<rect width="{W}" height="{H}" fill="#16224E" opacity="0.18"/>',
             chispa(t), numbers(t), zzz(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    sys.stdout.write(frame(float(sys.argv[1])))
