"""Cuento: Dino se lava los dientes — Es de noche y Dino quiere ir a dormir sin lavarse los dientes. Lola y
Wini le muestran cómo: 1 arriba, 2 abajo, 3 arriba, 4 abajo, 5 ¡brillan! Wini le da un cepillo gigante,
Dino se cepilla con muchas burbujas... ¡dientes limpitos! Y a dormir. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Dino se lava los dientes'
HOOK = ['¡Primero', 'los dientes!']
END = '¡Dientes limpitos!'
POS = {'dino': (-0.4, 0.2), 'lola': (1.2, 0.5), 'wini': (2.6, 0.2), 'pio': (-2.6, 0.6)}
MOUTH = {'dino': (1.62, 0.98), 'lola': (0.74, 0.52), 'wini': (0.64, 0.86), 'pio': (0.62, 0.62)}
STOP = 6.0
SHOW = [11.0 + 1.6 * k for k in range(5)]          # Lola and Wini brush
GIVE = 21.0
DBR = [24.4 + 1.6 * k for k in range(5)]           # Dino brushes
SHINE = 32.6
BED = 38.6
BEDPOS = {'dino': (2.6, -1.7), 'lola': (1.6, -1.5), 'wini': (3.7, -1.6), 'pio': (2.1, -2.3)}
WORDS = ['arriba', 'abajo', 'arriba', 'abajo', '¡brillan!']


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(SHOW):
        out.append((t + 0.1, t + 1.4, [str(k + 1), WORDS[k]]))
    for k, t in enumerate(DBR):
        out.append((t + 0.1, t + 1.4, [str(k + 1), WORDS[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def mouth(a, who, t):
    st = a.state(t)
    r, sc = st['rot'], st['scale']
    h, f = MOUTH[who]
    return (st['x'] + math.sin(r) * f * sc, tl.ground_h(st['x'], st['z']) + (st['hop'] + h) * sc, st['z'] + math.cos(r) * f * sc)


def build(aspect='h'):
    s = V.scene('night', aspect)
    V.meadow(s, variant=0, flowers=True, house=True)
    s.prop('blanket', x=2.6, z=-1.8, scale=2.4, col=(0.35, 0.45, 0.9))
    act = {w: s.actor(w, x=x, z=z, rot=0.0, scale=0.9 if w == 'dino' else (0.95 if w == 'lola' else 1.0)) for w, (x, z) in POS.items()}
    dino, lola, wini, pio = act['dino'], act['lola'], act['wini'], act['pio']

    def brusher(who, sc, col, t_on, t_off, strokes, big=False):
        a = act[who]
        b = s.prop('brush', x=0, z=0, y=1.0, scale=sc, col=col)
        b.base['visible'] = 0.0
        b.set(t_on, visible=1.0)
        b.set(t_off, visible=0.0)
        b.dyn = True
        bo = b.state

        def bst(t):
            s0 = bo(t)
            mx, my, mz = mouth(a, who, t)
            L = 0.38 * sc
            brushing = strokes[0] - 0.3 < t < strokes[-1] + 1.4
            if brushing:
                k = max(0, min(4, int((t - strokes[0]) / 1.6)))
                up = 0.06 * sc * (1 if k % 2 == 0 else -1)
                s0['x'] = mx - L - 0.02 + 0.07 * sc * math.sin(t * 22)
                s0['y'] = my + up * 0.5
                s0['z'] = mz + 0.06
                s0['p1'] = math.pi / 2
            else:                                     # held up in the paw, standing
                st = a.state(t)
                s0['x'] = st['x'] + 0.62 * st['scale']
                s0['y'] = tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.75) * st['scale']
                s0['z'] = st['z'] + 0.4
                s0['p1'] = 0.0
            s0['rot'] = 0.0
            return s0
        b.state = bst
        # foam bubbles while brushing
        n = 8 if big else 4
        for j in range(n):
            f = s.prop('bubble', x=0, z=0, y=1.0, scale=0.14 if not big else 0.26)
            f.base['visible'] = 0.0
            f.set(strokes[0] + 0.2 * j / n, visible=1.0)
            f.set(strokes[-1] + 1.4, visible=0.0)
            f.dyn = True
            fo = f.state

            def fst(t, fo=fo, j=j):
                s0 = fo(t)
                per = 1.4
                ph = ((t - strokes[0]) / per + j / n) % 1.0
                mx, my, mz = mouth(a, who, t)
                spread = 0.5 if big else 0.25
                s0['x'] = mx + spread * math.sin(j * 2.3 + ph * 3)
                s0['y'] = my + (1.6 if big else 0.8) * ph
                s0['z'] = mz + 0.1 + 0.15 * math.cos(j * 1.7)
                s0['scale'] = (0.26 if big else 0.14) * (0.5 + ph)
                return s0
            f.state = fst
        return b

    brusher('lola', 1.0, (1.0, 0.5, 0.75), STOP + 0.4, GIVE - 0.2, SHOW)
    brusher('wini', 1.1, (0.35, 0.75, 1.0), STOP + 2.6, GIVE - 0.4, SHOW)
    giant = brusher('dino', 2.8, (0.5, 0.9, 0.4), GIVE + 0.8, BED - 0.4, DBR, big=True)
    go = giant.state

    def gst(t):                                        # Wini hands it over first
        s0 = go(t)
        if t < GIVE + 2.0:
            w = wini.state(t)
            d = dino.state(t)
            u = ease((t - GIVE - 1.0) / 1.0)
            x0, y0, z0 = w['x'] - 0.4, tl.ground_h(w['x'], w['z']) + 0.9, w['z'] + 0.3
            x1, y1, z1 = d['x'] + 0.45, tl.ground_h(d['x'], d['z']) + 0.7 * 0.9, d['z'] + 0.3
            s0['x'], s0['y'], s0['z'] = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 0.6 * math.sin(math.pi * u), z0 + (z1 - z0) * u
            s0['p1'] = 0.0
        return s0
    giant.state = gst

    # 0-6: Dino yawns and heads to bed
    dino.express(0.2, STOP, happy=0.6, mouth=0.4)
    dino.to(0.6, 1.0, armL=150, armR=150)
    dino.express(0.6, 2.2, mouth=1.0, blink=1.0)
    dino.to(2.0, 2.4, armL=0, armR=0)
    dino.walk(3.6, STOP - 0.2, 0.4, -0.6)
    for w in ('lola', 'wini', 'pio'):
        act[w].express(0.2, DUR, happy=1.0, mouth=0.5)
        act[w].look(0.6, 3.0, x=-0.5, y=0.2)
    # 6: Lola: "teeth first!"; Dino: no, no
    lola.walk(STOP - 0.6, STOP + 0.4, 0.9, -0.2)
    lola.face(STOP + 0.45, -0.6)
    lola.to(STOP + 0.4, STOP + 0.7, armR=140)
    lola.hop(STOP + 0.5, height=0.35, dur=0.35)
    dino.face(STOP + 0.3, 0.5)
    dino.shake(STOP + 1.4, STOP + 2.4)
    dino.express(STOP + 1.2, GIVE + 1.0, sad=0.7, mouth=0.3, happy=0.0)
    dino.to(STOP + 1.4, STOP + 1.8, armL=60, armR=60)
    dino.walk(STOP + 2.6, STOP + 3.6, *POS['dino'])
    dino.face(STOP + 3.65, 0.0)
    lola.walk(STOP + 2.0, STOP + 3.2, *POS['lola'])
    lola.face(STOP + 3.25, 0.0)
    # 9.6-19: Lola and Wini show how: 1, 2, 3, 4, 5
    for w in ('lola', 'wini'):
        a = act[w]
        a.express(SHOW[0] - 0.3, SHOW[-1] + 1.4, happy=0.8, mouth=0.2)
        a.to(SHOW[0] - 0.4, SHOW[0] - 0.1, armR=100)
        a.to(SHOW[-1] + 1.4, SHOW[-1] + 1.7, armR=0)
        a.add(lambda t: {'tilt': 0.05 * math.sin(t * 11)} if SHOW[0] < t < SHOW[-1] + 1.4 else {})
    dino.look(SHOW[0] - 0.4, SHOW[-1] + 1.6, x=0.8, y=0.1)
    dino.to(SHOW[2], SHOW[2] + 0.4, armL=0, armR=0)
    pio.jump_joy(SHOW[2] + 0.5)
    # sparkly smiles
    for w in ('lola', 'wini'):
        a = act[w]
        a.express(SHOW[-1] + 1.5, DUR, happy=1.0, mouth=0.9)
        g = s.prop('star', x=0, z=0, y=1.0, scale=0.22, col=(1, 1, 0.9))
        g.base['visible'] = 0.0
        g.set(SHOW[-1] + 1.6, visible=1.0)
        g.set(SHOW[-1] + 2.6, visible=0.0)
        g.dyn = True
        o = g.state
        g.state = (lambda o, a, w: (lambda t: dict(o(t), **dict(zip(('x', 'y', 'z'), (lambda m: (m[0] + 0.15, m[1] + 0.05, m[2] + 0.12))(mouth(a, w, t)))), p1=t * 4)))(o, a, w)
    # 21: Wini gives Dino a GIANT toothbrush
    wini.walk(GIVE - 0.4, GIVE + 0.8, 0.9, 0.4)
    wini.face(GIVE + 0.85, -1.2)
    wini.to(GIVE + 0.8, GIVE + 1.1, armL=90, armR=90)
    dino.look(GIVE + 0.8, GIVE + 2.2, x=0.6, y=0.3)
    dino.express(GIVE + 1.4, DUR, happy=1.0, mouth=0.8, sad=0.0)
    dino.hop(GIVE + 2.1, height=0.4, dur=0.4)
    wini.walk(GIVE + 2.0, GIVE + 3.0, *POS['wini'])
    wini.face(GIVE + 3.05, 0.0)
    pio.jump_joy(GIVE + 2.3)
    # 23.4-32: Dino brushes: 1, 2, 3, 4, 5 — lots of bubbles
    dino.express(DBR[0] - 0.3, DBR[-1] + 1.4, happy=0.8, mouth=0.2)
    dino.to(DBR[0] - 0.4, DBR[0] - 0.1, armR=100)
    dino.add(lambda t: {'tilt': 0.06 * math.sin(t * 11)} if DBR[0] < t < DBR[-1] + 1.4 else {})
    for w in ('lola', 'wini', 'pio'):
        act[w].look(DBR[0] - 0.4, SHINE + 1.0, x=-0.8, y=0.1)
    # 32.6: shiny teeth!
    dino.to(SHINE - 0.4, SHINE - 0.1, armR=0)
    dino.express(SHINE, BED, happy=1.0, mouth=1.0)
    g = s.prop('star', x=0, z=0, y=1.0, scale=0.35, col=(1, 1, 0.9))
    g.base['visible'] = 0.0
    g.set(SHINE, visible=1.0)
    g.set(SHINE + 1.6, visible=0.0)
    g.dyn = True
    go2 = g.state
    g.state = lambda t: dict(go2(t), **dict(zip(('x', 'y', 'z'), (lambda m: (m[0] + 0.2, m[1] + 0.1, m[2] + 0.2))(mouth(dino, 'dino', t)))), p1=t * 4)
    for w in ('lola', 'wini', 'pio'):
        act[w].jump_joy(SHINE + 0.3)
    V.hearts(s, SHINE + 0.8, -0.6, 0.4, n=4, seed=4, y=2.6, dur=3.0)
    # 38.6: bedtime
    for k, (w, (bx, bz)) in enumerate(BEDPOS.items()):
        a = act[w]
        a.walk(BED + 0.2 * k, BED + 2.8 + 0.2 * k, bx, bz, speed=1.6)
        a.face(BED + 2.9 + 0.2 * k, 0.0)
        a.express(BED + 3.0, DUR, happy=0.6, mouth=0.2)
        a.sleep(BED + 4.2 + 0.3 * k, DUR)
    dino.to(BED + 3.2, BED + 3.6, armL=150, armR=150)
    dino.express(BED + 3.2, BED + 4.2, mouth=1.0)
    dino.to(BED + 4.0, BED + 4.4, armL=0, armR=0)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (-0.4, 1.7, 4.4), (-0.5, 1.4, 0.2), 64)
        c(STOP - 0.2, (0.3, 1.5, 4.4), (0.3, 1.2, -0.2), 64)
        c(SHOW[0] - 0.4, (1.5, 1.2, 3.2), (1.5, 0.9, 0.3), 60)
        c(SHOW[3], (-0.4, 1.5, 3.6), (-0.6, 1.3, 0.2), 60)
        c(GIVE - 0.2, (0.3, 1.5, 4.6), (0.3, 1.2, 0.2), 64)
        c(DBR[0] - 0.4, (-0.5, 1.6, 3.4), (-0.6, 1.5, 0.2), 60)
        c(SHINE - 0.2, (-0.5, 1.5, 2.8), (-0.6, 1.4, 0.2), 56)
        c(SHINE + 2.0, (0.6, 1.8, 5.6), (0.6, 1.2, 0.0), 70)
        c(BED + 1.0, (2.6, 1.6, 3.4), (2.7, 0.6, -1.8), 66)
        c(48.0, (2.7, 2.6, 2.4), (2.7, 0.4, -1.8), 62)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.4, 1.7, 6.0), (0.4, 1.1, -0.2), 50), None),
        (STOP - 0.2, 'cut', ((0.2, 1.5, 4.6), (0.2, 1.1, -0.2), 50), None),
        (SHOW[0] - 0.4, 'cut', ((1.5, 1.3, 3.8), (1.5, 0.9, 0.3), 50), None),
        (SHOW[3], 'cut', ((0.6, 1.5, 4.6), (0.6, 1.0, 0.2), 50), None),
        (GIVE - 0.2, 'cut', ((0.4, 1.6, 5.4), (0.4, 1.1, 0.2), 50), None),
        (DBR[0] - 0.4, 'cut', ((-0.4, 1.6, 4.0), (-0.6, 1.3, 0.2), 50), None),
        (SHINE - 0.2, 'cut', ((-0.4, 1.5, 3.2), (-0.6, 1.4, 0.2), 50), None),
        (SHINE + 2.0, 'cut', ((0.6, 1.9, 6.4), (0.6, 1.1, 0.0), 50), None),
        (BED + 1.0, 'cut', ((1.4, 1.8, 4.4), (2.6, 0.6, -1.6), 50), None),
        (47.0, 'cut', ((2.6, 2.4, 3.4), (2.7, 0.4, -1.8), 50), None),
        (47.1, 'move', ((2.7, 2.0, 2.4), (2.7, 0.4, -1.8), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, STOP, gain=0.5, seed=391)
    m.put(0.7, sfx.voice('dino', 'sad', 3, amp=0.12, seed=1))
    m.put(STOP + 0.4, sfx.voice('lola', 'talk', 3, seed=2))
    m.put(STOP + 1.5, sfx.voice('dino', 'sad', 2, seed=3))
    sfx.music(m, SHOW[0] - 0.8, BED, bpm=100, mood='happy', seed=392, gain=0.35, drums=False)
    for k, t in enumerate(SHOW):
        m.put(t, sfx.bell(523.25 * 2 ** ([0, 2, 4, 5, 7][k] / 12), 0.5, 0.08))
        for j in range(6):
            m.put(t + 0.25 * j, sfx.shaker(0.03))
    m.put(SHOW[-1] + 1.6, sfx.sparkle(0.08))
    m.put(GIVE + 1.0, sfx.whoosh(0.3, 0.06))
    m.put(GIVE + 1.8, sfx.voice('pio', 'laugh', 4, seed=4))
    m.put(GIVE + 2.1, sfx.voice('dino', 'happy', 3, seed=5))
    for k, t in enumerate(DBR):
        m.put(t, sfx.bell(392 * 2 ** ([0, 2, 4, 5, 7][k] / 12), 0.6, 0.09))
        for j in range(6):
            m.put(t + 0.25 * j, sfx.shaker(0.045))
        m.put(t + 0.8, sfx.pop(0.05))
    m.put(SHINE, sfx.bell(1567.98, 0.8, 0.1))
    m.put(SHINE + 0.05, sfx.sparkle(0.1))
    m.put(SHINE + 0.3, sfx.voice('lola', 'laugh', 4, seed=6))
    m.put(SHINE + 0.5, sfx.voice('wini', 'laugh', 4, seed=7))
    sfx.music_calm(m, BED - 0.4, DUR, gain=0.55, seed=393)
    m.put(BED + 3.3, sfx.voice('dino', 'sad', 2, amp=0.08, seed=8))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stdi_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
