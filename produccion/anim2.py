"""Episodio 2: Nubi y la hoja perdida — Short vertical 1080x1920, 30 fps, 52 s.
Los tiempos siguen la narración generada (voz A desde 2.0 s, pausa, voz B desde 24.98 s)."""
import math, sys

W, H = 1080, 1920
FPS = 30
DUR = 52.0
INK = "#1F1A3D"

# narration line spans in final-video time
A0, B0, BT = 2.0, 24.98, 20.37551
RAW = [0, 2.76898, 8.254694, 11.023673, 15.542857, 20.37551, 23.457959, 27.820408,
       29.622857, 32.052245, 35.683265, 39.079184, 42.161633]


def vt(s):
    return A0 + s if s < BT - 1e-6 else B0 + (s - BT)


LINES = [(vt(RAW[i]), vt(RAW[i + 1]) if i + 1 != 5 else A0 + BT) for i in range(12)]
# speakers: n = narrator, w = Wini, u = Nubi
SPEAK = ["n", "n", "w", "u", "n", "w", "n", "w", "u", "n", "n", "n"]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def seg(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, k):
    return a + (b - a) * k


def hex2rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def mix(c1, c2, k):
    a, b = hex2rgb(c1), hex2rgb(c2)
    return "#%02x%02x%02x" % tuple(int(round(lerp(x, y, k))) for x, y in zip(a, b))


def talking(t, who):
    for (a, b), s in zip(LINES, SPEAK):
        if s == who and a + 0.05 <= t <= b - 0.15:
            return 0.35 + 0.65 * abs(math.sin(2 * math.pi * 4.2 * (t - a)))
    return 0.0


def path_keys(t, keys):
    """keys: list of (time, value). Eased interpolation between keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, ease((t - t0) / (t1 - t0)))
    return keys[-1][1]


L = LINES
night = lambda t: seg(t, 43.9, 46.8)
dusk = lambda t: seg(t, 42.0, 44.0) * (1 - seg(t, 45.5, 47.0))

WX = [(0, 360), (L[5][0], 360), (L[5][0] + 1.4, 520), (L[6][0], 520), (L[6][0] + 1.5, 640),
      (L[6][0] + 2.2, 640), (L[6][0] + 3.9, 390), (L[9][1], 390), (L[9][1] + 1.2, 430)]
NX = [(0, 620), (L[5][0], 620), (L[5][0] + 1.6, 640), (L[6][0] + 0.3, 640), (L[6][0] + 1.9, 820),
      (L[6][0] + 2.4, 820), (L[6][0] + 4.1, 560), (L[8][0] + 0.1, 560), (L[8][0] + 1.3, 410),
      (L[9][0] + 0.2, 410), (L[9][0] + 1.8, 580)]
NY = [(0, 1010), (L[6][0] + 0.3, 1010), (L[6][0] + 1.9, 950), (L[6][0] + 4.1, 1040),
      (L[8][0] + 0.1, 1040), (L[8][0] + 1.3, 960), (L[9][0] + 0.2, 960), (L[9][0] + 1.8, 1040)]
LEAF0 = (330, 905)


def walking(t):
    ks = WX
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t <= t1 and abs(v1 - v0) > 1:
            return True
    return False


# ---------- background ----------
def defs():
    return ('<defs>'
            '<radialGradient id="glow"><stop offset="0" stop-color="#FFF6C8" stop-opacity="1"/>'
            '<stop offset="1" stop-color="#FFF6C8" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="sunglow"><stop offset="0" stop-color="#FFE7A0" stop-opacity="0.9"/>'
            '<stop offset="1" stop-color="#FFE7A0" stop-opacity="0"/></radialGradient></defs>')


def sky(t):
    n, d = night(t), dusk(t)
    top = mix(mix("#9FD3EE", "#F2A77E", d), "#1E2A52", n)
    bot = mix(mix("#E4F4FA", "#FBD9A6", d), "#3A4B80", n)
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')


def stars(t):
    n = night(t)
    if n < 0.02:
        return ""
    pts = [(120, 260), (300, 140), (520, 300), (760, 180), (950, 320), (210, 520), (640, 560),
           (880, 640), (420, 720), (980, 860), (90, 860), (560, 900), (760, 420), (330, 980)]
    out = []
    for i, (x, y) in enumerate(pts):
        tw = 0.6 + 0.4 * math.sin(t * 2 + i)
        out.append(f'<circle cx="{x}" cy="{y}" r="{4 + (i % 3) * 2}" fill="#FFF8DC" opacity="{n * tw:.3f}"/>')
    out.append(f'<circle cx="840" cy="300" r="70" fill="#FFF3C4" opacity="{n:.3f}"/>')
    out.append(f'<circle cx="868" cy="282" r="64" fill="#1E2A52" opacity="{n:.3f}"/>')
    return "".join(out)


def sun(t):
    y = lerp(900, 420, seg(t, 0.0, 3.5))
    y = lerp(y, 1300, seg(t, 42.0, 45.5))
    return (f'<circle cx="870" cy="{y:.1f}" r="230" fill="url(#sunglow)"/>'
            f'<circle cx="870" cy="{y:.1f}" r="95" fill="#FFD25A"/>')


def cloud(x, y, s, op=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" opacity="{op:.3f}">'
            f'<ellipse cx="0" cy="0" rx="110" ry="55" fill="#FFFFFF"/>'
            f'<circle cx="-50" cy="-30" r="55" fill="#FFFFFF"/><circle cx="35" cy="-45" r="65" fill="#FFFFFF"/></g>')


def rainbow(t):
    k = seg(t, L[9][0] + 0.3, L[9][0] + 2.6)
    if k <= 0:
        return ""
    fade = 1 - seg(t, 44.0, 46.0)
    cols = ["#FF6B6B", "#FFA24C", "#FFD94C", "#7ED36A", "#5CB8F0", "#9B7BE8"]
    out = []
    for i, c in enumerate(cols):
        r = 470 - i * 30
        circ = math.pi * r
        out.append(f'<path d="M{540 - r} 1230 A{r} {r} 0 0 1 {540 + r} 1230" stroke="{c}" stroke-width="30" '
                   f'fill="none" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ * (1 - k):.1f}" '
                   f'opacity="{0.85 * fade:.2f}"/>')
    return "".join(out)


def hills():
    return (f'<ellipse cx="200" cy="1260" rx="520" ry="220" fill="#A9D08E"/>'
            f'<ellipse cx="900" cy="1250" rx="560" ry="200" fill="#9CC782"/>'
            f'<rect x="0" y="1200" width="{W}" height="{H - 1200}" fill="#8DBF7A"/>'
            f'<ellipse cx="540" cy="1900" rx="900" ry="380" fill="#83B56F"/>')


def tree(t):
    sway = 3 * math.sin(t * 0.9)
    blobs = [(230, 870, 150), (130, 930, 100), (330, 935, 100), (235, 760, 110)]
    o = [f'<path d="M205 1235 L215 960 L250 960 L262 1235 Z" fill="#9B6B45" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>',
         f'<g transform="rotate({sway:.2f} 230 1000)">']
    for x, y, r in blobs:
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="14"/>')
    for x, y, r in blobs:
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#6FAF5A"/>')
    for x, y in ((180, 820), (280, 880), (150, 950), (250, 760)):
        o.append(f'<circle cx="{x}" cy="{y}" r="18" fill="#82C26B"/>')
    o.append('</g>')
    return "".join(o)


def house():
    return ('<g transform="translate(800,1080) scale(0.75)">'
            '<ellipse cx="0" cy="100" rx="200" ry="150" fill="#F2A24E" stroke="#1F1A3D" stroke-width="8"/>'
            '<path d="M-100 -30 Q-120 100 -100 230" stroke="#D9822F" stroke-width="8" fill="none"/>'
            '<path d="M100 -30 Q120 100 100 230" stroke="#D9822F" stroke-width="8" fill="none"/>'
            '<path d="M0 -50 Q10 -90 40 -110" stroke="#5E8F4E" stroke-width="18" fill="none" stroke-linecap="round"/>'
            '<path d="M-45 240 L-45 140 Q0 90 45 140 L45 240 Z" fill="#B07A4F" stroke="#1F1A3D" stroke-width="7"/>'
            '<circle cx="-110" cy="70" r="28" fill="#FFE6A6" stroke="#1F1A3D" stroke-width="6"/></g>')


def garden(t):
    sway = 3 * math.sin(t * 1.7)
    o = ('<ellipse cx="730" cy="1440" rx="150" ry="45" fill="#9A6A43"/>'
         '<ellipse cx="730" cy="1434" rx="138" ry="36" fill="#B07A4F"/>')
    o += f'<path d="M730 1430 Q726 1380 {730 + sway:.1f} 1300" stroke="#4F9A45" stroke-width="12" fill="none" stroke-linecap="round"/>'
    for (dx, dy, s) in ((0, 1300, 1.0), (0, 1360, 0.8)):
        o += (f'<g transform="translate({730 + sway * (1 if dy == 1300 else 0.5):.1f},{dy}) scale({s})">'
              f'<path d="M0 0 C-20 -40 -80 -40 -90 -5 C-60 10 -20 10 0 0 Z" fill="#7CCB5E" stroke="{INK}" stroke-width="5"/>'
              f'<path d="M0 0 C20 -40 80 -40 90 -5 C60 10 20 10 0 0 Z" fill="#7CCB5E" stroke="{INK}" stroke-width="5"/></g>')
    return o


def leaf_shape(x, y, rot, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})">'
            f'<path d="M0 30 C-40 5 -45 -30 -20 -40 C-8 -45 0 -35 0 -28 C0 -35 8 -45 20 -40 C45 -30 40 5 0 30 Z" '
            f'fill="#F2803A" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M0 26 L0 -22" stroke="#C25A1E" stroke-width="4"/>'
            f'<path d="M0 30 L0 48" stroke="{INK}" stroke-width="5" stroke-linecap="round"/></g>')


def leaf(t):
    nx, ny = path_keys(t, NX), path_keys(t, NY)
    k = seg(t, L[8][0] + 1.0, L[8][0] + 1.9)
    x = lerp(LEAF0[0], nx - 95, k)
    y = lerp(LEAF0[1], ny + 20, k) - 30 * math.sin(math.pi * k)
    rot = lerp(-20, 15, k) + (4 * math.sin(t * 1.3) if k < 0.01 else 0)
    glow = seg(t, L[7][0], L[7][0] + 0.4) * (1 - seg(t, L[8][0] + 1.0, L[8][0] + 2.0))
    o = ""
    if glow > 0:
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="90" fill="url(#glow)" opacity="{0.9 * glow:.2f}"/>'
    return o + leaf_shape(x, y, rot, 1.0)


# ---------- characters ----------
def wini(t):
    x = path_keys(t, WX)
    walk = walking(t)
    bounce = abs(math.sin(t * 7)) * 16 if walk else 0
    hop = 0
    if L[9][0] + 1.0 <= t <= L[9][0] + 2.0:
        hop = 45 * math.sin(math.pi * (t - L[9][0] - 1.0))
    breathe = 4 * math.sin(t * 2.4)
    base, s = 1470, 0.48
    nx, ny = path_keys(t, NX), path_keys(t, NY)
    # where to look
    lx, ly = 0.0, 0.0
    if 4.8 <= t <= L[6][0]:
        lx = 10 if nx > x else -10
        ly = -6
    if L[6][0] <= t <= L[6][0] + 2.2:
        lx = 14
    if L[6][0] + 2.2 < t <= L[8][1]:
        lx, ly = -8, -14
    if L[8][1] < t <= 43.5:
        lx = 10 if nx > x else -10
    blink = 1.0
    for bt in (3.4, 9.6, 19.0, 26.8, 38.6, 41.5):
        if bt <= t <= bt + 0.18:
            blink = 0.12
    yawn = seg(t, 45.0, 45.4) * (1 - seg(t, 46.1, 46.5))
    sleepy = seg(t, 46.3, 47.4)
    blink = min(blink, 1 - 0.9 * sleepy, 1 - 0.7 * yawn)
    eye_ry = 70 * max(blink, 0.1)
    pupil_ry = 30 * max(blink, 0.1)
    talk = talking(t, "w")
    worried = seg(t, 9.8, 10.6) * (1 - seg(t, L[8][0], L[8][0] + 0.6))
    happy = seg(t, L[8][0] + 0.4, L[8][0] + 0.9) * (1 - seg(t, 44.5, 45.0))
    star_glow = seg(t, L[7][0] - 0.2, L[7][0] + 0.2) * (1 - seg(t, L[8][1], L[8][1] + 0.8))
    star_fill = mix("#FFFFFF", "#FFF2A8", star_glow)
    star_dim = 1 - 0.75 * seg(t, 47.0, 48.4)
    point = seg(t, L[7][0] - 0.2, L[7][0] + 0.3) * (1 - seg(t, L[8][0] + 1.2, L[8][0] + 2.0))
    wave = 30 * math.sin(t * 8) * seg(t, L[10][0], L[10][0] + 0.4) * (1 - seg(t, L[10][1] - 0.5, L[10][1]))
    gx = f'translate({x - 400 * s:.1f},{base - 690 * s - bounce - hop:.1f}) scale({s})'
    o = [f'<g transform="{gx}">']
    if hop < 5:
        o.append('<ellipse cx="400" cy="705" rx="240" ry="35" fill="#000" opacity="0.12"/>')
    if star_glow > 0.02:
        o.append(f'<circle cx="436" cy="130" r="150" fill="url(#glow)" opacity="{star_glow:.2f}"/>')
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
        if worried > 0.05 and blink > 0.3:
            tilt = 1 if ex == 320 else -1
            o.append(f'<path d="M{ex - 40} {312 + 14 * tilt * worried:.1f} L{ex + 40} {312 - 14 * tilt * worried:.1f}" '
                     f'stroke="{INK}" stroke-width="9" stroke-linecap="round" opacity="{worried:.2f}"/>')
    o.append('<ellipse cx="250" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    o.append('<ellipse cx="550" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    if yawn > 0.05:
        o.append(f'<ellipse cx="400" cy="540" rx="{30 + 15 * yawn:.1f}" ry="{20 + 45 * yawn:.1f}" fill="{INK}"/>')
    elif talk > 0:
        o.append(f'<ellipse cx="400" cy="535" rx="{38 + 8 * talk:.1f}" ry="{8 + 30 * talk:.1f}" fill="{INK}"/>')
        o.append(f'<ellipse cx="400" cy="{540 + 18 * talk:.1f}" rx="{18 * talk:.1f}" ry="{8 * talk:.1f}" fill="#FF6B6B"/>')
    else:
        depth = 548 + 45 * happy - 10 * worried
        o.append(f'<path d="M335 515 Q400 {depth:.1f} 465 515 Z" fill="{INK}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
        if depth > 535:
            o.append('<rect x="380" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
            o.append('<rect x="402" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
    # arms (left arm can point up)
    lax, lay = lerp(130, 160, point), lerp(340, 150, point)
    lqx, lqy = lerp(120, 130, point), lerp(400, 300, point)
    o.append(f'<path d="M175 430 Q{lqx:.1f} {lqy - wave:.1f} {lax:.1f} {lay - wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M625 430 Q680 {400 + wave:.1f} 670 {340 + wave:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


NUBI_BLOBS = [(0, 30, 120, 62, "e"), (-62, 0, 58, 0, "c"), (22, -32, 72, 0, "c"), (88, 8, 50, 0, "c"), (-100, 30, 40, 0, "c")]


def nubi(t):
    x, y = path_keys(t, NX), path_keys(t, NY)
    y += 10 * math.sin(t * 1.6)
    sad = 1 - seg(t, L[8][0] + 0.3, L[8][0] + 1.0)
    rain = seg(t, 5.6, 7.0) * (1 - seg(t, L[9][0], L[9][0] + 1.0))
    sleepy = seg(t, 45.8, 47.0)
    talk = talking(t, "u")
    body = mix("#FFFFFF", "#D3DCEA", 0.8 * sad * seg(t, 5.0, 7.0))
    o = [f'<g transform="translate({x:.1f},{y:.1f})">']
    # rain under her
    if rain > 0.01:
        for i in range(9):
            ph = ((t * 1.3) + i * 0.37) % 1.0
            dx = -100 + (i * 27) % 200
            dy = 90 + ph * 260
            o.append(f'<path d="M{dx} {dy:.1f} q-10 20 0 28 q10 -8 0 -28 Z" fill="#7CC8F2" stroke="{INK}" stroke-width="3" opacity="{rain * (1 - ph):.2f}"/>')
    for bx, by, r, ry, kind in NUBI_BLOBS:
        if kind == "e":
            o.append(f'<ellipse cx="{bx}" cy="{by}" rx="{r}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="12"/>')
        else:
            o.append(f'<circle cx="{bx}" cy="{by}" r="{r}" fill="none" stroke="{INK}" stroke-width="12"/>')
    for bx, by, r, ry, kind in NUBI_BLOBS:
        if kind == "e":
            o.append(f'<ellipse cx="{bx}" cy="{by}" rx="{r}" ry="{ry}" fill="{body}"/>')
        else:
            o.append(f'<circle cx="{bx}" cy="{by}" r="{r}" fill="{body}"/>')
    # face
    eye_ry = 13 * (1 - 0.9 * sleepy)
    for ex in (-28, 28):
        if sleepy > 0.6:
            o.append(f'<path d="M{ex - 12} 12 Q{ex} 20 {ex + 12} 12" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        else:
            o.append(f'<ellipse cx="{ex}" cy="12" rx="10" ry="{eye_ry:.1f}" fill="{INK}"/>')
            o.append(f'<circle cx="{ex + 3}" cy="7" r="3.5" fill="#FFFFFF"/>')
        if sad > 0.05:
            tilt = 1 if ex < 0 else -1
            o.append(f'<path d="M{ex - 14} {-8 + 7 * tilt * sad:.1f} L{ex + 14} {-8 - 7 * tilt * sad:.1f}" stroke="{INK}" stroke-width="5" '
                     f'stroke-linecap="round" opacity="{sad:.2f}"/>')
    o.append('<ellipse cx="-50" cy="34" rx="12" ry="7" fill="#FF9EC0" opacity="0.8"/>')
    o.append('<ellipse cx="50" cy="34" rx="12" ry="7" fill="#FF9EC0" opacity="0.8"/>')
    if talk > 0:
        o.append(f'<ellipse cx="0" cy="40" rx="{12 + 3 * talk:.1f}" ry="{4 + 11 * talk:.1f}" fill="{INK}"/>')
    else:
        curve = lerp(10, -8, sad)  # positive = smile
        o.append(f'<path d="M-16 {40 - curve * 0.3:.1f} Q0 {40 + curve:.1f} 16 {40 - curve * 0.3:.1f}" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    # a tear while sad and early
    tear = seg(t, 13.3, 13.8) * (1 - seg(t, 17.0, 17.6))
    if tear > 0:
        ty = 30 + 25 * ((t - 13.3) % 1.4) / 1.4
        o.append(f'<path d="M36 {ty:.1f} q-5 10 0 14 q5 -4 0 -14 Z" fill="#7CC8F2" opacity="{tear:.2f}"/>')
    o.append('</g>')
    return "".join(o)


def fireflies(t):
    k = seg(t, 44.5, 46.5) * (1 - seg(t, 49.0, 50.5))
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
            f'<text x="540" y="670" font-size="80" fill="{INK}">Nubi y la hoja perdida</text>'
            f'<text x="540" y="745" font-size="44" fill="#7A4FC8">El Valle de Wini</text></g>')


def frame(t):
    n = night(t)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             defs(), sky(t), stars(t), sun(t), cloud(200 + t * 6, 330, 1.0, 0.9), cloud(-100 + t * 4, 640, 0.7, 0.8),
             rainbow(t),
             '<g transform="translate(540,1400) scale(1.3) translate(-540,-1400)">',
             hills(), tree(t), house(), garden(t), leaf(t) if t < L[8][0] + 1.0 else "",
             wini(t), nubi(t), leaf(t) if t >= L[8][0] + 1.0 else "", '</g>']
    if n > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#16224E" opacity="{0.45 * n:.3f}"/>')
    d = dusk(t)
    if d > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#F7A56B" opacity="{0.12 * d * (1 - n):.3f}"/>')
    parts += [fireflies(t), title(t)]
    blk = max(1 - seg(t, 0.0, 0.6), seg(t, 50.0, 51.8))
    if blk > 0:
        parts.append(f'<rect width="{W}" height="{H}" fill="#000" opacity="{blk:.3f}"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    if sys.argv[1] == "lines":
        for (a, b), s in zip(LINES, SPEAK):
            print(f"{a:6.2f} {b:6.2f} {s}")
    else:
        sys.stdout.write(frame(float(sys.argv[1])))
