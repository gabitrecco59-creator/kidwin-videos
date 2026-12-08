"""Episodio 6: Hojas rojas, amarillas y marrones — sin narración, musical. Vertical 1080x1920, 30 fps, 46 s.
Wini atrapa hojas y las tira en la canasta de su color: rojo = do, amarillo = mi, marrón = sol."""
import math, sys
import anim2 as base
import anim3
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, defs, cloud, hills)
import chars

FPS = 30
DUR = 46.0
WX0 = 560
HAND = (WX0 + 134, 1211)
BASKETS = [(320, 1560), (560, 1578), (800, 1560)]
BCOL = ["#E0452F", "#F2C230", "#9A5B2E"]
BNAME = ["rojo", "amarillo", "marrón"]
NIGHT0 = 35.5

# leaf events: color index, fall start, fall end (in hand), toss list [(start, end, basket, wrong)]
LEAVES = [
    dict(c=0, f0=5.0, f1=6.6, start=(300, 780), toss=[(7.4, 8.2, 0, False)]),
    dict(c=1, f0=8.8, f1=10.4, start=(180, 860), toss=[(11.2, 12.0, 1, False)]),
    dict(c=2, f0=12.6, f1=14.2, start=(330, 900), toss=[(15.0, 15.8, 2, False)]),
    dict(c=1, f0=16.4, f1=18.0, start=(240, 760), toss=[(18.8, 19.6, 0, True), (21.8, 22.6, 1, False)]),
]
QUIZ = dict(c=2, f0=23.8, hover=25.2, h1=28.6, drop=(28.8, 29.6), start=(260, 820), at=(560, 1100))
WRONG_T, BACK_T = (19.6, 19.8), (19.8, 20.4)
SWIRL = (30.4, 33.4)


def night(t):
    return seg(t, NIGHT0, NIGHT0 + 3.0)


def dusk(t):
    return seg(t, NIGHT0 - 2.5, NIGHT0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 3.0))


base.night = night
base.dusk = dusk
anim3.autumn = lambda t: 1.0


def sun(t):
    y = lerp(900, 420, seg(t, 0.0, 3.5))
    y = lerp(y, 1300, seg(t, NIGHT0 - 2.5, NIGHT0 + 1.0))
    return (f'<circle cx="870" cy="{y:.1f}" r="230" fill="url(#sunglow)"/>'
            f'<circle cx="870" cy="{y:.1f}" r="95" fill="#FFD25A"/>')


def leaf(x, y, rot, col, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<path d="M0 30 C-40 5 -45 -30 -20 -40 C-8 -45 0 -35 0 -28 C0 -35 8 -45 20 -40 C45 -30 40 5 0 30 Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M0 26 L0 -22" stroke="#00000033" stroke-width="4"/>'
            f'<path d="M0 30 L0 48" stroke="{INK}" stroke-width="5" stroke-linecap="round"/></g>')


def basket_top(i):
    x, y = BASKETS[i]
    return x, y - 55


def arc(p0, p1, k, h=120):
    return lerp(p0[0], p1[0], ease(k)), lerp(p0[1], p1[1], k) - h * math.sin(math.pi * k)


def deliveries(t):
    """how many leaves are inside each basket at time t"""
    n = [0, 0, 0]
    for L in LEAVES:
        for (a, b, bi, wrong) in L["toss"]:
            if t >= b and not wrong:
                n[bi] += 1
    if t >= QUIZ["drop"][1]:
        n[2] += 1
    return n


def flying_leaves(t):
    out = []
    held = None
    for L in LEAVES:
        col = BCOL[L["c"]]
        if t < L["f0"]:
            continue
        if t < L["f1"]:
            k = (t - L["f0"]) / (L["f1"] - L["f0"])
            x = lerp(L["start"][0], HAND[0], ease(k)) + 45 * math.sin(k * math.pi * 2.4)
            y = lerp(L["start"][1], HAND[1], k)
            out.append(leaf(x, y, 40 * math.sin(k * 9), col))
            continue
        pos = None
        for j, (a, b, bi, wrong) in enumerate(L["toss"]):
            prev_end = L["f1"] if j == 0 else (BACK_T[1] if L["toss"][j - 1][3] else L["toss"][j - 1][1])
            if prev_end <= t < a:
                held = col
                pos = "held"
                break
            if a <= t < b:
                k = (t - a) / (b - a)
                bx, by = basket_top(bi)
                x, y = arc(HAND, (bx, by), k)
                out.append(leaf(x, y, 360 * k, col))
                pos = "fly"
                break
            if wrong and b <= t < BACK_T[1]:
                k = clamp((t - BACK_T[0]) / (BACK_T[1] - BACK_T[0]))
                bx, by = basket_top(bi)
                x, y = arc((bx, by), HAND, k, 90)
                out.append(leaf(x, y, -300 * k, col))
                pos = "back"
                break
        if pos is None:
            continue
    # quiz leaf
    q = QUIZ
    col = BCOL[q["c"]]
    if q["f0"] <= t < q["drop"][1]:
        if t < q["hover"]:
            k = (t - q["f0"]) / (q["hover"] - q["f0"])
            x = lerp(q["start"][0], q["at"][0], ease(k)) + 40 * math.sin(k * 7)
            y = lerp(q["start"][1], q["at"][1], ease(k))
            out.append(leaf(x, y, 30 * math.sin(k * 8), col, 1.3))
        elif t < q["drop"][0]:
            x, y = q["at"][0], q["at"][1] + 8 * math.sin(t * 3)
            g = 0.6 + 0.3 * math.sin(t * 5)
            out.append(f'<circle cx="{x}" cy="{y:.1f}" r="110" fill="url(#glow)" opacity="{g:.2f}"/>')
            out.append(leaf(x, y, 6 * math.sin(t * 2), col, 1.5))
        else:
            k = (t - q["drop"][0]) / (q["drop"][1] - q["drop"][0])
            bx, by = basket_top(2)
            x, y = arc(q["at"], (bx, by), k, 60)
            out.append(leaf(x, y, 200 * k, col, lerp(1.5, 1.0, k)))
    return "".join(out), held


def swirl(t):
    a, b = SWIRL
    if not a <= t <= b:
        return ""
    k = (t - a) / (b - a)
    out = []
    for i in range(9):
        bi = i % 3
        bx, by = basket_top(bi)
        ang = i * 2 * math.pi / 9 + k * 2 * math.pi * 1.3
        r = 230 * math.sin(math.pi * k)
        cx, cy = 560 + r * math.cos(ang), 1260 + 0.55 * r * math.sin(ang) - 120 * math.sin(math.pi * k)
        e = math.sin(math.pi * k)
        x, y = lerp(bx, cx, e), lerp(by, cy, e)
        out.append(leaf(x, y, 400 * k + i * 40, BCOL[bi], 0.9))
    return "".join(out)


def baskets(t):
    out = []
    n = deliveries(t)
    for i, (x, y) in enumerate(BASKETS):
        glow = 0.0
        for L in LEAVES:
            for (a, b, bi, wrong) in L["toss"]:
                if bi == i and t >= b and not wrong:
                    glow = max(glow, math.exp(-(t - b) * 1.8))
        if i == 2 and t >= QUIZ["drop"][1]:
            glow = max(glow, math.exp(-(t - QUIZ["drop"][1]) * 1.8))
        # quiz: baskets light one by one
        for j, tq in enumerate((25.6, 26.3, 27.0)):
            if j == i and tq <= t <= 28.6:
                glow = max(glow, 0.45 + 0.15 * math.sin(t * 6))
        if SWIRL[0] - 0.2 <= t <= SWIRL[0] + 0.8:
            glow = max(glow, 0.9)
        shake = 0.0
        if i == 0 and WRONG_T[0] <= t <= WRONG_T[0] + 0.9:
            shake = 8 * math.sin((t - WRONG_T[0]) * 30) * (1 - (t - WRONG_T[0]) / 0.9)
        bounce = 0.0
        if glow > 0.3 and shake == 0:
            bounce = 0
        o = [f'<g transform="translate({x},{y}) rotate({shake:.1f} 0 40)">']
        if glow > 0.05:
            o.append(f'<ellipse cx="0" cy="-10" rx="130" ry="100" fill="url(#glow)" opacity="{glow:.2f}"/>')
        # leaves peeking out
        for k in range(min(n[i] + (1 if SWIRL[1] <= t else 0), 4)):
            o.append(leaf(-40 + k * 28, -62 - (k % 2) * 8, -30 + k * 20, BCOL[i], 0.8))
        o.append(f'<path d="M-85 -55 L85 -55 L65 45 L-65 45 Z" fill="#C8955E" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
        for k in range(-50, 51, 25):
            o.append(f'<path d="M{k} -55 L{k * 0.78:.1f} 45" stroke="#A9774A" stroke-width="4"/>')
        o.append(f'<path d="M-80 -30 L80 -30 M-74 0 L74 0" stroke="#A9774A" stroke-width="4"/>')
        o.append(f'<ellipse cx="0" cy="-55" rx="88" ry="14" fill="#B5814F" stroke="{INK}" stroke-width="6"/>')
        o.append(f'<circle cx="0" cy="-10" r="26" fill="{BCOL[i]}" stroke="{INK}" stroke-width="5"/>')
        o.append(f'<text x="0" y="82" font-family="DejaVu Sans" font-weight="bold" font-size="30" text-anchor="middle" fill="{INK}">{BNAME[i]}</text>')
        o.append('</g>')
        out.append("".join(o))
    return "".join(out)


def wini(t, held):
    x = lerp(1250, WX0, seg(t, 3.0, 5.0))
    walking = 3.0 <= t <= 5.0
    hop = abs(math.sin(t * 7)) * 14 if walking else 0.0
    if 29.7 <= t <= 30.6:
        hop = 55 * math.sin(math.pi * (t - 29.7) / 0.9)
    breathe = 4 * math.sin(t * 2.4)
    # arm up while catching/holding, swing on toss
    arm = 0.0
    for L in LEAVES:
        if L["f1"] - 0.4 <= t <= L["toss"][-1][0] + 0.15:
            arm = 1.0
            for (a, b, bi, wrong) in L["toss"]:
                if a <= t <= a + 0.25:
                    arm = 1 - 0.7 * (t - a) / 0.25
                elif a + 0.25 < t < b and not (wrong and t > b):
                    arm = 0.3
            if L["toss"][0][1] <= t < BACK_T[1] and L["toss"][0][3]:
                arm = 0.3 if t < BACK_T[0] + 0.3 else 1.0
    lx, ly = 0.0, 0.0
    for L in LEAVES:
        if L["f0"] <= t < L["f1"]:
            lx, ly = -10, -14
        for (a, b, bi, wrong) in L["toss"]:
            if a <= t < b + 0.4:
                lx, ly = (bi - 1) * 16, 14
    if 20.6 <= t < 21.8:
        lx, ly = 2, 14
    if QUIZ["f0"] <= t < 25.6:
        lx, ly = -6, -16
    if 25.6 <= t < 28.6:  # looks at the viewer: "¿y tú?"
        lx, ly = 0, 0
    if QUIZ["drop"][0] <= t < QUIZ["drop"][1]:
        lx, ly = 16, 14
    blink = 1.0
    for bt in (2.4, 9.6, 17.0, 23.2, 27.6, 33.0):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    yawn = seg(t, 36.8, 37.2) * (1 - seg(t, 37.9, 38.3))
    sleepy = seg(t, 38.2, 39.4)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    surprise = seg(t, 6.6, 6.8) * (1 - seg(t, 7.2, 7.4)) + seg(t, 19.6, 19.8) * (1 - seg(t, 20.3, 20.6))
    worried = seg(t, 19.8, 20.2) * (1 - seg(t, 21.6, 22.0))
    happy = seg(t, 8.2, 8.6) * (1 - seg(t, NIGHT0 + 1.0, NIGHT0 + 1.5)) * (1 - worried)
    glow = max(seg(t, 20.6, 20.9) * (1 - seg(t, 21.6, 22.2)), seg(t, 29.6, 29.9) * (1 - seg(t, 31.0, 31.8)))
    star_dim = 1 - 0.75 * seg(t, 39.6, 41.0)
    wave = 0.0
    arm_l = 0.0
    if 29.7 <= t <= 31.0 or 15.9 <= t <= 16.3:
        arm_l = 1.0
        wave = 22 * math.sin(t * 9)
    carry = leaf(0, -20, 10, held, 2.0) if held else None
    return chars.wini(x, 1470, 0.48, hop=hop, breathe=breathe, lx=lx, ly=ly, blink=blink, yawn=yawn,
                      happy=happy, worried=worried, surprise=min(1, surprise), glow=glow, star_dim=star_dim,
                      arm_l=arm_l, arm_r=max(arm, arm_l), wave=wave, carry=carry)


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
    k = seg(t, 0.3, 1.0) * (1 - seg(t, 2.8, 3.6))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="520" width="900" height="320" rx="40" fill="#FFFFFF" opacity="0.88"/>'
            f'<text x="540" y="625" font-size="68" fill="{INK}">Hojas rojas, amarillas</text>'
            f'<text x="540" y="710" font-size="68" fill="{INK}">y marrones</text>'
            f'<text x="540" y="795" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    fl, held = flying_leaves(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), base.sky(t), base.stars(t), sun(t), cloud(200 + t * 6, 330, 1.0, 0.9), cloud(-100 + t * 4, 640, 0.7, 0.8),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), anim3.tree(t), wini(t, held), baskets(t), fl, swirl(t), '</g>']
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
