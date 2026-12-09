"""Episodio 7: Wini no quiere dormir — sin narración. Interior de la casa-calabaza. 1080x1920, 30 fps, 48 s.
Rutina en 4 tarjetas: dientes, pijama, cuento, luz baja. Chispa guía cada paso."""
import math, sys
from anim2 import (W, H, INK, clamp, ease, seg, lerp, mix, path_keys, defs)
import chars

FPS = 30
DUR = 48.0
CARDS = [(205, 500), (375, 500), (205, 690), (375, 690)]
TICK_T = [17.6, 23.6, 32.6, 39.0]
CARD_ON = [11.0, 17.8, 23.8, 32.8]
LIGHTS_OFF = 34.2
BED_X, BED_BASE = 800, 1392


def room(t):
    o = [f'<rect width="{W}" height="{H}" fill="#F6C27A"/>']
    for x in range(-60, 1200, 180):
        o.append(f'<path d="M{x} 0 Q{x + 60} 760 {x} 1520" stroke="#E9A85E" stroke-width="22" fill="none" opacity="0.7"/>')
    o.append(f'<rect x="0" y="1500" width="{W}" height="{H - 1500}" fill="#C8955E"/>')
    for y in (1580, 1680, 1800):
        o.append(f'<path d="M0 {y} L{W} {y}" stroke="#A9774A" stroke-width="5"/>')
    o.append(f'<path d="M0 1500 L{W} 1500" stroke="{INK}" stroke-width="6"/>')
    o.append('<ellipse cx="540" cy="1660" rx="390" ry="95" fill="#B9A3F0" stroke="#1F1A3D" stroke-width="5"/>')
    o.append('<ellipse cx="540" cy="1660" rx="300" ry="62" fill="none" stroke="#9B7BE8" stroke-width="8"/>')
    return "".join(o)


def window(t):
    d = seg(t, 2.0, 9.0)
    top = mix("#F2A77E", "#1E2A52", d)
    bot = mix("#FBD9A6", "#3A4B80", d)
    o = [f'<defs><linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
         f'<stop offset="1" stop-color="{bot}"/></linearGradient><clipPath id="wc"><circle cx="780" cy="560" r="165"/></clipPath></defs>',
         '<circle cx="780" cy="560" r="185" fill="#B07A4F" stroke="#1F1A3D" stroke-width="8"/>',
         '<circle cx="780" cy="560" r="165" fill="url(#win)" stroke="#1F1A3D" stroke-width="6"/>',
         '<g clip-path="url(#wc)">']
    for i, (x, y) in enumerate(((700, 470), (860, 450), (740, 640), (880, 600), (650, 560), (820, 690))):
        tw = 0.6 + 0.4 * math.sin(t * 2 + i)
        o.append(f'<circle cx="{x}" cy="{y}" r="{4 + i % 3}" fill="#FFF8DC" opacity="{d * tw:.2f}"/>')
    o.append(f'<circle cx="830" cy="500" r="48" fill="#FFF3C4" opacity="{d:.2f}"/>')
    o.append(f'<circle cx="850" cy="488" r="44" fill="{top}" opacity="{d:.2f}"/>')
    o.append(f'<ellipse cx="780" cy="720" rx="200" ry="60" fill="#3E6B4A" opacity="0.9"/>')
    o.append('</g>')
    o.append(f'<path d="M780 395 L780 725 M615 560 L945 560" stroke="#B07A4F" stroke-width="10"/>')
    return "".join(o)


def icon(i, x, y):
    if i == 0:  # toothbrush
        return (f'<rect x="{x - 55}" y="{y - 8}" width="90" height="16" rx="8" fill="#5CB8F0" stroke="{INK}" stroke-width="4" transform="rotate(-30 {x} {y})"/>'
                f'<rect x="{x + 22}" y="{y - 22}" width="30" height="16" rx="4" fill="#FFFFFF" stroke="{INK}" stroke-width="4" transform="rotate(-30 {x} {y})"/>')
    if i == 1:  # pajama shirt
        return (f'<path d="M{x - 40} {y - 40} L{x - 15} {y - 50} Q{x} {y - 38} {x + 15} {y - 50} L{x + 40} {y - 40} L{x + 55} {y - 10} '
                f'L{x + 32} {y - 2} L{x + 32} {y + 45} L{x - 32} {y + 45} L{x - 32} {y - 2} L{x - 55} {y - 10} Z" '
                f'fill="#8FC9F2" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
                f'<circle cx="{x - 10}" cy="{y + 10}" r="5" fill="#FFF3A0"/><circle cx="{x + 14}" cy="{y - 15}" r="4" fill="#FFF3A0"/>')
    if i == 2:  # book
        return (f'<path d="M{x} {y - 30} Q{x - 30} {y - 42} {x - 55} {y - 32} L{x - 55} {y + 38} Q{x - 30} {y + 28} {x} {y + 40} Z" fill="#FFFFFF" stroke="{INK}" stroke-width="4"/>'
                f'<path d="M{x} {y - 30} Q{x + 30} {y - 42} {x + 55} {y - 32} L{x + 55} {y + 38} Q{x + 30} {y + 28} {x} {y + 40} Z" fill="#FFFFFF" stroke="{INK}" stroke-width="4"/>'
                f'<path d="M{x - 42} {y - 12} L{x - 12} {y - 8} M{x - 42} {y + 6} L{x - 12} {y + 10} M{x + 12} {y - 8} L{x + 42} {y - 12}" stroke="#9B7BE8" stroke-width="4"/>')
    return (f'<circle cx="{x}" cy="{y}" r="38" fill="#FFF3C4" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="{x + 18}" cy="{y - 12}" r="34" fill="#2B3A67"/>'
            f'<path d="M{x + 20} {y + 22} l4 -9 l4 9 l9 1 l-7 6 l2 9 l-8 -5 l-8 5 l2 -9 l-7 -6 Z" fill="#FFF3A0"/>')


def board(t):
    o = [f'<rect x="110" y="390" width="360" height="410" rx="22" fill="#D8B48A" stroke="{INK}" stroke-width="7"/>']
    for i, (x, y) in enumerate(CARDS):
        on = seg(t, CARD_ON[i], CARD_ON[i] + 0.4)
        done = seg(t, TICK_T[i], TICK_T[i] + 0.3)
        active = on * (1 - done)
        if active > 0.02:
            o.append(f'<rect x="{x - 95}" y="{y - 100}" width="190" height="200" rx="26" fill="url(#glow)" opacity="{0.8 * active:.2f}"/>')
        o.append(f'<rect x="{x - 72}" y="{y - 80}" width="144" height="160" rx="16" fill="{mix("#FFFFFF", "#FFF6C8", active)}" stroke="{INK}" stroke-width="5"/>')
        o.append(icon(i, x, y - 5))
        if done > 0:
            o.append(f'<circle cx="{x + 52}" cy="{y + 58}" r="{26 * done:.1f}" fill="#4FBF6A" stroke="{INK}" stroke-width="4"/>')
            o.append(f'<path d="M{x + 40} {y + 58} L{x + 49} {y + 68} L{x + 66} {y + 46}" stroke="#FFFFFF" stroke-width="7" fill="none" '
                     f'stroke-linecap="round" stroke-linejoin="round" opacity="{done:.2f}"/>')
    return "".join(o)


def sink(t):
    o = [f'<path d="M230 1500 L250 1320 L330 1320 L350 1500 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="6"/>',
         f'<path d="M150 1250 Q290 1350 430 1250 L430 1230 L150 1230 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>',
         f'<path d="M290 1230 L290 1180 Q290 1160 315 1160 L340 1160" stroke="#B9B9C9" stroke-width="16" fill="none" stroke-linecap="round"/>']
    if 12.8 <= t <= 13.6 or 16.8 <= t <= 17.4:
        o.append('<path d="M338 1170 L338 1240" stroke="#7CC8F2" stroke-width="8" stroke-linecap="round" opacity="0.8"/>')
    return "".join(o)


def lamp(t):
    on = 1 - seg(t, LIGHTS_OFF, LIGHTS_OFF + 0.4)
    o = []
    if on > 0.02:
        o.append(f'<circle cx="540" cy="880" r="560" fill="url(#glow)" opacity="{0.5 * on:.2f}"/>')
    o.append(f'<path d="M540 0 L540 760" stroke="{INK}" stroke-width="6"/>')
    o.append(f'<path d="M470 840 L610 840 L575 760 L505 760 Z" fill="{mix("#C9B27E", "#FFE9A8", on)}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    o.append(f'<circle cx="540" cy="850" r="16" fill="{mix("#8C8C8C", "#FFF6C8", on)}" stroke="{INK}" stroke-width="4"/>')
    return "".join(o)


def bed_back(t):
    return (f'<rect x="610" y="1140" width="40" height="360" rx="12" fill="#B07A4F" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M650 1180 Q820 1100 990 1180 L990 1300 L650 1300 Z" fill="#C8955E" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="640" y="1300" width="400" height="120" rx="20" fill="#FFFFFF" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="700" cy="1290" rx="70" ry="38" fill="#FFF3F8" stroke="{INK}" stroke-width="5"/>')


def blanket(t):
    up = seg(t, 35.8, 36.8)
    top = lerp(1405, 1355, up)
    o = [f'<path d="M640 {top:.1f} Q820 {top - 30:.1f} 1050 {top:.1f} L1050 1490 L640 1490 Z" fill="#8FC9F2" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>']
    for x, y in ((700, 1440), (790, 1415), (880, 1450), (960, 1420), (1010, 1465)):
        if y > top + 10:
            o.append(f'<path d="M{x} {y - 10} l4 8 l9 1 l-7 6 l2 9 l-8 -5 l-8 5 l2 -9 l-7 -6 l9 -1 Z" fill="#FFF3A0"/>')
    o.append(f'<rect x="1030" y="1140" width="40" height="360" rx="12" fill="#B07A4F" stroke="{INK}" stroke-width="6"/>')
    return "".join(o)


WINI_X = [(0, -250), (3.0, -250), (4.0, 420), (5.0, 560), (6.0, 400), (7.0, 560), (8.0, 400), (9.0, 500),
          (12.0, 500), (12.6, 430), (17.6, 430), (18.2, 500), (24.0, 500), (25.2, BED_X)]
WINI_Y = [(0, 1560), (24.0, 1560), (25.2, BED_BASE)]


def nightcap(k):
    """drawn in Wini local coords; k = 0..1 scale-in"""
    if k <= 0.01:
        return None
    return (f'<g transform="translate(400,250) scale({k:.3f}) translate(-400,-250)">'
            f'<path d="M200 300 Q230 200 340 180 Q300 140 230 150 Q150 165 120 250 L110 330 Q160 300 200 300 Z" '
            f'fill="#5CB8F0" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
            f'<path d="M190 290 Q400 200 610 290 Q610 250 590 235 Q400 160 210 235 Q190 250 190 290 Z" fill="#8FC9F2" stroke="{INK}" stroke-width="10"/>'
            f'<circle cx="105" cy="335" r="34" fill="#FFFFFF" stroke="{INK}" stroke-width="8"/>'
            f'<circle cx="250" cy="200" r="9" fill="#FFF3A0"/><circle cx="180" cy="240" r="7" fill="#FFF3A0"/></g>')


def toothbrush(t):
    if not 13.2 <= t <= 17.4:
        return None
    k = seg(t, 13.2, 13.5) * (1 - seg(t, 17.0, 17.4))
    dx = 40 * math.sin((t - 13.2) * 14)
    o = (f'<g opacity="{k:.2f}"><rect x="{430 + dx:.1f}" y="525" width="220" height="30" rx="14" fill="#5CB8F0" stroke="{INK}" stroke-width="7"/>'
         f'<rect x="{385 + dx:.1f}" y="505" width="60" height="30" rx="6" fill="#FFFFFF" stroke="{INK}" stroke-width="6"/>')
    for i in range(5):
        ph = ((t * 1.7) + i * 0.21) % 1
        o += f'<circle cx="{360 + i * 40 + 20 * math.sin(i + t * 3):.1f}" cy="{570 - ph * 120:.1f}" r="{10 + 6 * (i % 2)}" fill="#FFFFFF" stroke="#9EDBF7" stroke-width="3" opacity="{(1 - ph) * k:.2f}"/>'
    return o + '</g>'


def book(t):
    k = seg(t, 25.4, 25.9) * (1 - seg(t, 32.8, 33.4))
    if k <= 0:
        return ""
    flip = None
    for tf in (27.9, 29.9):
        if tf <= t <= tf + 0.5:
            flip = (t - tf) / 0.5
    o = [f'<g transform="translate({BED_X},1370) scale({k:.3f})">',
         f'<path d="M0 -40 Q-45 -55 -85 -42 L-85 40 Q-45 28 0 42 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="5"/>',
         f'<path d="M0 -40 Q45 -55 85 -42 L85 40 Q45 28 0 42 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="5"/>',
         f'<path d="M-90 -40 L-90 46 L90 46 L90 -40" stroke="#E0452F" stroke-width="8" fill="none"/>']
    if flip is not None:
        w = 85 * math.cos(math.pi * flip)
        o.append(f'<path d="M0 -40 Q{w / 2:.1f} -55 {w:.1f} -42 L{w:.1f} 40 Q{w / 2:.1f} 28 0 42 Z" fill="#F4F0FF" stroke="{INK}" stroke-width="4"/>')
    o.append('</g>')
    return "".join(o)


def dream(t):
    k = seg(t, 26.0, 26.6) * (1 - seg(t, 32.4, 33.0))
    if k <= 0:
        return ""
    cx, cy = 450, 960
    o = [f'<g opacity="{k:.2f}">',
         f'<circle cx="{cx}" cy="{cy}" r="150" fill="#FFFFFF" stroke="{INK}" stroke-width="6"/>',
         f'<circle cx="{cx + 170}" cy="{cy + 150}" r="22" fill="#FFFFFF" stroke="{INK}" stroke-width="5"/>',
         f'<circle cx="{cx + 230}" cy="{cy + 190}" r="12" fill="#FFFFFF" stroke="{INK}" stroke-width="4"/>']
    if t < 28.1:  # the seed sprout (ep 1)
        o.append(f'<ellipse cx="{cx}" cy="{cy + 70}" rx="90" ry="25" fill="#B07A4F"/>'
                 f'<path d="M{cx} {cy + 65} Q{cx - 4} {cy + 10} {cx} {cy - 40}" stroke="#4F9A45" stroke-width="12" fill="none" stroke-linecap="round"/>'
                 f'<path d="M{cx} {cy - 40} C{cx - 20} {cy - 80} {cx - 80} {cy - 80} {cx - 90} {cy - 45} C{cx - 60} {cy - 30} {cx - 20} {cy - 30} {cx} {cy - 40} Z" fill="#7CCB5E" stroke="{INK}" stroke-width="5"/>'
                 f'<path d="M{cx} {cy - 40} C{cx + 20} {cy - 80} {cx + 80} {cy - 80} {cx + 90} {cy - 45} C{cx + 60} {cy - 30} {cx + 20} {cy - 30} {cx} {cy - 40} Z" fill="#7CCB5E" stroke="{INK}" stroke-width="5"/>')
    elif t < 30.1:  # Nubi with a rainbow (ep 2)
        for i, c in enumerate(("#FF6B6B", "#FFD94C", "#5CB8F0")):
            r = 110 - i * 18
            o.append(f'<path d="M{cx - r} {cy + 30} A{r} {r} 0 0 1 {cx + r} {cy + 30}" stroke="{c}" stroke-width="16" fill="none"/>')
        o.append(f'<ellipse cx="{cx}" cy="{cy + 40}" rx="70" ry="38" fill="#FFFFFF" stroke="{INK}" stroke-width="6"/>'
                 f'<circle cx="{cx - 18}" cy="{cy + 36}" r="6" fill="{INK}"/><circle cx="{cx + 18}" cy="{cy + 36}" r="6" fill="{INK}"/>'
                 f'<path d="M{cx - 10} {cy + 52} Q{cx} {cy + 60} {cx + 10} {cy + 52}" stroke="{INK}" stroke-width="4" fill="none"/>')
    else:  # musical stones (ep 4)
        for i, c in enumerate(("#FF6B6B", "#FFA24C", "#FFD94C", "#7ED36A", "#5CB8F0")):
            o.append(f'<ellipse cx="{cx - 100 + i * 50}" cy="{cy + 30 - (i % 2) * 12}" rx="24" ry="12" fill="{c}" stroke="{INK}" stroke-width="4"/>')
        o.append(f'<path d="M{cx + 10} {cy - 70} L{cx + 10} {cy - 20} M{cx + 10} {cy - 70} L{cx + 40} {cy - 60}" stroke="{INK}" stroke-width="6" fill="none"/>'
                 f'<ellipse cx="{cx}" cy="{cy - 18}" rx="14" ry="10" fill="{INK}"/>')
    o.append('</g>')
    return "".join(o)


def wini(t):
    x = path_keys(t, WINI_X)
    by = path_keys(t, WINI_Y)
    moving = any(t0 <= t <= t1 and abs(v1 - v0) > 1 for (t0, v0), (t1, v1) in zip(WINI_X, WINI_X[1:]))
    hop = abs(math.sin(t * 8)) * 40 if (4.0 <= t <= 9.0) else (abs(math.sin(t * 7)) * 14 if moving else 0)
    if 24.0 <= t <= 25.2:
        hop = 120 * math.sin(math.pi * (t - 24.0) / 1.2)
    spin = 1.0
    if 18.6 <= t <= 20.0:
        spin = math.cos((t - 18.6) / 1.4 * 4 * math.pi)
    breathe = 4 * math.sin(t * 2.4)
    lx, ly = 0, 0
    if 9.0 <= t < 12.0:
        lx, ly = 14, -16  # looks at window / Chispa
    if 24.0 <= t < 26.0 or 32.6 <= t < 34.5:
        lx, ly = -10, -6
    if 26.0 <= t < 32.6:
        lx, ly = -6, -18  # looks up at the story bubble
    blink = 1.0
    for bt in (2.6, 7.4, 15.0, 21.0, 28.8):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    yawn = max(seg(t, 22.0, 22.3) * (1 - seg(t, 22.9, 23.2)), seg(t, 34.6, 35.0) * (1 - seg(t, 35.7, 36.1)))
    sleepy = seg(t, 33.0, 36.5) * 0.5 + seg(t, 36.6, 37.6) * 0.5
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    happy = seg(t, 3.5, 4.0) * (1 - seg(t, 36.0, 37.0))
    glow = seg(t, 9.2, 9.5) * (1 - seg(t, 10.8, 11.4))
    star_dim = 1 - 0.75 * seg(t, 38.6, 40.4)
    arms = seg(t, 4.0, 4.3) * (1 - seg(t, 8.6, 9.0))
    wave = 25 * math.sin(t * 10) * arms
    brush_arm = seg(t, 13.0, 13.3) * (1 - seg(t, 17.2, 17.5))
    cap = nightcap(seg(t, 19.6, 20.0))
    s = 0.6
    g = chars.wini(0, 0, s, hop=0, breathe=breathe, lx=lx, ly=ly, blink=blink, yawn=yawn, happy=happy,
                   glow=glow, star_dim=star_dim, arm_l=arms, arm_r=max(arms, 0.55 * brush_arm), wave=wave,
                   hat=cap, front=toothbrush(t))
    sparkle = ""
    if 18.6 <= t <= 20.2:
        k = (t - 18.6) / 1.6
        for j in range(8):
            ang = j * math.pi / 4 + k * 3
            r = 150 + 60 * k
            px, py = x + r * math.cos(ang), by - 250 + 0.8 * r * math.sin(ang)
            sparkle += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="10" fill="#FFF3A0" opacity="{1 - k:.2f}"/>'
    return (f'<g transform="translate({x:.1f},{by - hop:.1f}) scale({spin:.3f},1)">{g}</g>' + sparkle)


def chispa(t):
    keys = [(9.4, 780, 560), (11.0, 205, 420), (12.2, 300, 1100), (17.0, 330, 1100), (17.8, 375, 420),
            (19.0, 700, 1000), (23.0, 700, 1000), (23.8, 205, 610), (25.0, 985, 1100), (32.4, 985, 1100),
            (32.8, 375, 610), (33.8, 560, 1150), (34.4, 560, 1150), (35.4, 985, 1160), (40.5, 985, 1160),
            (42.5, 780, 560), (43.5, 900, 300)]
    if t < keys[0][0] or t > keys[-1][0]:
        return ""
    x, y = path_keys(t, [(a, b) for a, b, c in keys]), path_keys(t, [(a, c) for a, b, c in keys])
    y += 10 * math.sin(t * 4)
    return chars.chispa(x, y, t, sleepy=seg(t, 38, 40) * 0.6)


def zzz(t):
    out = []
    for i in range(3):
        t0 = 38.0 + i * 1.3
        k = ((t - t0) % 3.9) / 3.9 if t >= t0 else -1
        if 0 <= k <= 1 and t < DUR - 2.5:
            out.append(f'<text x="{BED_X + 40 + 60 * k:.1f}" y="{1100 - 220 * k:.1f}" font-family="DejaVu Sans" font-weight="bold" '
                       f'font-size="{50 + 30 * k:.0f}" fill="#FFFFFF" opacity="{(1 - k) * 0.9:.2f}">Z</text>')
    return "".join(out)


def title(t):
    k = seg(t, 0.3, 1.0) * (1 - seg(t, 2.6, 3.4))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="880" width="900" height="230" rx="40" fill="#FFFFFF" opacity="0.9"/>'
            f'<text x="540" y="990" font-size="76" fill="{INK}">Wini no quiere dormir</text>'
            f'<text x="540" y="1065" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    dark = 0.12 * seg(t, 2.0, 9.0) + 0.45 * seg(t, LIGHTS_OFF, LIGHTS_OFF + 0.5)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), '<g transform="translate(540,1300) scale(1.15) translate(-540,-1300)">',
             room(t), board(t), sink(t), lamp(t), bed_back(t), wini(t), blanket(t), book(t)]
    parts.append(f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="#16224E" opacity="{dark:.3f}"/>')
    parts += [window(t), dream(t), chispa(t), zzz(t), '</g>', title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, DUR - 2.0, DUR - 0.2))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    sys.stdout.write(frame(float(sys.argv[1])))
