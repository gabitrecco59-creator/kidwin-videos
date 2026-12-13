"""Cuento: La zanahoria gigante (cuento popular) — Lola no puede sacar una zanahoria enorme; se suman Wini, Dino,
Pío, Tito... y al final la chiquita Chispa. ¡Plop! Sale y todos se caen de cola. Juntos podemos. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'La zanahoria gigante'
HOOK = ['¡Una zanahoria', 'gigante!']
END = '¡Juntos podemos!'
CX, CZ = 1.8, 0.2
TRY = [7.5, 13.5, 19.5, 25.5, 31.5, 37.5]          # pull attempts (1..6 friends)
CHAIN = ['lola', 'wini', 'dino', 'pio', 'tito', 'chispa']
POS = [(1.0, 0.25), (0.0, 0.3), (-1.0, 0.3), (-1.85, 0.3), (-2.65, 0.3), (-3.35, 0.4)]


def overlays():
    out = [(0.3, 3.2, [TITLE])]
    for k, t in enumerate(TRY):
        out.append((t - 0.2, t + 1.8, [str(k + 1), '¡a tirar!']))
    out.append((40.0, 43.5, ['¡Plop!']))
    out.append((55.0, DUR - 0.3, [END]))
    return out


def pull(a, t0, ok=False):
    # lean back and forth 3 times, then relax (or fall back on success)
    def f(t, t0=t0):
        u = t - t0
        if u < 0 or u > 2.2:
            return {}
        w = math.sin(min(1.0, u / 2.2) * math.pi)
        return {'tilt': 0.22 * w * (0.6 + 0.4 * math.sin(u * 9)), 'sy': -0.08 * w * abs(math.sin(u * 4.5)),
                'mouth': 0.5 * w, 'blink': 0.6 * w}
    a.add(f)


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True, house=False)
    carrot = s.prop('carrot', x=CX + 0.2, z=CZ, scale=5.0)
    carrot.base['y'] = tl.ground_h(CX, CZ) - 2.1
    actors = []
    for k, (kind, (x, z)) in enumerate(zip(CHAIN, POS)):
        a = s.actor(kind, x=x - 4.0 if kind != 'lola' else x, z=z, rot=1.0, scale=0.8 if kind in ('wini', 'dino') else 1.0,
                    fly=0.9 if kind == 'chispa' else 0.0)
        if kind != 'lola':
            a.base['visible'] = 0.0
            a.set(TRY[k] - 3.4, visible=1.0)
        actors.append(a)
    lola = actors[0]
    # 0-7: Lola finds the leaves, sniffs, happy
    lola.set(0.0, x=-0.6)
    lola.hops(0.4, [(0.2, 0.25), (POS[0][0], POS[0][1])], gap=0.55)
    lola.face(1.6, 1.0)
    lola.look(1.8, 4.5, x=0.4, y=-0.3)
    lola.express(2.0, 6.5, happy=1.0, mouth=0.6)
    lola.add(lambda t: {'wob': 0.12 * math.sin(t * 9)} if 2.4 < t < 4.4 else {})
    lola.to(5.6, 6.2, armL=10, armR=10)
    # each new friend walks in from the left and grabs the one in front
    for k in range(1, len(CHAIN)):
        a = actors[k]
        x, z = POS[k]
        t0 = TRY[k] - 3.2
        if a.kind == 'chispa':
            a.set(t0, x=x - 3.0)
            a.to(t0, t0 + 2.2, x=x, z=z)
        else:
            a.walk(t0, t0 + 2.2, x, z, face=False)
        a.face(t0 + 2.3, 1.0)
        a.to(t0 + 2.4, t0 + 2.8, armL=10, armR=10)
        a.express(t0 + 0.2, t0 + 2.4, happy=0.8, mouth=0.5)
    # attempts
    for k, t in enumerate(TRY):
        for a in actors[:k + 1]:
            pull(a, t)
        if k < len(TRY) - 1:
            for a in actors[:k + 1]:
                a.express(t + 2.3, t + 3.4, sad=0.8)
            carrot.add(lambda tt, t=t: {'p2': 0.06 * math.sin((tt - t) * 9) * math.sin(min(1, (tt - t) / 2.2) * math.pi)} if t < tt < t + 2.2 else {})
    # success: carrot pops at 40.0, everyone falls back
    tpop = 40.0
    carrot.to(tpop, tpop + 0.5, 'out', y=tl.ground_h(CX, CZ) + 1.2)
    carrot.to(tpop + 0.5, tpop + 1.4, 'in', y=tl.ground_h(CX, CZ) - 0.05, p2=1.45)
    carrot.to(tpop + 0.5, tpop + 1.4, x=CX + 0.9)
    for k, a in enumerate(actors):
        x, z = POS[k]
        if a.kind == 'chispa':
            a.to(tpop, tpop + 0.6, x=x - 0.8, fly=0.5)
            continue
        a.hop(tpop + 0.02 * k, x=x - 0.7, z=z + 0.2, height=0.5, dur=0.4)
        a.add(lambda t: {'sy': -0.35 * math.exp(-(t - tpop - 0.45) * 3.5)} if tpop + 0.42 < t < tpop + 2.6 else {})
        a.express(tpop, tpop + 2.0, mouth=1.0)
        a.to(tpop, tpop + 0.3, armL=80, armR=80)
    # laugh + celebrate around the carrot
    for k, a in enumerate(actors):
        a.express(tpop + 2.0, DUR, happy=1.0, mouth=0.7)
        a.face(tpop + 3.0, 0.3 if k < 3 else 0.0)
        a.to(tpop + 2.6, tpop + 3.0, armL=-40, armR=-40)
    lola.walk(tpop + 3.4, tpop + 5.0, CX - 0.4, CZ + 1.0)
    lola.face(tpop + 5.1, 0.5)
    for k, a in enumerate(actors):
        if a.kind == 'chispa':
            continue
        a.jump_joy(tpop + 5.6 + 0.15 * k, height=0.6)
        a.dance(tpop + 7.5, DUR, bpm=120, style=k % 3)
    V.confetti(s, tpop + 5.6, 0.0, 0.4, y=3.0, n=18, seed=17)
    V.hearts(s, 50.0, 0.0, 0.4, n=5, y=2.4)

    V.cams(s, aspect, [
        (0.0, 'cut', ((1.2, 1.6, 4.6), (1.2, 0.9, 0.2), 44), ((1.0, 1.7, 5.0), (1.0, 1.0, 0.2), 56)),
        (TRY[1] - 3.4, 'cut', ((-0.2, 2.4, 6.4), (-0.2, 1.0, 0.2), 46), ((-0.4, 3.2, 9.8), (-0.4, 1.0, 0.2), 62)),
        (TRY[3] - 0.4, 'cut', ((0.4, 1.8, 4.8), (0.8, 0.9, 0.2), 44), ((0.6, 1.8, 5.0), (0.8, 1.0, 0.2), 54)),
        (TRY[4] - 3.4, 'cut', ((-0.7, 2.4, 7.0), (-0.7, 1.0, 0.2), 46), ((-0.8, 3.4, 11.0), (-0.8, 1.0, 0.2), 62)),
        (tpop - 0.2, 'cut', ((-0.2, 2.6, 7.4), (-0.2, 1.2, 0.2), 46), ((-0.4, 3.4, 11.0), (-0.2, 1.1, 0.2), 62)),
        (tpop + 5.0, 'cut', ((0.0, 2.4, 7.0), (0.0, 1.1, 0.3), 46), ((0.0, 2.8, 9.6), (0.0, 1.2, 0.3), 62)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 6.6, bpm=116, mood='happy', seed=101, gain=0.55, drums=True)
    for k in range(2):
        m.put(0.4 + 0.55 * k, sfx.boing(0.12))
    m.put(2.2, sfx.voice('lola', 'wow', 1, seed=1))
    m.put(4.6, sfx.voice('lola', 'happy', 3, seed=2))
    for k, t in enumerate(TRY):
        m.put(t - 0.1, sfx.bell(sfx.hz(['C5', 'D5', 'E5', 'F5', 'G5', 'A5'][k]), 0.8, 0.12))
        for j in range(3):
            m.put(t + 0.2 + 0.7 * j, sfx.voice(CHAIN[j % (k + 1)], 'talk', 1, seed=10 * k + j))
            m.put(t + 0.2 + 0.7 * j, sfx.sweep(120, 90, 0.5, 0.08, decay=2))
        if k < len(TRY) - 1:
            m.put(t + 2.4, sfx.voice(CHAIN[k], 'sad', 2, seed=60 + k))
            m.put(TRY[k + 1] - 3.2, sfx.voice(CHAIN[k + 1], 'happy', 3, seed=70 + k))
            for j in range(7):
                m.put(TRY[k + 1] - 3.2 + 0.3 * j, sfx.step(0.05))
    sfx.music_calm(m, 7.0, 39.8, gain=0.5, seed=102)
    m.put(39.0, sfx.drumroll(1.0, 0.12))
    m.put(40.0, sfx.pop(0.6)); m.put(40.05, sfx.boing(0.3)); m.put(40.1, sfx.tada(0.16))
    for k, kind in enumerate(CHAIN):
        m.put(40.2 + 0.08 * k, sfx.voice(kind, 'gasp', 1, seed=80 + k))
    m.put(41.4, sfx.boing(0.2))
    for k, kind in enumerate(CHAIN):
        m.put(42.2 + 0.25 * k, sfx.voice(kind, 'laugh', 5, seed=90 + k))
    sfx.music(m, 44.0, DUR, bpm=120, mood='happy', seed=103, gain=0.8, drums=True)
    m.put(45.6, sfx.sparkle(0.14))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stzz_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
