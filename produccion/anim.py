"""Wini y la semilla — Short vertical 1080x1920, 30 fps. Dibuja cada cuadro en SVG."""
import math, sys

W, H = 1080, 1920
FPS = 30
DUR = 51.0
INK = "#1F1A3D"


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def seg(t, a, b):
    """0..1 progress of t between a and b, eased."""
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, k):
    return a + (b - a) * k


def hex2rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def mix(c1, c2, k):
    a, b = hex2rgb(c1), hex2rgb(c2)
    return "#%02x%02x%02x" % tuple(int(round(lerp(x, y, k))) for x, y in zip(a, b))


# ---------- timeline ----------
DAYS = [(29.0, 32.6), (32.6, 36.2), (36.2, 39.8)]


def night_amount(t):
    n = 0.0
    for a, b in DAYS:
        # quick night dip in the first 40% of each day
        mid = a + 0.7
        if a <= t <= a + 1.4:
            n = max(n, 1 - abs(t - mid) / 0.7)
    # final dusk
    n = max(n, seg(t, 43.5, 47.5))
    return clamp(n)


def dusk_amount(t):
    return seg(t, 42.5, 45.5) * (1 - seg(t, 46.5, 48.0))


# ---------- pieces ----------
def sky(t):
    n = night_amount(t)
    d = dusk_amount(t)
    top = mix(mix("#9FD3EE", "#F2A77E", d), "#1E2A52", n)
    bot = mix(mix("#E4F4FA", "#FBD9A6", d), "#3A4B80", n)
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
            f'<radialGradient id="glow"><stop offset="0" stop-color="#FFF6C8" stop-opacity="1"/>'
            f'<stop offset="1" stop-color="#FFF6C8" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="sunglow"><stop offset="0" stop-color="#FFE7A0" stop-opacity="0.9"/>'
            f'<stop offset="1" stop-color="#FFE7A0" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="lila"><stop offset="0" stop-color="#E9D8FF" stop-opacity="0.9"/>'
            f'<stop offset="1" stop-color="#E9D8FF" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')


def stars(t):
    n = night_amount(t)
    if n < 0.02:
        return ""
    pts = [(120, 260), (300, 140), (520, 300), (760, 180), (950, 320), (210, 520), (640, 560),
           (880, 640), (420, 720), (980, 860), (90, 860), (560, 900), (760, 420), (330, 980)]
    out = []
    for i, (x, y) in enumerate(pts):
        tw = 0.6 + 0.4 * math.sin(t * 2 + i)
        out.append(f'<circle cx="{x}" cy="{y}" r="{4 + (i % 3) * 2}" fill="#FFF8DC" opacity="{n * tw:.3f}"/>')
    # moon
    out.append(f'<circle cx="840" cy="300" r="70" fill="#FFF3C4" opacity="{n:.3f}"/>')
    out.append(f'<circle cx="868" cy="282" r="64" fill="#1E2A52" opacity="{n:.3f}"/>')
    return "".join(out)


def sun(t):
    k = seg(t, 0.3, 4.5)
    y = lerp(1250, 430, k)
    sink = 0.0
    for a, b in DAYS:
        if a <= t <= a + 1.4:
            sink = max(sink, 1 - abs(t - (a + 0.7)) / 0.7)
    sink = max(sink, seg(t, 42.5, 46.0))
    y = lerp(y, 1300, ease(sink))
    shine = 1 + 0.25 * seg(t, 23.0, 25.0) * (1 - seg(t, 27.0, 29.0))
    r = 95
    return (f'<circle cx="860" cy="{y:.1f}" r="{230 * shine:.1f}" fill="url(#sunglow)"/>'
            f'<circle cx="860" cy="{y:.1f}" r="{r}" fill="#FFD25A"/>')


def cloud(x, y, s, op=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" opacity="{op:.3f}">'
            f'<ellipse cx="0" cy="0" rx="110" ry="55" fill="#FFFFFF"/>'
            f'<circle cx="-50" cy="-30" r="55" fill="#FFFFFF"/><circle cx="35" cy="-45" r="65" fill="#FFFFFF"/>'
            f'</g>')


def clouds(t):
    out = cloud(200 + t * 6, 330, 1.0, 0.9) + cloud(-100 + t * 4, 640, 0.7, 0.8)
    # the cloud that uncovers the sun (scene 22-26)
    cx = lerp(860, 1290, seg(t, 21.5, 25.0)) if t >= 17 else 1400
    if t >= 17:
        cy = 430
        out += cloud(cx, cy + 20, 1.3, 1.0)
    return out


def hills():
    return (f'<ellipse cx="200" cy="1260" rx="520" ry="220" fill="#A9D08E"/>'
            f'<ellipse cx="900" cy="1250" rx="560" ry="200" fill="#9CC782"/>'
            f'<rect x="0" y="1200" width="{W}" height="{H - 1200}" fill="#8DBF7A"/>'
            f'<ellipse cx="540" cy="1900" rx="900" ry="380" fill="#83B56F"/>')


def house():
    # pumpkin house, background right
    return ('<g transform="translate(800,1080) scale(0.75)">'
            '<ellipse cx="0" cy="100" rx="200" ry="150" fill="#F2A24E" stroke="#1F1A3D" stroke-width="8"/>'
            '<path d="M-100 -30 Q-120 100 -100 230" stroke="#D9822F" stroke-width="8" fill="none"/>'
            '<path d="M100 -30 Q120 100 100 230" stroke="#D9822F" stroke-width="8" fill="none"/>'
            '<path d="M0 -50 Q10 -90 40 -110" stroke="#5E8F4E" stroke-width="18" fill="none" stroke-linecap="round"/>'
            '<path d="M-45 240 L-45 140 Q0 90 45 140 L45 240 Z" fill="#B07A4F" stroke="#1F1A3D" stroke-width="7"/>'
            '<circle cx="-110" cy="70" r="28" fill="#FFE6A6" stroke="#1F1A3D" stroke-width="6"/>'
            '</g>')


def soil(t):
    mound = seg(t, 13.6, 14.6)
    out = ('<ellipse cx="600" cy="1440" rx="230" ry="62" fill="#9A6A43"/>'
           '<ellipse cx="600" cy="1432" rx="215" ry="50" fill="#B07A4F"/>')
    # fence posts
    for x in (350, 850):
        out += f'<rect x="{x - 9}" y="1360" width="18" height="90" rx="6" fill="#C89A6A" stroke="{INK}" stroke-width="4"/>'
    if mound > 0:
        out += f'<ellipse cx="730" cy="1420" rx="{60 * mound:.1f}" ry="{18 * mound:.1f}" fill="#8A5A36"/>'
    wet = seg(t, 18.5, 21.5) * (1 - seg(t, 27, 29))
    if wet > 0:
        out += f'<ellipse cx="730" cy="1425" rx="95" ry="22" fill="#6E4428" opacity="{0.6 * wet:.2f}"/>'
    return out


def seed(t):
    if t < 9.0 or t > 14.6:
        return ""
    appear = seg(t, 9.0, 9.8)
    sink = seg(t, 13.6, 14.5)
    y = 1395 + 30 * sink
    op = appear * (1 - sink)
    glow = 0.8 * seg(t, 9.0, 9.8) * (1 - seg(t, 11.5, 12.5))
    return (f'<circle cx="730" cy="{y:.1f}" r="70" fill="url(#glow)" opacity="{glow:.2f}"/>'
            f'<ellipse cx="730" cy="{y:.1f}" rx="22" ry="16" fill="#7A4A2A" stroke="{INK}" stroke-width="5" opacity="{op:.2f}"/>'
            f'<path d="M722 {y - 6:.1f} Q730 {y - 12:.1f} 738 {y - 6:.1f}" stroke="#B98252" stroke-width="3" fill="none" opacity="{op:.2f}"/>')


def sprout(t):
    g = seg(t, 38.4, 40.6)
    if g <= 0:
        return ""
    sway = 4 * math.sin(t * 2.2) * seg(t, 40.6, 41.5)
    h = 120 * g
    top = 1415 - h
    leaf = seg(t, 39.4, 41.0)
    out = (f'<path d="M730 1418 Q{726 + sway:.1f} {1415 - h / 2:.1f} {730 + sway:.1f} {top:.1f}" '
           f'stroke="#4F9A45" stroke-width="12" fill="none" stroke-linecap="round"/>')
    if leaf > 0:
        out += (f'<g transform="translate({730 + sway:.1f},{top:.1f}) scale({leaf:.3f})">'
                f'<path d="M0 0 C-20 -40 -80 -40 -90 -5 C-60 10 -20 10 0 0 Z" fill="#7CCB5E" stroke="{INK}" stroke-width="5"/>'
                f'<path d="M0 0 C20 -40 80 -40 90 -5 C60 10 20 10 0 0 Z" fill="#7CCB5E" stroke="{INK}" stroke-width="5"/>'
                f'</g>')
    glow = 0.7 * seg(t, 38.8, 39.6) * (1 - seg(t, 41.5, 43))
    if glow > 0:
        out = f'<circle cx="730" cy="{top:.1f}" r="160" fill="url(#glow)" opacity="{glow:.2f}"/>' + out
    return out


def can(t):
    if t < 17.0 or t > 22.6:
        return ""
    k = seg(t, 17.0, 17.8) * (1 - seg(t, 21.8, 22.6))
    tilt = 30 * seg(t, 17.6, 18.3) * (1 - seg(t, 21.3, 21.9))
    out = (f'<g transform="translate(640,1270) rotate({tilt:.1f}) scale({k:.3f})">'
           f'<rect x="-55" y="-45" width="110" height="90" rx="22" fill="#5FB37A" stroke="{INK}" stroke-width="6"/>'
           f'<path d="M50 -10 L120 -50" stroke="#5FB37A" stroke-width="20" stroke-linecap="round"/>'
           f'<path d="M50 -10 L120 -50" stroke="{INK}" stroke-width="4" fill="none" opacity="0.4"/>'
           f'<path d="M-40 -45 Q0 -95 40 -45" stroke="{INK}" stroke-width="8" fill="none"/>'
           f'</g>')
    # drops
    if 18.3 <= t <= 21.4:
        for i in range(6):
            ph = ((t - 18.3) * 1.6 + i / 6) % 1.0
            x = 740 + (i % 3) * 12
            y = lerp(1292, 1415, ph)
            out += f'<ellipse cx="{x}" cy="{y:.1f}" rx="9" ry="13" fill="#6CC6F0" stroke="{INK}" stroke-width="3"/>'
    return out


def wini(t):
    if t < 5.0:
        return ""
    # position
    x = lerp(1260, 400, seg(t, 5.0, 9.0))
    x = lerp(x, 470, seg(t, 12.6, 13.4))
    walking = 5.0 <= t <= 9.0
    bounce = abs(math.sin(t * 7)) * 18 if walking else 0
    jump = 0
    if 39.4 <= t <= 41.2:
        jump = 60 * math.sin(math.pi * clamp((t - 39.4) / 0.9)) + 40 * math.sin(math.pi * clamp((t - 40.3) / 0.9))
    breathe = 4 * math.sin(t * 2.4)
    base = 1470
    s = 0.48
    # eyes
    look = 0.0
    if 9.2 <= t <= 13.6:
        look = 8 * seg(t, 9.2, 9.6)
    blink = 1.0
    for bt in (3.0, 7.5, 15.2, 16.4, 24.0, 33.5, 42.0):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    sleepy = seg(t, 46.4, 47.6)
    blink = min(blink, 1 - 0.9 * sleepy)
    # mouth: yawn around 45.4-46.6
    yawn = seg(t, 45.2, 45.6) * (1 - seg(t, 46.3, 46.7))
    blink = min(blink, 1 - 0.75 * yawn)
    happy = seg(t, 39.4, 39.8) * (1 - seg(t, 43, 44))
    eye_ry = 70 * max(blink, 0.1)
    pupil_ry = 30 * max(blink, 0.1)
    # antenna glow
    glow = max(seg(t, 9.8, 10.3) * (1 - seg(t, 12, 12.8)),
               seg(t, 38.8, 39.4) * (1 - seg(t, 43.0, 44.0)))
    star_fill = mix("#FFFFFF", "#FFF2A8", glow)
    star_dim = 1 - 0.75 * seg(t, 47.0, 48.4)
    # body color darkens slightly at night handled by overlay
    gx = f'translate({x - 400 * s:.1f},{base - 690 * s - bounce - jump + breathe * 0.2:.1f}) scale({s})'
    o = [f'<g transform="{gx}">']
    o.append('<ellipse cx="400" cy="705" rx="240" ry="35" fill="#000" opacity="0.12"/>' if jump < 5 else '')
    if glow > 0.02:
        o.append(f'<circle cx="436" cy="130" r="150" fill="url(#glow)" opacity="{glow:.2f}"/>')
    o.append(f'<path d="M400 230 C400 190 410 160 430 140" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M436 92 L448 118 L476 121 L455 140 L461 168 L436 154 L411 168 L417 140 L396 121 L424 118 Z" '
             f'fill="{star_fill}" stroke="{INK}" stroke-width="8" stroke-linejoin="round" opacity="{star_dim:.2f}"/>')
    # feet
    o.append(f'<ellipse cx="320" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="480" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="400" cy="{440 - breathe:.1f}" rx="{230 + breathe * 0.5:.1f}" ry="215" fill="#F28C38" stroke="{INK}" stroke-width="12"/>')
    for ex in (320, 480):
        o.append(f'<ellipse cx="{ex}" cy="400" rx="62" ry="{eye_ry:.1f}" fill="#FFFFFF" stroke="{INK}" stroke-width="10"/>')
        if blink > 0.3:
            py = 412 + (12 if 13.4 <= t <= 17 or 29 <= t <= 39 else 0)
            o.append(f'<ellipse cx="{ex + 12 + look:.1f}" cy="{py}" rx="30" ry="{pupil_ry:.1f}" fill="{INK}"/>')
            o.append(f'<circle cx="{ex + 24 + look:.1f}" cy="{py - 14}" r="10" fill="#FFFFFF"/>')
        else:
            o.append(f'<path d="M{ex - 45} 405 Q{ex} 425 {ex + 45} 405" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    o.append('<ellipse cx="250" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    o.append('<ellipse cx="550" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    if yawn > 0.05:
        o.append(f'<ellipse cx="400" cy="540" rx="{30 + 15 * yawn:.1f}" ry="{20 + 45 * yawn:.1f}" fill="{INK}"/>')
    else:
        depth = 560 + 40 * happy
        o.append(f'<path d="M330 515 Q400 {depth:.1f} 470 515 Z" fill="{INK}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
        o.append('<rect x="380" y="516" width="18" height="18" rx="4" fill="#FFFFFF"/>')
        o.append('<rect x="402" y="516" width="18" height="18" rx="4" fill="#FFFFFF"/>')
    # arms
    wave = 0
    if 39.4 <= t <= 42:
        wave = 35 * math.sin(t * 9)
    o.append(f'<path d="M175 430 Q120 {400 - wave:.1f} 130 {340 - wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M625 430 Q680 {400 + wave:.1f} 670 {340 + wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


def pipa(t):
    if t < 26.0:
        return ""
    x = lerp(-180, 250, seg(t, 26.0, 29.0))
    y = 1520
    s = 0.85
    sleepy = seg(t, 46.4, 47.6)
    eye = 14 * (1 - 0.85 * sleepy)
    o = [f'<g transform="translate({x:.1f},{y}) scale({s})">']
    o.append('<ellipse cx="0" cy="40" rx="130" ry="18" fill="#000" opacity="0.12"/>')
    # body
    o.append(f'<path d="M-120 35 Q-130 -10 -95 -20 L60 -20 Q120 -20 125 35 Z" fill="#C9A7F0" stroke="{INK}" stroke-width="7"/>')
    # head + stalks
    o.append(f'<path d="M85 -15 Q85 -70 110 -90" stroke="{INK}" stroke-width="7" fill="none"/>')
    o.append(f'<path d="M65 -15 Q60 -70 75 -95" stroke="{INK}" stroke-width="7" fill="none"/>')
    o.append(f'<circle cx="110" cy="-95" r="9" fill="{INK}"/><circle cx="75" cy="-100" r="9" fill="{INK}"/>')
    o.append(f'<circle cx="95" cy="5" r="{eye:.1f}" fill="{INK}"/>')
    o.append(f'<circle cx="95" cy="5" r="24" fill="none" stroke="{INK}" stroke-width="5"/>')
    o.append(f'<path d="M80 22 Q95 32 110 22" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    o.append('<ellipse cx="112" cy="20" rx="10" ry="6" fill="#FF8FB8" opacity="0.7"/>')
    # shell
    o.append(f'<circle cx="-20" cy="-55" r="80" fill="#F4E4C1" stroke="{INK}" stroke-width="7"/>')
    o.append(f'<path d="M-20 -55 m0 -10 a10 10 0 1 1 -10 10 a22 22 0 1 1 22 22 a36 36 0 1 1 -36 -36 a52 52 0 1 1 52 52" '
             f'stroke="#C49A6C" stroke-width="7" fill="none"/>')
    o.append('</g>')
    return "".join(o)


DIGITS = {
    1: "M-20 -50 L10 -70 L10 70",
    2: "M-40 -40 Q-35 -75 0 -75 Q40 -75 40 -40 Q40 -10 -40 70 L45 70",
    3: "M-40 -55 Q0 -90 35 -55 Q55 -25 5 -5 Q60 10 40 50 Q10 90 -40 60",
}


def numbers(t):
    out = []
    xs = {1: 300, 2: 540, 3: 780}
    for i, (a, b) in enumerate(DAYS, start=1):
        st = a + 1.8
        k = seg(t, st, st + 0.9)
        if k <= 0:
            continue
        fade = 1 - seg(t, 47.0, 48.6)
        pop = 1 + 0.25 * math.sin(math.pi * clamp((t - st) / 0.6)) if t < st + 0.6 else 1
        x, y = xs[i], 1740
        out.append(f'<circle cx="{x}" cy="{y}" r="{110 * pop:.1f}" fill="url(#lila)" opacity="{0.8 * fade:.2f}"/>')
        out.append(f'<path d="{DIGITS[i]}" transform="translate({x},{y}) scale({pop:.3f})" stroke="#FFFFFF" '
                   f'stroke-width="26" fill="none" stroke-linecap="round" stroke-linejoin="round" '
                   f'stroke-dasharray="400" stroke-dashoffset="{400 * (1 - k):.1f}" opacity="{fade:.2f}"/>')
        out.append(f'<path d="{DIGITS[i]}" transform="translate({x},{y}) scale({pop:.3f})" stroke="#9B6BE0" '
                   f'stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round" '
                   f'stroke-dasharray="400" stroke-dashoffset="{400 * (1 - k):.1f}" opacity="{fade:.2f}"/>')
    return "".join(out)


def fireflies(t):
    k = seg(t, 44.0, 46.0) * (1 - seg(t, 48.2, 49.5))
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
    k = seg(t, 0.8, 1.8) * (1 - seg(t, 4.0, 5.0))
    if k <= 0:
        return ""
    return (f'<g opacity="{k:.2f}" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">'
            f'<rect x="90" y="700" width="900" height="230" rx="40" fill="#FFFFFF" opacity="0.85"/>'
            f'<text x="540" y="810" font-size="92" fill="{INK}">Wini y la semilla</text>'
            f'<text x="540" y="885" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night_amount(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             sky(t), stars(t), sun(t), clouds(t),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), house(), soil(t), seed(t), sprout(t), pipa(t), wini(t), can(t), '</g>']
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk_amount(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.12 * d * (1 - n):.3f}"/>')
    parts += [numbers(t), fireflies(t), title(t)]
    fade_in = 1 - seg(t, 0.0, 0.8)
    fade_out = seg(t, 48.4, 50.2)
    blk = max(fade_in, fade_out)
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    t = float(sys.argv[1])
    sys.stdout.write(frame(t))
