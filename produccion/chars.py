"""Personajes reutilizables de El Valle de Wini (dibujo SVG paramétrico)."""
import math

INK = "#1F1A3D"


def mixc(c1, c2, k):
    a = [int(c1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(c2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))


def wini(x, base_y, s=0.48, hop=0.0, breathe=0.0, lx=0.0, ly=0.0, blink=1.0, talk=0.0, yawn=0.0,
         happy=0.0, worried=0.0, surprise=0.0, glow=0.0, star_dim=1.0, arm_l=0.0, arm_r=0.0, wave=0.0,
         squash=0.0, carry=None, hat=None, front=None):
    """arm_l / arm_r: 0 = down, 1 = raised. carry: svg snippet drawn at the right hand (local coords)."""
    eye_ry, pupil_ry = 70 * max(blink, 0.1), 30 * max(blink, 0.1)
    big = 1 + 0.15 * surprise
    sx, sy = 1 + squash, 1 - squash
    o = [f'<g transform="translate({x:.1f},{base_y - hop:.1f}) scale({s * sx:.4f},{s * sy:.4f}) translate(-400,-690)">']
    if hop < 5:
        o.append('<ellipse cx="400" cy="705" rx="240" ry="35" fill="#000" opacity="0.12"/>')
    if glow > 0.02:
        o.append(f'<circle cx="436" cy="130" r="150" fill="url(#glow)" opacity="{glow:.2f}"/>')
    star_fill = mixc("#FFFFFF", "#FFF2A8", min(1, glow))
    o.append(f'<path d="M400 230 C400 190 410 160 430 140" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M436 92 L448 118 L476 121 L455 140 L461 168 L436 154 L411 168 L417 140 L396 121 L424 118 Z" '
             f'fill="{star_fill}" stroke="{INK}" stroke-width="8" stroke-linejoin="round" opacity="{star_dim:.2f}"/>')
    o.append(f'<ellipse cx="320" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="480" cy="660" rx="60" ry="32" fill="#E07A28" stroke="{INK}" stroke-width="10"/>')
    o.append(f'<ellipse cx="400" cy="{440 - breathe:.1f}" rx="{230 + breathe * 0.5:.1f}" ry="{215 + breathe * 0.3:.1f}" fill="#F28C38" stroke="{INK}" stroke-width="12"/>')
    if hat:
        o.append(hat)
    for ex in (320, 480):
        o.append(f'<ellipse cx="{ex}" cy="400" rx="{62 * big:.1f}" ry="{eye_ry * big:.1f}" fill="#FFFFFF" stroke="{INK}" stroke-width="10"/>')
        if blink > 0.3:
            pr = 1 - 0.2 * surprise
            o.append(f'<ellipse cx="{ex + 10 + lx:.1f}" cy="{410 + ly:.1f}" rx="{30 * pr:.1f}" ry="{pupil_ry * pr:.1f}" fill="{INK}"/>')
            o.append(f'<circle cx="{ex + 22 + lx:.1f}" cy="{396 + ly:.1f}" r="10" fill="#FFFFFF"/>')
        else:
            o.append(f'<path d="M{ex - 45} 405 Q{ex} 425 {ex + 45} 405" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>')
        if worried > 0.05 and blink > 0.3:
            tilt = 1 if ex == 320 else -1
            o.append(f'<path d="M{ex - 40} {312 + 14 * tilt * worried:.1f} L{ex + 40} {312 - 14 * tilt * worried:.1f}" '
                     f'stroke="{INK}" stroke-width="9" stroke-linecap="round" opacity="{min(1, worried):.2f}"/>')
    o.append('<ellipse cx="250" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    o.append('<ellipse cx="550" cy="500" rx="30" ry="18" fill="#FF6FA0" opacity="0.6"/>')
    if yawn > 0.05:
        o.append(f'<ellipse cx="400" cy="540" rx="{30 + 15 * yawn:.1f}" ry="{20 + 45 * yawn:.1f}" fill="{INK}"/>')
    elif talk > 0:
        o.append(f'<ellipse cx="400" cy="535" rx="{38 + 8 * talk:.1f}" ry="{8 + 30 * talk:.1f}" fill="{INK}"/>')
        o.append(f'<ellipse cx="400" cy="{540 + 18 * talk:.1f}" rx="{18 * talk:.1f}" ry="{8 * talk:.1f}" fill="#FF6B6B"/>')
    elif surprise > 0.1:
        o.append(f'<ellipse cx="400" cy="540" rx="{26 * surprise:.1f}" ry="{32 * surprise:.1f}" fill="{INK}"/>')
    else:
        depth = 548 + 44 * happy - 10 * worried
        o.append(f'<path d="M335 515 Q400 {depth:.1f} 465 515 Z" fill="{INK}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
        if depth > 535:
            o.append('<rect x="380" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
            o.append('<rect x="402" y="516" width="18" height="16" rx="4" fill="#FFFFFF"/>')
    lyy = 340 - 190 * arm_l - wave
    o.append(f'<path d="M175 430 Q{120 - 10 * arm_l:.1f} {400 - 100 * arm_l - wave:.1f} {130 - 10 * arm_l:.1f} {lyy:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    ryy = 340 - 190 * arm_r + wave
    o.append(f'<path d="M625 430 Q{680 + 10 * arm_r:.1f} {400 - 100 * arm_r + wave:.1f} {670 + 10 * arm_r:.1f} {ryy:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    if carry:
        o.append(f'<g transform="translate({670 + 10 * arm_r:.1f},{ryy:.1f})">{carry}</g>')
    if front:
        o.append(front)
    o.append('</g>')
    return "".join(o)


def chispa(x, y, t, sleepy=0.0, glow=1.0):
    flap = abs(math.sin(t * 22))
    tw = (0.75 + 0.25 * math.sin(t * 6)) * glow
    e = 4.5 * (1 - 0.8 * sleepy)
    return (f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle cx="0" cy="18" r="80" fill="url(#glow)" opacity="{tw:.2f}"/>'
            f'<ellipse cx="-14" cy="-18" rx="{16 * (0.5 + 0.5 * flap):.1f}" ry="22" fill="#E8F6FF" stroke="{INK}" stroke-width="3" opacity="0.85" transform="rotate(-25 -14 -18)"/>'
            f'<ellipse cx="14" cy="-18" rx="{16 * (0.5 + 0.5 * flap):.1f}" ry="22" fill="#E8F6FF" stroke="{INK}" stroke-width="3" opacity="0.85" transform="rotate(25 14 -18)"/>'
            f'<ellipse cx="0" cy="22" rx="17" ry="20" fill="#FFE45C" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="0" cy="-6" r="19" fill="#4A3B6B" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="-7" cy="-8" r="{e:.1f}" fill="#FFFFFF"/><circle cx="7" cy="-8" r="{e:.1f}" fill="#FFFFFF"/>'
            f'<path d="M-6 2 Q0 7 6 2" stroke="#FFFFFF" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
            f'<path d="M-6 -24 Q-12 -40 -18 -44 M6 -24 Q12 -40 18 -44" stroke="{INK}" stroke-width="3" fill="none"/></g>')


def scarf(x, y, s=1.0, rot=0.0, flutter=0.0):
    """green knitted scarf with yellow stripes, hanging (local origin = fold point)"""
    f = flutter
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<path d="M-40 0 Q0 -14 40 0 L36 18 Q0 6 -36 18 Z" fill="#4FA35A" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-34 10 L{-40 + 6 * f:.1f} 110 L{-12 + 6 * f:.1f} 110 L-8 14 Z" fill="#4FA35A" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M10 14 L{18 + 10 * f:.1f} 95 L{44 + 10 * f:.1f} 92 L34 12 Z" fill="#4FA35A" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M{-37 + 3 * f:.1f} 50 L{-11 + 3 * f:.1f} 50 M{-38 + 5 * f:.1f} 80 L{-10 + 5 * f:.1f} 80" stroke="#F7CF5A" stroke-width="7"/>'
            f'<path d="M{14 + 5 * f:.1f} 45 L{38 + 5 * f:.1f} 44 M{16 + 8 * f:.1f} 72 L{41 + 8 * f:.1f} 70" stroke="#F7CF5A" stroke-width="7"/>'
            f'<path d="M{-40 + 6 * f:.1f} 110 l-4 12 M{-30 + 6 * f:.1f} 110 l0 12 M{-18 + 6 * f:.1f} 110 l3 12" stroke="#4FA35A" stroke-width="5" stroke-linecap="round"/>'
            f'</g>')


def abuelo(x, base_y, s=0.9, talk=0.0, blink=1.0, happy=0.0, sad=0.0, sleepy=0.0, bob=0.0,
           has_scarf=False, bloom=0.0, look=0.0):
    """Abuelo Musgo: old tortoise facing right. base_y = ground under his feet."""
    o = [f'<g transform="translate({x:.1f},{base_y + bob:.1f}) scale({s:.3f})">']
    o.append('<ellipse cx="0" cy="0" rx="190" ry="22" fill="#000" opacity="0.12"/>')
    # legs
    for lx in (-120, -40, 50, 120):
        o.append(f'<rect x="{lx - 22}" y="-55" width="44" height="58" rx="18" fill="#9DB57A" stroke="{INK}" stroke-width="7"/>')
    # head + neck (right)
    o.append(f'<path d="M110 -70 Q170 -90 185 -140" stroke="{INK}" stroke-width="62" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M110 -70 Q170 -90 185 -140" stroke="#9DB57A" stroke-width="48" fill="none" stroke-linecap="round"/>')
    o.append(f'<ellipse cx="205" cy="-165" rx="62" ry="50" fill="#9DB57A" stroke="{INK}" stroke-width="7"/>')
    # eyes: half-closed wise eyes
    ey = 1 - 0.85 * sleepy
    ey = min(ey, blink)
    for i, ex in enumerate((193, 235)):
        if ey > 0.3:
            o.append(f'<ellipse cx="{ex}" cy="-175" rx="14" ry="{16 * ey:.1f}" fill="#FFFFFF" stroke="{INK}" stroke-width="4"/>')
            o.append(f'<circle cx="{ex + 3 + look:.1f}" cy="-173" r="{8 * min(1, ey + 0.2):.1f}" fill="{INK}"/>')
            o.append(f'<circle cx="{ex + 6 + look:.1f}" cy="-177" r="2.5" fill="#FFFFFF"/>')
        else:
            o.append(f'<path d="M{ex - 12} -174 Q{ex} -166 {ex + 12} -174" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        tilt = (1 if i == 0 else -1) * sad
        o.append(f'<path d="M{ex - 14} {-197 + 6 * tilt:.1f} L{ex + 14} {-197 - 6 * tilt:.1f}" stroke="#E8E2D0" stroke-width="7" stroke-linecap="round"/>')
    o.append('<ellipse cx="248" cy="-150" rx="12" ry="7" fill="#FF9EC0" opacity="0.7"/>')
    if talk > 0:
        o.append(f'<ellipse cx="232" cy="-138" rx="{12 + 3 * talk:.1f}" ry="{3 + 10 * talk:.1f}" fill="{INK}"/>')
    else:
        c = 8 * happy - 6 * sad
        o.append(f'<path d="M214 -140 Q232 {-138 + c:.1f} 250 -142" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    if has_scarf:
        o.append(f'<path d="M130 -95 Q165 -70 200 -112" stroke="{INK}" stroke-width="34" fill="none" stroke-linecap="round"/>')
        o.append(f'<path d="M130 -95 Q165 -70 200 -112" stroke="#4FA35A" stroke-width="24" fill="none" stroke-linecap="round"/>')
        o.append(f'<path d="M150 -85 L138 -20 L162 -20 L168 -82 Z" fill="#4FA35A" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
        o.append('<path d="M141 -45 L163 -45" stroke="#F7CF5A" stroke-width="6"/>')
    # tail
    o.append(f'<path d="M-170 -40 L-205 -30 L-168 -22 Z" fill="#9DB57A" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    # shell
    o.append(f'<path d="M-180 -40 Q-170 -250 0 -255 Q170 -250 180 -40 Z" fill="#8C7A52" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
    o.append(f'<path d="M-180 -40 L180 -40" stroke="{INK}" stroke-width="8"/>')
    o.append(f'<path d="M-185 -40 Q0 -15 185 -40 L180 -28 Q0 -2 -180 -28 Z" fill="#C9B27E" stroke="{INK}" stroke-width="6"/>')
    for px, py in ((-100, -110), (0, -130), (100, -110), (-50, -190), (50, -190)):
        o.append(f'<path d="M{px - 30} {py} l15 -26 h30 l15 26 l-15 26 h-30 Z" fill="none" stroke="#6D5E3C" stroke-width="5"/>')
    # moss garden on top
    for mx, mr in ((-90, 34), (-40, 40), (15, 44), (70, 38), (115, 28)):
        o.append(f'<circle cx="{mx}" cy="{-238 + abs(mx) * 0.25:.1f}" r="{mr}" fill="#6FAF5A" stroke="{INK}" stroke-width="5"/>')
    for mx, mr in ((-90, 30), (-40, 36), (15, 40), (70, 34), (115, 24)):
        o.append(f'<circle cx="{mx}" cy="{-238 + abs(mx) * 0.25:.1f}" r="{mr}" fill="#7FBF66"/>')
    # mushroom + flowers (bloom 0..1 makes them bigger and adds more)
    o.append(f'<rect x="40" y="-300" width="14" height="34" rx="5" fill="#F4E9D8" stroke="{INK}" stroke-width="4"/>')
    o.append(f'<path d="M22 -296 Q47 -336 72 -296 Z" fill="#E0452F" stroke="{INK}" stroke-width="5"/>')
    o.append('<circle cx="40" cy="-310" r="5" fill="#FFFFFF"/><circle cx="56" cy="-306" r="4" fill="#FFFFFF"/>')
    flowers = [(-80, -268, "#FF8FB8"), (-20, -284, "#FFD94C"), (100, -262, "#FFFFFF")]
    if bloom > 0:
        flowers += [(-120, -250, "#FF8FB8"), (-50, -278, "#FFFFFF"), (130, -246, "#FFD94C")]
    for i, (fx, fy, fc) in enumerate(flowers):
        r = 11 if i < 3 else 11 * bloom
        if r < 0.5:
            continue
        o.append(f'<path d="M{fx} {fy + 18} L{fx} {fy}" stroke="#4F9A45" stroke-width="4"/>')
        for a in range(5):
            ang = a * 2 * math.pi / 5
            o.append(f'<circle cx="{fx + r * 0.9 * math.cos(ang):.1f}" cy="{fy + r * 0.9 * math.sin(ang):.1f}" r="{r * 0.6:.1f}" fill="{fc}" stroke="{INK}" stroke-width="2"/>')
        o.append(f'<circle cx="{fx}" cy="{fy}" r="{r * 0.45:.1f}" fill="#F2A33A"/>')
    o.append('</g>')
    return "".join(o)


def acorn(x, y, s=1.0, rot=0.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<ellipse cx="0" cy="8" rx="17" ry="21" fill="#D9A15B" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M-21 -4 Q0 -24 21 -4 Q0 4 -21 -4 Z" fill="#8B5A2B" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M0 -16 L2 -26" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M-10 -8 L10 -8" stroke="#6E4422" stroke-width="2"/></g>')


def squirrel(x, base_y, s=0.9, face=1, blink=1.0, happy=0.0, think=0.0, chew=0.0, sleepy=0.0, hop=0.0,
             tail_swish=0.0, hug=0.0, carry=None):
    """Ardi the squirrel. face=1 looks right, -1 looks left. base_y = ground."""
    o = [f'<g transform="translate({x:.1f},{base_y - hop:.1f}) scale({s * face:.3f},{s:.3f})">']
    o.append('<ellipse cx="0" cy="0" rx="70" ry="12" fill="#000" opacity="0.12"/>')
    sw = 8 * math.sin(tail_swish)
    o.append(f'<path d="M-40 -30 C-120 -40 -130 -150 -80 -190 C-40 -220 10 -200 0 -160 C-10 -130 -60 -150 -60 -110 '
             f'C-60 -80 -30 -70 -20 -50 Z" fill="#C8783E" stroke="{INK}" stroke-width="6" stroke-linejoin="round" '
             f'transform="rotate({sw:.1f} -40 -30)"/>')
    o.append(f'<path d="M-70 -170 C-50 -185 -25 -180 -22 -160" stroke="#E2A06A" stroke-width="10" fill="none" stroke-linecap="round" '
             f'transform="rotate({sw:.1f} -40 -30)"/>')
    o.append(f'<ellipse cx="0" cy="-55" rx="48" ry="58" fill="#C8783E" stroke="{INK}" stroke-width="6"/>')
    o.append('<ellipse cx="10" cy="-48" rx="28" ry="40" fill="#F4E1C6"/>')
    o.append(f'<ellipse cx="-20" cy="-4" rx="22" ry="10" fill="#B06A33" stroke="{INK}" stroke-width="5"/>')
    o.append(f'<ellipse cx="26" cy="-4" rx="22" ry="10" fill="#B06A33" stroke="{INK}" stroke-width="5"/>')
    # head
    o.append(f'<path d="M5 -150 L12 -185 L30 -155 Z" fill="#C8783E" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    o.append(f'<circle cx="22" cy="-125" r="42" fill="#C8783E" stroke="{INK}" stroke-width="6"/>')
    o.append('<ellipse cx="45" cy="-112" rx="22" ry="16" fill="#F4E1C6"/>')
    o.append(f'<ellipse cx="63" cy="-118" rx="8" ry="6" fill="{INK}"/>')
    ey = min(blink, 1 - 0.9 * sleepy)
    if ey > 0.3:
        o.append(f'<ellipse cx="34" cy="-135" rx="9" ry="{11 * ey:.1f}" fill="{INK}"/><circle cx="37" cy="-139" r="3" fill="#FFFFFF"/>')
    else:
        o.append(f'<path d="M24 -134 Q34 -127 44 -134" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    if think > 0.05:
        o.append(f'<path d="M24 -152 L44 {-150 - 4 * think:.1f}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
    o.append('<ellipse cx="38" cy="-106" rx="9" ry="5" fill="#FF8FB8" opacity="0.8"/>')
    if chew > 0:
        o.append(f'<ellipse cx="52" cy="-100" rx="{6 + 2 * chew:.1f}" ry="{2 + 5 * chew:.1f}" fill="{INK}"/>')
        o.append(f'<circle cx="30" cy="-108" r="{10 + 6 * chew:.1f}" fill="#C8783E" opacity="0.9"/>')
    else:
        c = 6 * happy
        o.append(f'<path d="M44 -100 Q52 {-98 + c:.1f} 60 -101" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    # arms (hug the pile when hug>0)
    ax = 40 + 25 * hug
    o.append(f'<path d="M15 -70 Q{ax:.1f} -60 {ax + 15:.1f} {-45 + 15 * hug:.1f}" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M15 -70 Q{ax:.1f} -60 {ax + 15:.1f} {-45 + 15 * hug:.1f}" stroke="#C8783E" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if carry:
        o.append(f'<g transform="translate({ax + 18:.1f},-48)">{carry}</g>')
    o.append('</g>')
    return "".join(o)
