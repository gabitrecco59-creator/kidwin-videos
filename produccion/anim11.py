"""Episodio 11: La ardilla que guardaba nueces — sin narración. 1080x1920, 30 fps, 44 s.
Ardi junta 5 bellotas (contamos 1-5), Wini y Pipa llegan con hambre, Ardi piensa y comparte."""
import math, sys
import anim2 as base
import anim3
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, path_keys, defs, cloud, hills)
import chars

FPS = 30
DUR = 44.0
FALL_T = [4.0, 6.2, 8.4, 10.6, 12.8]
LAND_X = [180, 250, 140, 230, 300]
PILE = (290, 1478)
HOME_X = 385
ARRIVE = 18.0
THINK = (21.0, 24.0)
GIVE = [(24.4, "w"), (26.4, "p")]
MUNCH = (28.4, 31.6)
NIGHT0 = 35.5
WINI_X, PIPA_X = 650, 845


def night(t):
    return seg(t, NIGHT0, NIGHT0 + 3.0)


def dusk(t):
    return seg(t, NIGHT0 - 2.0, NIGHT0) * (1 - seg(t, NIGHT0 + 1.5, NIGHT0 + 3.0))


base.night = night
base.dusk = dusk
anim3.autumn = lambda t: 1.0


def sun(t):
    y = lerp(900, 420, seg(t, 0.0, 3.5))
    y = lerp(y, 1300, seg(t, NIGHT0 - 2.0, NIGHT0 + 1.5))
    return (f'<circle cx="870" cy="{y:.1f}" r="230" fill="url(#sunglow)"/>'
            f'<circle cx="870" cy="{y:.1f}" r="95" fill="#FFD25A"/>')


def pile_count(t):
    n = sum(1 for ft in FALL_T if t >= ft + 2.0)
    n -= sum(1 for gt, who in GIVE if t >= gt)
    return n


def pile(t):
    n = pile_count(t)
    spots = [(-30, 0), (30, 0), (0, -2), (-15, -34), (15, -34)]
    o = []
    for i in range(n):
        dx, dy = spots[i]
        o.append(chars.acorn(PILE[0] + dx, PILE[1] - 18 + dy, 1.2, (i * 37) % 30 - 15))
    return "".join(o)


def squirrel_x(t):
    keys = [(0, HOME_X)]
    for i, ft in enumerate(FALL_T):
        keys += [(ft + 0.4, HOME_X), (ft + 1.2, LAND_X[i]), (ft + 1.4, LAND_X[i]), (ft + 2.0, HOME_X)]
    keys += [(GIVE[0][0] - 0.6, HOME_X), (GIVE[0][0], WINI_X - 140), (GIVE[0][0] + 0.6, HOME_X),
             (GIVE[1][0] - 0.6, HOME_X), (GIVE[1][0], WINI_X - 110), (GIVE[1][0] + 0.7, HOME_X + 40)]
    return path_keys(t, keys)


def falling_acorns(t):
    o = []
    for i, ft in enumerate(FALL_T):
        if ft <= t < ft + 1.2:
            k = (t - ft) / 1.2
            x = LAND_X[i] + 10 * math.sin(k * 8)
            y = lerp(880, PILE[1] - 18, k * k)
            o.append(chars.acorn(x, y, 1.2, 200 * k))
        elif ft + 1.2 <= t < ft + 1.4:
            o.append(chars.acorn(LAND_X[i], PILE[1] - 18, 1.2, 0))
    # sharing: acorn hops from Ardi's hands to Wini / Pipa
    for gt, who in GIVE:
        k = (t - (gt - 0.1)) / 0.5
        if 0 <= k <= 1:
            sx = squirrel_x(t) + 40
            tx, ty = (WINI_X + 134, 1300) if who == "w" else (PIPA_X - 115, 1440)
            o.append(chars.acorn(lerp(sx, tx, k), lerp(1410, ty, k) - 80 * math.sin(math.pi * k), 1.2, 300 * k))
    # Pipa's acorn rests in front of her until eaten
    if GIVE[1][0] + 0.4 <= t < MUNCH[1]:
        s = 1.2 * (1 - 0.6 * seg(t, MUNCH[0], MUNCH[1]))
        o.append(chars.acorn(PIPA_X - 115, 1440, s, 0))
    return "".join(o)


def carrying(t):
    """is Ardi carrying an acorn back to the pile, or one to give?"""
    for i, ft in enumerate(FALL_T):
        if ft + 1.4 <= t < ft + 2.0:
            return True
    for gt, who in GIVE:
        if gt - 0.6 <= t < gt - 0.1:
            return True
    if MUNCH[0] <= t < MUNCH[1]:
        return True
    return False


def ardi(t):
    x = squirrel_x(t)
    keys = [(0, HOME_X)]
    moving = False
    for dt in (0.05,):
        moving = abs(squirrel_x(t + dt) - x) > 1
    face = 1
    if squirrel_x(t + 0.05) < x - 1:
        face = -1
    hop = abs(math.sin(t * 12)) * 22 if moving else 0.0
    happy = max(seg(t, 14.6, 15.2) * (1 - seg(t, ARRIVE + 0.5, ARRIVE + 1.0)), seg(t, GIVE[0][0], GIVE[0][0] + 0.4) * (1 - seg(t, NIGHT0 + 2, NIGHT0 + 3)))
    hug = seg(t, 15.0, 15.4) * (1 - seg(t, ARRIVE + 2.0, ARRIVE + 2.6))
    think = seg(t, THINK[0], THINK[0] + 0.4) * (1 - seg(t, THINK[1] - 0.2, THINK[1]))
    chew = 0.0
    if MUNCH[0] <= t <= MUNCH[1]:
        chew = abs(math.sin((t - MUNCH[0]) * 9))
    blink = 1.0
    for bt in (3.2, 9.4, 16.2, 22.4, 33.0):
        if bt <= t <= bt + 0.18:
            blink = 0.1
    sleepy = seg(t, NIGHT0 + 2.0, NIGHT0 + 3.0)
    carry = chars.acorn(0, 0, 1.0) if carrying(t) else None
    if THINK[0] <= t <= THINK[1]:
        face = 1 if int((t - THINK[0]) / 0.75) % 2 == 0 else -1  # looks at the pile, then at Wini
    return chars.squirrel(x, PILE[1] + 8, 0.95, face=face, blink=blink, happy=happy, think=think, chew=chew,
                          sleepy=sleepy, hop=hop, tail_swish=t * 4 if (15 <= t <= 17.5 or MUNCH[0] <= t <= MUNCH[1]) else t * 1.2,
                          hug=hug, carry=carry)


def wini(t):
    x = path_keys(t, [(0, 1300), (ARRIVE - 2.0, 1300), (ARRIVE, WINI_X)])
    walking = ARRIVE - 2.0 <= t <= ARRIVE
    hop = abs(math.sin(t * 7)) * 14 if walking else 0.0
    if GIVE[0][0] + 0.4 <= t <= GIVE[0][0] + 1.2:
        hop = 40 * math.sin(math.pi * (t - GIVE[0][0] - 0.4) / 0.8)
    lx, ly = -14, 6
    if THINK[0] <= t <= THINK[1]:
        lx, ly = 0, 0  # looks at the viewer
    blink = 1.0
    for bt in (19.6, 27.6, 33.4):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    yawn = seg(t, NIGHT0 + 1.0, NIGHT0 + 1.4) * (1 - seg(t, NIGHT0 + 2.1, NIGHT0 + 2.5))
    sleepy = seg(t, NIGHT0 + 2.4, NIGHT0 + 3.4)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    worried = seg(t, ARRIVE + 0.6, ARRIVE + 1.0) * (1 - seg(t, GIVE[0][0], GIVE[0][0] + 0.3))
    happy = seg(t, GIVE[0][0] + 0.3, GIVE[0][0] + 0.6) * (1 - seg(t, NIGHT0 + 0.8, NIGHT0 + 1.2))
    talk = abs(math.sin((t - MUNCH[0]) * 9)) * 0.7 if MUNCH[0] <= t <= MUNCH[1] else 0.0
    has = GIVE[0][0] + 0.4 <= t < MUNCH[1] - 0.4
    carry = chars.acorn(0, -10, 2.4 * (1 - 0.6 * seg(t, MUNCH[0], MUNCH[1]))) if has else None
    star_dim = 1 - 0.75 * seg(t, NIGHT0 + 3.0, NIGHT0 + 4.4)
    rumble = ""
    if ARRIVE + 0.8 <= t <= ARRIVE + 2.6:  # tummy rumble lines
        k = (t - ARRIVE - 0.8) / 1.8
        rumble = "".join(f'<path d="M{170 - j * 25} {520 + j * 30} q-20 10 -40 0" stroke="{INK}" stroke-width="8" fill="none" '
                         f'stroke-linecap="round" opacity="{0.8 * math.sin(math.pi * k):.2f}"/>' for j in range(3))
    return chars.wini(x, 1470, 0.48, hop=hop, breathe=4 * math.sin(t * 2.4), lx=lx, ly=ly, blink=blink, yawn=yawn,
                      talk=talk, happy=happy, worried=worried, star_dim=star_dim, arm_r=0.55 if has else 0.0,
                      carry=carry, front=rumble or None)


def pipa(t):
    x = path_keys(t, [(0, 1400), (ARRIVE - 1.5, 1400), (ARRIVE + 1.2, PIPA_X)])
    s = 0.85
    sleepy = seg(t, NIGHT0 + 2.2, NIGHT0 + 3.4)
    eye = 14 * (1 - 0.85 * sleepy)
    chew = abs(math.sin((t - MUNCH[0]) * 8)) if MUNCH[0] <= t <= MUNCH[1] else 0.0
    o = [f'<g transform="translate({x:.1f},1470) scale({-s},{s})">',
         '<ellipse cx="0" cy="40" rx="130" ry="18" fill="#000" opacity="0.12"/>',
         f'<path d="M-120 35 Q-130 -10 -95 -20 L60 -20 Q120 -20 125 35 Z" fill="#C9A7F0" stroke="{INK}" stroke-width="7"/>',
         f'<path d="M85 -15 Q85 -70 110 -90" stroke="{INK}" stroke-width="7" fill="none"/>',
         f'<path d="M65 -15 Q60 -70 75 -95" stroke="{INK}" stroke-width="7" fill="none"/>',
         f'<circle cx="110" cy="-95" r="9" fill="{INK}"/><circle cx="75" cy="-100" r="9" fill="{INK}"/>',
         f'<circle cx="95" cy="5" r="{eye:.1f}" fill="{INK}"/>',
         f'<circle cx="95" cy="5" r="24" fill="none" stroke="{INK}" stroke-width="5"/>']
    if chew > 0:
        o.append(f'<ellipse cx="96" cy="28" rx="{7 + 2 * chew:.1f}" ry="{2 + 6 * chew:.1f}" fill="{INK}"/>')
    else:
        o.append(f'<path d="M80 22 Q95 32 110 22" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    o += ['<ellipse cx="112" cy="20" rx="10" ry="6" fill="#FF8FB8" opacity="0.7"/>',
          f'<circle cx="-20" cy="-55" r="80" fill="#F4E4C1" stroke="{INK}" stroke-width="7"/>',
          f'<path d="M-20 -55 m0 -10 a10 10 0 1 1 -10 10 a22 22 0 1 1 22 22 a36 36 0 1 1 -36 -36 a52 52 0 1 1 52 52" '
          f'stroke="#C49A6C" stroke-width="7" fill="none"/>', '</g>']
    return "".join(o)


def think_bubble(t):
    k = seg(t, THINK[0], THINK[0] + 0.4) * (1 - seg(t, THINK[1] - 0.3, THINK[1]))
    if k <= 0:
        return ""
    x, y = HOME_X - 40, 1150
    return (f'<g opacity="{k:.2f}"><circle cx="{x - 50}" cy="{y + 120}" r="12" fill="#FFFFFF" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="{x - 25}" cy="{y + 80}" r="18" fill="#FFFFFF" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="{x + 40}" cy="{y}" rx="95" ry="70" fill="#FFFFFF" stroke="{INK}" stroke-width="5"/>'
            + chars.acorn(x + 5, y + 5, 1.0, -10) + f'<path d="M{x + 40} {y + 5} l20 0 m-10 -10 l0 20" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
            + f'<path d="M{x + 75} {y - 20} q14 -10 10 -22 m0 0 q-4 -12 -16 -8" stroke="{INK}" stroke-width="0"/>'
            + f'<circle cx="{x + 90}" cy="{y + 5}" r="22" fill="#F28C38" stroke="{INK}" stroke-width="4"/></g>')


def hearts(t):
    out = []
    for i, (hx, t0) in enumerate(((HOME_X + 40, 28.6), (WINI_X, 29.2), (PIPA_X - 60, 29.8), (HOME_X + 60, 31.0), (WINI_X + 30, 31.6))):
        k = (t - t0) / 2.2
        if 0 <= k <= 1:
            x, y = hx + 20 * math.sin(k * 6), 1240 - 220 * k
            out.append(f'<path d="M{x:.1f} {y + 18:.1f} C{x - 30:.1f} {y - 2:.1f} {x - 20:.1f} {y - 26:.1f} {x:.1f} {y - 10:.1f} '
                       f'C{x + 20:.1f} {y - 26:.1f} {x + 30:.1f} {y - 2:.1f} {x:.1f} {y + 18:.1f} Z" fill="#FF8FB8" stroke="{INK}" '
                       f'stroke-width="3" opacity="{1 - k:.2f}"/>')
    return "".join(out)


def numbers(t):
    out = []
    fade = 1 - seg(t, ARRIVE - 0.5, ARRIVE + 0.3)
    for i in range(5):
        st = FALL_T[i] + 2.0
        k = seg(t, st, st + 0.6)
        if k <= 0 or fade <= 0:
            continue
        pop = 1 + 0.3 * math.sin(math.pi * clamp((t - st) / 0.6)) if t < st + 0.6 else 1
        x, y = 160 + i * 190, 1800
        sc = 0.7 * pop
        out.append(f'<circle cx="{x}" cy="{y}" r="{85 * pop:.1f}" fill="url(#lila3)" opacity="{0.8 * fade:.2f}"/>')
        for col, w in (("#FFFFFF", 26), ("#9B6BE0", 14)):
            out.append(f'<path d="{anim3.DIGITS[i + 1]}" transform="translate({x},{y}) scale({sc:.3f})" stroke="{col}" '
                       f'stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" '
                       f'stroke-dasharray="420" stroke-dashoffset="{420 * (1 - k):.1f}" opacity="{fade:.2f}"/>')
    return "".join(out)


def title(t):
    k = seg(t, 0.3, 1.0) * (1 - seg(t, 2.6, 3.4))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="520" width="900" height="320" rx="40" fill="#FFFFFF" opacity="0.88"/>'
            f'<text x="540" y="625" font-size="72" fill="{INK}">La ardilla que</text>'
            f'<text x="540" y="712" font-size="72" fill="{INK}">guardaba nueces</text>'
            f'<text x="540" y="795" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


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


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), '<defs><radialGradient id="lila3"><stop offset="0" stop-color="#E9D8FF" stop-opacity="0.95"/>'
             '<stop offset="1" stop-color="#E9D8FF" stop-opacity="0"/></radialGradient></defs>',
             base.sky(t), base.stars(t), sun(t), cloud(200 + t * 6, 330, 1.0, 0.9), cloud(-100 + t * 4, 640, 0.7, 0.8),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), anim3.tree(t), pile(t), pipa(t), wini(t), ardi(t), falling_acorns(t), think_bubble(t), hearts(t), '</g>']
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.12 * d * (1 - n):.3f}"/>')
    parts += [numbers(t), fireflies(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    sys.stdout.write(frame(float(sys.argv[1])))
