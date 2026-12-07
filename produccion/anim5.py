"""Episodio 5: La bufanda perdida del Abuelo Musgo — vertical 1080x1920, 30 fps, 51 s, con narración."""
import math, sys
import anim2 as base
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, path_keys, defs, cloud, hills, tree)
import chars

FPS = 30
DUR = 51.0
A0, PAUSE = 2.0, 3.0
RAW = [0, 3.239184, 8.228571, 12.277551, 15.516735, 19.800816, 24.32, 28.995918, 31.190204,
       34.429388, 38.060408, 41.848163]
SPLIT = 7
BT = RAW[SPLIT]
B0 = A0 + BT + PAUSE


def vt(s):
    return A0 + s if s < BT - 1e-6 else B0 + (s - BT)


LINES = []
for i in range(11):
    a = vt(RAW[i])
    b = (A0 + BT) if i + 1 == SPLIT else vt(RAW[i + 1])
    LINES.append((a, b))
SPEAK = ["n", "n", "a", "w", "n", "a", "n", "w", "a", "n", "n"]
L = LINES
PAUSE_A, PAUSE_B = A0 + BT, B0
NIGHT0 = L[10][0] - 0.3
FENCE_X, FENCE_Y = 880, 1300
SCARF_HOOK = (880, 1205)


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


def sun(t):
    y = lerp(900, 420, seg(t, 0.0, 3.5))
    y = lerp(y, 1300, seg(t, NIGHT0 - 2.0, NIGHT0 + 1.5))
    return (f'<circle cx="870" cy="{y:.1f}" r="230" fill="url(#sunglow)"/>'
            f'<circle cx="870" cy="{y:.1f}" r="95" fill="#FFD25A"/>')


WX = [(0, 660), (L[4][0] + 0.1, 660), (L[4][0] + 0.9, 850), (L[4][0] + 1.9, 580), (L[4][0] + 2.8, 820),
      (L[4][0] + 3.7, 640), (PAUSE_B + 0.4, 640), (PAUSE_B + 1.6, 790), (PAUSE_B + 2.1, 790),
      (PAUSE_B + 3.5, 670)]
GRAB_T = PAUSE_B + 1.8
GIVE_T = PAUSE_B + 3.7


def moving(t):
    for (t0, v0), (t1, v1) in zip(WX, WX[1:]):
        if t0 <= t <= t1 and abs(v1 - v0) > 1:
            return True, (1 if v1 > v0 else -1), (t1 - t0) < 1.05
    return False, 0, False


def fence(t):
    o = []
    for px in (FENCE_X - 60, FENCE_X + 60):
        o.append(f'<rect x="{px - 10}" y="{FENCE_Y - 150}" width="20" height="150" rx="6" fill="#C89A6A" stroke="{INK}" stroke-width="5"/>')
    for ry in (FENCE_Y - 120, FENCE_Y - 70):
        o.append(f'<rect x="{FENCE_X - 95}" y="{ry}" width="190" height="16" rx="6" fill="#D6A877" stroke="{INK}" stroke-width="5"/>')
    return "".join(o)


def scarf_on_fence(t):
    if t >= GRAB_T:
        return ""
    flutter = math.sin(t * 3.0) * (1 + 0.6 * seg(t, 1.5, 3.0) * (1 - seg(t, 9.0, 10.0)))
    glow = 0.0
    if PAUSE_A <= t <= PAUSE_B + 0.6:
        glow = 0.55 + 0.35 * math.sin((t - PAUSE_A) * 4)
    o = ""
    if glow > 0:
        o += f'<circle cx="{SCARF_HOOK[0]}" cy="{SCARF_HOOK[1] + 50}" r="110" fill="url(#glow)" opacity="{glow:.2f}"/>'
    return o + chars.scarf(SCARF_HOOK[0], SCARF_HOOK[1] - 70, 0.95, 4 * flutter, flutter)


def wind(t):
    k = seg(t, 1.0, 2.0) * (1 - seg(t, 8.5, 10.0))
    if k <= 0:
        return ""
    out = []
    for i in range(7):
        ph = ((t * 0.35) + i / 7) % 1.0
        x = 1150 - ph * 1300
        y = 900 + i * 90 + 40 * math.sin(ph * 9 + i)
        out.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ph * 720:.0f})" opacity="{k:.2f}">'
                   f'<path d="M0 -12 C10 -4 10 6 0 12 C-10 6 -10 -4 0 -12 Z" fill="#7CCB5E" stroke="{INK}" stroke-width="3"/></g>')
        out.append(f'<path d="M{x + 30:.1f} {y - 10:.1f} q40 -12 80 0" stroke="#FFFFFF" stroke-width="5" fill="none" '
                   f'stroke-linecap="round" opacity="{0.6 * k:.2f}"/>')
    return "".join(out)


def wini(t):
    x = path_keys(t, WX)
    mv, dirn, run = moving(t)
    hop = 0.0
    if mv:
        hop = abs(math.sin(t * (11 if run else 7))) * (22 if run else 14)
    if L[9][0] + 0.2 <= t <= L[9][0] + 1.1:
        hop = max(hop, 55 * math.sin(math.pi * (t - L[9][0] - 0.2) / 0.9))
    breathe = 4 * math.sin(t * 2.4)
    deep = seg(t, L[6][0] + 0.2, L[6][0] + 0.8) * (1 - seg(t, L[6][0] + 2.0, L[6][0] + 2.6))
    breathe += 22 * deep
    lx, ly = 0.0, 0.0
    if L[1][0] <= t < L[4][0]:
        lx, ly = -12, -4
    if L[4][0] <= t < L[5][0]:
        lx, ly = 12 * dirn, 14
    if L[5][0] <= t < L[6][0] + 2.0:
        lx, ly = -12, -4
    if L[6][0] + 2.0 <= t < L[6][0] + 3.1:
        lx, ly = -16, 4
    if L[6][0] + 3.1 <= t < GRAB_T:
        lx, ly = 15, -10
    if GRAB_T <= t < GIVE_T + 0.4:
        lx, ly = -12, 0
    blink = 1.0
    for bt in (3.6, 9.4, 14.0, 23.2, 33.0, 41.6):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    if L[6][0] + 0.2 <= t <= L[6][0] + 1.6:  # eyes closed while breathing in
        blink = 0.12
    yawn = seg(t, L[10][0] + 1.1, L[10][0] + 1.5) * (1 - seg(t, L[10][0] + 2.2, L[10][0] + 2.6))
    sleepy = seg(t, L[10][1] - 0.6, L[10][1] + 0.6)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    talk = talking(t, "w")
    worried = seg(t, L[1][0] + 1.0, L[1][0] + 1.6) * (1 - seg(t, L[3][0], L[3][0] + 0.4))
    happy = max(seg(t, L[3][0], L[3][0] + 0.4) * (1 - seg(t, L[4][1], L[4][1] + 0.5)),
                seg(t, PAUSE_B, PAUSE_B + 0.4) * (1 - seg(t, NIGHT0 + 1.0, NIGHT0 + 1.5)))
    surprise = seg(t, PAUSE_A + 2.0, PAUSE_A + 2.3) * (1 - seg(t, PAUSE_B, PAUSE_B + 0.15))
    glow = max(seg(t, PAUSE_B - 0.3, PAUSE_B) * (1 - seg(t, GRAB_T, GRAB_T + 0.6)),
               seg(t, L[9][0], L[9][0] + 0.3) * (1 - seg(t, L[9][1], L[9][1] + 0.6)))
    star_dim = 1 - 0.75 * seg(t, L[10][1] + 0.2, L[10][1] + 1.6)
    arm_up = seg(t, L[3][0], L[3][0] + 0.3) * (1 - seg(t, L[3][1] - 0.4, L[3][1]))
    point = seg(t, PAUSE_B - 0.1, PAUSE_B + 0.2) * (1 - seg(t, PAUSE_B + 1.2, PAUSE_B + 1.5))
    carry_k = seg(t, GRAB_T, GRAB_T + 0.2) * (1 - seg(t, GIVE_T - 0.1, GIVE_T + 0.1))
    carry = None
    if carry_k > 0.05:
        carry = chars.scarf(10, -30, 1.7 * carry_k, 20, math.sin(t * 6))
    wave = 28 * math.sin(t * 8) * (arm_up + seg(t, L[9][0], L[9][0] + 0.3) * (1 - seg(t, L[9][1] - 0.3, L[9][1])))
    arms = max(arm_up, seg(t, L[9][0], L[9][0] + 0.3) * (1 - seg(t, L[9][1] - 0.3, L[9][1])))
    return chars.wini(x, 1470, 0.48, hop=hop, breathe=breathe, lx=lx, ly=ly, blink=blink, talk=talk, yawn=yawn,
                      happy=happy, worried=worried, surprise=surprise, glow=glow, star_dim=star_dim,
                      arm_l=arms, arm_r=max(arms, point, 0.45 * carry_k), wave=wave, carry=carry)


def abuelo(t):
    talk = talking(t, "a")
    sad = seg(t, L[1][0] + 0.5, L[1][0] + 1.2) * (1 - seg(t, L[8][0], L[8][0] + 0.5))
    happy = seg(t, L[8][0], L[8][0] + 0.5) * (1 - seg(t, L[10][1], L[10][1] + 1))
    blink = 1.0
    for bt in (4.4, 12.5, 20.0, 27.8, 38.5):
        if bt <= t <= bt + 0.2:
            blink = 0.1
    sleepy = seg(t, L[10][0] + 1.6, L[10][0] + 3.0)
    look = 0.0
    if L[1][0] <= t <= L[2][0]:
        look = 8 * math.sin((t - L[1][0]) * 2.5)
    bob = 3 * math.sin(t * 1.4)
    has_scarf = t >= GIVE_T + 0.15
    bloom = seg(t, L[9][0] + 0.3, L[9][0] + 1.5)
    return chars.abuelo(280, 1478, 0.9, talk=talk, blink=blink, happy=happy, sad=sad, sleepy=sleepy, bob=bob,
                        has_scarf=has_scarf, bloom=bloom, look=look)


def flying_scarf(t):
    """scarf travelling from Wini's hand to the Abuelo's neck"""
    k = (t - (GIVE_T - 0.1)) / 0.35
    if not 0 <= k <= 1:
        return ""
    x0, y0 = path_keys(t, WX) + 0.48 * 270, 1470 - 0.48 * 360
    x1, y1 = 280 + 0.9 * 165, 1478 - 0.9 * 90
    return chars.scarf(lerp(x0, x1, k), lerp(y0, y1, k) - 40 * math.sin(math.pi * k), 0.8, 20 * (1 - k), 0)


def sparkles(t):
    out = []
    for t0, cx, cy in ((GIVE_T + 0.2, 330, 1300), (L[9][0] + 0.4, 160, 1080)):
        k = (t - t0) / 1.2
        if 0 <= k <= 1:
            for j in range(8):
                ang = j * math.pi / 4
                r = 40 + 130 * k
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
            f'<text x="540" y="625" font-size="72" fill="{INK}">La bufanda perdida</text>'
            f'<text x="540" y="712" font-size="72" fill="{INK}">del Abuelo Musgo</text>'
            f'<text x="540" y="795" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), base.sky(t), base.stars(t), sun(t), cloud(200 + t * 8, 330, 1.0, 0.9), cloud(-100 + t * 6, 640, 0.7, 0.8),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), tree(t), fence(t), scarf_on_fence(t), abuelo(t), wini(t), flying_scarf(t), '</g>', wind(t)]
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.12 * d * (1 - n):.3f}"/>')
    parts += [sparkles(t), fireflies(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    if sys.argv[1] == "lines":
        for (a, b), s in zip(LINES, SPEAK):
            print(f"{a:6.2f} {b:6.2f} {s}")
        print("pause", round(PAUSE_A, 2), round(PAUSE_B, 2), "grab", round(GRAB_T, 2), "give", round(GIVE_T, 2))
    else:
        sys.stdout.write(frame(float(sys.argv[1])))
