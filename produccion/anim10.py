"""Episodio 10: Formas en las nubes — sin narración. 1080x1920, 30 fps, 44 s.
Wini mira el cielo: las nubes se vuelven círculo, triángulo, cuadrado y corazón; sorpresa final: estrella."""
import math, sys
import anim2 as base
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, path_keys, defs)
import chars

FPS = 30
DUR = 44.0
SHAPES = ["circulo", "triangulo", "cuadrado", "corazon"]
NAMES = ["círculo", "triángulo", "cuadrado", "corazón"]
COLS = ["#FF8A8A", "#7FD8C8", "#8FB8FF", "#FF9EC0"]
T0 = [6.0, 11.5, 17.0, 22.5]
QUIZ = (28.0, 31.4)
STAR_T = 32.0
NIGHT0 = 38.0
CX, CY = 540, 560


def night(t):
    return seg(t, NIGHT0, NIGHT0 + 3.0)


def dusk(t):
    return seg(t, 35.0, NIGHT0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 3.0))


base.night = night
base.dusk = dusk


def shape_path(kind, x, y, s):
    if kind == "circulo":
        return f'<circle cx="{x}" cy="{y}" r="{110 * s:.1f}"/>'
    if kind == "triangulo":
        return f'<path d="M{x} {y - 120 * s:.1f} L{x + 130 * s:.1f} {y + 95 * s:.1f} L{x - 130 * s:.1f} {y + 95 * s:.1f} Z" stroke-linejoin="round"/>'
    if kind == "cuadrado":
        return f'<rect x="{x - 105 * s:.1f}" y="{y - 105 * s:.1f}" width="{210 * s:.1f}" height="{210 * s:.1f}" rx="{18 * s:.1f}"/>'
    if kind == "corazon":
        return (f'<path d="M{x} {y + 110 * s:.1f} C{x - 170 * s:.1f} {y - 10 * s:.1f} {x - 110 * s:.1f} {y - 140 * s:.1f} {x} {y - 60 * s:.1f} '
                f'C{x + 110 * s:.1f} {y - 140 * s:.1f} {x + 170 * s:.1f} {y - 10 * s:.1f} {x} {y + 110 * s:.1f} Z"/>')
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = (130 if i % 2 == 0 else 58) * s
        pts.append(f"{x + rr * math.cos(ang):.1f},{y + rr * math.sin(ang):.1f}")
    return f'<path d="M{" L".join(pts)} Z" stroke-linejoin="round"/>'


def fluffy(x, y, s, op):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})" opacity="{op:.2f}">'
            f'<ellipse cx="0" cy="20" rx="160" ry="70" fill="#FFFFFF"/><circle cx="-70" cy="-10" r="75" fill="#FFFFFF"/>'
            f'<circle cx="30" cy="-45" r="92" fill="#FFFFFF"/><circle cx="110" cy="5" r="62" fill="#FFFFFF"/></g>')


def cloud_shape(t, t0, kind, col, final=False):
    """drift in (2s) -> morph (0.8s) -> hold (2s) -> drift out"""
    if t < t0 or t > t0 + 5.8 + (2 if final else 0):
        return ""
    x = lerp(1300, CX, ease(clamp((t - t0) / 2.0)))
    if not final:
        x = lerp(x, -260, ease(clamp((t - t0 - 4.8) / 1.0)))
    y = CY + 10 * math.sin(t * 1.3)
    m = ease(clamp((t - t0 - 2.0) / 0.8))
    o = [fluffy(x, y, 1.3, 1 - m)]
    if m > 0:
        pop = 1 + 0.12 * math.sin(math.pi * clamp((t - t0 - 2.0) / 0.9))
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="300" fill="url(#glow)" opacity="{0.6 * m:.2f}"/>')
        o.append(f'<g fill="{mix("#FFFFFF", col, 0.35)}" stroke="{INK}" stroke-width="8" opacity="{m:.2f}">{shape_path(kind, x, y, 1.5 * pop)}</g>')
        # little face
        o.append(f'<g opacity="{m:.2f}"><circle cx="{x - 28:.1f}" cy="{y:.1f}" r="9" fill="{INK}"/><circle cx="{x + 28:.1f}" cy="{y:.1f}" r="9" fill="{INK}"/>'
                 f'<path d="M{x - 18:.1f} {y + 26:.1f} Q{x:.1f} {y + 40:.1f} {x + 18:.1f} {y + 26:.1f}" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/></g>')
        # puff sparkles at the morph
        k = (t - t0 - 2.0) / 1.0
        if 0 <= k <= 1:
            for j in range(10):
                ang = j * math.pi / 5
                r = 150 + 90 * k
                o.append(f'<circle cx="{x + r * math.cos(ang):.1f}" cy="{y + r * math.sin(ang):.1f}" r="{14 * (1 - k):.1f}" fill="#FFFFFF" opacity="{1 - k:.2f}"/>')
    return "".join(o)


def bottom_row(t):
    out = []
    fade = 1 - seg(t, NIGHT0 + 1.0, NIGHT0 + 2.5)
    for i, kind in enumerate(SHAPES):
        st = T0[i] + 2.6
        k = seg(t, st, st + 0.6)
        if k <= 0:
            continue
        pop = 1.0
        ph = (t - QUIZ[0]) - i * 0.8
        if 0 <= ph <= 0.5:
            pop += 0.45 * math.sin(math.pi * ph / 0.5)
        x, y = 195 + i * 230, 1760
        out.append(f'<g opacity="{k * fade:.2f}">'
                   f'<circle cx="{x}" cy="{y}" r="{80 * pop:.1f}" fill="url(#glow)" opacity="0.5"/>'
                   f'<g fill="{COLS[i]}" stroke="{INK}" stroke-width="6">{shape_path(kind, x, y, 0.42 * pop)}</g>'
                   f'<text x="{x}" y="{y + 105}" font-family="DejaVu Sans" font-weight="bold" font-size="34" text-anchor="middle" fill="{INK}">{NAMES[i]}</text></g>')
    return "".join(out)


def ground(t):
    return (f'<ellipse cx="250" cy="1350" rx="620" ry="200" fill="#A9D08E"/>'
            f'<ellipse cx="900" cy="1340" rx="560" ry="180" fill="#9CC782"/>'
            f'<rect x="0" y="1330" width="{W}" height="{H - 1330}" fill="#8DBF7A"/>'
            f'<ellipse cx="540" cy="1920" rx="900" ry="240" fill="#83B56F"/>'
            + "".join(f'<circle cx="{x}" cy="{1460 + (x % 3) * 30}" r="10" fill="{c}" stroke="{INK}" stroke-width="3"/>'
                      for x, c in ((120, "#FF8FB8"), (260, "#FFFFFF"), (840, "#FFD94C"), (980, "#FF8FB8"))))


def wini(t):
    x = path_keys(t, [(0, -200), (3.0, -200), (5.2, 540)])
    walking = 3.0 <= t <= 5.2
    hop = abs(math.sin(t * 7)) * 16 if walking else 0.0
    if STAR_T + 2.8 <= t <= STAR_T + 3.7:
        hop = 60 * math.sin(math.pi * (t - STAR_T - 2.8) / 0.9)
    lx, ly = 0, -18
    if walking:
        lx, ly = 12, 0
    if QUIZ[0] <= t <= QUIZ[1]:
        lx, ly = 0, 0
    blink = 1.0
    for bt in (2.4, 10.4, 16.0, 21.4, 27.0, 34.5):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    yawn = seg(t, NIGHT0 - 0.4, NIGHT0) * (1 - seg(t, NIGHT0 + 0.7, NIGHT0 + 1.1))
    sleepy = seg(t, NIGHT0 + 1.2, NIGHT0 + 2.2)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    surprise = max([seg(t, a + 2.0, a + 2.2) * (1 - seg(t, a + 2.7, a + 3.0)) for a in T0 + [STAR_T]])
    happy = seg(t, 5.0, 5.5) * (1 - seg(t, NIGHT0, NIGHT0 + 0.5))
    arms = max([seg(t, a + 2.3, a + 2.5) * (1 - seg(t, a + 3.4, a + 3.7)) for a in T0] +
               [seg(t, STAR_T + 2.6, STAR_T + 2.9) * (1 - seg(t, STAR_T + 4.0, STAR_T + 4.4))])
    glow = seg(t, STAR_T + 2.6, STAR_T + 2.9) * (1 - seg(t, STAR_T + 4.0, STAR_T + 4.6))
    star_dim = 1 - 0.75 * seg(t, NIGHT0 + 2.0, NIGHT0 + 3.4)
    return chars.wini(x, 1580, 0.55, hop=hop, breathe=4 * math.sin(t * 2.4), lx=lx, ly=ly, blink=blink, yawn=yawn,
                      happy=happy, surprise=surprise, glow=glow, star_dim=star_dim, arm_l=arms, arm_r=arms,
                      wave=18 * math.sin(t * 9) * arms)


def title(t):
    k = seg(t, 0.3, 1.0) * (1 - seg(t, 2.6, 3.4))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="880" width="900" height="230" rx="40" fill="#FFFFFF" opacity="0.9"/>'
            f'<text x="540" y="990" font-size="76" fill="{INK}">Formas en las nubes</text>'
            f'<text x="540" y="1065" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), base.sky(t), base.stars(t)]
    parts += [fluffy(120 + 10 * math.sin(t * 0.3), 260, 0.45, 0.9), fluffy(950 - 6 * t, 1050, 0.35, 0.8)]
    for i, kind in enumerate(SHAPES):
        parts.append(cloud_shape(t, T0[i], kind, COLS[i]))
    parts.append(cloud_shape(t, STAR_T, "estrella", "#FFE27A", final=True))
    parts += [ground(t), wini(t)]
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.14 * d * (1 - n):.3f}"/>')
    parts += [bottom_row(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    sys.stdout.write(frame(float(sys.argv[1])))
