"""Cuento: El baño de Dino — Dino salta en un charco de barro y queda lleno de manchas. Wini trae burbujas y
Nubi hace una ducha de lluvia: 5, 4, 3, 2, 1... ¡limpio! Pero Dino mira el charco otra vez... ¡splash!
Y Nubi nos baña a todos, con arcoíris. ~62 s."""
import math
import sys
import random
import tl
import sfx
import valley as V


def mud_splash(s, *a, **k):
    n0 = len(s.props)
    V.splash(s, *a, **k)
    for p in s.props[n0:]:
        p.base['p2'] = 1.0

DUR = 62.0
TITLE = 'El baño de Dino'
HOOK = ['¡Uy, Dino!', '¿Qué pasó?']
END = '¡Qué lindo bañarse!'
PUD = (0.9, 0.4)
START = (-2.4, -0.5)
SHOWER = (-0.7, -0.3)
JUMP = 2.5
LAND = 3.2
OUT = 7.4
BUB = 12.0
NUBI_IN = 19.0
RAIN = (22.0, 33.0)
OFF = [24.4, 26.2, 28.0, 29.8, 31.6]
CLEAN = 33.2
LOOK = 41.6
JUMP2 = 45.4
LAND2 = 46.2
RAIN2 = (48.4, 58.0)
BOW = 52.0
MUD = (0.42, 0.27, 0.13)
# spots on Dino: (local x, local y) on the body ellipsoid, or on the head
SPOTS = [(-0.35, 1.12, 'b'), (0.32, 0.72, 'b'), (0.42, 1.18, 'b'), (-0.22, 0.52, 'b'), (0.24, 1.96, 'h')]
FRIENDS = {'lola': ((-6.4, 0.8), (-2.6, 0.7), 0.6), 'pio': ((6.4, 1.2), (2.5, 1.1), -0.6),
           'wini': ((6.6, -1.4), (1.5, -1.3), -0.5)}


def overlays():
    out = [(0.3, 3.4, [TITLE]), (4.0, 6.6, ['¡Uy, Dino!']), (BUB + 0.4, BUB + 3.0, ['¡Burbujas!']),
           (NUBI_IN + 1.2, NUBI_IN + 3.6, ['¡A la ducha!']), (RAIN[0] + 0.4, OFF[0], ['5 manchas'])]
    for k, t in enumerate(OFF):
        out.append((t + 0.05, t + 1.7, [str(4 - k)] if k < 4 else ['¡limpio!']))
    out += [(LOOK + 0.6, LOOK + 3.2, ['¿Otra vez?']), (LAND2 + 0.2, LAND2 + 2.6, ['¡Splash!']),
            (DUR - 8.0, DUR - 0.3, [END])]
    return out


def spot_pt(a, t, lx, ly, kind):
    st = a.state(t)
    r, sc = st['rot'], st['scale']
    if kind == 'b':
        u = 1 - (lx / 0.72) ** 2 - ((ly - 0.9) / 0.84) ** 2
        lz = 0.68 * math.sqrt(max(0.0, u)) + 0.03
    else:
        u = 0.56 ** 2 - lx ** 2 - (ly - 1.82) ** 2
        lz = 0.15 + math.sqrt(max(0.0, u)) + 0.03
    x = st['x'] + (math.cos(r) * lx + math.sin(r) * lz) * sc
    z = st['z'] + (-math.sin(r) * lx + math.cos(r) * lz) * sc
    y = tl.ground_h(st['x'], st['z']) + (st['hop'] + (ly - 0.0) * st['sy']) * sc
    return x, y, z


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True, house=False)
    s.prop('puddle', x=PUD[0], z=PUD[1], scale=1.7, col=MUD, p2=1.0)
    dino = s.actor('dino', x=START[0], z=START[1], rot=1.2)
    nubi = s.actor('nubi', x=SHOWER[0], z=SHOWER[1], fly=7.0)
    nubi.base['visible'] = 0.0
    nubi.set(NUBI_IN - 0.05, visible=1.0)
    fr = {}
    for w, ((x0, z0), (x1, z1), r) in FRIENDS.items():
        a = s.actor(w, x=x0, z=z0, rot=1.57 if x0 < 0 else -1.57, scale=0.95 if w in ('lola', 'pio') else 1.0)
        fr[w] = a
    lola, pio, wini = fr['lola'], fr['pio'], fr['wini']
    # mud spots
    for k, (lx, ly, kind) in enumerate(SPOTS):
        d = s.prop('ball', x=0, z=0, y=1.0, scale=0.26, col=MUD, p2=1.0)
        d.base['visible'] = 0.0
        d.set(LAND + 0.04 * k, visible=1.0)
        d.set(OFF[4 - k] if k < 5 else OFF[-1], visible=0.0)
        d.dyn = True
        do = d.state

        def dst(t, do=do, lx=lx, ly=ly, kind=kind, k=k):
            s0 = do(t)
            s0['x'], s0['y'], s0['z'] = spot_pt(dino, t, lx, ly, kind)
            t_off = OFF[4 - k]
            sc = 0.26 * min(1.0, (t - LAND) / 0.15 + 0.3)
            if t > t_off - 0.4:
                sc *= max(0.05, (t_off - t) / 0.4)
            s0['scale'] = sc
            return s0
        d.state = dst
    # 0-7: into the mud!
    dino.express(0.2, DUR, happy=1.0, mouth=0.6)
    dino.walk(0.4, JUMP, PUD[0] - 1.1, PUD[1] - 0.2)
    dino.walk(JUMP, LAND, PUD[0], PUD[1], speed=4.0)
    dino.hop(JUMP, height=0.7, dur=LAND - JUMP)
    dino.face(LAND + 0.1, 0.0, dur=0.4)
    mud_splash(s, LAND, PUD[0], PUD[1], kind='drop', col=MUD, n=12, seed=2)
    for t in (4.4, 5.4):
        dino.hop(t, height=0.25, dur=0.4)
        mud_splash(s, t + 0.4, PUD[0], PUD[1], kind='drop', col=MUD, n=8, seed=int(t * 10))
    dino.talk(LAND + 0.3, LAND + 1.4)
    dino.to(4.0, 4.3, armL=140, armR=140)
    dino.to(6.2, 6.5, armL=-50, armR=-50)
    # 7-12: the friends arrive and laugh
    for w, ((x0, z0), (x1, z1), r) in FRIENDS.items():
        a = fr[w]
        t0 = OUT + (0.0 if w == 'lola' else 0.6 if w == 'pio' else 2.4)
        a.walk(t0, t0 + 2.0, x1, z1)
        a.face(t0 + 2.05, r, dur=0.4)
        a.express(t0, DUR, happy=1.0, mouth=0.7)
        a.look(t0 + 2.0, t0 + 4.0, x=0.5 if x1 < PUD[0] else -0.5, y=0.2)
        a.talk(t0 + 2.2, t0 + 3.2)
    dino.walk(OUT + 0.6, OUT + 2.4, *SHOWER)
    dino.face(OUT + 2.5, 0.0, dur=0.4)
    dino.look(OUT + 2.4, BUB, x=0.0, y=-0.5)
    # 12-19: Wini blows bubbles around Dino
    wini.to(BUB - 0.3, BUB, armR=110)
    wini.talk(BUB, BUB + 1.0)
    rnd = random.Random(8)
    for k in range(9):
        b = s.prop('bubble', x=SHOWER[0], z=SHOWER[1], y=1.0, scale=rnd.uniform(1.1, 1.9))
        tb = BUB + 0.35 * k
        b.base['visible'] = 0.0
        b.set(tb, visible=1.0)
        b.set(tb + rnd.uniform(3.5, 6.0), visible=0.0)
        b.dyn = True
        bo = b.state
        ang0, rad, h0 = rnd.uniform(0, 6.28), rnd.uniform(0.9, 1.3), rnd.uniform(0.4, 1.6)

        def bst(t, bo=bo, tb=tb, ang0=ang0, rad=rad, h0=h0):
            s0 = bo(t)
            u = t - tb
            a = ang0 + u * 0.9
            s0['x'] = SHOWER[0] + rad * math.cos(a)
            s0['z'] = SHOWER[1] + rad * math.sin(a) * 0.7
            s0['y'] = tl.ground_h(*SHOWER) + h0 + u * 0.28
            return s0
        b.state = bst
    dino.look(BUB + 0.5, NUBI_IN, x=0.4, y=0.5)
    dino.add(lambda t: {'tilt': 0.09 * math.sin((t - BUB) * 5)} if BUB + 1.0 < t < BUB + 5.0 else {})
    dino.talk(BUB + 2.0, BUB + 3.2)
    # 19-33: Nubi's shower
    nubi.express(NUBI_IN, DUR, happy=1.0, mouth=0.6)
    nubi.to(NUBI_IN, NUBI_IN + 2.4, fly=2.25)
    for w, a in list(fr.items()) + [('dino', dino)]:
        a.look(NUBI_IN, NUBI_IN + 2.6, x=0.0 if w == 'dino' else (0.4 if a.state(NUBI_IN)['x'] < SHOWER[0] else -0.4), y=0.9)
    V.rain(s, nubi, RAIN[0], RAIN[1], n=16, top=0.9, spread=0.75, seed=4)
    dino.express(RAIN[0], RAIN[1], blink=0.7, mouth=0.8)
    dino.add(lambda t: {'tilt': 0.07 * math.sin((t - RAIN[0]) * 2.4)} if RAIN[0] < t < RAIN[1] else {})
    dino.to(RAIN[0] + 0.5, RAIN[0] + 1.0, armL=60, armR=60)
    for t in OFF:
        for w, a in fr.items():
            a.hop(t + 0.05, height=0.2, dur=0.3)
    dino.to(RAIN[1] - 0.3, RAIN[1], armL=-50, armR=-50)
    # 33-41: clean and shiny
    nubi.to(RAIN[1], RAIN[1] + 1.4, fly=3.0)
    V.splash(s, CLEAN, SHOWER[0], SHOWER[1], kind='star', col=(1.0, 0.9, 0.4), scale=1.1)
    dino.jump_joy(CLEAN + 0.2)
    for w, a in fr.items():
        a.jump_joy(CLEAN + 0.4)
    dino.dance(35.6, LOOK - 0.3, bpm=116, style=1)
    for k, (w, a) in enumerate(fr.items()):
        a.dance(36.0, LOOK - 0.3, bpm=116, style=(k + 2) % 3)
    # 41-48: the puddle again... splash!
    dino.face(LOOK, 1.8, dur=0.5)
    dino.look(LOOK + 0.4, JUMP2, x=0.4, y=-0.6)
    for w, a in fr.items():
        a.face(LOOK + 0.4, -0.3 if a.state(LOOK)['x'] > 0 else 0.4, dur=0.4)
        a.express(LOOK + 0.8, JUMP2 + 0.2, mouth=1.0)
        a.to(LOOK + 0.8, LOOK + 1.2, armL=150, armR=150)
        a.shake(LOOK + 1.3, LOOK + 2.6)
        a.to(JUMP2 - 0.2, JUMP2 + 0.1, armL=-40, armR=-40)
    dino.walk(JUMP2, LAND2, PUD[0], PUD[1], speed=4.0)
    dino.hop(JUMP2, height=0.9, dur=LAND2 - JUMP2)
    dino.face(LAND2 + 0.1, 0.0, dur=0.4)
    mud_splash(s, LAND2, PUD[0], PUD[1], kind='drop', col=MUD, n=18, seed=7, scale=1.4)
    for w, a in fr.items():
        a.hop(LAND2 + 0.05, height=0.4, dur=0.35)
        a.express(LAND2 + 0.4, DUR, happy=1.0, mouth=0.8)
        a.talk(LAND2 + 0.6, LAND2 + 1.8)
    dino.talk(LAND2 + 0.3, LAND2 + 1.8)
    # 48-62: Nubi gives everybody a shower; rainbow
    nubi.to(LAND2 + 0.4, RAIN2[0], x=0.2, z=0.0, fly=2.6)
    V.rain(s, nubi, RAIN2[0], RAIN2[1], n=16, top=0.9, spread=1.9, seed=9)
    final = {'lola': (-1.5, 0.5), 'pio': (1.6, 0.6), 'wini': (0.9, -0.9)}
    for w, (x, z) in final.items():
        fr[w].walk(RAIN2[0] - 1.0, RAIN2[0] + 0.4, x, z)
        fr[w].face(RAIN2[0] + 0.5, 0.0, dur=0.4)
    dino.walk(RAIN2[0] - 1.0, RAIN2[0] + 0.4, -0.3, -0.4)
    dino.face(RAIN2[0] + 0.5, 0.0, dur=0.4)
    for k, a in enumerate([dino, fr['lola'], fr['pio'], fr['wini']]):
        a.dance(RAIN2[0] + 0.8, DUR - 0.8, bpm=112, style=k % 3)
        a.look(RAIN2[0] + 0.8, DUR, x=0.0, y=0.2)
    bow = s.prop('rainbow', x=0.2, z=-6.0, y=0.0, scale=1.0, p1=0.0)
    bow.base['visible'] = 0.0
    bow.set(BOW, visible=1.0)
    bow.to(BOW + 0.1, BOW + 2.6, p1=1.0)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 2.0, 8.4), (0.0, 1.1, 0.0), 70)
        c(3.6, (0.7, 1.6, 5.6), (0.7, 1.3, 0.2), 68)
        c(OUT - 0.2, (0.0, 2.0, 8.6), (0.0, 1.2, 0.0), 72)
        c(BUB - 0.4, (-0.6, 1.7, 5.4), (-0.7, 1.5, -0.3), 70)
        c(NUBI_IN, (-0.6, 2.0, 6.2), (-0.7, 2.2, -0.3), 72)
        c(CLEAN - 0.2, (0.0, 2.0, 8.4), (0.0, 1.2, 0.0), 72)
        c(LOOK, (0.8, 1.6, 5.4), (0.2, 1.2, 0.1), 70)
        c(LAND2 + 1.4, (0.1, 2.0, 7.8), (0.1, 1.6, -0.2), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.9, 7.4), (0.0, 1.1, 0.0), 50), None),
        (3.6, 'cut', ((0.6, 1.5, 4.4), (0.6, 1.2, 0.2), 50), None),
        (OUT - 0.2, 'cut', ((0.0, 1.9, 7.4), (0.0, 1.2, 0.0), 50), None),
        (BUB - 0.4, 'cut', ((-0.4, 1.6, 5.0), (-0.6, 1.5, -0.3), 50), None),
        (NUBI_IN, 'cut', ((-0.6, 1.8, 5.6), (-0.7, 2.0, -0.3), 52), None),
        (CLEAN - 0.2, 'cut', ((0.0, 1.9, 7.2), (0.0, 1.2, 0.0), 50), None),
        (LOOK, 'cut', ((0.8, 1.4, 4.6), (0.3, 1.1, 0.1), 50), None),
        (LAND2 + 1.4, 'cut', ((0.0, 2.1, 8.0), (0.0, 1.6, -0.4), 50), None),
        (LAND2 + 1.5, 'move', ((0.0, 1.9, 6.8), (0.0, 1.6, -0.4), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 11.0, bpm=108, mood='happy', seed=461, gain=0.4, drums=False)
    m.put(LAND, sfx.splash(0.2))
    for t in (4.8, 5.8):
        m.put(t, sfx.splash(0.12))
    m.put(LAND + 0.3, sfx.voice('dino', 'laugh', 3, seed=1))
    m.put(OUT + 2.2, sfx.voice('lola', 'laugh', 2, seed=2))
    m.put(OUT + 2.8, sfx.voice('pio', 'laugh', 2, seed=3))
    sfx.music_calm(m, 11.0, 34.0, gain=0.42, seed=462)
    for k in range(9):
        m.put(BUB + 0.35 * k, sfx.pop(0.05))
    m.put(NUBI_IN + 0.3, sfx.voice('nubi', 'happy', 2, seed=4))
    for k in range(int((RAIN[1] - RAIN[0]) / 0.5)):
        m.put(RAIN[0] + 0.5 * k, sfx.shaker(0.025))
    for t in OFF:
        m.put(t, sfx.bell(sfx.hz('G5'), 0.8, 0.08))
    m.put(CLEAN, sfx.sparkle(0.1))
    m.put(CLEAN + 0.2, sfx.tada(0.12))
    sfx.music(m, 35.4, LOOK, bpm=116, mood='happy', seed=463, gain=0.45, drums=True)
    m.put(LOOK + 0.8, sfx.voice('wini', 'gasp', 2, seed=5))
    m.put(JUMP2 + 0.1, sfx.sweep(400, 1200, 0.6, 0.06))
    m.put(LAND2, sfx.splash(0.28))
    m.put(LAND2 + 0.6, sfx.voice('pio', 'laugh', 3, seed=6))
    for k in range(int((RAIN2[1] - RAIN2[0]) / 0.5)):
        m.put(RAIN2[0] + 0.5 * k, sfx.shaker(0.025))
    sfx.music(m, RAIN2[0], DUR, bpm=112, mood='happy', seed=464, gain=0.5, drums=True)
    m.put(BOW, sfx.sparkle(0.09))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stba_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
