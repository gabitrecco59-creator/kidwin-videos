"""Episodio 3: ¿Cuántas hojas tiene el árbol? — Short vertical 1080x1920, 30 fps, 47 s.
Tiempos atados a la narración: voz A desde 2.0 s (líneas 0-9), pausa de 3 s, voz B (líneas 10-13)."""
import math, sys
import anim2 as base
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, path_keys, defs, cloud, hills)

FPS = 30
DUR = 47.0
A0, PAUSE = 2.0, 3.0
RAW = [0, 2.690612, 7.209796, 10.13551, 12.982857, 15.25551, 17.293061, 19.40898, 20.244898,
       22.595918, 24.476735, 27.167347, 30.484898, 33.645714, 36.728163]
SPLIT = 10  # pause inserted before this line
BT = RAW[SPLIT]
B0 = A0 + BT + PAUSE


def vt(s):
    return A0 + s if s < BT - 1e-6 else B0 + (s - BT)


LINES = []
for i in range(14):
    a = vt(RAW[i])
    b = (A0 + BT) if i + 1 == SPLIT else vt(RAW[i + 1])
    LINES.append((a, b))
SPEAK = ["n", "n", "w", "p", "n", "n", "n", "n", "n", "n", "n", "w", "n", "n"]
L = LINES

# number i (1..5) appears near the end of its counting line
NUM_T = [L[4][1] - 0.75, L[5][1] - 0.7, L[6][1] - 0.7, L[7][0] + 0.12, L[8][1] - 0.75]
PAUSE_A, PAUSE_B = A0 + BT, B0
PILE_T = L[11][0] + 0.2
NIGHT0 = L[13][0] - 0.3


def night(t):
    return seg(t, NIGHT0, NIGHT0 + 3.0)


def dusk(t):
    return seg(t, NIGHT0 - 2.0, NIGHT0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 3.0))


base.night = night
base.dusk = dusk


def talking(t, who):
    for (a, b), s in zip(LINES, SPEAK):
        if s == who and a + 0.05 <= t <= b - 0.15:
            return 0.35 + 0.65 * abs(math.sin(2 * math.pi * 4.2 * (t - a)))
    return 0.0


def autumn(t):
    return seg(t, L[1][0], L[1][0] + 3.5)


def sun(t):
    y = lerp(900, 420, seg(t, 0.0, 3.5))
    y = lerp(y, 1300, seg(t, NIGHT0 - 2.0, NIGHT0 + 1.5))
    return (f'<circle cx="870" cy="{y:.1f}" r="230" fill="url(#sunglow)"/>'
            f'<circle cx="870" cy="{y:.1f}" r="95" fill="#FFD25A"/>')


def tree(t):
    a = autumn(t)
    sway = 3 * math.sin(t * 0.9)
    blobs = [(230, 870, 150, "#6FAF5A", "#E9A23B"), (130, 930, 100, "#6FAF5A", "#D9733A"),
             (330, 935, 100, "#6FAF5A", "#E8C547"), (235, 760, 110, "#6FAF5A", "#E07B3C")]
    o = [f'<path d="M205 1235 L215 960 L250 960 L262 1235 Z" fill="#9B6B45" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>',
         f'<g transform="rotate({sway:.2f} 230 1000)">']
    for x, y, r, c0, c1 in blobs:
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="14"/>')
    for x, y, r, c0, c1 in blobs:
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{mix(c0, c1, a)}"/>')
    for x, y in ((180, 820), (280, 880), (150, 950), (250, 760)):
        o.append(f'<circle cx="{x}" cy="{y}" r="18" fill="{mix("#82C26B", "#F6D06A", a)}"/>')
    o.append('</g>')
    return "".join(o)


def bushes():
    o = ""
    for x, y, s in ((950, 1210, 1.0), (700, 1225, 0.7)):
        o += (f'<g transform="translate({x},{y}) scale({s})">'
              f'<circle cx="-50" cy="0" r="55" fill="#6FA85A" stroke="{INK}" stroke-width="7"/>'
              f'<circle cx="30" cy="-15" r="65" fill="#6FA85A" stroke="{INK}" stroke-width="7"/>'
              f'<circle cx="-50" cy="0" r="50" fill="#6FA85A"/></g>')
    return o


# ---------- characters (group coordinates) ----------
def wini(t):
    x = 540
    base_y, s = 1470, 0.48
    hop = 0
    for h0 in (L[10][0] + 0.3, PILE_T + 1.2):
        if h0 <= t <= h0 + 0.9:
            hop = max(hop, 55 * math.sin(math.pi * (t - h0) / 0.9))
    breathe = 4 * math.sin(t * 2.4)
    lx, ly = 0.0, 0.0
    if L[1][0] <= t < L[2][0]:
        lx, ly = -14, -10
    elif L[2][0] <= t < L[4][0]:
        lx = 12
    elif L[4][0] <= t < PAUSE_A:
        lx, ly = -10, 10
    elif PAUSE_A <= t < PAUSE_B:
        lx, ly = 0, 0
    elif PAUSE_B <= t < NIGHT0:
        lx, ly = 6, 8
    blink = 1.0
    for bt in (3.2, 8.4, 13.6, 27.4, 34.8, 37.6):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    yawn = seg(t, L[13][0] + 1.0, L[13][0] + 1.4) * (1 - seg(t, L[13][0] + 2.1, L[13][0] + 2.5))
    sleepy = seg(t, L[13][1] - 0.6, L[13][1] + 0.6)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    eye_ry, pupil_ry = 70 * max(blink, 0.1), 30 * max(blink, 0.1)
    talk = talking(t, "w")
    happy = max(seg(t, L[2][0], L[2][0] + 0.4) * (1 - seg(t, L[4][0], L[4][0] + 0.5)),
                seg(t, PAUSE_B, PAUSE_B + 0.4) * (1 - seg(t, NIGHT0 + 1.0, NIGHT0 + 1.5)))
    glow = seg(t, L[2][0] - 0.3, L[2][0]) * (1 - seg(t, L[3][0], L[3][0] + 0.6))
    glow = max(glow, seg(t, PAUSE_B, PAUSE_B + 0.3) * (1 - seg(t, L[11][1], L[11][1] + 0.8)))
    star_fill = mix("#FFFFFF", "#FFF2A8", glow)
    star_dim = 1 - 0.75 * seg(t, L[13][1] + 0.2, L[13][1] + 1.6)
    wave = 30 * math.sin(t * 8) * (seg(t, L[2][0], L[2][0] + 0.3) * (1 - seg(t, L[2][1] - 0.3, L[2][1]))
                                    + seg(t, PAUSE_B, PAUSE_B + 0.3) * (1 - seg(t, L[10][1] - 0.3, L[10][1])))
    gx = f'translate({x - 400 * s:.1f},{base_y - 690 * s - hop:.1f}) scale({s})'
    o = [f'<g transform="{gx}">']
    if hop < 5:
        o.append('<ellipse cx="400" cy="705" rx="240" ry="35" fill="#000" opacity="0.12"/>')
    if glow > 0.02:
        o.append(f'<circle cx="436" cy="130" r="150" fill="url(#glow)" opacity="{glow:.2f}"/>')
    o.append(f'<path d="M400 230 C400 190 410 160 430 140" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M436 92 L448 118 L476 121 L455 140 L461 168 L436 154 L411 168 L417 140 L396 121 L424 118 Z" '
             f'fill="{star_fill}" stroke="{INK}" stroke-width="8" stroke-linejoin="round" opacity="{star_dim:.2f}"/>')
    o.append(f'<ellipse cx="320" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="480" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="400" cy="{440 - breathe:.1f}" rx="{230 + breathe * 0.5:.1f}" ry="215" fill="#F28C38" stroke="{INK}" stroke-width="12"/>')
    for ex in (320, 480):
        o.append(f'<ellipse cx="{ex}" cy="400" rx="62" ry="{eye_ry:.1f}" fill="#FFFFFF" stroke="{INK}" stroke-width="10"/>')
        if blink > 0.3:
            o.append(f'<ellipse cx="{ex + 10 + lx:.1f}" cy="{410 + ly:.1f}" rx="30" ry="{pupil_ry:.1f}" fill="{INK}"/>')
            o.append(f'<circle cx="{ex + 22 + lx:.1f}" cy="{396 + ly:.1f}" r="10" fill="#FFFFFF"/>')
        else:
            o.append(f'<path d="M{ex - 45} 405 Q{ex} 425 {ex + 45} 405" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    o.append('<ellipse cx="250" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    o.append('<ellipse cx="550" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    if yawn > 0.05:
        o.append(f'<ellipse cx="400" cy="540" rx="{30 + 15 * yawn:.1f}" ry="{20 + 45 * yawn:.1f}" fill="{INK}"/>')
    elif talk > 0:
        o.append(f'<ellipse cx="400" cy="535" rx="{38 + 8 * talk:.1f}" ry="{8 + 30 * talk:.1f}" fill="{INK}"/>')
        o.append(f'<ellipse cx="400" cy="{540 + 18 * talk:.1f}" rx="{18 * talk:.1f}" ry="{8 * talk:.1f}" fill="#FF6B6B"/>')
    else:
        depth = 552 + 40 * happy
        o.append(f'<path d="M335 515 Q400 {depth:.1f} 465 515 Z" fill="{INK}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
        o.append('<rect x="380" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
        o.append('<rect x="402" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
    o.append(f'<path d="M175 430 Q120 {400 - wave:.1f} 130 {340 - wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M625 430 Q680 {400 + wave:.1f} 670 {340 + wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


def pipa(t):
    x = lerp(1250, 820, seg(t, L[2][0] + 0.3, L[3][0] + 0.2))
    y = 1470
    s = 0.85
    sleepy = seg(t, L[13][1] - 0.4, L[13][1] + 0.8)
    eye = 14 * (1 - 0.85 * sleepy)
    talk = talking(t, "p")
    nod = 6 * math.sin(t * 6) * seg(t, PAUSE_A, PAUSE_A + 0.3) * (1 - seg(t, PAUSE_B - 0.3, PAUSE_B))
    o = [f'<g transform="translate({x:.1f},{y}) scale({-s},{s})">']  # mirrored: faces left
    o.append('<ellipse cx="0" cy="40" rx="130" ry="18" fill="#000" opacity="0.12"/>')
    o.append(f'<path d="M-120 35 Q-130 -10 -95 -20 L60 -20 Q120 -20 125 35 Z" fill="#C9A7F0" stroke="{INK}" stroke-width="7"/>')
    o.append(f'<g transform="rotate({nod:.1f} 90 0)">')
    o.append(f'<path d="M85 -15 Q85 -70 110 -90" stroke="{INK}" stroke-width="7" fill="none"/>')
    o.append(f'<path d="M65 -15 Q60 -70 75 -95" stroke="{INK}" stroke-width="7" fill="none"/>')
    o.append(f'<circle cx="110" cy="-95" r="9" fill="{INK}"/><circle cx="75" cy="-100" r="9" fill="{INK}"/>')
    o.append(f'<circle cx="95" cy="5" r="{eye:.1f}" fill="{INK}"/>')
    o.append(f'<circle cx="95" cy="5" r="24" fill="none" stroke="{INK}" stroke-width="5"/>')
    if talk > 0:
        o.append(f'<ellipse cx="96" cy="28" rx="{7 + 2 * talk:.1f}" ry="{2 + 7 * talk:.1f}" fill="{INK}"/>')
    else:
        o.append(f'<path d="M80 22 Q95 32 110 22" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    o.append('<ellipse cx="112" cy="20" rx="10" ry="6" fill="#FF8FB8" opacity="0.7"/>')
    o.append('</g>')
    o.append(f'<circle cx="-20" cy="-55" r="80" fill="#F4E4C1" stroke="{INK}" stroke-width="7"/>')
    o.append(f'<path d="M-20 -55 m0 -10 a10 10 0 1 1 -10 10 a22 22 0 1 1 22 22 a36 36 0 1 1 -36 -36 a52 52 0 1 1 52 52" '
             f'stroke="#C49A6C" stroke-width="7" fill="none"/>')
    o.append('</g>')
    return "".join(o)


# ---------- falling leaves & numbers (screen coordinates) ----------
LEAF_COLORS = ["#E0452F", "#F2803A", "#F2C230", "#B5672E", "#F29A2E"]
LEAF_START = [(170, 640), (330, 720), (90, 760), (260, 560), (380, 830)]
SLOT_X = [200, 370, 540, 710, 880]
SLOT_Y = 1655
PILE = [(500, 1662, -20), (580, 1666, 25), (540, 1635, 5), (470, 1640, -40), (610, 1642, 40)]


def leaf_shape(x, y, rot, s, col):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<path d="M0 30 C-40 5 -45 -30 -20 -40 C-8 -45 0 -35 0 -28 C0 -35 8 -45 20 -40 C45 -30 40 5 0 30 Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M0 26 L0 -22" stroke="#00000033" stroke-width="4"/>'
            f'<path d="M0 30 L0 48" stroke="{INK}" stroke-width="5" stroke-linecap="round"/></g>')


def leaves(t):
    out = []
    a = autumn(t)
    for i in range(5):
        t_land = NUM_T[i] - 0.05
        fall = 1.5 if i != 3 else 0.9
        t0 = t_land - fall
        sx, sy = LEAF_START[i]
        if t < t0:
            if a < 0.3:
                continue
            x, y, rot = sx, sy, -10 + 5 * math.sin(t * 2 + i)
        elif t < t_land:
            k = (t - t0) / fall
            x = lerp(sx, SLOT_X[i], ease(k)) + 50 * math.sin(k * math.pi * 2.2)
            y = lerp(sy, SLOT_Y, k * k * 0.4 + k * 0.6)
            rot = 40 * math.sin(k * math.pi * 3)
        else:
            x, y, rot = SLOT_X[i], SLOT_Y, 8 * math.sin(i)
            pk = seg(t, PILE_T + i * 0.12, PILE_T + 0.7 + i * 0.12)
            px, py, pr = PILE[i]
            x, y, rot = lerp(x, px, pk), lerp(y, py, pk) - 60 * math.sin(math.pi * pk), lerp(rot, pr, pk)
            wig = seg(t, PAUSE_A, PAUSE_A + 0.2) * (1 - seg(t, PAUSE_B - 0.2, PAUSE_B))
            if wig > 0:
                ph = (t - PAUSE_A) - i * 0.55
                if 0 <= ph <= 0.45:
                    y -= 35 * math.sin(math.pi * ph / 0.45)
        out.append(leaf_shape(x, y, rot, 1.35, mix(LEAF_COLORS[i], LEAF_COLORS[i], 1)))
    return "".join(out)


DIGITS = {
    1: "M-20 -50 L10 -70 L10 70",
    2: "M-40 -40 Q-35 -75 0 -75 Q40 -75 40 -40 Q40 -10 -40 70 L45 70",
    3: "M-40 -55 Q0 -90 35 -55 Q55 -25 5 -5 Q60 10 40 50 Q10 90 -40 60",
    4: "M25 70 L25 -70 L-45 30 L50 30",
    5: "M40 -70 L-30 -70 L-38 -5 Q0 -28 32 0 Q55 32 30 60 Q0 82 -42 58",
}


def numbers(t):
    out = []
    fade = 1 - seg(t, PILE_T - 0.2, PILE_T + 0.5)
    for i in range(5):
        st = NUM_T[i]
        k = seg(t, st, st + 0.7)
        if k <= 0 or fade <= 0:
            continue
        pop = 1 + 0.3 * math.sin(math.pi * clamp((t - st) / 0.6)) if t < st + 0.6 else 1
        # counting bounce during the pause, and the big five
        ph = (t - PAUSE_A) - i * 0.55
        if 0 <= ph <= 0.45:
            pop += 0.35 * math.sin(math.pi * ph / 0.45)
        if i == 4 and PAUSE_B <= t <= PAUSE_B + 1.2:
            pop += 0.5 * math.sin(math.pi * (t - PAUSE_B) / 1.2)
        x, y = SLOT_X[i], 1800
        sc = 0.75 * pop
        out.append(f'<circle cx="{x}" cy="{y}" r="{90 * pop:.1f}" fill="url(#lila3)" opacity="{0.85 * fade:.2f}"/>')
        for col, w in (("#FFFFFF", 26), ("#9B6BE0", 14)):
            out.append(f'<path d="{DIGITS[i + 1]}" transform="translate({x},{y}) scale({sc:.3f})" stroke="{col}" '
                       f'stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" '
                       f'stroke-dasharray="420" stroke-dashoffset="{420 * (1 - k):.1f}" opacity="{fade:.2f}"/>')
    return "".join(out)


def sparkles(t):
    out = []
    for t0, cx, cy in ((PAUSE_B, 880, 1790), (PILE_T + 1.2, 540, 1620)):
        k = (t - t0) / 1.2
        if 0 <= k <= 1:
            for j in range(8):
                ang = j * math.pi / 4
                r = 40 + 140 * k
                x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
                out.append(f'<path d="M{x:.1f} {y - 14:.1f} L{x + 5:.1f} {y - 4:.1f} L{x + 15:.1f} {y:.1f} L{x + 5:.1f} {y + 4:.1f} '
                           f'L{x:.1f} {y + 14:.1f} L{x - 5:.1f} {y + 4:.1f} L{x - 15:.1f} {y:.1f} L{x - 5:.1f} {y - 4:.1f} Z" '
                           f'fill="#FFE27A" opacity="{1 - k:.2f}"/>')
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
            f'<rect x="90" y="520" width="900" height="320" rx="40" fill="#FFFFFF" opacity="0.88"/>'
            f'<text x="540" y="625" font-size="76" fill="{INK}">¿Cuántas hojas</text>'
            f'<text x="540" y="715" font-size="76" fill="{INK}">tiene el árbol?</text>'
            f'<text x="540" y="795" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), '<defs><radialGradient id="lila3"><stop offset="0" stop-color="#E9D8FF" stop-opacity="0.95"/>'
             '<stop offset="1" stop-color="#E9D8FF" stop-opacity="0"/></radialGradient></defs>',
             base.sky(t), base.stars(t), sun(t), cloud(200 + t * 6, 330, 1.0, 0.9), cloud(-100 + t * 4, 640, 0.7, 0.8),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), bushes(), tree(t), pipa(t), wini(t), '</g>', leaves(t)]
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.12 * d * (1 - n):.3f}"/>')
    parts += [numbers(t), sparkles(t), fireflies(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    if sys.argv[1] == "lines":
        for (a, b), s in zip(LINES, SPEAK):
            print(f"{a:6.2f} {b:6.2f} {s}")
        print("nums", [round(x, 2) for x in NUM_T], "pause", round(PAUSE_A, 2), round(PAUSE_B, 2), "B0", round(B0, 3))
    else:
        sys.stdout.write(frame(float(sys.argv[1])))
