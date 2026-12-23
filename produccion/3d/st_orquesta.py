"""Cuento: La orquesta del valle — Wini dirige. Entran de a uno: 1 el tambor de Tito, 2 las maracas de
Avellana, 3 la campanita de Lola, 4 el silbato de Pío, y suena lindo. Llega Dino con un tambor gigante y
toca ¡MUY FUERTE! Todos se tapan las orejas. Wini le enseña despacito... y tocan todos juntos. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'La orquesta del valle'
HOOK = ['¡Bum, bum,', 'chiqui-chiqui!']
END = '¡Ta-chán!'
BEAT = 0.6
POS = {'tito': (-2.8, -0.4), 'avellana': (-1.4, -0.85), 'lola': (0.0, -1.0), 'pio': (1.4, -0.8)}
CON = (3.6, 0.9)                         # Wini, the conductor
DINO = (-3.9, 0.35)
START = {'tito': 4.4, 'avellana': 9.2, 'lola': 14.0, 'pio': 18.8}
NAME = {'tito': 'tambor', 'avellana': 'maracas', 'lola': 'campanita', 'pio': 'silbato'}
ORDER = ['tito', 'avellana', 'lola', 'pio']
STOP1 = 30.8                               # Dino's BOOM stops the music
DINO0 = 28.0
LOUD = [30.8, 31.4]
SOFT0 = 36.4                               # Wini shows "softly"
SOFTH = [38.6, 39.8]
TOG0 = 41.0                                # all together again
FIN = 53.8                                 # ta-chan!
MEL = [523.25, 659.25, 783.99, 659.25, 698.46, 880.0, 783.99, 0, 659.25, 783.99, 1046.5, 783.99, 698.46, 659.25, 587.33, 523.25]


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, w in enumerate(ORDER):
        t = START[w]
        out.append((t + 0.2, t + 2.4, [str(k + 1), NAME[w]]))
    out.append((SOFT0 + 1.0, SOFT0 + 3.2, ['despacito...']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def beats(t0, t1, step=BEAT):
    n = int((t1 - t0) / step + 1e-6)
    return [t0 + step * k for k in range(n)]


def playing(w, t):
    return (START[w] <= t < STOP1) or (TOG0 <= t < FIN + 0.2)


def hits(w):
    """the times a player sounds (also drive the animation)."""
    if w == 'tito':
        return [b for b in beats(START[w], STOP1) + beats(TOG0, FIN)]
    if w == 'avellana':
        return [b for b in beats(START[w], STOP1, BEAT / 2) + beats(TOG0, FIN, BEAT / 2)]
    if w == 'lola':
        return [b for b in beats(START[w], STOP1) + beats(TOG0, FIN)]
    if w == 'pio':
        return [b for b in beats(START[w], STOP1, BEAT * 2) + beats(TOG0, FIN, BEAT * 2)]
    return []


DHITS = LOUD + SOFTH + beats(TOG0, FIN, BEAT * 2)


def hand(actor, t, side=1.0, oy=0.62, ox=0.42, oz=0.18):
    a = actor.state(t)
    r, sc = a['rot'], a['scale']
    x = side * ox
    wx = (math.cos(r) * x + math.sin(r) * oz) * sc
    wz = (-math.sin(r) * x + math.cos(r) * oz) * sc
    return a['x'] + wx, tl.ground_h(a['x'], a['z']) + (a['hop'] + oy) * sc, a['z'] + wz


def pulse(t, hs, dur=0.25):
    v = 0.0
    for h in hs:
        if h <= t < h + dur:
            v = max(v, 1 - (t - h) / dur)
    return v


def build(aspect='h'):
    s = V.scene('sunset', aspect)
    V.meadow(s, variant=2, flowers=True, house=True)
    pl = {}
    for w in ORDER:
        x, z = POS[w]
        pl[w] = s.actor(w, x=x, z=z, rot=V.face(x, z, CON[0], CON[1], 0.55), scale=0.95 if w in ('lola', 'avellana') else 1.0)
    wini = s.actor('wini', x=CON[0], z=CON[1], rot=V.face(CON[0], CON[1], -0.6, -0.7, 0.45))
    dino = s.actor('dino', x=-7.0, z=DINO[1], rot=1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(DINO0, visible=1.0)
    everyone = dict(pl, wini=wini, dino=dino)

    # --- instruments ---------------------------------------------------------------------------
    th = hits('tito')
    a = pl['tito'].state(0)
    fx, fz = math.sin(a['rot']), math.cos(a['rot'])
    drum = s.prop('drum', x=POS['tito'][0] + fx * 0.62, z=POS['tito'][1] + fz * 0.62, scale=1.0, col=(0.9, 0.2, 0.25))
    drum.add(lambda t: {'p1': pulse(t, th)})
    ah = hits('avellana')
    for side in (1.0, -1.0):
        n = s.prop('nut', x=0, z=0, y=1.0, scale=2.3)
        n.dyn = True
        o = n.state

        def nst(t, o=o, side=side):
            s0 = o(t)
            x, y, z = hand(pl['avellana'], t, side, oy=0.85, ox=0.5, oz=0.32)
            sh = 0.09 * math.sin(t * math.pi * 2 / (BEAT / 2)) if playing('avellana', t) else 0.0
            s0['x'], s0['y'], s0['z'] = x, y + sh * side, z
            return s0
        n.state = nst
    lh = hits('lola')
    hb = s.prop('bell', x=0, z=0, y=1.0, scale=0.8, col=(1.0, 0.82, 0.2))
    hb.dyn = True
    ho = hb.state

    def hbst(t):
        s0 = ho(t)
        x, y, z = hand(pl['lola'], t, -1.0, oy=1.05, ox=0.48, oz=0.32)
        s0['x'], s0['y'], s0['z'] = x, y - 0.45, z
        v = 0.0
        for h in lh:
            if h <= t < h + BEAT:
                v = 0.5 * math.sin((t - h) / BEAT * math.pi * 2) * math.exp(-(t - h) * 2)
        s0['p1'] = v
        return s0
    hb.state = hbst
    big = s.prop('drum', x=DINO[0] + 0.85, z=DINO[1] + 0.3, scale=1.9, col=(0.3, 0.45, 0.95))
    big.base['visible'] = 0.0
    big.set(DINO0, visible=1.0)
    big.dyn = True
    bo = big.state

    def bst(t):
        s0 = bo(t)
        if t < DINO0 + 2.2:                       # Dino rolls it in
            d = dino.state(t)
            s0['x'] = d['x'] + 0.85
            s0['z'] = d['z'] + 0.3
            s0['rot'] = -(t - DINO0) * 3
        else:
            s0['x'], s0['z'] = DINO[0] + 0.85, DINO[1] + 0.3
        s0['y'] = tl.ground_h(s0['x'], s0['z'])
        s0['p1'] = max(pulse(t, LOUD, 0.5) * 1.6, pulse(t, SOFTH + beats(TOG0, FIN, BEAT * 2), 0.3) * 0.7)
        return s0
    big.state = bst

    # floating notes from each player while playing
    for w in ORDER + ['dino']:
        ts = (beats(START[w], STOP1 - 0.6, BEAT * 4) + beats(TOG0, FIN - 1.0, BEAT * 4)) if w != 'dino' else LOUD + SOFTH + beats(TOG0, FIN - 1.0, BEAT * 4)
        src = everyone[w]
        for k, t in enumerate(ts):
            nt = s.prop('note', x=0, z=0, y=1.0, scale=0.45 if w != 'dino' else (0.9 if t in LOUD else 0.5),
                        col={'tito': (1, 0.3, 0.3), 'avellana': (0.9, 0.55, 0.2), 'lola': (1, 0.85, 0.2), 'pio': (0.4, 0.7, 1.0), 'dino': (0.4, 0.5, 1.0)}[w])
            nt.base['visible'] = 0.0
            nt.set(t, visible=1.0)
            nt.set(t + 1.7, visible=0.0)
            nt.dyn = True
            o = nt.state

            def ntst(tt, o=o, t=t, src=src, k=k):
                s0 = o(tt)
                a = src.state(t)
                u = tt - t
                s0['x'] = a['x'] + 0.3 * math.sin(u * 3 + k)
                s0['z'] = a['z'] + 0.2
                s0['y'] = tl.ground_h(a['x'], a['z']) + 1.3 * a['scale'] + 0.7 * u
                return s0
            nt.state = ntst

    # --- animation ---------------------------------------------------------------------------
    for w, a in everyone.items():
        if w != 'dino':
            a.express(0.2, STOP1, happy=1.0, mouth=0.5)
    wini.to(0.8, 1.4, armL=130, armR=130)
    wini.to(3.6, 4.2, armL=40, armR=40)
    for w, a in pl.items():
        a.look(0.6, 4.4, x=0.8, y=0.2)
    # conductor: arms beat in time while the music plays
    wini.add(lambda t: {'armL': 30 * math.sin((t - 4.4) / BEAT * math.pi), 'armR': -30 * math.sin((t - 4.4) / BEAT * math.pi)}
             if (4.4 < t < STOP1 or TOG0 < t < FIN) else {})
    wini.add(lambda t: {'tilt': 0.06 * math.sin((t - 4.4) / BEAT * math.pi)} if (4.4 < t < STOP1 or TOG0 < t < FIN) else {})
    # each one starts: the others look
    for k, w in enumerate(ORDER):
        t = START[w]
        for w2, b in everyone.items():
            if w2 not in (w, 'dino'):
                bx = POS.get(w2, CON)[0]
                b.look(t - 0.2, t + 2.0, x=max(-1.0, min(1.0, (POS[w][0] - bx) * 0.45)), y=0.0)
        pl[w].express(t, STOP1, happy=1.0, mouth=0.8)
        wini.to(t - 0.5, t - 0.2, armR=110)
    pl['tito'].add(lambda t: {'armL': -40 * pulse(t, th, 0.3), 'armR': -40 * pulse(t, th, 0.3), 'sy': -0.04 * pulse(t, th, 0.3)})
    pl['avellana'].add(lambda t: {'armL': 70, 'armR': 70} if playing('avellana', t) else {})
    pl['lola'].add(lambda t: {'armL': 100} if playing('lola', t) else {})
    ph = hits('pio')
    pl['pio'].add(lambda t: {'mouth': 0.9 * pulse(t, ph, 0.8), 'sy': 0.05 * pulse(t, ph, 0.8)})
    for w in ORDER:
        st0 = START[w]
        pl[w].add(lambda t, st0=st0: {'tilt': 0.05 * math.sin((t - st0) / BEAT * math.pi)} if (st0 < t < STOP1 or TOG0 < t < FIN) else {})
    # 28: Dino rolls in a GIANT drum
    dino.walk(DINO0, DINO0 + 2.2, DINO[0], DINO[1], speed=3.0)
    dino.face(DINO0 + 2.25, 0.7, dur=0.3)
    dino.express(DINO0, STOP1 + 0.4, happy=1.0, mouth=0.8)
    for w, a in pl.items():
        a.look(DINO0 + 0.4, STOP1, x=-0.9, y=0.0)
    # 30.8: BOOM! BOOM! — everyone covers their ears
    for t in LOUD:
        dino.to(t - 0.25, t, armL=140, armR=140)
        dino.to(t, t + 0.15, armL=-30, armR=-30)
    for w, a in dict(pl, wini=wini).items():
        a.hop(LOUD[0] + 0.05, height=0.5, dur=0.4)
        a.to(LOUD[0] + 0.1, LOUD[0] + 0.3, armL=160, armR=160)
        a.express(LOUD[0], SOFT0 + 2.6, sad=0.8, happy=0.0, mouth=0.6, blink=0.0)
        a.to(34.2, 34.6, armL=0, armR=0)
        a.shake(32.2, 33.4)
    V.splash(s, LOUD[0] + 0.1, DINO[0] + 0.85, DINO[1] + 0.3, n=10, col=(0.5, 0.6, 1.0), seed=3, kind='drop')
    dino.express(STOP1 + 1.2, SOFT0 + 3.0, sad=1.0, mouth=0.3)
    dino.look(STOP1 + 1.2, SOFT0, x=0.6, y=-0.5)
    # 36.4: Wini shows him: softly...
    wini.walk(SOFT0 - 1.8, SOFT0 - 0.2, -1.55, 0.95, speed=4.0)
    wini.face(SOFT0 - 0.15, V.face(-1.55, 0.95, DINO[0], DINO[1], 0.5))
    wini.express(SOFT0 - 1.6, DUR, happy=1.0, mouth=0.4)
    wini.to(SOFT0, SOFT0 + 0.4, armL=90, armR=90)
    wini.to(SOFT0 + 0.5, SOFT0 + 2.0, armL=10, armR=10)
    dino.look(SOFT0, SOFTH[0], x=0.7, y=0.0)
    for t in SOFTH:
        dino.to(t - 0.3, t, armL=50, armR=50)
        dino.to(t, t + 0.2, armL=-10, armR=-10)
    dino.express(SOFTH[0] + 0.3, DUR, happy=1.0, mouth=0.7)
    for w, a in pl.items():
        a.express(SOFTH[0] + 0.3, DUR, happy=1.0, mouth=0.7)
        a.look(SOFTH[0], TOG0, x=-0.8, y=0.0)
    wini.jump_joy(SOFTH[1] + 0.3)
    wini.walk(TOG0 - 0.6, TOG0 + 0.6, CON[0], CON[1], speed=4.0)
    wini.face(TOG0 + 0.65, V.face(CON[0], CON[1], -0.6, -0.7, 0.45))
    dino.add(lambda t: {'armL': -10 + 50 * pulse(t, beats(TOG0, FIN, BEAT * 2), 0.6), 'armR': -10 + 50 * pulse(t, beats(TOG0, FIN, BEAT * 2), 0.6)}
             if TOG0 < t < FIN else {})
    # 53.8: ta-chan! and a bow
    for w, a in everyone.items():
        a.jump_joy(FIN + 0.05)
        a.look(FIN + 0.2, DUR, x=0.0, y=0.0)
    V.confetti(s, FIN, 0.0, -0.2, y=3.2, n=12, seed=7)
    for w, a in everyone.items():
        a.add(lambda t: {'sy': -0.08 * math.sin(min(1.0, (t - 56.0) / 0.6) * math.pi)} if 56.0 < t < 56.6 else {})
        a.dance(57.0, DUR, bpm=116, style=hash(w) % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (1.8, 1.4, 4.6), (2.4, 1.0, 0.4), 64)
        for w in ORDER:
            x, z = POS[w]
            c(START[w] - 0.3, (x + 0.5, 1.4, z + 3.6), (x, 0.9, z), 60)
        c(23.4, (-0.6, 1.8, 7.6), (-0.6, 1.0, -0.6), 74)
        c(DINO0 + 0.8, (-3.2, 1.6, 4.8), (-3.6, 1.1, 0.4), 64)
        c(LOUD[0] + 0.3, (-0.6, 1.8, 7.6), (-0.6, 1.1, -0.6), 74)
        c(SOFT0 - 0.4, (-3.0, 1.6, 5.2), (-2.6, 1.0, 0.5), 66)
        c(TOG0 + 0.6, (-0.8, 1.9, 8.4), (-0.8, 1.1, -0.4), 74)
        c(46.0, (-3.0, 1.6, 4.6), (-3.4, 1.2, 0.4), 64)
        c(49.0, (0.6, 1.4, 4.4), (0.4, 1.0, -0.7), 64)
        c(FIN - 0.2, (-0.8, 1.9, 8.4), (-0.8, 1.2, -0.4), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.3, 1.9, 7.8), (0.3, 0.8, -0.4), 50), None),
        (START['tito'] - 0.3, 'cut', ((-2.2, 1.3, 3.6), (-2.6, 0.7, -0.4), 50), None),
        (START['avellana'] - 0.3, 'cut', ((-1.0, 1.5, 3.4), (-1.35, 0.95, -0.85), 50), None),
        (START['lola'] - 0.3, 'cut', ((-0.3, 1.6, 3.4), (0.0, 1.0, -1.0), 50), None),
        (START['pio'] - 0.3, 'cut', ((0.4, 1.4, 3.0), (1.2, 0.8, -0.8), 50), None),
        (23.4, 'cut', ((0.3, 1.9, 7.8), (0.3, 0.8, -0.4), 50), None),
        (DINO0 + 0.8, 'cut', ((-1.6, 1.7, 6.2), (-2.6, 0.9, 0.0), 50), None),
        (LOUD[0] + 0.3, 'cut', ((-0.6, 1.9, 8.0), (-0.6, 0.9, -0.3), 50), None),
        (SOFT0 - 0.4, 'cut', ((-3.6, 1.5, 4.8), (-2.6, 0.9, 0.5), 50), None),
        (TOG0 + 0.6, 'cut', ((-0.6, 2.0, 8.4), (-0.6, 0.9, -0.3), 50), None),
        (47.0, 'cut', ((-2.2, 1.5, 4.6), (-2.8, 1.0, 0.0), 50), None),
        (50.0, 'cut', ((0.8, 1.5, 4.4), (0.4, 0.9, -0.7), 50), None),
        (FIN - 0.2, 'cut', ((-0.6, 2.1, 8.6), (-0.6, 1.0, -0.3), 50), None),
        (FIN - 0.1, 'move', ((-0.6, 1.8, 7.6), (-0.6, 1.0, -0.3), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    m.put(0.8, sfx.voice('wini', 'happy', 3, seed=1))
    m.put(3.6, sfx.sparkle(0.08))
    for t in hits('tito'):
        m.put(t, sfx.kick(0.2))
    for j, t in enumerate(hits('avellana')):
        m.put(t, sfx.shaker(0.06 if j % 2 else 0.04))
    for j, t in enumerate(hits('lola')):
        f = MEL[j % len(MEL)]
        if f:
            m.put(t, sfx.bell(f, 0.7, 0.07))
    for j, t in enumerate(hits('pio')):
        m.put(t, sfx.sweep(1300, 1700 if j % 2 else 1500, 0.35, 0.05))
    for t in beats(23.6, STOP1, BEAT * 4) + beats(TOG0 + 2.4, FIN, BEAT * 4):
        m.put(t, sfx.pluck_bass(130.81 if int((t - 23.6) / 2.4) % 2 == 0 else 174.61, 1.0, 0.12))
    m.put(DINO0 + 0.2, sfx.voice('dino', 'happy', 3, seed=2))
    for k in range(5):
        m.put(DINO0 + 0.4 * k, sfx.rattle(0.3, 0.05))
    for t in LOUD:
        m.put(t, sfx.kick(0.55))
        m.put(t + 0.02, sfx.crack(0.2))
    m.put(LOUD[0] + 0.2, sfx.voice('lola', 'gasp', 2, seed=3))
    m.put(LOUD[0] + 0.3, sfx.voice('pio', 'gasp', 2, seed=4))
    m.put(32.4, sfx.voice('avellana', 'sad', 3, seed=5))
    m.put(STOP1 + 1.4, sfx.voice('dino', 'sad', 3, seed=6))
    sfx.music_calm(m, STOP1 + 2.0, TOG0, gain=0.4, seed=311)
    m.put(SOFT0 + 0.2, sfx.voice('wini', 'talk', 4, amp=0.12, seed=7))
    for t in SOFTH:
        m.put(t, sfx.kick(0.12))
    m.put(SOFTH[1] + 0.3, sfx.voice('wini', 'laugh', 4, seed=8))
    for t in beats(TOG0, FIN, BEAT * 2):
        m.put(t, sfx.kick(0.13))
    m.put(FIN - 0.6, sfx.drumroll(0.6, 0.08))
    m.put(FIN, sfx.tada(0.18))
    m.put(FIN + 0.1, sfx.kick(0.25))
    m.put(FIN + 0.4, sfx.voice('tito', 'laugh', 4, seed=9))
    sfx.music(m, 57.0, DUR, bpm=116, mood='happy', seed=312, gain=0.5, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stor_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
