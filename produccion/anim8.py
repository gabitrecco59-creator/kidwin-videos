"""Episodio 8: Nubi se pone gris — sin narración. 1080x1920, 30 fps, 46 s.
La torre de Nubi se cae, Nubi se enoja (gris, truenitos suaves); Wini le enseña a respirar con un círculo guía 1-2-3."""
import math, sys
import anim2 as base
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, path_keys, defs, cloud, hills, tree, house)
import chars

FPS = 30
DUR = 46.0
NIGHT0 = 38.5
CYCLES = [(15.5, 21.5), (21.5, 27.5), (27.5, 33.5)]
BLOCKS = [("#E0452F", 4.0, 34.0), ("#F2C230", 5.2, 35.0), ("#5CB8F0", 6.4, 36.0)]
FALL = (9.0, 10.2)
TOWER_X, GROUND = 830, 1480
NUBI_POS = (700, 1090)


def night(t):
    return seg(t, NIGHT0, NIGHT0 + 3.0)


def dusk(t):
    return seg(t, NIGHT0 - 2.0, NIGHT0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 3.0))


base.night = night
base.dusk = dusk


def sun(t):
    y = lerp(900, 420, seg(t, 0.0, 3.5))
    y = lerp(y, 1300, seg(t, NIGHT0 - 2.0, NIGHT0 + 1.5))
    dim = 1 - 0.4 * seg(t, 10.2, 11.0) * (1 - seg(t, 27.5, 33.5))
    return (f'<circle cx="870" cy="{y:.1f}" r="230" fill="url(#sunglow)" opacity="{dim:.2f}"/>'
            f'<circle cx="870" cy="{y:.1f}" r="95" fill="#FFD25A"/>')


def breath(t):
    """0..1 inhale amount for the active cycle"""
    for a, b in CYCLES:
        if a <= t < b:
            k = (t - a) / (b - a)
            return math.sin(math.pi * clamp(k / 0.5)) if k < 0.5 else 1 - ease((k - 0.5) / 0.5), k, (a, b)
    return 0.0, None, None


def greyness(t):
    g = seg(t, 10.2, 11.0)
    g *= 1 - 0.25 * seg(t, *CYCLES[0]) - 0.4 * seg(t, *CYCLES[1]) - 0.35 * seg(t, *CYCLES[2])
    return clamp(g)


def blocks(t):
    o = []
    size = 80
    for i, (col, t_in, t_back) in enumerate(BLOCKS):
        hx, hy = TOWER_X, GROUND - size / 2 - i * size
        if t < t_in:
            continue
        if t < t_in + 0.6:  # drops from Nubi into place
            k = ease((t - t_in) / 0.6)
            x, y, r = lerp(NUBI_POS[0], hx, k), lerp(NUBI_POS[1] + 60, hy, k), 0
        elif t < FALL[0]:
            wob = 3 * math.sin(t * 9) if t > 8.2 else 0
            x, y, r = hx + wob * (i + 1), hy, wob * 2
        elif t < t_back:
            k = clamp((t - FALL[0]) / (FALL[1] - FALL[0]))
            fx = lerp(hx, [800, 905, 700][i], k)
            fy = GROUND - size / 2
            x = fx
            y = lerp(hy, fy, k * k) - (40 * math.sin(math.pi * k) if i else 0)
            r = 90 * k * (1 if i % 2 else -1) * (i > 0)
            if t > 33.6:  # lift back
                pass
        else:
            k = ease(clamp((t - t_back) / 0.7))
            fx = [800, 905, 700][i]
            fy = GROUND - size / 2
            x = lerp(fx, hx, k)
            y = lerp(fy, hy, k) - 80 * math.sin(math.pi * k)
            r = lerp(90 * (1 if i % 2 else -1) * (i > 0), 0, k)
        glow = 0.0
        if t_back <= t <= t_back + 1.0:
            glow = 1 - (t - t_back)
        if glow > 0:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="80" fill="url(#glow)" opacity="{glow:.2f}"/>')
        o.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({r:.1f})">'
                 f'<rect x="-40" y="-40" width="80" height="80" rx="14" fill="{col}" stroke="{INK}" stroke-width="6"/>'
                 f'<circle cx="-18" cy="-18" r="8" fill="#FFFFFF" opacity="0.5"/></g>')
    return "".join(o)


BLOBS = [(0, 30, 120, 62, "e"), (-62, 0, 58, 0, "c"), (22, -32, 72, 0, "c"), (88, 8, 50, 0, "c"), (-100, 30, 40, 0, "c")]


def nubi(t):
    x, y = NUBI_POS
    y += 10 * math.sin(t * 1.6)
    g = greyness(t)
    angry = seg(t, 10.2, 10.8) * (1 - seg(t, 21.5, 25.0))
    happy = max(seg(t, 3.5, 4.0) * (1 - seg(t, 9.0, 9.4)), seg(t, 31.0, 33.0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 2.5)))
    b, k, cyc = breath(t)
    joins = cyc is not None and cyc != CYCLES[0]
    puff = 1 + (0.14 * b if joins else 0)
    shake = 4 * math.sin(t * 40) * angry * (1 - seg(t, 15.5, 18.0))
    sleepy = seg(t, NIGHT0 + 2.0, NIGHT0 + 3.5)
    body = mix("#FFFFFF", "#8E98AA", g)
    o = [f'<g transform="translate({x + shake:.1f},{y:.1f}) scale({puff:.3f})">']
    # little thunder zigzags (soft, only while angry and before the first breath)
    for tz in (11.5, 12.6, 13.6):
        kz = (t - tz) / 0.5
        if 0 <= kz <= 1:
            o.append(f'<path d="M-20 95 L5 135 L-12 140 L15 185" stroke="#FFD94C" stroke-width="9" fill="none" '
                     f'stroke-linejoin="round" stroke-linecap="round" opacity="{1 - kz:.2f}"/>')
    if happy > 0.5 and t > 30:
        for i in range(8):
            ang = i * math.pi / 4 + t * 0.5
            o.append(f'<path d="M{150 * math.cos(ang):.1f} {150 * math.sin(ang) + 10:.1f} L{190 * math.cos(ang):.1f} {190 * math.sin(ang) + 10:.1f}" '
                     f'stroke="#FFD94C" stroke-width="8" stroke-linecap="round" opacity="{(happy - 0.5) * 2 * (1 - night(t)):.2f}"/>')
    for bx, by, r, ry, kind in BLOBS:
        if kind == "e":
            o.append(f'<ellipse cx="{bx}" cy="{by}" rx="{r}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="12"/>')
        else:
            o.append(f'<circle cx="{bx}" cy="{by}" r="{r}" fill="none" stroke="{INK}" stroke-width="12"/>')
    for bx, by, r, ry, kind in BLOBS:
        if kind == "e":
            o.append(f'<ellipse cx="{bx}" cy="{by}" rx="{r}" ry="{ry}" fill="{body}"/>')
        else:
            o.append(f'<circle cx="{bx}" cy="{by}" r="{r}" fill="{body}"/>')
    closed = sleepy > 0.6 or (joins and k is not None and k < 0.5)
    for ex in (-28, 28):
        if closed:
            o.append(f'<path d="M{ex - 12} 12 Q{ex} 20 {ex + 12} 12" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        else:
            o.append(f'<ellipse cx="{ex}" cy="12" rx="10" ry="13" fill="{INK}"/><circle cx="{ex + 3}" cy="7" r="3.5" fill="#FFFFFF"/>')
        if angry > 0.05:
            tilt = -1 if ex < 0 else 1  # angry: inner ends down
            o.append(f'<path d="M{ex - 14} {-10 + 7 * tilt * angry:.1f} L{ex + 14} {-10 - 7 * tilt * angry:.1f}" stroke="{INK}" '
                     f'stroke-width="6" stroke-linecap="round" opacity="{angry:.2f}"/>')
    o.append('<ellipse cx="-50" cy="34" rx="12" ry="7" fill="#FF9EC0" opacity="0.8"/>')
    o.append('<ellipse cx="50" cy="34" rx="12" ry="7" fill="#FF9EC0" opacity="0.8"/>')
    if joins and k is not None and k >= 0.5:  # exhaling: small "o" and a breeze
        o.append('<ellipse cx="0" cy="42" rx="9" ry="11" fill="#1F1A3D"/>')
        kk = (k - 0.5) / 0.5
        for j in range(3):
            o.append(f'<path d="M{-40 - 60 * kk - j * 20:.1f} {40 + j * 16} q-30 -8 -60 0" stroke="#FFFFFF" stroke-width="6" '
                     f'fill="none" stroke-linecap="round" opacity="{(1 - kk) * 0.9:.2f}"/>')
    else:
        curve = lerp(-9, 10, max(happy, 1 - angry) * (1 - g * 0.6))
        if angry > 0.3:
            curve = -9
        o.append(f'<path d="M-16 {40 - curve * 0.3:.1f} Q0 {40 + curve:.1f} 16 {40 - curve * 0.3:.1f}" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


def rainbow(t):
    k = seg(t, 36.4, 37.8) * (1 - seg(t, NIGHT0, NIGHT0 + 1.5))
    if k <= 0:
        return ""
    x, y = NUBI_POS
    out = []
    for i, c in enumerate(("#FF6B6B", "#FFA24C", "#FFD94C", "#7ED36A", "#5CB8F0", "#9B7BE8")):
        r = 200 - i * 16
        circ = math.pi * r
        out.append(f'<path d="M{x - r} {y + 40} A{r} {r} 0 0 1 {x + r} {y + 40}" stroke="{c}" stroke-width="16" fill="none" '
                   f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ * (1 - k):.1f}" opacity="0.85"/>')
    return "".join(out)


def wini(t):
    x = path_keys(t, [(0, 400), (14.0, 400), (15.3, 520)])
    walking = 14.0 <= t <= 15.3
    hop = abs(math.sin(t * 7)) * 14 if walking else 0.0
    if 36.2 <= t <= 37.1:
        hop = 50 * math.sin(math.pi * (t - 36.2) / 0.9)
    b, k, cyc = breath(t)
    breathe = 4 * math.sin(t * 2.4) + 26 * b
    lx, ly = 14, -12  # looks at Nubi
    if 4.0 <= t <= 9.0 or 33.8 <= t <= 36.4:
        lx, ly = 16, 4  # looks at the tower
    blink = 1.0
    for bt in (2.6, 7.6, 12.0, 30.5, 34.6):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    if cyc is not None and k < 0.5:
        blink = 0.12  # eyes closed while breathing in
    yawn = seg(t, NIGHT0 + 1.2, NIGHT0 + 1.6) * (1 - seg(t, NIGHT0 + 2.3, NIGHT0 + 2.7))
    sleepy = seg(t, NIGHT0 + 2.6, NIGHT0 + 3.6)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    surprise = seg(t, 9.0, 9.3) * (1 - seg(t, 10.0, 10.4))
    worried = seg(t, 10.2, 10.8) * (1 - seg(t, 14.0, 14.6))
    happy = max(seg(t, 3.5, 4.0) * (1 - seg(t, 9.0, 9.3)), seg(t, 33.0, 33.5) * (1 - seg(t, NIGHT0 + 1.0, NIGHT0 + 1.5)))
    glow = seg(t, 14.6, 14.9) * (1 - seg(t, 15.6, 16.2))
    star_dim = 1 - 0.75 * seg(t, NIGHT0 + 3.0, NIGHT0 + 4.4)
    exhale = cyc is not None and k >= 0.5
    front = None
    if exhale:
        kk = (k - 0.5) / 0.5
        front = "".join(f'<path d="M{480 + 60 * kk + j * 30:.1f} {520 + j * 30} q60 -15 120 0" stroke="#FFFFFF" stroke-width="12" '
                        f'fill="none" stroke-linecap="round" opacity="{(1 - kk) * 0.9:.2f}"/>' for j in range(3))
        front += '<ellipse cx="400" cy="540" rx="22" ry="26" fill="#1F1A3D"/>'
    arms = seg(t, 15.5, 15.9) * (1 - seg(t, 33.2, 33.6))
    arm_open = arms * (0.25 + 0.55 * b)
    return chars.wini(x, 1470, 0.48, hop=hop, breathe=breathe, lx=lx, ly=ly, blink=blink, yawn=yawn,
                      happy=happy, worried=worried, surprise=surprise, glow=glow, star_dim=star_dim,
                      arm_l=arm_open, arm_r=arm_open, front=front)


def guide(t):
    """breathing circle with 1-2-3 dots, screen coordinates"""
    b, k, cyc = breath(t)
    vis = seg(t, CYCLES[0][0] - 0.4, CYCLES[0][0]) * (1 - seg(t, CYCLES[2][1] - 0.2, CYCLES[2][1] + 0.4))
    if vis <= 0:
        return ""
    r = 70 + 130 * b
    o = [f'<g opacity="{vis:.2f}">',
         f'<circle cx="540" cy="560" r="{r + 30:.1f}" fill="#BFF0E8" opacity="0.35"/>',
         f'<circle cx="540" cy="560" r="{r:.1f}" fill="#7FD8C8" stroke="{INK}" stroke-width="6" opacity="0.9"/>']
    if cyc is not None:
        if k < 0.5:
            n = min(3, int(k / 0.5 * 3) + 1)
            arrow = f'<path d="M520 {600:.0f} L540 520 L560 600" stroke="#FFFFFF" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        else:
            n = 3 - min(3, int((k - 0.5) / 0.5 * 3))
            arrow = f'<path d="M520 520 L540 600 L560 520" stroke="#FFFFFF" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        for j in range(3):
            on = j < n
            o.append(f'<circle cx="{480 + j * 60}" cy="{560 + r + 70:.1f}" r="20" fill="{"#FFFFFF" if on else "none"}" stroke="#FFFFFF" stroke-width="5"/>')
    o.append('</g>')
    return "".join(o)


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
            f'<rect x="90" y="560" width="900" height="230" rx="40" fill="#FFFFFF" opacity="0.88"/>'
            f'<text x="540" y="672" font-size="80" fill="{INK}">Nubi se pone gris</text>'
            f'<text x="540" y="745" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), base.sky(t), base.stars(t), sun(t), cloud(200 + t * 6, 330, 1.0, 0.9), cloud(-100 + t * 4, 640, 0.7, 0.8),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), tree(t), rainbow(t), blocks(t), wini(t), nubi(t), '</g>']
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.12 * d * (1 - n):.3f}"/>')
    parts += [guide(t), fireflies(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    sys.stdout.write(frame(float(sys.argv[1])))
