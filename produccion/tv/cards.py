"""Tarjetas de inicio y cierre (1920x1080) para la recopilación horizontal."""
import sys
sys.path.insert(0, "/home/claude/wini")
import chars
from anim2 import INK

def card(title1, title2, sub, out):
    w = chars.wini(0, 0, 0.62, happy=1.0, arm_l=0.6, arm_r=0.6)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2B3A67"/><stop offset="1" stop-color="#6A6FA8"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#FFF6C8" stop-opacity="1"/><stop offset="1" stop-color="#FFF6C8" stop-opacity="0"/></radialGradient></defs>
<rect width="1920" height="1080" fill="url(#s)"/>
''' + "".join(f'<circle cx="{(i*263)%1900+10}" cy="{(i*157)%700+20}" r="{2+(i%3)}" fill="#FFF8DC" opacity="0.7"/>' for i in range(60)) + f'''
<circle cx="1620" cy="190" r="90" fill="#FFF3C4"/><circle cx="1655" cy="165" r="82" fill="#2F3E6D"/>
<ellipse cx="960" cy="1180" rx="1300" ry="330" fill="#3B6B4A"/>
<g transform="translate(560,900)">{w}</g>
<g font-family="DejaVu Sans" font-weight="bold">
<text x="1240" y="430" font-size="96" fill="#FFFFFF" text-anchor="middle">{title1}</text>
<text x="1240" y="545" font-size="96" fill="#FFFFFF" text-anchor="middle">{title2}</text>
<text x="1240" y="650" font-size="52" fill="#FFE27A" text-anchor="middle">{sub}</text></g>
</svg>'''
    open(out, "w").write(svg)

card("Cuentos tranquilos", "para dormir", "El Valle de Wini", "/home/claude/wini/tv/intro.svg")
card("¡Buenas noches!", "Hasta mañana", "El Valle de Wini · kidwin-ai", "/home/claude/wini/tv/outro.svg")
