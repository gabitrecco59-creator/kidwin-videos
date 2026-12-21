"""Cuento: El barquito de Tito — Tito pone su barquito en la laguna pero no hay viento. Entre todos
soplan (1, 2, 3) y el barquito cruza hasta Pipa. Pipa se sube, Dino aletea y el barquito vuelve. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El barquito de Tito'
HOOK = ['¡Soplamos', 'todos juntos!']
END = '¡A navegar!'
NUMS = ['uno', 'dos', 'tres']
PX, PZ, PS = 4.50, -2.00, 2.6                 # pond
BS = 1.8                                    # boat scale
LAUNCH = 4.6
BLOW = [10.6, 13.8, 17.0]                  # three big blows
BX = [2.30, 3.30, 4.30, 5.30]               # boat x before/after each blow
ARRIVE = 27.0                              # boat reaches Pipa
CLIMB = 29.8
DINO0 = 28.6
BACK0, BACK1 = 32.6, 40.4
HOME = {'tito': (1.10, -1.00), 'lola': (0.25, -1.30), 'pio': (0.70, -2.40), 'pipa': (8.00, -1.20), 'dino': (8.00, -2.40)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(BLOW):
        out.append((t + 0.3, t + 2.0, [str(k + 1), NUMS[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def boat_xz(t):
    if t < LAUNCH:
        return None
    if t < BLOW[0]:
        return BX[0] + 0.15 * ease((t - 7.6) / 1.0), -1.20
    for k, tb in enumerate(BLOW):
        nxt = BLOW[k + 1] if k + 1 < len(BLOW) else ARRIVE
        if t < nxt:
            x0 = BX[k] + (0.15 if k == 0 else 0.0)
            if k < 2:
                return x0 + (BX[k + 1] - x0) * ease((t - tb) / 1.6), -1.20
            return x0 + (7.05 - x0) * ease((t - tb) / (ARRIVE - tb)), -1.20 - 0.2 * ease((t - tb) / (ARRIVE - tb))
    if t < BACK0:
        return 7.05, -1.40
    if t < BACK1:
        u = ease((t - BACK0) / (BACK1 - BACK0))
        return 7.05 + (2.20 - 7.05) * u, -1.40 + 0.2 * u
    return 2.20, -1.20


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True, house=False)
    s.prop('puddle', x=PX, z=PZ, scale=PS)
    s.prop('rock', x=2.90, z=-4.70, scale=1.0)
    s.prop('bush', x=6.90, z=-4.50, scale=1.3)
    act = {k: s.actor(k, x=x, z=z, rot=(0.9 if x < 0 else -0.9), scale=(0.8 if k == 'pipa' else (0.9 if k == 'dino' else 1.0)))
           for k, (x, z) in HOME.items()}
    tito, lola, pio, pipa, dino = act['tito'], act['lola'], act['pio'], act['pipa'], act['dino']
    dino.base['visible'] = 0.0
    dino.set(DINO0, visible=1.0)
    for a in act.values():
        a.base['y'] = 0.0

    boat = s.prop('boat', x=-2.9, z=0.6, y=0.5, scale=BS, col=(0.95, 0.3, 0.3))
    boat.dyn = True
    borig = boat.state

    def bst(t):
        s0 = borig(t)
        p = boat_xz(t)
        if p is None:                       # Tito holds it
            st = tito.state(t)
            s0['x'] = st['x'] + 0.55
            s0['z'] = st['z'] + 0.25
            s0['y'] = tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.35) * st['scale']
            s0['rot'] = 0.0
            return s0
        if t < LAUNCH + 0.4:
            u = (t - LAUNCH) / 0.4
            st = tito.state(LAUNCH)
            x0, z0 = st['x'] + 0.55, st['z'] + 0.25
            s0['x'], s0['z'] = x0 + (p[0] - x0) * u, z0 + (p[1] - z0) * u
            s0['y'] = tl.ground_h(PX, PZ) + 0.35 * (1 - u) + 0.3 * math.sin(math.pi * u)
        else:
            s0['x'], s0['z'] = p
            s0['y'] = tl.ground_h(PX, PZ) + 0.02 + 0.03 * math.sin(t * 2.2)
        moving = any(tb < t < tb + 1.6 for tb in BLOW) or BACK0 < t < BACK1
        s0['rot'] = 0.0 if t < BACK0 else math.pi
        s0['rot'] += (0.12 * math.sin(t * 7) if moving else 0.04 * math.sin(t * 1.8))
        return s0
    boat.state = bst

    # 0-5: Tito shows his boat and puts it on the water
    tito.express(0.2, 5.2, happy=1.0, mouth=0.7)
    tito.hop(1.2, height=0.4)
    tito.walk(2.6, 4.2, BX[0] - 0.9, -0.95)
    tito.face(4.25, 1.2)
    for k in ('lola', 'pio'):
        act[k].look(0.6, 4.6, x=0.5)
        act[k].express(0.4, 5.0, happy=1.0, mouth=0.5)
    V.splash(s, LAUNCH + 0.4, BX[0], -1.20, n=8, seed=3, scale=0.7)
    # 5-10: no wind... it doesn't move
    tito.look(5.4, 9.8, x=0.6, y=-0.3)
    tito.express(6.2, 9.6, sad=0.6, mouth=0.3)
    tito.to(7.4, 7.7, armR=60)
    tito.to(8.6, 8.9, armR=-40)
    for k, (x, z) in (('lola', (0.25, -1.30)), ('pio', (0.70, -2.40))):
        act[k].face(7.7, V.face(x, z, BX[1], -1.20, 0.7))
    # 10-20: they blow together: 1, 2, 3
    for k, tb in enumerate(BLOW):
        for kind in ('tito', 'lola', 'pio'):
            a = act[kind]
            a.express(tb - 0.8, tb - 0.1, mouth=0.2, happy=0.3)
            a.add(lambda t, tb=tb: {'sy': 0.12 * math.sin(math.pi * min(1, max(0, (t - tb + 0.8) / 0.7)))} if tb - 0.8 < t < tb else {})
            a.express(tb, tb + 1.0, mouth=0.55, blink=0.6)
            a.add(lambda t, tb=tb: {'tilt': 0.15 * math.sin(math.pi * (t - tb))} if tb < t < tb + 1.0 else {})
            a.express(tb + 1.2, tb + 2.4, happy=1.0, mouth=0.8)
        V.splash(s, tb + 0.2, BX[k] + 0.4, -1.10, n=5, seed=20 + k, scale=0.5)
    for kind in ('tito', 'lola', 'pio'):
        act[kind].look(19.6, 27.0, x=0.8)
        act[kind].express(19.6, 27.0, happy=1.0, mouth=0.6)
    # 24-32: on the other side, Pipa waits; Dino arrives; Pipa climbs on board
    pipa.express(20.0, DUR, happy=1.0, mouth=0.6)
    pipa.look(22.0, ARRIVE, x=-0.8)
    pipa.walk(ARRIVE - 1.0, CLIMB - 0.2, 7.60, -1.35, speed=3.0)
    pipa.hop(CLIMB, height=0.5, dur=0.5)
    pipa.to(CLIMB, CLIMB + 0.5, y=0.3 / 0.8)
    pipa.face(CLIMB + 0.5, math.pi * 0.5 + 0.9)
    pipa.add(lambda t: (lambda p: {'dx': p[0] - 7.60, 'dz': p[1] - -1.35})(boat_xz(t)) if t > CLIMB + 0.5 else {})
    dino.walk(DINO0, DINO0 + 1.6, 8.20, -1.80)
    dino.face(DINO0 + 1.7, -1.2)
    dino.express(DINO0, DUR, happy=1.0, mouth=0.7)
    # 32.6-40.4: Dino flaps his wings, the boat sails back with Pipa aboard
    dino.to(BACK0 - 0.4, BACK0, armL=100, armR=100)
    dino.add(lambda t: {'ex1': (t - BACK0) * 30} if BACK0 < t < BACK1 - 1.0 else {})
    dino.to(BACK1 - 1.0, BACK1 - 0.6, armL=-30, armR=-30)
    for kind in ('tito', 'lola', 'pio'):
        act[kind].wave(BACK0 + 1.0, BACK1 - 1.0, 'R')
    # 40-46: arrival; hugs
    for kind in ('tito', 'lola', 'pio'):
        act[kind].jump_joy(BACK1 + 0.3, height=0.6)
    V.hearts(s, BACK1 + 0.4, 2.20, -1.10, n=5, seed=4, y=1.4, dur=3.0)
    # 46-62: they dance on the shore while the boat bobs; Pipa sails in circles
    tito.dance(46.0, DUR, bpm=116, style=0)
    lola.dance(46.0, DUR, bpm=116, style=1)
    pio.dance(46.0, DUR, bpm=116, style=2)
    dino.dance(46.0, DUR, bpm=116, style=1)
    V.confetti(s, 46.2, 1.90, -0.90, y=2.8, n=14, seed=9)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (1.70, 1.0, 2.90), (1.50, 0.7, -1.20), 64)
        c(9.6, (2.90, 1.4, 4.10), (2.90, 0.6, -1.30), 68)
        c(19.6, (5.50, 1.6, 4.90), (5.70, 0.4, -1.70), 70)
        c(ARRIVE - 1.0, (7.50, 1.0, 2.90), (7.70, 0.6, -1.50), 64)
        c(BACK0 + 0.4, (4.50, 2.2, 6.30), (4.50, 0.4, -1.70), 74)
        c(BACK1 - 0.6, (1.90, 1.1, 3.10), (1.90, 0.7, -1.10), 66)
        c(46.0, (2.70, 1.5, 5.10), (2.70, 0.8, -1.30), 70)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((2.30, 1.4, 3.30), (1.70, 0.6, -1.20), 50), None),
        (9.6, 'cut', ((3.50, 1.7, 4.50), (3.10, 0.5, -1.30), 52), None),
        (19.6, 'cut', ((4.50, 2.4, 7.10), (4.50, 0.3, -1.80), 50), None),
        (ARRIVE - 1.0, 'cut', ((6.90, 1.4, 3.30), (7.50, 0.5, -1.50), 50), None),
        (BACK0 + 0.4, 'cut', ((4.50, 2.4, 7.10), (4.50, 0.3, -1.80), 50), None),
        (BACK1 - 0.6, 'cut', ((2.50, 1.4, 3.50), (1.90, 0.6, -1.20), 50), None),
        (46.0, 'cut', ((3.90, 2.0, 5.90), (3.50, 0.6, -1.50), 52), None),
        (46.1, 'move', ((4.10, 1.8, 5.10), (3.70, 0.6, -1.50), 52), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 9.6, bpm=108, mood='happy', seed=271, gain=0.5, drums=False)
    m.put(1.2, sfx.voice('tito', 'happy', 3, seed=1)); m.put(1.3, sfx.boing(0.1))
    m.put(LAUNCH + 0.4, sfx.splash(0.2))
    m.put(6.4, sfx.voice('tito', 'sad', 2, amp=0.12, seed=2))
    m.put(8.0, sfx.voice('lola', 'ask', 2, seed=3))
    sfx.music(m, 9.6, 20.0, bpm=112, mood='happy', seed=272, gain=0.45, drums=True)
    notes = [523.25, 659.25, 783.99]
    for k, tb in enumerate(BLOW):
        m.put(tb - 0.8, sfx.sweep(300, 500, 0.6, 0.04, decay=1))
        m.put(tb, sfx.whoosh(1.2, 0.12))
        m.put(tb + 0.3, sfx.marimba(notes[k], 0.6, 0.2))
        m.put(tb + 1.2, sfx.voice('pio', 'laugh', 3, seed=10 + k))
    m.put(BLOW[-1] + 1.5, sfx.tada(0.14))
    sfx.music_calm(m, 20.0, BACK0, gain=0.7, seed=273)
    m.put(23.0, sfx.voice('pipa', 'happy', 2, seed=4))
    m.put(DINO0 + 0.2, sfx.voice('dino', 'happy', 3, seed=5))
    m.put(CLIMB, sfx.boing(0.12)); m.put(CLIMB + 0.5, sfx.splash(0.1))
    sfx.music(m, BACK0, DUR, bpm=116, mood='happy', seed=274, gain=0.55, drums=True)
    t = BACK0
    while t < BACK1 - 1.0:
        m.put(t, sfx.whoosh(0.2, 0.05)); t += 0.25
    m.put(BACK1 + 0.3, sfx.voice('tito', 'laugh', 4, seed=6)); m.put(BACK1 + 0.5, sfx.voice('lola', 'laugh', 4, seed=7))
    m.put(BACK1 + 0.4, sfx.sparkle(0.1))
    m.put(46.2, sfx.tada(0.14))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stbq_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
