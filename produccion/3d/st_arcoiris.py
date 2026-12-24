"""Cuento: Nubi y el arcoíris — Nubi riega el valle con una lluvia suavecita, sale el sol y aparece el
arcoíris. Cada amigo busca algo de un color: 1 rojo (manzana), 2 naranja (zanahoria), 3 amarillo (estrella),
4 verde (hoja), 5 azul (pelota), 6 violeta (flor). Al final se ponen en fila como el arcoíris. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V
from st_muneco import lerp_env

DUR = 62.0
TITLE = 'Nubi y el arcoíris'
HOOK = ['¿De qué color', 'es?']
END = '¡Todos los colores!'
RAIN0, RAIN1 = 5.6, 11.6
SUN0 = 11.8
BOW = 13.8
T_C = [17.6 + 3.9 * k for k in range(6)]
LINE = 41.4
# who, object, colour name, object kwargs, where it lies
FINDS = [('wini', 'apple', 'rojo', dict(scale=1.0), (-2.9, 1.5)),
         ('lola', 'carrot', 'naranja', dict(scale=1.2), (-1.6, 2.0)),
         ('pio', 'star', 'amarillo', dict(scale=0.75, col=(1.0, 0.85, 0.15)), (-0.4, 1.6)),
         ('tito', 'leaf', 'verde', dict(scale=3.2, col=(0.3, 0.8, 0.3)), (0.8, 2.0)),
         ('avellana', 'ball', 'azul', dict(scale=0.75, col=(0.3, 0.5, 1.0), p2=1.0), (2.0, 1.5)),
         ('pipa', 'flower', 'violeta', dict(scale=2.6, col=(0.62, 0.38, 0.92)), (3.1, 1.9))]
START = {'wini': (-2.6, -0.4), 'lola': (-1.55, -0.6), 'pio': (-0.5, -0.4), 'tito': (0.55, -0.6), 'avellana': (1.6, -0.4), 'pipa': (2.8, -0.6)}
LINEX = [-3.0, -1.8, -0.6, 0.6, 1.8, 3.0]
HAND = {'wini': (0.85, 1.05), 'lola': (0.62, 1.0), 'pio': (0.62, 0.85), 'tito': (0.62, 0.75), 'avellana': (0.62, 0.95), 'pipa': (0.4, 1.15)}
NOTES = [523.25, 587.33, 659.25, 698.46, 783.99, 880.0]


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, (who, obj, name, kw, pos) in enumerate(FINDS):
        out.append((T_C[k] + 1.6, T_C[k] + 3.6, [str(k + 1), name]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('cloudy', aspect)
    sunny = tl.ENVS['day']
    for k in range(9):
        u = k / 8.0
        s.envs.append((SUN0 + k * 0.4, lerp_env(tl.ENVS['cloudy'], sunny, u)))
    V.meadow(s, variant=0, flowers=False, house=True)
    bow = s.prop('rainbow', x=0.0, z=-6.5, y=0.0, scale=1.0, p1=0.0)
    bow.base['visible'] = 0.0
    bow.set(BOW, visible=1.0)
    bow.to(BOW + 0.1, BOW + 3.0, p1=1.0)
    act = {}
    for who, (x, z) in START.items():
        act[who] = s.actor(who, x=x, z=z, rot=0.0, scale=0.95 if who in ('lola', 'avellana') else 1.0)
    nubi = s.actor('nubi', x=-6.5, z=-0.8, fly=2.2)

    # the coloured things: lying in the grass, then held up high
    for k, (who, kind, name, kw, (ox, oz)) in enumerate(FINDS):
        p = s.prop(kind, x=ox, z=oz, **kw)
        p.dyn = True
        po = p.state
        hx, hy = HAND[who]
        a = act[who]

        def pst(t, po=po, a=a, hx=hx, hy=hy, k=k, ox=ox, oz=oz, kind=kind):
            s0 = po(t)
            gy = tl.ground_h(ox, oz) + (0.15 if kind in ('apple', 'ball') else 0.02)
            if kind == 'star':
                gy += 0.05
            pick = T_C[k] + 1.3
            if t < pick:
                s0['x'], s0['y'], s0['z'] = ox, gy, oz
                if kind == 'star':
                    s0['p1'] = t * 1.5
                return s0
            st = a.state(t)
            r, sc = st['rot'], st['scale']
            wx = (math.cos(r) * hx + math.sin(r) * 0.35) * sc
            wz = (-math.sin(r) * hx + math.cos(r) * 0.35) * sc
            tx = st['x'] + wx
            tz = st['z'] + wz
            ty = tl.ground_h(st['x'], st['z']) + (st['hop'] + hy) * sc
            u = min(1.0, (t - pick) / 0.35)
            s0['x'] = ox + (tx - ox) * u
            s0['z'] = oz + (tz - oz) * u
            s0['y'] = gy + (ty - gy) * u
            if kind == 'star':
                s0['p1'] = t * 1.5
            return s0
        p.state = pst

    # 0-5: Nubi floats in over the friends
    nubi.to(0.4, RAIN0 - 0.2, x=-1.6, z=-0.9, fly=2.4)
    nubi.express(0.4, DUR, happy=1.0, mouth=0.6)
    for who, a in act.items():
        a.look(0.6, RAIN0, x=-0.6, y=0.7)
        a.express(0.4, DUR, happy=1.0, mouth=0.5)
    # 5.6-11.6: a soft rain, over everybody
    nubi.to(RAIN0, RAIN1, x=2.0, z=-0.9, fly=2.4)
    V.rain(s, nubi, RAIN0, RAIN1, n=14, top=0.9, spread=0.9)
    for who, a in act.items():
        a.add(lambda t: {'sy': 0.04 * math.sin(t * 12)} if RAIN0 + 0.5 < t < RAIN1 else {})
        a.look(RAIN0, RAIN1, y=0.8)
    act['tito'].jump_joy(8.2)
    act['pio'].jump_joy(9.6)
    # 11.8: the sun comes out... and a rainbow!
    nubi.to(RAIN1 + 0.3, BOW + 1.4, x=3.6, z=-2.6, fly=3.0)
    for who, a in act.items():
        a.look(BOW - 0.4, T_C[0] - 0.2, y=0.9)
        a.express(BOW + 0.4, T_C[0], happy=1.0, mouth=1.0)
    act['wini'].jump_joy(BOW + 2.0)
    act['lola'].jump_joy(BOW + 2.3)
    # 17.6-41: one colour each
    for k, (who, kind, name, kw, (ox, oz)) in enumerate(FINDS):
        a = act[who]
        t = T_C[k]
        a.look(t, t + 0.6, x=0.0, y=-0.5)
        a.walk(t + 0.1, t + 1.2, ox - 0.35, oz - 0.55)
        a.face(t + 1.25, 0.0, dur=0.15)
        a.to(t + 1.2, t + 1.45, armR=150)
        a.hop(t + 1.5, height=0.45, dur=0.45)
        a.express(t + 1.4, DUR, happy=1.0, mouth=0.9)
        a.look(t + 1.6, t + 3.4, x=0.0, y=0.1)
        for w2, b in act.items():
            if b is not a:
                bx = START[w2][0]
                b.look(t + 0.2, t + 3.6, x=max(-1.0, min(1.0, (ox - bx) * 0.4)), y=-0.1)
    # 41.4: a line, in rainbow order
    for k, (who, kind, name, kw, pos) in enumerate(FINDS):
        a = act[who]
        a.walk(LINE + 0.12 * k, LINE + 2.0 + 0.12 * k, LINEX[k], 0.6)
        a.face(LINE + 2.1 + 0.12 * k, 0.0)
        a.look(LINE + 2.2, 48.0, x=0.0, y=0.0)
    nubi.to(LINE, LINE + 2.4, x=0.0, z=-0.8, fly=2.9)
    V.hearts(s, LINE + 3.0, 0.0, -0.8, n=4, seed=4, y=3.4, dur=3.0)
    for k, (who, kind, name, kw, pos) in enumerate(FINDS):
        act[who].hop(45.0 + 0.3 * k, height=0.5, dur=0.4)
    # 48-62: dance under the rainbow
    V.confetti(s, 48.2, 0.0, 0.6, y=3.2, n=12, seed=5)
    for j, (who, a) in enumerate(act.items()):
        a.dance(48.6, DUR, bpm=114, style=j % 3)
    nubi.add(lambda t: {'tilt': 0.1 * math.sin((t - 48.6) * 3.0)} if t > 48.6 else {})

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (-1.4, 1.8, 6.0), (-1.4, 1.6, -0.6), 72)
        c(RAIN0 + 0.4, (0.2, 1.8, 5.6), (0.2, 1.5, -0.6), 72)
        c(BOW - 0.2, (0.0, 1.6, 7.6), (0.0, 2.6, -3.0), 72)
        for k, (who, kind, name, kw, (ox, oz)) in enumerate(FINDS):
            c(T_C[k] - 0.1, (ox * 0.8, 1.6, oz + 3.8), (ox - 0.2, 0.9, oz - 0.3), 62)
        c(LINE + 1.0, (0.0, 1.8, 9.8), (0.0, 1.8, -0.4), 74)
        c(48.4, (-1.2, 1.5, 5.2), (-1.2, 1.2, 0.4), 66)
        c(52.0, (1.2, 1.5, 5.2), (1.2, 1.2, 0.4), 66)
        c(56.0, (0.0, 1.8, 9.8), (0.0, 1.8, -0.4), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.8, 7.6), (0.0, 1.2, -0.5), 50), None),
        (RAIN0 + 0.4, 'cut', ((0.4, 1.4, 5.4), (0.4, 1.3, -0.5), 50), None),
        (BOW - 0.2, 'cut', ((0.0, 1.4, 8.0), (0.0, 2.2, -3.0), 50), None),
        (T_C[0] - 0.1, 'cut', ((-2.0, 1.5, 5.2), (-2.4, 0.8, 1.0), 50), None),
        (T_C[2] - 0.1, 'cut', ((0.0, 1.5, 5.2), (-0.4, 0.8, 1.0), 50), None),
        (T_C[4] - 0.1, 'cut', ((2.2, 1.5, 5.2), (2.4, 0.8, 1.0), 50), None),
        (LINE + 1.0, 'cut', ((0.0, 1.7, 8.6), (0.0, 1.8, -1.0), 50), None),
        (48.2, 'cut', ((0.0, 1.9, 9.0), (0.0, 1.8, -1.0), 50), None),
        (48.3, 'move', ((0.0, 1.6, 7.6), (0.0, 1.6, -1.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, RAIN0, gain=0.6, seed=321)
    m.put(1.0, sfx.voice('nubi', 'happy', 3, seed=1))
    for k in range(int((RAIN1 - RAIN0) / 0.18)):
        m.put(RAIN0 + 0.18 * k, sfx.pop(0.02 + 0.015 * (k % 3)))
    m.put(8.3, sfx.voice('tito', 'laugh', 4, seed=2))
    m.put(9.7, sfx.voice('pio', 'laugh', 3, seed=3))
    m.put(SUN0, sfx.sparkle(0.1))
    for k in range(6):
        m.put(BOW + 0.2 + 0.25 * k, sfx.bell(NOTES[k] * 2, 0.6, 0.05))
    m.put(BOW + 0.8, sfx.voice('wini', 'happy', 3, seed=4))
    sfx.music_calm(m, BOW, LINE, gain=0.45, seed=322)
    for k, (who, kind, name, kw, pos) in enumerate(FINDS):
        t = T_C[k]
        m.put(t + 1.3, sfx.pop(0.12))
        m.put(t + 1.55, sfx.bell(NOTES[k], 0.8, 0.1))
        m.put(t + 1.7, sfx.voice(who, 'happy', 2, amp=0.12, seed=10 + k))
    for k in range(6):
        m.put(45.0 + 0.3 * k, sfx.bell(NOTES[k], 0.5, 0.08))
    m.put(LINE + 3.0, sfx.sparkle(0.08))
    m.put(48.2, sfx.tada(0.16))
    sfx.music(m, 48.4, DUR, bpm=114, mood='happy', seed=323, gain=0.55, drums=True)
    m.put(48.8, sfx.voice('lola', 'laugh', 4, seed=20)); m.put(49.2, sfx.voice('nubi', 'laugh', 4, seed=21))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'star_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
