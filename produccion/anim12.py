"""Episodio 12: Charcos para saltar — sin narración. 1080x1920, 30 fps, 44 s.
Llueve suave (Nubi), Wini salta en 5 charcos que suenan do-re-mi-fa-sol, luego vuelve; sale el sol y los charcos se secan."""
import math, sys
import anim2 as base
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, defs, cloud, hills, tree, house)
import chars

FPS = 30
DUR = 44.0
PUD = [(250, 1545), (395, 1560), (540, 1545), (685, 1560), (830, 1545)]
PCOL = ["#FF6B6B", "#FFA24C", "#FFD94C", "#7ED36A", "#5CB8F0"]
START = (250, 1440)
WP = [(0.0, -160, None, 0), (6.5, START[0], None, 0)]
for i, tl in enumerate([7.5, 9.5, 11.5, 13.5, 15.5]):
    WP.append((tl, PUD[i][0], i, 0.6))
BIG = 18.0
WP.append((BIG, PUD[4][0], 4, 1.0))
for i, tl in zip([3, 2, 1, 0], [25.6, 26.6, 27.6, 28.6]):
    WP.append((tl, PUD[i][0], i, 0.5))
WP.append((29.8, START[0], None, 0.6))
QUIZ = (21.0, 24.6)
CLEAR = (30.0, 33.0)
NIGHT0 = 35.0


def night(t):
    return seg(t, NIGHT0, NIGHT0 + 3.0)


def dusk(t):
    return seg(t, NIGHT0 - 2.0, NIGHT0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 3.0))


base.night = night
base.dusk = dusk


def rain_amt(t):
    return seg(t, 0.5, 2.0) * (1 - seg(t, *CLEAR))


def sky(t):
    c = 1 - rain_amt(t)
    n, d = night(t), dusk(t)
    top = mix(mix(mix("#8E9AB0", "#9FD3EE", c), "#F2A77E", d), "#1E2A52", n)
    bot = mix(mix(mix("#C9D2DE", "#E4F4FA", c), "#FBD9A6", d), "#3A4B80", n)
    return (f'<defs><linearGradient id="sky12" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bot}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#sky12)"/>')


def sun(t):
    k = seg(t, CLEAR[0] + 0.5, CLEAR[1] + 0.5)
    if k <= 0:
        return ""
    y = lerp(700, 420, k)
    y = lerp(y, 1300, seg(t, NIGHT0 - 2.0, NIGHT0 + 1.5))
    return (f'<circle cx="870" cy="{y:.1f}" r="230" fill="url(#sunglow)" opacity="{k:.2f}"/>'
            f'<circle cx="870" cy="{y:.1f}" r="95" fill="#FFD25A" opacity="{k:.2f}"/>')


def rain(t):
    a = rain_amt(t)
    if a <= 0.02:
        return ""
    o = []
    for i in range(60):
        ph = (t * 1.1 + i * 0.137) % 1.0
        x = (i * 97) % 1180 - 60 + ph * 90
        y = -80 + ph * 2000
        o.append(f'<path d="M{x:.1f} {y:.1f} l-14 46" stroke="#E8F2FF" stroke-width="5" stroke-linecap="round" opacity="{0.55 * a:.2f}"/>')
    return "".join(o)


def hits(i):
    return [tl for tl, x, pi, d in WP if pi == i]


def puddles(t):
    o = []
    dry = seg(t, CLEAR[0] + 0.5, CLEAR[1] + 2.0)
    for i, (x, y) in enumerate(PUD):
        g = 0.0
        for h in hits(i):
            if t >= h:
                g = max(g, math.exp(-(t - h) * 1.8))
        ph = (t - QUIZ[0]) - i * 0.7
        if 0 <= ph <= 0.6:
            g = max(g, 0.8 * math.sin(math.pi * ph / 0.6))
        s = (0.9 + 0.08 * i) * (1 - 0.75 * dry)
        if s < 0.05:
            continue
        rx, ry = 66 * s, 25 * s
        if g > 0.05:
            o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx * 1.6:.1f}" ry="{ry * 2.2:.1f}" fill="url(#glow)" opacity="{g:.2f}"/>')
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{mix(mix("#7CB8E0", PCOL[i], 0.18), PCOL[i], 0.75 * g)}" stroke="#4E86A8" stroke-width="4"/>')
        o.append(f'<ellipse cx="{x - rx * 0.3:.1f}" cy="{y - ry * 0.3:.1f}" rx="{rx * 0.35:.1f}" ry="{ry * 0.25:.1f}" fill="#FFFFFF" opacity="0.45"/>')
        # raindrop ripples
        if rain_amt(t) > 0.1:
            for j in range(2):
                k = ((t * 0.9 + i * 0.31 + j * 0.5) % 1.0)
                o.append(f'<ellipse cx="{x + (j * 2 - 1) * rx * 0.35:.1f}" cy="{y:.1f}" rx="{8 + 30 * k:.1f}" ry="{3 + 9 * k:.1f}" fill="none" '
                         f'stroke="#FFFFFF" stroke-width="3" opacity="{0.6 * (1 - k) * rain_amt(t):.2f}"/>')
    return "".join(o)


def splashes(t):
    o = []
    for tl, x, pi, d in WP:
        if pi is None:
            continue
        big = tl == BIG
        dur = 1.4 if big else 0.8
        k = (t - tl) / dur
        if not 0 <= k <= 1:
            continue
        y = PUD[pi][1]
        n = 18 if big else 10
        for j in range(n):
            ang = math.pi * (0.1 + 0.8 * j / (n - 1))
            sp = (520 if big else 260) * (0.7 + 0.3 * ((j * 7) % 5) / 4)
            dx = -math.cos(ang) * sp * k
            dy = -math.sin(ang) * sp * k * 1.3 + 500 * k * k * (1.4 if big else 1.0)
            r = (24 if big else 17) * (1 - 0.5 * k)
            o.append(f'<path d="M{x + dx:.1f} {y + dy - r:.1f} q{-r * 0.8:.1f} {r * 1.4:.1f} 0 {r * 2:.1f} q{r * 0.8:.1f} {-r * 0.6:.1f} 0 {-r * 2:.1f} Z" '
                     f'fill="#9EDBF7" stroke="{INK}" stroke-width="2.5" opacity="{1 - k:.2f}"/>')
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="{60 + (220 if big else 110) * k:.1f}" ry="{18 + 40 * k:.1f}" fill="none" stroke="#FFFFFF" '
                 f'stroke-width="5" opacity="{0.8 * (1 - k):.2f}"/>')
    return "".join(o)


def wini_pos(t):
    prev = WP[0]
    for wp in WP[1:]:
        tl, x, pi, d = wp
        y = PUD[pi][1] - 6 if pi is not None else START[1]
        py = PUD[prev[2]][1] - 6 if prev[2] is not None else START[1]
        if t < tl:
            if d == 0:
                k = seg(t, prev[0], tl)
                return lerp(prev[1], x, k), lerp(py, y, k), 0.0, 99, True
            if t >= tl - d:
                k = (t - (tl - d)) / d
                h = 170 if tl == BIG else 80
                return lerp(prev[1], x, ease(k)), lerp(py, y, k) - h * math.sin(math.pi * k), math.sin(math.pi * k), 99, False
            return prev[1], py, 0.0, t - prev[0], False
        prev = wp
    py = PUD[prev[2]][1] - 6 if prev[2] is not None else START[1]
    return prev[1], py, 0.0, t - prev[0], False


def boots():
    o = ""
    for bx in (320, 480):
        o += (f'<path d="M{bx - 58} 600 L{bx - 50} 690 Q{bx} 712 {bx + 66} 690 L{bx + 52} 600 Z" fill="#FFD23F" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
              f'<path d="M{bx - 56} 615 L{bx + 52} 615" stroke="#E0A800" stroke-width="10"/>')
    return o


def drips(t):
    k = seg(t, BIG + 0.2, BIG + 0.5) * (1 - seg(t, CLEAR[0] + 1.0, CLEAR[0] + 2.0))
    if k <= 0:
        return ""
    o = ""
    for j, (dx, dy) in enumerate(((230, 300), (300, 230), (520, 240), (590, 330), (400, 210))):
        ph = ((t * 0.8) + j * 0.23) % 1.0
        o += (f'<path d="M{dx} {dy + 120 * ph:.1f} q-10 18 0 26 q10 -8 0 -26 Z" fill="#9EDBF7" stroke="{INK}" stroke-width="3" '
              f'opacity="{k * (1 - ph):.2f}"/>')
    return o


def wini(t):
    x, yf, air, since, walking = wini_pos(t)
    hop = abs(math.sin(t * 7)) * 14 if (walking and t < 6.5) else 0.0
    squash = math.sin(math.pi * since / 0.25) * 0.1 if (not walking and 0 <= since < 0.25 and air == 0) else 0.0
    wiggle = 0.0
    if CLEAR[0] + 0.6 <= t <= CLEAR[0] + 2.0:
        wiggle = 10 * math.sin((t - CLEAR[0]) * 30)  # shakes the water off
    lx, ly = 10, 10
    if QUIZ[0] <= t <= QUIZ[1]:
        lx, ly = 0, 0
    if t > CLEAR[0]:
        lx, ly = 12, -14
    blink = 1.0
    for bt in (3.0, 10.6, 19.6, 23.8, 32.6):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    if BIG <= t <= BIG + 0.5:
        blink = 0.12
    yawn = seg(t, NIGHT0 + 1.0, NIGHT0 + 1.4) * (1 - seg(t, NIGHT0 + 2.1, NIGHT0 + 2.5))
    sleepy = seg(t, NIGHT0 + 2.4, NIGHT0 + 3.4)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    surprise = seg(t, BIG + 0.5, BIG + 0.7) * (1 - seg(t, BIG + 1.6, BIG + 2.0))
    happy = seg(t, 7.6, 8.0) * (1 - seg(t, NIGHT0 + 0.8, NIGHT0 + 1.2))
    arms = 0.0
    if air > 0.2:
        arms = air
    arms = max(arms, seg(t, 16.2, 16.5) * (1 - seg(t, 17.0, 17.3)))
    glow = seg(t, CLEAR[0] + 2.0, CLEAR[0] + 2.4) * (1 - seg(t, CLEAR[1] + 1.0, CLEAR[1] + 1.6))
    star_dim = 1 - 0.75 * seg(t, NIGHT0 + 3.0, NIGHT0 + 4.4)
    front = boots() + drips(t)
    g = chars.wini(0, 0, 0.44, squash=squash, breathe=4 * math.sin(t * 2.4), lx=lx, ly=ly, blink=blink, yawn=yawn,
                   happy=happy, surprise=surprise, glow=glow, star_dim=star_dim, arm_l=arms, arm_r=arms,
                   wave=15 * math.sin(t * 9) * arms, front=front)
    return f'<g transform="translate({x + wiggle:.1f},{yf - hop:.1f})">{g}</g>'


BLOBS = [(0, 30, 120, 62, "e"), (-62, 0, 58, 0, "c"), (22, -32, 72, 0, "c"), (88, 8, 50, 0, "c"), (-100, 30, 40, 0, "c")]


def nubi(t):
    x, y = 560 + 60 * math.sin(t * 0.4), 960 + 10 * math.sin(t * 1.6)
    a = rain_amt(t)
    sleepy = seg(t, NIGHT0 + 2.0, NIGHT0 + 3.2)
    happy = 1.0
    o = [f'<g transform="translate({x:.1f},{y:.1f}) scale(0.85)">']
    for bx, by, r, ry, kind in BLOBS:
        o.append(f'<ellipse cx="{bx}" cy="{by}" rx="{r}" ry="{ry or r}" fill="none" stroke="{INK}" stroke-width="12"/>' if kind == "e"
                 else f'<circle cx="{bx}" cy="{by}" r="{r}" fill="none" stroke="{INK}" stroke-width="12"/>')
    body = mix("#FFFFFF", "#E3E9F2", a * 0.5)
    for bx, by, r, ry, kind in BLOBS:
        o.append(f'<ellipse cx="{bx}" cy="{by}" rx="{r}" ry="{ry}" fill="{body}"/>' if kind == "e"
                 else f'<circle cx="{bx}" cy="{by}" r="{r}" fill="{body}"/>')
    for ex in (-28, 28):
        if sleepy > 0.6:
            o.append(f'<path d="M{ex - 12} 12 Q{ex} 20 {ex + 12} 12" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        else:
            o.append(f'<ellipse cx="{ex}" cy="12" rx="10" ry="13" fill="{INK}"/><circle cx="{ex + 3}" cy="7" r="3.5" fill="#FFFFFF"/>')
    o.append('<ellipse cx="-50" cy="34" rx="12" ry="7" fill="#FF9EC0" opacity="0.8"/><ellipse cx="50" cy="34" rx="12" ry="7" fill="#FF9EC0" opacity="0.8"/>')
    o.append(f'<path d="M-16 37 Q0 50 16 37" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


def rainbow(t):
    k = seg(t, CLEAR[0] + 1.0, CLEAR[1] + 0.5) * (1 - seg(t, NIGHT0, NIGHT0 + 1.5))
    if k <= 0:
        return ""
    out = []
    for i, c in enumerate(("#FF6B6B", "#FFA24C", "#FFD94C", "#7ED36A", "#5CB8F0", "#9B7BE8")):
        r = 470 - i * 30
        circ = math.pi * r
        out.append(f'<path d="M{540 - r} 1230 A{r} {r} 0 0 1 {540 + r} 1230" stroke="{c}" stroke-width="30" fill="none" '
                   f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ * (1 - k):.1f}" opacity="0.8"/>')
    return "".join(out)


def fireflies(t):
    k = seg(t, NIGHT0 + 1.0, NIGHT0 + 3.0) * (1 - seg(t, DUR - 3.0, DUR - 1.5))
    if k <= 0:
        return ""
    out = []
    for i in range(14):
        x = 80 + (i * 73) % 940 + 30 * math.sin(t * 0.8 + i)
        y = 1000 + (i * 131) % 600 + 25 * math.cos(t * 0.7 + i * 1.3)
        tw = 0.5 + 0.5 * math.sin(t * 3 + i * 2)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="26" fill="url(#glow)" opacity="{k * tw:.2f}"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#FFF3A0" opacity="{k * (0.6 + 0.4 * tw):.2f}"/>')
    return "".join(out)


def title(t):
    k = seg(t, 0.3, 1.0) * (1 - seg(t, 2.6, 3.4))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="560" width="900" height="230" rx="40" fill="#FFFFFF" opacity="0.9"/>'
            f'<text x="540" y="672" font-size="80" fill="{INK}">Charcos para saltar</text>'
            f'<text x="540" y="745" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), sky(t), base.stars(t), sun(t), cloud(200 + t * 6, 330, 1.0, 0.9), cloud(-100 + t * 4, 640, 0.7, 0.8),
             rainbow(t),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), tree(t), house(), puddles(t), wini(t), splashes(t), nubi(t), '</g>', rain(t)]
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.12 * d * (1 - n):.3f}"/>')
    parts += [fireflies(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    sys.stdout.write(frame(float(sys.argv[1])))
