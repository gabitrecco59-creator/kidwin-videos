"""Episodio 4: El arroyo que canta — sin narración, musical. Vertical 1080x1920, 30 fps, 46 s.
Wini salta sobre 5 piedras que suenan do-re-mi-fa-sol; Chispa propone una melodía (do-mi-sol) y Wini la repite."""
import math, sys
import anim2 as base
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, defs, cloud)

FPS = 30
DUR = 46.0

STONES = [(260, 1505), (400, 1488), (540, 1508), (680, 1490), (820, 1506)]
STONE_COL = ["#FF6B6B", "#FFA24C", "#FFD94C", "#7ED36A", "#5CB8F0"]
BANK = (300, 1388)

# Wini waypoints: (landing time, x, y_of_feet, stone index or None, hop duration)
WP = [(0.0, -150, 1388, None, 0), (6.5, BANK[0], BANK[1], None, 0)]
for k, tl in enumerate([9.0, 10.8, 12.6, 14.4, 16.2]):
    WP.append((tl, STONES[k][0], STONES[k][1], k, 0.55))
for k, tl in zip([3, 2, 1, 0], [20.6, 21.4, 22.2, 23.0]):
    WP.append((tl, STONES[k][0], STONES[k][1], k, 0.45))
WP.append((24.0, BANK[0], BANK[1], None, 0.55))
for k, tl in zip([0, 2, 4], [31.0, 32.3, 33.6]):
    WP.append((tl, STONES[k][0], STONES[k][1], k, 0.7))

HITS = {i: [] for i in range(5)}
for tl, x, y, si, d in WP:
    if si is not None:
        HITS[si].append(tl)
CHISPA_HITS = [(27.5, 0), (28.5, 2), (29.5, 4)]
for tl, si in CHISPA_HITS:
    HITS[si].append(tl)

NIGHT0 = 36.5


def night(t):
    return seg(t, NIGHT0, NIGHT0 + 3.0)


def dusk(t):
    return seg(t, 24.0, 27.0) * (1 - seg(t, NIGHT0 + 1.0, NIGHT0 + 3.0))


base.night = night
base.dusk = dusk


def wini_pos(t):
    """returns x, y_feet, airborne(0..1 arc), landed_since"""
    prev = WP[0]
    for wp in WP[1:]:
        tl, x, y, si, d = wp
        if t < tl:
            if d == 0:  # walk
                k = seg(t, prev[0], tl)
                return lerp(prev[1], x, k), lerp(prev[2], y, k), 0.0, 99, True
            if t >= tl - d:
                k = (t - (tl - d)) / d
                arc = math.sin(math.pi * k)
                return lerp(prev[1], x, ease(k)), lerp(prev[2], y, k) - (70 + 30 * (d > 0.6)) * arc, arc, 99, False
            return prev[1], prev[2], 0.0, t - prev[0], False
        prev = wp
    return prev[1], prev[2], 0.0, t - prev[0], False


def sun(t):
    y = lerp(900, 380, seg(t, 0.0, 3.5))
    y = lerp(y, 1150, seg(t, 23.0, NIGHT0 + 1.0))
    return (f'<circle cx="860" cy="{y:.1f}" r="230" fill="url(#sunglow)"/>'
            f'<circle cx="860" cy="{y:.1f}" r="95" fill="#FFD25A"/>')


def land(t):
    return (f'<ellipse cx="250" cy="1110" rx="600" ry="200" fill="#A9D08E"/>'
            f'<ellipse cx="900" cy="1100" rx="560" ry="180" fill="#9CC782"/>'
            f'<rect x="0" y="1080" width="{W}" height="{H - 1080}" fill="#8DBF7A"/>'
            f'<ellipse cx="540" cy="1900" rx="900" ry="260" fill="#83B56F"/>')


def scenery(t):
    o = []
    # small pumpkin house far away, tree far left
    o.append('<g transform="translate(860,1030) scale(0.42)">'
             '<ellipse cx="0" cy="100" rx="200" ry="150" fill="#F2A24E" stroke="#1F1A3D" stroke-width="10"/>'
             '<path d="M0 -50 Q10 -90 40 -110" stroke="#5E8F4E" stroke-width="18" fill="none" stroke-linecap="round"/>'
             '<path d="M-45 240 L-45 140 Q0 90 45 140 L45 240 Z" fill="#B07A4F" stroke="#1F1A3D" stroke-width="8"/></g>')
    o.append(f'<rect x="150" y="900" width="26" height="170" fill="#9B6B45" stroke="{INK}" stroke-width="5"/>')
    o.append(f'<circle cx="163" cy="870" r="85" fill="#6FAF5A" stroke="{INK}" stroke-width="7"/>')
    # flowers on the top bank
    for x, c in ((300, "#FF8FB8"), (470, "#FFFFFF"), (640, "#FFD94C"), (990, "#FF8FB8"), (60, "#FFD94C")):
        sway = 3 * math.sin(t * 1.5 + x)
        o.append(f'<path d="M{x} 1395 Q{x + sway:.1f} 1370 {x + sway:.1f} 1350" stroke="#4F9A45" stroke-width="5" fill="none"/>')
        o.append(f'<circle cx="{x + sway:.1f}" cy="1345" r="12" fill="{c}" stroke="{INK}" stroke-width="3"/>')
    return "".join(o)


def stream(t):
    o = []
    o.append(f'<path d="M-20 1420 Q270 1400 540 1425 T1100 1418 L1100 1600 Q810 1615 540 1595 T-20 1602 Z" '
             f'fill="#7CC8F2" stroke="{INK}" stroke-width="6"/>')
    for row, y in enumerate((1450, 1490, 1540, 1575)):
        off = (t * 60 + row * 37) % 120
        o.append(f'<path d="M-40 {y} L1120 {y}" stroke="#D8F1FF" stroke-width="5" stroke-linecap="round" '
                 f'stroke-dasharray="40 80" stroke-dashoffset="{-off:.1f}" opacity="0.8"/>')
    # reeds bottom bank
    for x in (40, 120, 980, 1050, 620):
        sway = 4 * math.sin(t * 1.2 + x)
        o.append(f'<path d="M{x} 1640 Q{x + sway:.1f} 1590 {x + 2 * sway:.1f} 1545" stroke="#4F8A3D" stroke-width="7" fill="none" stroke-linecap="round"/>')
        o.append(f'<ellipse cx="{x + 2 * sway:.1f}" cy="1550" rx="9" ry="22" fill="#8B5A2B"/>')
    return "".join(o)


def stones(t):
    o = []
    for i, (x, y) in enumerate(STONES):
        g = 0.0
        for h in HITS[i]:
            if t >= h:
                g = max(g, math.exp(-(t - h) * 1.6))
        # chispa's hint glow is softer but steady until Wini answers
        for tl, si in CHISPA_HITS:
            if si == i and tl <= t < 33.6:
                g = max(g, 0.35)
        # ripples
        for h in HITS[i]:
            k = (t - h) / 1.3
            if 0 <= k <= 1:
                o.append(f'<ellipse cx="{x}" cy="{y + 8}" rx="{60 + 80 * k:.1f}" ry="{30 + 30 * k:.1f}" fill="none" '
                         f'stroke="#FFFFFF" stroke-width="5" opacity="{0.8 * (1 - k):.2f}"/>')
        fill = mix("#B9B9C9", STONE_COL[i], g)
        if g > 0.05:
            o.append(f'<ellipse cx="{x}" cy="{y}" rx="110" ry="55" fill="url(#glow)" opacity="{g:.2f}"/>')
        o.append(f'<ellipse cx="{x}" cy="{y + 6}" rx="62" ry="28" fill="#6E7A8A"/>')
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="60" ry="26" fill="{fill}" stroke="{INK}" stroke-width="6"/>')
        o.append(f'<ellipse cx="{x - 18}" cy="{y - 9}" rx="22" ry="7" fill="#FFFFFF" opacity="0.5"/>')
    return "".join(o)


def wini(t):
    x, yf, air, since, walking = wini_pos(t)
    s = 0.42
    squash = 0.0
    if not walking and 0 <= since < 0.25 and air == 0:
        squash = math.sin(math.pi * since / 0.25) * 0.08
    if walking and t < 6.5:
        yf -= abs(math.sin(t * 7)) * 14
    breathe = 4 * math.sin(t * 2.4)
    # expressions
    first_note = seg(t, 9.0, 9.2) * (1 - seg(t, 10.3, 10.7))  # surprise
    happy = seg(t, 10.5, 11.0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 2.0))
    sitting = seg(t, 35.0, 35.6)
    yawn = seg(t, 39.8, 40.2) * (1 - seg(t, 40.9, 41.3))
    sleepy = seg(t, 41.0, 42.0)
    blink = 1.0
    for bt in (3.0, 7.8, 18.4, 25.6, 34.6, 37.2):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    eye_ry, pupil_ry = 70 * max(blink, 0.1), 30 * max(blink, 0.1)
    lx, ly = 0, 10
    if 16.2 <= t < 20.0:
        lx, ly = -14, 0
    if 24.5 <= t < 27.0:
        lx, ly = 14, -12
    if 27.0 <= t < 30.5:
        lx = -10 + 20 * ((t - 27.0) / 3.5)
        ly = 8
    if t >= 35.0:
        lx, ly = 10, -8
    glow = max(seg(t, 9.0, 9.3) * (1 - seg(t, 10.5, 11.5)), seg(t, 33.6, 33.9) * (1 - seg(t, 35.0, 36.0)))
    star_fill = mix("#FFFFFF", "#FFF2A8", glow)
    star_dim = 1 - 0.75 * seg(t, 41.6, 43.0)
    arms_up = seg(t, 16.3, 16.7) * (1 - seg(t, 19.6, 20.0)) + seg(t, 33.7, 34.0) * (1 - seg(t, 34.8, 35.2))
    wave = 25 * math.sin(t * 9) * arms_up
    sy = (1 - squash) * (1 - 0.06 * sitting)
    sx = 1 + squash
    gx = (f'translate({x:.1f},{yf:.1f}) scale({s * sx:.4f},{s * sy:.4f}) translate(-400,-690)')
    o = [f'<g transform="{gx}">']
    if air < 0.2:
        o.append('<ellipse cx="400" cy="700" rx="200" ry="30" fill="#000" opacity="0.12"/>')
    if glow > 0.02:
        o.append(f'<circle cx="436" cy="130" r="150" fill="url(#glow)" opacity="{glow:.2f}"/>')
    o.append(f'<path d="M400 230 C400 190 410 160 430 140" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M436 92 L448 118 L476 121 L455 140 L461 168 L436 154 L411 168 L417 140 L396 121 L424 118 Z" '
             f'fill="{star_fill}" stroke="{INK}" stroke-width="8" stroke-linejoin="round" opacity="{star_dim:.2f}"/>')
    o.append(f'<ellipse cx="320" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="480" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="400" cy="{440 - breathe:.1f}" rx="{230 + breathe * 0.5:.1f}" ry="215" fill="#F28C38" stroke="{INK}" stroke-width="12"/>')
    big = 1 + 0.15 * first_note
    for ex in (320, 480):
        o.append(f'<ellipse cx="{ex}" cy="400" rx="{62 * big:.1f}" ry="{eye_ry * big:.1f}" fill="#FFFFFF" stroke="{INK}" stroke-width="10"/>')
        if blink > 0.3:
            o.append(f'<ellipse cx="{ex + 10 + lx:.1f}" cy="{410 + ly:.1f}" rx="{30 * (1 - 0.2 * first_note):.1f}" ry="{pupil_ry * (1 - 0.2 * first_note):.1f}" fill="{INK}"/>')
            o.append(f'<circle cx="{ex + 22 + lx:.1f}" cy="{396 + ly:.1f}" r="10" fill="#FFFFFF"/>')
        else:
            o.append(f'<path d="M{ex - 45} 405 Q{ex} 425 {ex + 45} 405" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    o.append('<ellipse cx="250" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    o.append('<ellipse cx="550" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    if yawn > 0.05:
        o.append(f'<ellipse cx="400" cy="540" rx="{30 + 15 * yawn:.1f}" ry="{20 + 45 * yawn:.1f}" fill="{INK}"/>')
    elif first_note > 0.1:
        o.append(f'<ellipse cx="400" cy="540" rx="{26 * first_note:.1f}" ry="{32 * first_note:.1f}" fill="{INK}"/>')
    else:
        depth = 552 + 40 * happy
        o.append(f'<path d="M335 515 Q400 {depth:.1f} 465 515 Z" fill="{INK}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
        o.append('<rect x="380" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
        o.append('<rect x="402" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
    ay = lerp(340, 150, arms_up)
    o.append(f'<path d="M175 430 Q{lerp(120, 110, arms_up):.1f} {lerp(400, 300, arms_up) - wave:.1f} {lerp(130, 120, arms_up):.1f} {ay - wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M625 430 Q{lerp(680, 690, arms_up):.1f} {lerp(400, 300, arms_up) + wave:.1f} {lerp(670, 680, arms_up):.1f} {ay + wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


def chispa_pos(t):
    keys = [(24.5, 1180, 820), (26.6, 760, 1250), (27.3, 260, 1420), (28.3, 540, 1420), (29.3, 820, 1420),
            (30.3, 700, 1270), (33.6, 700, 1270), (34.4, 720, 1290), (36.0, 710, 1300), (40.0, 730, 1320)]
    if t <= keys[0][0]:
        return None
    for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = ease((t - t0) / (t1 - t0))
            return lerp(x0, x1, k), lerp(y0, y1, k) - 40 * math.sin(math.pi * k)
    return keys[-1][1], keys[-1][2]


def chispa(t):
    p = chispa_pos(t)
    if p is None:
        return ""
    x, y = p
    y += 8 * math.sin(t * 5)
    flap = abs(math.sin(t * 22))
    tw = 0.75 + 0.25 * math.sin(t * 6)
    sleepy = seg(t, 41.0, 42.0)
    return (f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle cx="0" cy="18" r="70" fill="url(#glow)" opacity="{tw:.2f}"/>'
            f'<ellipse cx="-14" cy="-18" rx="{16 * (0.5 + 0.5 * flap):.1f}" ry="22" fill="#E8F6FF" stroke="{INK}" stroke-width="3" opacity="0.85" transform="rotate(-25 -14 -18)"/>'
            f'<ellipse cx="14" cy="-18" rx="{16 * (0.5 + 0.5 * flap):.1f}" ry="22" fill="#E8F6FF" stroke="{INK}" stroke-width="3" opacity="0.85" transform="rotate(25 14 -18)"/>'
            f'<ellipse cx="0" cy="22" rx="17" ry="20" fill="#FFE45C" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="0" cy="-6" r="19" fill="#4A3B6B" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="-7" cy="-8" r="{4.5 * (1 - 0.8 * sleepy):.1f}" fill="#FFFFFF"/><circle cx="7" cy="-8" r="{4.5 * (1 - 0.8 * sleepy):.1f}" fill="#FFFFFF"/>'
            f'<path d="M-6 2 Q0 7 6 2" stroke="#FFFFFF" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
            f'<path d="M-6 -24 Q-12 -40 -18 -44 M6 -24 Q12 -40 18 -44" stroke="{INK}" stroke-width="3" fill="none"/></g>')


def notes_fly(t):
    """little music notes rising from a stone when it sounds"""
    out = []
    for i, (x, y) in enumerate(STONES):
        for h in HITS[i]:
            k = (t - h) / 1.4
            if 0 <= k <= 1:
                nx = x + 30 * math.sin(k * 6 + i)
                ny = y - 60 - 180 * k
                c = STONE_COL[i]
                out.append(f'<g transform="translate({nx:.1f},{ny:.1f})" opacity="{(1 - k):.2f}">'
                           f'<ellipse cx="0" cy="0" rx="13" ry="10" fill="{c}" stroke="{INK}" stroke-width="3" transform="rotate(-20)"/>'
                           f'<path d="M11 -4 L11 -40 L26 -32" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/></g>')
    return "".join(out)


def fireflies(t):
    k = seg(t, NIGHT0 + 1.0, NIGHT0 + 3.0) * (1 - seg(t, DUR - 3.0, DUR - 1.5))
    if k <= 0:
        return ""
    out = []
    for i in range(12):
        x = 80 + (i * 83) % 940 + 30 * math.sin(t * 0.8 + i)
        y = 1000 + (i * 97) % 450 + 25 * math.cos(t * 0.7 + i * 1.3)
        tw = 0.5 + 0.5 * math.sin(t * 3 + i * 2)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="24" fill="url(#glow)" opacity="{k * tw:.2f}"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#FFF3A0" opacity="{k * (0.6 + 0.4 * tw):.2f}"/>')
    return "".join(out)


def title(t):
    k = seg(t, 0.3, 1.0) * (1 - seg(t, 3.0, 3.8))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="560" width="900" height="230" rx="40" fill="#FFFFFF" opacity="0.88"/>'
            f'<text x="540" y="672" font-size="80" fill="{INK}">El arroyo que canta</text>'
            f'<text x="540" y="745" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), base.sky(t), base.stars(t), sun(t), cloud(200 + t * 6, 330, 1.0, 0.9), cloud(-100 + t * 4, 640, 0.7, 0.8),
             '<g transform="translate(540,1450) scale(1.35) translate(-540,-1450)">',
             land(t), scenery(t), stream(t), stones(t), wini(t), notes_fly(t), chispa(t), '</g>']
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
