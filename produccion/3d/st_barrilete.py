"""Cuento: El barrilete de Pío — un día de viento Pío remonta su barrilete; una ráfaga se lo lleva
y queda enganchado en un árbol. Dino vuela, lo rescata y después vuela al lado del barrilete. ~62 s."""
import math
import random
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El barrilete de Pío'
HOOK = ['¡Arriba,', 'barrilete!']
END = '¡Gracias, Dino!'
TRX, TRZ = 3.7, -1.8                      # the tree where it gets stuck
STUCK = (TRX - 0.7, 3.0, TRZ + 1.5)
P0 = (-2.6, 0.7)                          # Pío starts
P1 = (0.6, 0.8)                           # Pío after running
RUN0, RUN1 = 4.0, 9.0
GUST = 20.4
DINO0 = 29.6
GRAB = 35.4
GIVE = 38.4
AGAIN = 41.0
NDOT = 14


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True, house=False)
    s.prop('tree', x=TRX, z=TRZ, p1=1, scale=1.35)
    pio = s.actor('pio', x=P0[0], z=P0[1], rot=0.3)
    wini = s.actor('wini', x=-0.9, z=-0.2, rot=0.2)
    lola = s.actor('lola', x=-1.9, z=-0.6, rot=0.3, scale=0.95)
    dino = s.actor('dino', x=6.5, z=0.3, rot=-1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(DINO0, visible=1.0)

    def hand(t):
        a = pio.state(t)
        r = a['rot']
        sc = a['scale']
        return (a['x'] + (math.cos(r) * 0.42 + math.sin(r) * 0.15) * sc,
                tl.ground_h(a['x'], a['z']) + (a['hop'] + 0.75) * sc,
                a['z'] + (-math.sin(r) * 0.42 + math.cos(r) * 0.15) * sc)

    def flying(t, base):
        return (base[0] - 1.8 + 0.5 * math.sin(t * 1.3),
                base[1] + 4.0 + 0.3 * math.sin(t * 1.9),
                base[2] - 2.6 + 0.2 * math.sin(t * 0.9))

    def dino_hand(t):
        a = dino.state(t)
        return (a['x'] - 0.1, tl.ground_h(a['x'], a['z']) + (a['hop'] + 0.55) * a['scale'], a['z'] + 0.35)

    def kite_pos(t):
        if t < RUN0:
            hx, hy, hz = hand(t)
            return (hx + 0.5, hy + 0.6, hz - 0.2)
        if t < 12.0:
            u = ease((t - RUN0) / 8.0)
            hx, hy, hz = hand(t)
            fx, fy, fz = flying(t, (hx, hy, hz))
            return (hx + (fx - hx) * u, hy + 0.35 + (fy - hy - 0.35) * u, hz + (fz - hz) * u)
        if t < GUST:
            return flying(t, hand(t))
        if t < GUST + 3.4:
            u = ease((t - GUST) / 3.4)
            x0, y0, z0 = flying(GUST, hand(GUST))
            return (x0 + (STUCK[0] - x0) * u, y0 + (STUCK[1] - y0) * u + 1.6 * math.sin(math.pi * u), z0 + (STUCK[2] - z0) * u)
        if t < GRAB:
            return (STUCK[0] + 0.05 * math.sin(t * 7), STUCK[1], STUCK[2])
        if t < GIVE:
            return dino_hand(t)
        if t < AGAIN:
            hx, hy, hz = hand(t)
            return (hx + 0.5, hy + 0.6, hz - 0.2)
        u = ease((t - AGAIN) / 4.0)
        hx, hy, hz = hand(t)
        fx, fy, fz = flying(t, (hx, hy, hz))
        return (hx + (fx - hx) * u, hy + 0.35 + (fy - hy - 0.35) * u, hz + (fz - hz) * u)

    kite = s.prop('kite', x=P0[0], z=P0[1], y=1.0, scale=1.7, col=(1.0, 0.35, 0.35))
    kite.dyn = True
    korig = kite.state

    def kst(t):
        s0 = korig(t)
        s0['x'], s0['y'], s0['z'] = kite_pos(t)
        air = (RUN0 + 1.0 < t < GRAB) or t > AGAIN + 0.5
        s0['p1'] = (0.25 * math.sin(t * 2.3) + (0.6 * math.sin(t * 9) if GUST < t < GUST + 3.4 else 0.0)) if air else 0.1
        s0['p2'] = t * 5.0
        s0['rot'] = 0.0
        return s0
    kite.state = kst

    # the string: a sagging line of dots from Pío's hand to the kite
    for k in range(NDOT):
        u = (k + 1) / (NDOT + 1.0)
        d = s.prop('dot', x=0, z=0, y=0)
        d.dyn = True
        dorig = d.state

        def dst(t, u=u, dorig=dorig):
            s0 = dorig(t)
            on = (RUN0 + 0.6 < t < GUST) or (t > AGAIN + 0.6)
            s0['visible'] = 1.0 if on else 0.0
            hx, hy, hz = hand(t)
            kx, ky, kz = kite_pos(t)
            ky -= 0.95
            s0['x'] = hx + (kx - hx) * u
            s0['y'] = hy + (ky - hy) * u - 0.35 * math.sin(math.pi * u)
            s0['z'] = hz + (kz - hz) * u
            return s0
        d.state = dst

    # wind: leaves blowing across
    rnd = random.Random(5)
    for k in range(9):
        y0, z0, ph, sp = rnd.uniform(0.4, 3.2), rnd.uniform(-2.5, 1.5), rnd.random(), rnd.uniform(0.18, 0.3)
        lf = s.prop('leaf', x=0, z=z0, y=y0, scale=1.2, col=(0.5 + 0.4 * rnd.random(), 0.75, 0.25))
        lf.dyn = True
        lorig = lf.state

        def lst(t, y0=y0, z0=z0, ph=ph, sp=sp, lorig=lorig):
            s0 = lorig(t)
            g = 2.2 if GUST - 0.4 < t < GUST + 3.6 else 1.0
            u = (t * sp * g + ph) % 1.0
            s0['x'] = -7.0 + 14.0 * u
            s0['y'] = y0 + 0.4 * math.sin(t * 2.0 + ph * 6)
            s0['z'] = z0
            s0['rot'] = t * 3.0 + ph * 6
            return s0
        lf.state = lst

    # 0-4: Pío shows his kite
    pio.express(0.2, 4.0, happy=1.0, mouth=0.7)
    pio.to(0.2, 0.5, armR=60)
    for a in (wini, lola):
        a.express(0.4, 12.0, happy=1.0, mouth=0.5)
        a.look(0.4, 3.6, x=-0.6)
    # 4-12: he runs and the kite goes up
    pio.walk(RUN0, RUN1, P1[0], P1[1], speed=12.0)
    pio.face(RUN1 + 0.1, -0.4)
    pio.express(RUN0, 20.0, happy=1.0, mouth=0.8)
    pio.look(RUN1, GUST, x=-0.5, y=0.9)
    for a in (wini, lola):
        a.look(RUN0 + 2.0, GUST, x=-0.3, y=0.8)
    wini.jump_joy(10.6)
    lola.jump_joy(11.0)
    # 12-20: flying high
    pio.hop(14.0, height=0.3, dur=0.35)
    pio.hop(16.5, height=0.3, dur=0.35)
    wini.wave(13.0, 17.0, 'R')
    lola.hops(15.0, [(-1.7, -0.5), (-1.9, -0.6)], gap=0.8, height=0.4)
    # 20.4: a big gust! the string slips and the kite goes to the tree
    pio.to(GUST - 0.2, GUST + 0.2, armR=-60)
    pio.shake(GUST - 0.2, GUST + 0.4, amt=0.12)
    for a in (pio, wini, lola):
        a.express(GUST, 24.0, mouth=1.0)
        a.look(GUST + 0.4, 29.0, x=0.7, y=0.9)
    pio.walk(GUST + 0.6, GUST + 2.6, TRX - 1.6, TRZ + 2.2)
    wini.walk(GUST + 1.0, GUST + 3.0, TRX - 0.1, TRZ + 2.3)
    lola.walk(GUST + 1.2, GUST + 3.4, TRX - 2.7, TRZ + 1.8)
    pio.express(24.0, DINO0 + 2.0, sad=1.0, mouth=0.3)
    for a in (wini, lola):
        a.express(24.0, DINO0 + 1.0, sad=0.6, mouth=0.3)
    wini.hop(25.4, height=1.0, dur=0.6)
    wini.to(25.4, 25.6, armR=120)
    wini.to(26.4, 26.6, armR=-33)
    lola.hop(27.0, height=1.1, dur=0.6)
    # 29.6: Dino flies in and gets it
    dino.add(lambda t: {'ex1': (t - DINO0) * 30} if DINO0 < t < GIVE + 0.2 or t > AGAIN + 1.0 else {})
    dino.to(DINO0, DINO0 + 2.2, x=TRX + 0.8, z=TRZ + 2.4, fly=1.2)
    dino.express(DINO0, DUR, happy=1.0, mouth=0.7)
    dino.to(DINO0 + 2.6, GRAB - 0.2, x=STUCK[0] + 0.2, z=STUCK[2] + 0.4, fly=(STUCK[1] - 0.45) / 0.9 - 0.1)
    dino.to(GRAB + 0.2, GIVE - 0.2, x=TRX - 2.8, z=TRZ + 2.7, fly=0.2)
    for a in (pio, wini, lola):
        a.look(DINO0 + 0.4, GRAB, x=0.8, y=0.6)
        a.express(DINO0 + 1.8, 31.6, mouth=1.0, happy=0.5)
    pio.express(GIVE, DUR, happy=1.0, mouth=0.8)
    pio.face(GIVE - 0.4, V.face(TRX - 1.6, TRZ + 2.2, TRX - 2.8, TRZ + 2.7, 0.6))
    pio.jump_joy(GIVE + 0.3)
    V.hearts(s, GIVE + 0.4, TRX - 1.9, TRZ + 2.5, n=4, seed=2, y=1.2, dur=2.6)
    for a in (wini, lola):
        a.express(GIVE, DUR, happy=1.0, mouth=0.7)
        a.jump_joy(GIVE + 0.5)
    # 41-62: fly it again; Dino flies next to the kite
    pio.walk(AGAIN - 1.6, AGAIN, P1[0], P1[1])
    pio.face(AGAIN + 0.1, -0.4)
    pio.to(AGAIN, AGAIN + 0.3, armR=60)
    dino.add(lambda t: (lambda k: {'dx': k[0] + 1.0 - (TRX - 2.8), 'dz': k[2] + 0.4 - (TRZ + 2.7),
                                   'hop': (k[1] - 0.5) / 0.9 - 0.2})(kite_pos(t)) if t > AGAIN + 1.0 else {})
    for a in (wini, lola):
        a.walk(AGAIN - 1.4, AGAIN + 0.4, a.base['x'] + (0.6 if a is wini else -0.2), -0.1)
        a.face(AGAIN + 0.5, 0.0)
        a.look(AGAIN + 1.0, DUR, y=0.8)
    wini.dance(48.0, DUR, bpm=116, style=0)
    lola.dance(48.0, DUR, bpm=116, style=1)
    pio.add(lambda t: {'hop': 0.08 * abs(math.sin((t - 48) * 6))} if t > 48.0 else {})
    V.confetti(s, 48.0, P1[0], P1[1], y=3.0, n=14, seed=8)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov, move=None):
            if move is None:
                sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
            else:
                sh.append((t, 'move', (pos, tgt, fov), (pos, tgt, fov), move))
        c(0.0, (-2.4, 1.2, 4.4), (-2.4, 1.1, 0.6), 64)
        c(RUN0, (-1.2, 1.6, 6.0), (-0.6, 2.0, 0.0), 68)
        c(12.0, (0.2, 1.2, 7.4), (-0.6, 3.0, -1.5), 72)
        c(GUST - 0.2, (1.8, 1.6, 8.0), (2.4, 2.8, -1.0), 72)
        c(24.4, (2.4, 1.4, 6.4), (2.8, 2.4, -1.0), 70)
        c(DINO0 + 0.4, (2.8, 1.8, 6.4), (3.4, 2.4, -1.0), 68)
        c(GIVE - 0.4, (2.0, 1.3, 4.6), (2.3, 1.1, 0.6), 64)
        c(AGAIN + 1.0, (0.4, 1.2, 8.0), (0.0, 3.0, -1.5), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((-1.6, 1.5, 5.4), (-1.9, 1.2, -0.1), 48), ((-2.4, 1.2, 4.4), (-2.4, 1.1, 0.6), 64)),
        (RUN0, 'cut', ((-0.6, 2.2, 8.6), (-0.6, 2.0, 0.0), 52), ((-1.2, 1.6, 6.4), (-0.6, 2.2, 0.0), 70)),
        (12.0, 'cut', ((0.6, 0.9, 8.2), (-0.4, 3.0, -1.5), 52), ((0.2, 1.2, 7.4), (-0.6, 3.0, -1.5), 72)),
        (GUST - 0.2, 'cut', ((1.2, 1.6, 9.2), (1.6, 2.6, -1.0), 54), ((1.8, 1.6, 8.0), (2.4, 2.8, -1.0), 72)),
        (24.4, 'cut', ((1.8, 1.4, 7.6), (2.4, 2.2, -1.0), 52), ((2.4, 1.4, 6.4), (2.8, 2.4, -1.0), 70)),
        (DINO0 + 0.4, 'cut', ((1.6, 1.8, 8.6), (2.4, 2.6, -1.0), 52), ((2.8, 1.8, 6.8), (3.2, 2.6, -1.0), 70)),
        (GIVE - 0.4, 'cut', ((2.2, 1.6, 6.8), (2.1, 1.1, 0.2), 52), ((2.0, 1.3, 4.8), (2.3, 1.1, 0.6), 64)),
        (AGAIN + 1.0, 'move', ((0.6, 1.2, 9.2), (0.0, 2.8, -1.5), 54), ((0.4, 1.2, 9.8), (0.0, 3.0, -1.5), 56), DUR),
    ])
    return s


def overlays():
    return [(0.3, 3.4, [TITLE]), (DUR - 8.0, DUR - 0.3, [END])]


def audio(path):
    m = sfx.Mix(DUR)
    t = 0.0
    while t < DUR:                                  # wind
        m.put(t, sfx.whoosh(2.0, 0.035))
        t += 2.2
    sfx.music(m, 0.0, GUST, bpm=116, mood='happy', seed=221, gain=0.5, drums=True)
    m.put(0.4, sfx.voice('pio', 'happy', 3, seed=1))
    m.put(RUN0, sfx.voice('pio', 'laugh', 4, seed=2))
    tt = RUN0
    while tt < RUN1:
        m.put(tt, sfx.step(0.07)); tt += 0.25
    m.put(10.4, sfx.sparkle(0.1)); m.put(10.6, sfx.voice('wini', 'wow', 2, seed=3)); m.put(11.0, sfx.voice('lola', 'happy', 2, seed=4))
    m.put(GUST - 0.4, sfx.whoosh(3.0, 0.14))
    m.put(GUST, sfx.voice('pio', 'gasp', 1, seed=5))
    m.put(GUST + 3.3, sfx.rattle(0.8, 0.14))
    sfx.music_calm(m, GUST + 1.0, DINO0, gain=0.7, seed=222)
    m.put(24.6, sfx.voice('pio', 'sad', 3, amp=0.13, seed=6))
    m.put(25.4, sfx.boing(0.12)); m.put(27.0, sfx.boing(0.12))
    sfx.music(m, DINO0, DUR, bpm=120, mood='happy', seed=223, gain=0.55, drums=True)
    m.put(DINO0 + 0.2, sfx.voice('dino', 'happy', 3, seed=7))
    m.put(GRAB, sfx.pop(0.18)); m.put(GRAB + 0.1, sfx.sparkle(0.1))
    m.put(GIVE, sfx.tada(0.15)); m.put(GIVE + 0.3, sfx.voice('pio', 'laugh', 4, seed=8))
    m.put(GIVE + 0.6, sfx.voice('wini', 'laugh', 3, seed=9))
    m.put(AGAIN + 1.2, sfx.voice('dino', 'laugh', 4, seed=10))
    m.put(48.0, sfx.sparkle(0.1))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stba_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
