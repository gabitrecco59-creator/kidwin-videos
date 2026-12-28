"""Cuento: El tesoro escondido — El Abuelo Musgo le da un mapa a Wini. Siguen las pistas: 1 detrás del
árbol, 2 junto a la piedra, 3 al lado del arbusto... ¡la X! Dino ayuda a cavar, aparece un cofre:
3, 2, 1... ¡galletitas para todos! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El tesoro escondido'
HOOK = ['¡Seguimos', 'el mapa!']
END = '¡Encontramos el tesoro!'
MUSGO = (-4.5, 0.5)
SPOTS = [('tree', (-2.6, -2.4)), ('rock', (0.3, -2.9)), ('bush', (3.0, -2.2))]
T_S = [9.2, 15.6, 22.0]
X = (3.0, -1.1)                                     # where the treasure is
DIG0, DIG1 = 27.0, 31.0
COUNT = [32.6, 33.4, 34.2]
OPEN = 35.0
EAT = [40.0, 41.0, 42.0]
GROUP = ['wini', 'lola', 'pio']
OFF = {'wini': (0.0, 0.0), 'lola': (-0.9, 0.35), 'pio': (0.85, 0.35)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(T_S):
        out.append((t + 0.3, t + 2.2, [str(k + 1), 'pista' if k == 0 else 'pistas']))
    for k, t in enumerate(COUNT):
        out.append((t, t + 0.75, [str(3 - k), '...']))
    out.append((OPEN + 0.4, OPEN + 2.6, ['¡Galletitas!']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def hand(a, t, ox=0.55, oy=0.75, oz=0.3):
    st = a.state(t)
    r, sc = st['rot'], st['scale']
    wx = (math.cos(r) * ox + math.sin(r) * oz) * sc
    wz = (-math.sin(r) * ox + math.cos(r) * oz) * sc
    return st['x'] + wx, tl.ground_h(st['x'], st['z']) + (st['hop'] + oy) * sc, st['z'] + wz


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=2, flowers=True, house=True)
    s.prop('tree', x=SPOTS[0][1][0], z=SPOTS[0][1][1], p1=1, scale=1.3)
    s.prop('rock', x=SPOTS[1][1][0], z=SPOTS[1][1][1], scale=1.2)
    s.prop('bush', x=SPOTS[2][1][0], z=SPOTS[2][1][1], scale=1.3)
    musgo = s.actor('musgo', x=MUSGO[0], z=MUSGO[1], rot=0.6, scale=0.95)
    act = {'wini': s.actor('wini', x=-2.9, z=1.0, rot=-0.5),
           'lola': s.actor('lola', x=-1.3, z=1.4, rot=-0.3, scale=0.95),
           'pio': s.actor('pio', x=-0.5, z=1.1, rot=-0.3)}
    dino = s.actor('dino', x=7.6, z=0.2, rot=-1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(DIG0 - 2.4, visible=1.0)
    everyone = dict(act, musgo=musgo, dino=dino)
    wini = act['wini']

    # the map: from the Abuelo to Wini, held up
    mp = s.prop('map', x=0, z=0, y=1.0, scale=1.5, col=(0.93, 0.85, 0.65))
    mp.dyn = True
    mo = mp.state

    def mst(t):
        s0 = mo(t)
        if t < 1.4:
            x, y, z = hand(musgo, t, 0.4, 0.75, 0.45)
        elif t < 2.0:
            a = hand(musgo, 1.4, 0.4, 0.75, 0.45)
            b = hand(wini, t, 0.0, 1.0, 0.98)
            u = ease((t - 1.4) / 0.6)
            x, y, z = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 0.3 * math.sin(math.pi * u), a[2] + (b[2] - a[2]) * u
        else:
            x, y, z = hand(wini, t, 0.0, 1.0, 0.98)
        if t > DIG0 - 1.0:
            s0['visible'] = 0.0
        s0['x'], s0['y'], s0['z'] = x, y, z
        s0['rot'] = wini.state(t)['rot'] if t > 2.0 else 0.6
        return s0
    mp.state = mst

    # the three clue stars: pop up at each spot, then follow the group
    for k, (kind, (sx, sz)) in enumerate(SPOTS):
        st = s.prop('star', x=sx, z=sz, y=1.0, scale=0.55, col=(1.0, 0.85, 0.15))
        st.base['visible'] = 0.0
        st.set(T_S[k] - 0.2, visible=1.0)
        st.set(OPEN, visible=0.0)
        st.dyn = True
        so = st.state

        def sst(t, so=so, k=k, sx=sx, sz=sz):
            s0 = so(t)
            gy = tl.ground_h(sx, sz)
            px = sx + 0.5
            pz = sz + 0.3
            if t < T_S[k] + 1.2:
                u = ease((t - T_S[k] + 0.2) / 0.6)
                x, y, z = px, gy + 0.2 + 1.2 * u, pz
            else:
                w = wini.state(t)
                ang = t * 1.6 + k * 2.1
                tx, ty, tz = w['x'] + 0.9 * math.cos(ang), tl.ground_h(w['x'], w['z']) + 2.3 + 0.15 * math.sin(t * 3 + k), w['z'] + 0.5 * math.sin(ang)
                u = ease((t - T_S[k] - 1.2) / 0.8)
                x, y, z = px + (tx - px) * u, gy + 1.4 + (ty - gy - 1.4) * u, pz + (tz - pz) * u
            s0['x'], s0['y'], s0['z'] = x, y, z
            s0['p1'] = t * 1.5
            return s0
        st.state = sst

    # the chest rises out of the hole
    ch = s.prop('chest', x=X[0], z=X[1], scale=2.0, col=(0.6, 0.36, 0.16))
    ch.base['visible'] = 0.0
    ch.set(DIG1 - 0.6, visible=1.0)
    ch.dyn = True
    co = ch.state

    def cst(t):
        s0 = co(t)
        gy = tl.ground_h(*X)
        s0['y'] = gy - 0.55 * (1 - ease((t - DIG1 + 0.6) / 1.0))
        s0['p1'] = ease((t - OPEN) / 0.5)
        s0['rot'] = 0.0
        return s0
    ch.state = cst

    # cookies jump out of the chest, one for each friend
    eaters = ['wini', 'lola', 'pio', 'dino', 'musgo']
    for k, w in enumerate(eaters):
        c = s.prop('cookie', x=X[0], z=X[1], y=0.4, scale=1.3, col=(0.88, 0.62, 0.3))
        c.base['visible'] = 0.0
        c.set(OPEN + 0.3 + 0.25 * k, visible=1.0)
        c.dyn = True
        cco = c.state
        a = everyone[w]

        def ckst(t, cco=cco, k=k, a=a, w=w):
            s0 = cco(t)
            t0 = OPEN + 0.3 + 0.25 * k
            gy = tl.ground_h(*X) + 0.45
            hx, hy, hz = hand(a, t, 0.45 if w != 'musgo' else 0.35, 0.8 if w != 'dino' else 1.3, 0.35)
            u = ease((t - t0) / 0.7)
            s0['x'] = X[0] + (hx - X[0]) * u
            s0['y'] = gy + (hy - gy) * u + 1.0 * math.sin(math.pi * u)
            s0['z'] = X[1] + (hz - X[1]) * u
            bites = sum(1 for e in EAT if t > e + 0.15 * k)
            s0['scale'] *= max(0.0, 1 - 0.33 * bites)
            if bites >= 3:
                s0['visible'] = 0.0
            return s0
        c.state = ckst

    # 0-6: the Abuelo gives Wini a map
    musgo.express(0.2, DUR, happy=1.0, mouth=0.6)
    musgo.to(0.6, 1.0, armR=90)
    musgo.to(1.6, 1.9, armR=0)
    for w, a in act.items():
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
        a.look(0.6, 2.2, x=-0.8, y=0.1)
    wini.to(1.6, 2.0, armL=100, armR=100)
    wini.hop(2.3, height=0.35, dur=0.4)
    for w in ('lola', 'pio'):
        act[w].look(2.2, 5.6, x=-0.4, y=0.3)
    # 6-24: follow the clues: 1 the tree, 2 the rock, 3 the bush
    for k, (kind, (sx, sz)) in enumerate(SPOTS):
        t = T_S[k]
        gx, gz = sx + 1.5, sz + 0.7
        for w, a in act.items():
            ox, oz = OFF[w]
            a.walk(t - 3.2 + 0.15 * (w == 'pio'), t - 0.6, gx + ox, gz + oz)
            a.face(t - 0.55, V.face(gx + ox, gz + oz, sx, sz, 0.5))
            a.look(t - 0.2, t + 1.4, y=0.6)
        for w, a in act.items():
            a.hop(t + 0.5 + 0.12 * GROUP.index(w), height=0.45, dur=0.4)
    # 24.6: the X! Dino comes to dig
    xs = (X[0] - 0.6, X[1] + 1.2)
    for w, a in act.items():
        ox, oz = OFF[w]
        gx2, gz2 = X[0] - 1.0 + ox * 1.1, X[1] - 0.9 - oz * 0.8
        a.walk(24.4, 26.2, gx2, gz2)
        a.face(26.25, V.face(gx2, gz2, X[0], X[1] + 0.6, 0.6))
        a.look(26.3, OPEN + 1.0, y=-0.3)
    dino.walk(DIG0 - 2.4, DIG0 - 0.2, X[0] + 1.1, X[1] + 0.3)
    dino.face(DIG0 - 0.15, -1.3, dur=0.3)
    dino.express(DIG0 - 2.4, DUR, happy=1.0, mouth=0.7)
    for k in range(8):
        t = DIG0 + 0.5 * k
        dino.to(t, t + 0.2, armL=90, armR=90)
        dino.to(t + 0.25, t + 0.45, armL=-20, armR=-20)
        V.splash(s, t + 0.25, X[0] + 0.2, X[1], n=5, col=(0.55, 0.38, 0.2), seed=20 + k, kind='drop', scale=0.7)
    # 32.6: 3, 2, 1... open!
    for t in COUNT:
        for w, a in everyone.items():
            a.add(lambda tt, t=t: {'sy': 0.05 * math.sin((tt - t) / 0.75 * math.pi)} if t < tt < t + 0.75 else {})
    V.confetti(s, OPEN + 0.1, X[0], X[1], y=2.4, n=10, seed=5)
    for w, a in everyone.items():
        a.express(OPEN, DUR, happy=1.0, mouth=1.0)
    for k, w in enumerate(eaters):
        a = everyone[w]
        a.to(OPEN + 0.6 + 0.25 * k, OPEN + 0.9 + 0.25 * k, armR=90)
        a.hop(OPEN + 1.0 + 0.25 * k, height=0.35, dur=0.35)
    musgo.walk(OPEN - 9.0, OPEN - 1.0, X[0] - 2.4, X[1] + 0.4, speed=2.5)
    musgo.face(OPEN - 0.9, 0.3)
    # 40-43: yum, yum, yum
    for e in EAT:
        for k, w in enumerate(eaters):
            everyone[w].talk(e + 0.15 * k, e + 0.15 * k + 0.5)
    V.hearts(s, 44.0, X[0] - 0.6, X[1] + 0.6, n=4, seed=8, y=2.2, dur=3.0)
    # 48-62: dance
    V.confetti(s, 48.4, X[0] - 0.6, X[1] + 0.6, y=3.0, n=10, seed=9)
    for j, (w, a) in enumerate(everyone.items()):
        a.dance(48.8, DUR, bpm=114, style=j % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (-3.4, 1.6, 5.6), (-3.6, 1.2, 0.7), 66)
        c(2.4, (-2.9, 1.7, 4.4), (-2.9, 1.5, 1.0), 60)
        c(5.4, (-1.6, 2.2, 6.4), (-1.8, 1.0, -1.0), 70)
        for k, (kind, (sx, sz)) in enumerate(SPOTS):
            c(T_S[k] - 1.6, (sx + 1.0, 2.0, sz + 6.4), (sx + 1.0, 1.0, sz + 0.3), 70)
        c(DIG0 - 0.4, (2.4, 1.8, 4.8), (2.6, 1.0, -0.9), 68)
        c(OPEN - 0.6, (2.4, 1.8, 4.4), (2.7, 1.0, -1.0), 66)
        c(OPEN + 2.4, (2.2, 1.5, 4.6), (2.2, 1.2, -0.6), 66)
        c(48.4, (2.2, 1.6, 5.0), (2.2, 1.2, -0.6), 68)
        V.cams(s, aspect, sh)
        return s
    sh = [(0.0, 'cut', ((-3.0, 1.7, 5.6), (-3.4, 1.1, 0.6), 50), None),
          (2.4, 'cut', ((-2.7, 1.7, 4.0), (-2.9, 1.5, 1.0), 50), None),
          (5.6, 'cut', ((0.0, 2.6, 7.6), (0.0, 0.8, -1.2), 50), None)]
    for k, (kind, (sx, sz)) in enumerate(SPOTS):
        sh.append((T_S[k] - 1.0, 'cut', ((sx + 1.0, 1.9, sz + 5.8), (sx + 0.9, 0.9, sz + 0.2), 50), None))
    sh += [(DIG0 - 0.4, 'cut', ((2.4, 2.0, 5.6), (2.6, 0.9, -1.0), 50), None),
           (OPEN - 0.6, 'cut', ((2.7, 1.6, 3.6), (2.8, 0.8, -1.1), 50), None),
           (OPEN + 2.4, 'cut', ((1.8, 2.1, 6.4), (2.2, 1.2, -0.6), 50), None),
           (48.4, 'cut', ((1.8, 2.2, 7.0), (2.2, 1.3, -0.6), 50), None),
           (48.5, 'move', ((1.8, 2.0, 6.0), (2.2, 1.3, -0.6), 50), None, DUR)]
    V.cams(s, aspect, sh)
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 6.0, gain=0.55, seed=381)
    m.put(0.8, sfx.voice('musgo', 'happy', 3, seed=1))
    m.put(1.6, sfx.whoosh(0.3, 0.05))
    m.put(2.3, sfx.voice('wini', 'happy', 3, seed=2))
    sfx.music(m, 6.0, DIG0, bpm=96, mood='happy', seed=382, gain=0.4, drums=False)
    for k, t in enumerate(T_S):
        m.put(t, sfx.sparkle(0.1))
        m.put(t + 0.2, sfx.bell(659.25 * 2 ** ([0, 4, 7][k] / 12), 0.7, 0.09))
        m.put(t + 0.5, sfx.voice(GROUP[k], 'laugh', 3, amp=0.12, seed=10 + k))
    m.put(DIG0 - 2.0, sfx.voice('dino', 'happy', 3, seed=20))
    for k in range(8):
        m.put(DIG0 + 0.5 * k + 0.25, sfx.shaker(0.06))
    m.put(DIG1 - 0.4, sfx.boing(0.12))
    for k, t in enumerate(COUNT):
        m.put(t, sfx.bell(392 + 98 * k, 0.6, 0.09))
    m.put(OPEN, sfx.tada(0.18))
    m.put(OPEN + 0.1, sfx.sparkle(0.12))
    for k in range(5):
        m.put(OPEN + 0.3 + 0.25 * k, sfx.pop(0.12))
    sfx.music_calm(m, OPEN + 1.0, 48.4, gain=0.45, seed=383)
    for e in EAT:
        for k in range(5):
            m.put(e + 0.15 * k, sfx.shaker(0.04))
    m.put(44.0, sfx.sparkle(0.08))
    m.put(48.4, sfx.tada(0.14))
    sfx.music(m, 48.6, DUR, bpm=114, mood='happy', seed=384, gain=0.55, drums=True)
    m.put(49.0, sfx.voice('dino', 'laugh', 4, seed=30)); m.put(49.4, sfx.voice('lola', 'laugh', 4, seed=31))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stte_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
