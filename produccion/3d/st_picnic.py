"""Cuento: El picnic de Lola — Lola pone el mantel y cada amigo trae algo rico (manzana, zanahoria,
nueces y pastel: contamos 1 a 4). Falta Pipa... ¡la esperan! Comen todos juntos. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El picnic de Lola'
HOOK = ['¿Qué traen', 'al picnic?']
END = '¡Qué rico picnic!'
BX, BZ, BS = 0.0, 0.3, 1.9                 # blanket
FOOD = [('pio', 'apple', 'manzana', (-0.55, -0.35)), ('tito', 'carrot', 'zanahoria', (0.5, -0.4)),
        ('avellana', 'nut', 'nueces', (-0.45, 0.45)), ('dino', 'cake', 'pastel', (0.5, 0.4))]
T_F = [5.0, 9.6, 14.2, 18.8]              # each friend arrives
SEATS = {'lola': (-2.1, 0.5), 'pio': (-1.6, -0.7), 'tito': (1.6, -0.7), 'avellana': (-0.5, -1.35),
         'dino': (2.2, 0.5), 'pipa': (0.6, -1.4)}
PIPA0, PIPA1 = 24.0, 33.6
EAT = 35.0


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(T_F):
        out.append((t + 2.6, t + 4.2, [str(k + 1), FOOD[k][2]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('morning', aspect)
    V.meadow(s, variant=2, flowers=True, house=False)
    s.prop('tree', x=-2.6, z=-2.0, p1=0, scale=1.2)
    bl = s.prop('blanket', x=BX, z=BZ, scale=0.05, col=(0.9, 0.25, 0.3))
    bl.to(1.0, 1.8, 'out', scale=BS)
    lola = s.actor('lola', x=-1.6, z=1.0, rot=0.4, scale=0.95)
    act = {'lola': lola}
    starts = {'pio': (-5.6, -0.6), 'tito': (5.6, -0.6), 'avellana': (-5.6, -1.4), 'dino': (5.8, 0.6)}
    for k, (kind, _, _, _) in enumerate(FOOD):
        x, z = starts[kind]
        a = s.actor(kind, x=x, z=z, rot=1.3 if x < 0 else -1.3, scale=0.9 if kind in ('dino', 'avellana') else 1.0)
        a.base['visible'] = 0.0
        a.set(T_F[k], visible=1.0)
        act[kind] = a
    pipa = s.actor('pipa', x=6.4, z=-1.0, rot=-1.3)
    pipa.base['visible'] = 0.0
    pipa.set(PIPA0, visible=1.0)
    act['pipa'] = pipa

    # 0-5: Lola spreads the blanket
    lola.express(0.2, 5.0, happy=1.0, mouth=0.6)
    lola.to(0.8, 1.1, armL=60, armR=60)
    lola.to(1.9, 2.2, armL=-40, armR=-40)
    lola.walk(2.6, 3.6, SEATS['lola'][0], SEATS['lola'][1])
    lola.face(3.7, V.face(SEATS['lola'][0], SEATS['lola'][1], BX, BZ, 0.5))
    lola.jump_joy(3.9)

    # 5-23: each friend brings something: 1, 2, 3, 4
    foods = []
    for k, (kind, prop, name, (ox, oz)) in enumerate(FOOD):
        a = act[kind]
        t = T_F[k]
        sx, sz = SEATS[kind]
        fx, fz = BX + ox * BS * 0.55, BZ + oz * BS * 0.55
        drop = (fx + (0.55 if sx > fx else -0.55), fz + (0.4 if sz > fz else -0.4))
        a.walk(t, t + 2.0, drop[0], drop[1])
        a.face(t + 2.05, V.face(drop[0], drop[1], fx, fz, 0.6), dur=0.2)
        a.express(t, t + 4.4, happy=1.0, mouth=0.7)
        a.hop(t + 2.3, height=0.25, dur=0.3)
        a.walk(t + 3.0, t + 3.8, sx, sz)
        a.face(t + 3.85, V.face(sx, sz, BX, BZ, 0.5))
        sc = {'apple': 0.9, 'carrot': 1.0, 'nut': 1.3, 'cake': 0.75}[prop]
        f = s.prop(prop, x=fx, z=fz, scale=sc)
        f.dyn = True
        forig = f.state

        def fst(tt, a=a, t=t, fx=fx, fz=fz, forig=forig, k=k):
            s0 = forig(tt)
            if tt < t + 2.3:
                st = a.state(tt)
                s0['x'] = st['x'] + math.sin(st['rot']) * 0.45
                s0['z'] = st['z'] + math.cos(st['rot']) * 0.45
                s0['y'] = tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.45) * st['scale']
            elif tt < t + 2.7:
                u = (tt - t - 2.3) / 0.4
                st = a.state(t + 2.3)
                x0, z0 = st['x'] + math.sin(st['rot']) * 0.45, st['z'] + math.cos(st['rot']) * 0.45
                y0 = (st['hop'] + 0.45) * st['scale']
                s0['x'], s0['z'] = x0 + (fx - x0) * u, z0 + (fz - z0) * u
                s0['y'] = y0 * (1 - u) + 0.05 + 0.4 * math.sin(math.pi * u)
            else:
                s0['x'], s0['y'], s0['z'] = fx, 0.05, fz
                if tt > EAT + 1.0 + k * 1.2:
                    s0['scale'] = s0['scale'] * max(0.35, 1 - (tt - EAT - 1.0 - k * 1.2) * 0.5)
            return s0
        f.state = fst
        f.base['visible'] = 0.0
        f.set(t, visible=1.0)
        if prop == 'cake':
            f.base['p1'] = 0.0
        foods.append(f)
        lola.look(t + 1.6, t + 3.0, x=max(-1.0, min(1.0, (fx - SEATS['lola'][0]) * 0.4)), y=-0.3)
        lola.express(t + 2.6, t + 4.0, happy=1.0, mouth=0.9)
        lola.hop(t + 2.7, height=0.3, dur=0.35)

    # 23-34: someone's missing... Pipa! they wait and cheer her on
    for kind, a in act.items():
        if kind == 'pipa':
            continue
        a.look(23.2, 24.4, x=-0.6)
        a.look(24.4, 25.6, x=0.6)
        a.express(23.2, 25.8, sad=0.4, mouth=0.3)
        a.look(25.8, PIPA1, x=0.9)
        a.express(25.8, PIPA1 + 1.0, happy=1.0, mouth=0.7)
    pipa.walk(PIPA0, PIPA1, SEATS['pipa'][0], SEATS['pipa'][1], speed=3.0)
    pipa.express(PIPA0, DUR, happy=1.0, mouth=0.5)
    pipa.face(PIPA1 + 0.1, V.face(SEATS['pipa'][0], SEATS['pipa'][1], BX, BZ, 0.5))
    lola.wave(27.0, 31.0, 'R')
    act['tito'].wave(27.4, 31.0, 'L')
    act['dino'].hop(28.4, height=0.3); act['dino'].hop(30.0, height=0.3)
    for kind, a in act.items():
        a.jump_joy(PIPA1 + 0.3, height=0.5 if kind != 'pipa' else 0.2)

    # 35-48: everybody eats (chomp chomp)
    for kind, a in act.items():
        a.look(EAT, 47.0, x=0.0, y=-0.3)
        a.talk(EAT + 0.4, 46.0, rate=5.0, amt=0.6)
        a.express(EAT, DUR, happy=1.0)
        a.add(lambda t: {'sy': 0.04 * math.sin(t * 10)} if EAT + 0.4 < t < 46.0 else {})
    for k in range(4):
        V.confetti(s, EAT + 1.0 + k * 1.2, foods[k].base['x'], foods[k].base['z'], y=0.4, n=5, seed=50 + k, dur=1.2)
    V.hearts(s, 46.5, BX, BZ, n=6, seed=4, y=1.4, dur=3.0)

    # 48-62: happy and full; they dance around the blanket
    for j, kind in enumerate(['lola', 'pio', 'tito', 'avellana', 'dino']):
        act[kind].dance(48.6, DUR, bpm=112, style=j % 3)
    pipa.add(lambda t: {'tilt': 0.15 * math.sin((t - 48.6) * 6), 'hop': 0.05 * abs(math.sin((t - 48.6) * 6))} if t > 48.6 else {})

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov, move=None):
            if move is None:
                sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
            else:
                sh.append((t, 'move', (pos, tgt, fov), (pos, tgt, fov), move))
        c(0.0, (-0.8, 1.6, 5.2), (-0.6, 0.6, 0.4), 66)
        for k, t in enumerate(T_F):
            sx, sz = SEATS[FOOD[k][0]]
            cx = (sx + BX) * 0.5
            c(t + 0.8, (cx, 1.5, 5.4), (cx, 0.6, BZ), 66)
        c(PIPA0 - 0.2, (3.0, 1.0, 5.6), (3.4, 0.7, 1.8), 64)
        c(PIPA1 - 0.4, (0.0, 2.2, 6.8), (0.0, 0.5, 0.3), 70)
        c(48.4, (0.0, 2.0, 7.4), (0.0, 0.7, 0.3), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((-0.6, 2.0, 6.6), (-0.6, 0.6, 0.2), 50), None),
        (4.8, 'cut', ((0.0, 2.4, 7.4), (0.0, 0.5, 0.2), 52), None),
        (T_F[2] - 0.2, 'cut', ((0.0, 1.9, 6.0), (0.0, 0.5, 0.4), 52), None),
        (PIPA0 - 0.2, 'cut', ((2.4, 1.6, 6.4), (3.4, 0.6, -0.8), 50), None),
        (PIPA1 - 0.4, 'cut', ((0.0, 2.6, 7.4), (0.0, 0.4, 0.3), 52), None),
        (EAT + 0.5, 'cut', ((0.4, 1.4, 4.8), (0.0, 0.4, 0.3), 54), None),
        (48.4, 'cut', ((0.0, 2.6, 7.8), (0.0, 0.6, 0.3), 52), None),
        (48.5, 'move', ((0.0, 2.2, 7.0), (0.0, 0.6, 0.3), 54), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 23.0, bpm=112, mood='happy', seed=251, gain=0.5, drums=True)
    m.put(1.0, sfx.whoosh(0.8, 0.06)); m.put(1.8, sfx.pop(0.12))
    m.put(3.9, sfx.voice('lola', 'laugh', 3, seed=1))
    notes = [523.25, 659.25, 783.99, 1046.5]
    for k, t in enumerate(T_F):
        kind = FOOD[k][0]
        m.put(t + 0.2, sfx.voice(kind, 'happy', 3, seed=10 + k))
        m.put(t + 2.7, sfx.pop(0.16))
        m.put(t + 2.75, sfx.marimba(notes[k], 0.7, 0.2))
        m.put(t + 2.8, sfx.voice('lola', 'wow', 2, seed=20 + k))
    sfx.music_calm(m, 23.0, PIPA1, gain=0.7, seed=252)
    m.put(23.4, sfx.voice('lola', 'ask', 3, seed=30))
    m.put(26.0, sfx.voice('pipa', 'happy', 2, seed=31))
    for t in (27.2, 28.4, 29.6, 30.8, 32.0):
        m.put(t, sfx.voice('tito', 'happy', 2, amp=0.1, seed=int(t * 10)))
    m.put(PIPA1 + 0.3, sfx.tada(0.15))
    sfx.music(m, PIPA1 + 0.2, DUR, bpm=112, mood='happy', seed=253, gain=0.55, drums=True)
    t = EAT + 0.4
    while t < 46.0:
        m.put(t, sfx.pop(0.04)); t += 0.4
    m.put(46.5, sfx.sparkle(0.1))
    m.put(48.6, sfx.voice('lola', 'laugh', 4, seed=40)); m.put(48.9, sfx.voice('dino', 'laugh', 4, seed=41))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stpi_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
