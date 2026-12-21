"""Cuento: La Navidad del valle — los amigos decoran un pino con bolitas de colores (contamos 1 a 4),
Dino vuela a poner la estrella, se prenden las lucecitas y el Abuelo Musgo trae regalos. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'La Navidad del valle'
HOOK = ['¡Vamos a', 'armar el arbolito!']
END = '¡Feliz Navidad!'
TX, TZ, TS = 0.0, -2.2, 2.0                 # the pine
SPOTS = [(-0.75, 0.55), (0.75, 0.6), (-0.35, 1.05), (0.4, 1.1)]
BCOL = [(1.0, 0.2, 0.2), (0.25, 0.45, 1.0), (1.0, 0.85, 0.1), (1.0, 0.5, 0.75)]
BNAME = ['roja', 'azul', 'amarilla', 'rosa']
T_OR = [5.0, 8.2, 11.4, 14.6]
TOP = (TX, (2.75 + 0.05) * TS, TZ)
STAR_UP = 22.4                              # Dino takes the star
STAR_ON = 26.0
LIGHTS = 26.4
MUSGO0 = 30.6
GIFT0 = 36.6
OPEN = 41.2
HOME = {'lola': (-3.3, 0.3), 'pio': (-2.2, 1.0), 'wini': (2.2, 1.0), 'avellana': (3.3, 0.3)}


def _taper(p, a, b, r1, r2):
    ba = [b[i] - a[i] for i in range(3)]
    l2 = sum(v * v for v in ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    pa = [p[i] - a[i] for i in range(3)]
    y = sum(pa[i] * ba[i] for i in range(3))
    z = y - l2
    w = [pa[i] * l2 - ba[i] * y for i in range(3)]
    x2 = sum(v * v for v in w)
    y2 = y * y * l2
    z2 = z * z * l2
    k = (1 if rr > 0 else -1) * rr * rr * x2
    if (1 if z > 0 else -1) * a2 * z2 > k:
        return math.sqrt(x2 + z2) * il2 - r2
    if (1 if y > 0 else -1) * a2 * y2 < k:
        return math.sqrt(x2 + y2) * il2 - r1
    return (math.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1


def pine_sdf(x, y, z):
    p = (x, y, z)
    return min(_taper(p, (0, 0.32, 0), (0, 1.5, 0), 1.1, 0.06),
               _taper(p, (0, 1.0, 0), (0, 2.15, 0), 0.85, 0.05),
               _taper(p, (0, 1.7, 0), (0, 2.75, 0), 0.6, 0.03))


def surf(x, y, dirx=0.0):
    """world-free local surface point along the horizontal direction (dirx, 1) from the axis."""
    n = math.hypot(dirx, 1.0)
    dx, dz = dirx / n, 1.0 / n
    lo, hi = 0.0, 2.0
    for _ in range(30):
        mid = (lo + hi) * 0.5
        if pine_sdf(dx * mid, y, dz * mid) < 0:
            lo = mid
        else:
            hi = mid
    return dx * lo, dz * lo


def spot(k):
    dirx, y = SPOTS[k]
    lx, lz = surf(0.0, y, dirx)
    return (TX + lx * TS, y * TS, TZ + lz * TS + 0.12)


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(T_OR):
        out.append((t + 1.9, t + 3.4, [str(k + 1), BNAME[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('night', aspect)
    V.meadow(s, variant=0, flowers=False, house=True)
    s.prop('pine', x=TX, z=TZ, scale=TS, col=(0.12, 0.5, 0.25))
    order = ['lola', 'pio', 'avellana', 'wini']
    act = {}
    for kind, (x, z) in HOME.items():
        act[kind] = s.actor(kind, x=x, z=z, rot=0.0, scale=0.95 if kind in ('lola', 'avellana') else 1.0)
    wini = act['wini']
    dino = s.actor('dino', x=6.0, z=0.4, rot=-1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(20.4, visible=1.0)
    musgo = s.actor('musgo', x=-5.8, z=1.0, rot=1.3, scale=0.95)
    musgo.base['visible'] = 0.0
    musgo.set(MUSGO0, visible=1.0)

    # 0-4: it's Christmas!
    for kind, a in act.items():
        a.express(0.2, 4.4, happy=1.0, mouth=0.6)
        a.look(0.4, 4.0, y=0.6)
    wini.jump_joy(1.4)

    # 4-17: each friend hangs a ball on the pine: 1, 2, 3, 4
    for k, kind in enumerate(order):
        a = act[kind]
        hx, hz = HOME[kind]
        sx, sy, sz = spot(k)
        t = T_OR[k]
        stand = (sx + (0.2 if sx > TX else -0.2), sz + 0.8)
        ball = s.prop('ball', x=hx, z=hz, scale=0.45, col=BCOL[k], p2=1.0)
        ball.dyn = True
        borig = ball.state

        def bst(tt, a=a, t=t, sx=sx, sy=sy, sz=sz, borig=borig):
            s0 = borig(tt)
            if tt < t + 1.5:
                st = a.state(tt)
                s0['x'], s0['z'] = st['x'] + math.sin(st['rot']) * 0.4, st['z'] + math.cos(st['rot']) * 0.4
                s0['y'] = tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.5) * st['scale']
            elif tt < t + 1.9:
                u = (tt - t - 1.5) / 0.4
                st = a.state(t + 1.5)
                x0, z0 = st['x'] + math.sin(st['rot']) * 0.4, st['z'] + math.cos(st['rot']) * 0.4
                y0 = (st['hop'] + 0.5) * st['scale']
                s0['x'], s0['z'] = x0 + (sx - x0) * u, z0 + (sz - z0) * u
                s0['y'] = y0 + (sy - 0.2 - y0) * u + 0.6 * math.sin(math.pi * u)
            else:
                s0['x'], s0['y'], s0['z'] = sx, sy - 0.2, sz
            return s0
        ball.state = bst
        ball.base['visible'] = 0.0
        ball.set(t - 0.6, visible=1.0)
        a.walk(t, t + 1.4, stand[0], stand[1])
        a.face(t + 1.45, V.face(stand[0], stand[1], sx, sz - 0.3, 0.4), dur=0.2)
        a.hop(t + 1.5, height=0.7, dur=0.45)
        a.express(t + 1.9, t + 3.4, happy=1.0, mouth=0.9)
        a.walk(t + 2.2, t + 3.0, hx, hz)
        a.face(t + 3.05, 0.0)
        for kind2, b in act.items():
            if b is not a:
                b.look(t + 1.0, t + 2.4, x=max(-1.0, min(1.0, (sx - HOME[kind2][0]) * 0.4)), y=0.4)

    # 17-26: the star on top; Wini can't reach it, Dino flies it up
    star = s.prop('star', x=1.2, z=1.0, y=0.8, scale=0.6, col=(1.0, 0.85, 0.2))
    star.dyn = True
    sorig = star.state

    def wini_hand(t):
        st = wini.state(t)
        return (st['x'] - 0.1, tl.ground_h(st['x'], st['z']) + (st['hop'] + 1.0) * st['scale'], st['z'] + 0.3)

    def dino_hand(t):
        st = dino.state(t)
        return (st['x'] - 0.05, tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.75) * st['scale'], st['z'] + 0.35)

    def sst(t):
        s0 = sorig(t)
        if t < STAR_UP:
            s0['x'], s0['y'], s0['z'] = wini_hand(t)
            s0['y'] -= 0.25
        elif t < STAR_ON:
            s0['x'], s0['y'], s0['z'] = dino_hand(t)
            s0['y'] -= 0.25
        else:
            s0['x'], s0['y'], s0['z'] = TOP[0], TOP[1] - 0.2, TOP[2]
            s0['rot'] = 0.15 * math.sin(t * 1.5)
        s0['p2'] = 0.0 if t < LIGHTS else min(1.0, (t - LIGHTS) * 1.5)
        return s0
    star.state = sst
    star.base['visible'] = 0.0
    star.set(16.8, visible=1.0)
    wini.walk(17.0, 18.0, TX + 1.3, TZ + 2.6)
    wini.face(18.05, -0.3)
    wini.look(18.0, 22.4, y=0.9)
    wini.hop(18.6, height=0.9, dur=0.55)
    wini.hop(19.8, height=1.0, dur=0.55)
    wini.express(20.6, 22.0, sad=0.7, mouth=0.3)
    # Dino flies in
    dino.add(lambda t: {'ex1': (t - 20.4) * 30} if 20.4 < t < 29.0 else {})
    dino.to(20.4, 22.2, x=TX + 2.1, z=TZ + 2.7, fly=0.6)
    dino.express(20.4, DUR, happy=1.0, mouth=0.7)
    dino.to(22.6, STAR_ON - 0.1, x=TX + 0.35, z=TZ + 0.6, fly=(TOP[1] - 0.6) / 0.9)
    dino.to(STAR_ON + 0.6, 28.6, x=4.2, z=1.0, fly=0.0)
    dino.face(28.7, -0.2)
    wini.express(22.4, 26.0, happy=1.0, mouth=0.7)
    for kind, a in act.items():
        a.look(22.6, 26.4, y=1.0)

    # 26.4: lights on!
    cols = [(1, 0.3, 0.3), (1, 0.9, 0.3), (0.4, 0.6, 1), (0.4, 1, 0.5), (1, 0.55, 0.85)]
    lights = [(-0.9, 0.5), (-0.3, 0.45), (0.35, 0.5), (0.95, 0.45), (-0.6, 0.85), (0.1, 0.8), (0.7, 0.85),
              (-0.5, 1.3), (0.15, 1.25), (0.6, 1.35), (-0.35, 1.75), (0.3, 1.8), (-0.1, 2.2), (0.25, 2.35)]
    for k, (dirx, yy) in enumerate(lights):
        lx, lz = surf(0.0, yy, dirx)
        L = s.prop('star', x=TX + lx * TS, z=TZ + lz * TS + 0.08, y=yy * TS - 0.14, scale=0.28, col=cols[k % 5])
        L.base['visible'] = 0.0
        L.set(LIGHTS + 0.12 * k, visible=1.0)
        L.add(lambda t, k=k: {'p2': 0.8 + 0.4 * math.sin(t * 4 + k)})
    for kind, a in act.items():
        a.express(LIGHTS, 29.0, mouth=1.0, happy=0.8)
    for kind, a in act.items():
        a.jump_joy(29.2 + 0.15 * list(act).index(kind))

    # 30.6: the Abuelo Musgo arrives with presents
    musgo.walk(MUSGO0, 36.2, -0.3, 1.3, speed=3.0)
    musgo.face(36.3, 0.0)
    musgo.express(MUSGO0, DUR, happy=1.0, mouth=0.5)
    for kind, a in act.items():
        a.look(MUSGO0 + 0.5, 36.0, x=-0.7)
        a.express(MUSGO0 + 0.5, 36.0, mouth=0.8)
    gcols = [(0.9, 0.2, 0.25), (0.2, 0.55, 0.9), (0.95, 0.75, 0.2), (0.6, 0.35, 0.9)]
    for k, kind in enumerate(order):
        a = act[kind]
        hx, hz = HOME[kind]
        tgx, tgz = hx, hz + 0.6
        g = s.prop('gift', x=0, z=0, scale=0.45, col=gcols[k])
        g.base['visible'] = 0.0
        g.set(MUSGO0, visible=1.0)
        g.dyn = True
        gorig = g.state
        tf = GIFT0 + k * 0.9

        def gst(t, k=k, tf=tf, tgx=tgx, tgz=tgz, gorig=gorig):
            s0 = gorig(t)
            m = musgo.state(min(t, tf))
            mx, mz = m['x'], m['z']
            my = tl.ground_h(mx, mz) + 0.78 * m['scale'] + k * 0.27
            if t < tf:
                s0['x'], s0['y'], s0['z'] = mx, my, mz
            elif t < tf + 0.7:
                u = (t - tf) / 0.7
                s0['x'] = mx + (tgx - mx) * u
                s0['z'] = mz + (tgz - mz) * u
                s0['y'] = my * (1 - u) + 1.2 * math.sin(math.pi * u)
            else:
                s0['x'], s0['y'], s0['z'] = tgx, 0.0, tgz
            s0['p1'] = 0.0 if t < OPEN + 0.2 * k else min(1.0, (t - OPEN - 0.2 * k) * 2.5)
            return s0
        g.state = gst
        a.jump_joy(tf + 0.8, height=0.5)
        a.express(tf + 0.7, DUR, happy=1.0, mouth=0.8)
        a.look(tf + 0.8, OPEN + 1.2, y=-0.5)
        V.confetti(s, OPEN + 0.2 * k + 0.2, tgx, tgz, y=0.5, n=8, seed=40 + k, dur=1.6)
    V.hearts(s, OPEN + 1.2, 0.0, 1.0, n=6, seed=7, y=1.6, dur=3.0)

    # 45-62: dance around the tree
    for j, (kind, a) in enumerate(act.items()):
        a.dance(45.0, DUR, bpm=112, style=j % 3)
    dino.dance(45.0, DUR, bpm=112, style=2)
    musgo.add(lambda t: {'tilt': 0.1 * math.sin((t - 45) * 3.0)} if t > 45 else {})

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov, move=None):
            if move is None:
                sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
            else:
                sh.append((t, 'move', (pos, tgt, fov), (pos, tgt, fov), move))
        c(0.0, (0.0, 1.8, 9.0), (0.0, 2.4, -1.5), 72)
        for k, t in enumerate(T_OR):
            sx, sy, sz = spot(k)
            c(t - 0.2, (sx * 0.6, 1.4, sz + 5.2), (sx * 0.8, 1.3, sz), 66)
        c(16.8, (1.0, 1.4, 5.4), (0.8, 1.8, -0.5), 66)
        c(21.8, (0.6, 1.4, 9.4), (0.2, 3.4, -2.2), 72)
        c(LIGHTS - 0.2, (0.0, 1.8, 9.8), (0.0, 2.8, -2.2), 72)
        c(MUSGO0 + 0.2, (-1.2, 1.4, 7.2), (-1.6, 1.0, 0.8), 68)
        c(OPEN - 0.6, (0.0, 1.6, 7.6), (0.0, 1.2, 0.6), 72)
        c(45.0, (0.0, 1.8, 10.0), (0.0, 2.6, -1.8), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.2, 10.6), (0.0, 2.2, -1.5), 50), None),
        (4.6, 'cut', ((0.0, 1.9, 7.2), (0.0, 1.6, -1.2), 52), None),
        (16.8, 'cut', ((1.8, 1.5, 6.4), (1.2, 1.8, -1.0), 50), None),
        (21.8, 'cut', ((0.8, 1.6, 10.6), (0.2, 3.4, -2.2), 54), None),
        (LIGHTS - 0.2, 'cut', ((0.0, 2.0, 10.8), (0.0, 2.7, -2.2), 52), None),
        (MUSGO0 + 0.2, 'cut', ((-0.6, 1.7, 8.0), (-0.6, 1.3, 0.0), 52), None),
        (OPEN - 0.6, 'cut', ((0.0, 1.5, 7.0), (0.0, 1.0, 0.6), 56), None),
        (45.0, 'cut', ((0.0, 2.0, 11.0), (0.0, 2.6, -1.8), 52), None),
        (45.1, 'move', ((0.0, 1.8, 9.6), (0.0, 2.5, -1.8), 52), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, LIGHTS, bpm=100, mood='happy', seed=241, gain=0.45, drums=False)
    m.put(0.4, sfx.sparkle(0.08)); m.put(1.4, sfx.voice('wini', 'laugh', 4, seed=1))
    notes = [523.25, 659.25, 783.99, 1046.5]
    for k, t in enumerate(T_OR):
        m.put(t + 1.5, sfx.boing(0.1))
        m.put(t + 1.9, sfx.marimba(notes[k], 0.7, 0.2)); m.put(t + 1.95, sfx.sparkle(0.07))
    m.put(18.6, sfx.boing(0.12)); m.put(19.8, sfx.boing(0.12))
    m.put(20.8, sfx.voice('wini', 'sad', 2, amp=0.12, seed=2))
    m.put(20.6, sfx.voice('dino', 'happy', 3, seed=3))
    t = 20.6
    while t < 26.0:
        m.put(t, sfx.whoosh(0.18, 0.04)); t += 0.24
    m.put(STAR_ON, sfx.pop(0.18))
    m.put(LIGHTS, sfx.drumroll(0.9, 0.06))
    for k in range(12):
        m.put(LIGHTS + 0.12 * k, sfx.marimba(1046.5 * 2 ** ((k % 5) * 2 / 12), 0.3, 0.08))
    m.put(LIGHTS + 1.5, sfx.tada(0.16))
    m.put(LIGHTS + 1.6, sfx.voice('pio', 'wow', 2, seed=4)); m.put(LIGHTS + 1.9, sfx.voice('lola', 'wow', 2, seed=5))
    sfx.music(m, LIGHTS + 1.0, DUR, bpm=112, mood='happy', seed=242, gain=0.55, drums=True)
    m.put(MUSGO0 + 0.4, sfx.voice('musgo', 'happy', 3, seed=6))
    for k in range(4):
        m.put(GIFT0 + k * 0.9, sfx.whoosh(0.6, 0.06)); m.put(GIFT0 + k * 0.9 + 0.7, sfx.pop(0.14))
    for k in range(4):
        m.put(OPEN + 0.2 * k + 0.2, sfx.pop(0.16))
    m.put(OPEN + 0.4, sfx.sparkle(0.12))
    m.put(OPEN + 0.9, sfx.voice('avellana', 'laugh', 4, seed=7)); m.put(OPEN + 1.1, sfx.voice('wini', 'laugh', 4, seed=8))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stna_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
