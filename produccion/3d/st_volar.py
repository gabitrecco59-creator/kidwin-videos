"""Cuento: Dino quiere volar — sus alitas son chiquitas; prueba, se cae, Wini le trae globos, los globos explotan
y Nubi lo atrapa y lo lleva a pasear por el cielo. Al final Dino flota un ratito solo. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Dino quiere volar'
HOOK = ['¡Dino quiere', 'volar!']
END = '¡Lo logró!'


def flap(a, t0, t1, rate=26.0):
    a.add(lambda t, t0=t0, t1=t1: {'ex1': (t - t0) * rate} if t0 < t < t1 else {})


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True)
    dino = s.actor('dino', x=0.0, z=0.6, scale=0.85)
    wini = s.actor('wini', x=-4.6, z=0.8)
    chispa = s.actor('chispa', x=4.5, z=0.0, fly=1.6)
    nubi = s.actor('nubi', x=4.0, z=-3.0, fly=3.5)
    wini.base['visible'] = 0.0
    wini.set(5.8, visible=1.0)
    chispa.base['visible'] = 0.0
    chispa.set(9.8, visible=1.0)

    # 0-3: tries to fly, flaps like crazy, falls flat
    dino.express(0.0, 1.6, happy=0.6, mouth=0.6)
    flap(dino, 0.2, 2.0)
    dino.hop(0.4, height=0.9, dur=0.7)
    dino.to(0.2, 0.5, armL=60, armR=60)
    dino.to(1.2, 1.5, armL=-50, armR=-50)
    dino.express(1.2, 2.4, mouth=1.0)
    dino.add(lambda t: {'sy': -0.3 * math.exp(-(t - 1.1) * 5) * math.cos((t - 1.1) * 18)} if 1.1 < t < 2.4 else {})
    # 3-10: sad; Wini comes to comfort
    dino.express(2.6, 9.6, sad=1.0, looky=-0.5)
    dino.to(2.6, 3.0, tilt=0.12)
    wini.hops(6.0, [(-3.4, 0.8), (-2.2, 0.7), (-1.3, 0.7)], gap=0.6)
    wini.face(7.9, 0.6)
    wini.express(8.0, 9.6, sad=0.6)
    wini.to(8.2, 8.6, armR=40)
    wini.to(9.2, 9.6, armR=-33)
    dino.to(9.6, 9.9, tilt=0.0)
    # 10-17: Chispa shows how it's done
    chispa.to(9.8, 11.6, x=1.4, z=1.0, fly=1.8)
    chispa.add(lambda t: {'hop': 0.5 * math.sin((t - 11.6) * 3.0)} if 11.6 < t < 14.2 else {})
    chispa.to(11.6, 14.2, x=-0.6, z=1.4)
    chispa.to(14.2, 15.4, x=1.2, z=1.2, fly=2.0)
    chispa.express(10.5, 16.0, happy=1.0, mouth=0.5)
    for a in (dino, wini):
        a.look(10.0, 15.6, x=0.4, y=0.6)
    dino.express(12.0, 15.0, mouth=0.6)
    # second try: hovers a moment, then plop
    flap(dino, 15.8, 18.4, rate=34.0)
    dino.express(15.8, 18.0, happy=0.5, mouth=0.4)
    dino.hop(16.0, height=1.1, dur=0.9)
    dino.to(16.0, 16.4, armL=70, armR=70)
    dino.to(17.0, 17.3, armL=-50, armR=-50)
    dino.add(lambda t: {'sy': -0.25 * math.exp(-(t - 16.9) * 5) * math.cos((t - 16.9) * 18)} if 16.9 < t < 18.0 else {})
    dino.express(17.0, 19.4, sad=1.0)
    # 19-28: Wini's idea: balloons
    wini.jump_joy(19.6, height=0.5)
    wini.express(19.4, 21.0, happy=1.0)
    wini.walk(20.4, 21.6, -1.7, 0.5)
    wini.face(21.7, 0.8)
    bcols = [(1, .4, .5), (.4, .7, 1), (1, .85, .2)]
    balloons = []
    for k in range(3):
        b = s.prop('balloon', scale=0.75, col=bcols[k])
        b.base['visible'] = 0.0
        b.set(20.4, visible=1.0)
        b.set(29.6 + 0.35 * k, visible=0.0)
        V.follow(b, wini if k < 0 else dino, off=(-0.25 + 0.25 * k, 1.2, 0.0))
        balloons.append(b)
    # balloons first held by Wini (before 22.2) then given to Dino (shown on Dino the whole time for simplicity)
    dino.express(22.0, 28.5, happy=1.0, mouth=0.7)
    dino.base['y'] = 0.0
    dino.to(22.6, 26.0, y=1.8)
    dino.add(lambda t: {'tilt': 0.08 * math.sin((t - 22.6) * 2)} if 22.6 < t < 29.5 else {})
    dino.to(22.6, 23.0, armL=80, armR=80)
    wini.look(22.6, 28.0, y=0.8)
    wini.express(23.0, 28.0, happy=1.0, mouth=0.8)
    wini.jump_joy(24.0, height=0.5)
    # balloons pop -> Dino falls -> Nubi catches him
    nubi.to(26.0, 29.4, x=0.0, z=0.6, fly=0.8)
    nubi.express(27.5, 40.0, happy=1.0, mouth=0.5)
    dino.express(29.5, 30.6, mouth=1.0)
    dino.to(30.0, 30.5, 'in', y=3.35)      # lands on top of Nubi: y = (nubi fly + 2.05) / dino scale
    dino.set(30.5, y=3.35)
    # 30-45: Nubi flies Dino around the valley (both follow the same path)
    path = [(30.8, 0.0, 0.6), (33.5, 2.6, -1.0), (36.5, 0.0, -3.0), (39.5, -2.6, -1.0), (42.5, 0.0, 0.6)]
    for (ta, xa, za), (tb, xb, zb) in zip(path, path[1:]):
        for a in (nubi, dino):
            a.to(ta, tb, 'io' if ta == 30.8 or tb == 42.5 else 'lin', x=xb, z=zb)
    nubi.to(30.8, 33.0, fly=1.6)
    dino.to(30.8, 33.0, y=4.29)
    nubi.to(40.5, 42.5, fly=0.8)
    dino.to(40.5, 42.5, y=3.35)
    flap(dino, 31.0, 42.0, rate=20.0)
    dino.express(31.0, 43.0, happy=1.0, mouth=0.8)
    dino.to(31.0, 31.4, armL=70, armR=70)
    wini.look(30.8, 42.5, x=0.0, y=0.6)
    wini.express(31.0, 43.0, happy=1.0, mouth=0.6)
    chispa.to(30.8, 42.5, x=2.4, z=0.8)
    # 43-55: back on the ground, Dino tries alone: he hovers!
    dino.to(42.8, 43.4, 'out', y=0.0, x=0.6, z=1.4)
    nubi.to(43.4, 45.0, x=-0.4, z=-1.6, fly=1.8)
    dino.to(43.4, 43.8, armL=-50, armR=-50)
    dino.express(44.0, 45.5, mouth=0.3)
    flap(dino, 45.6, 51.0, rate=40.0)
    dino.to(45.8, 46.8, 'out', y=0.55)
    dino.add(lambda t: {'hop': 0.08 * math.sin((t - 46.8) * 6)} if 46.8 < t < 50.6 else {})
    dino.to(50.6, 51.0, 'in', y=0.0)
    dino.express(46.0, DUR, happy=1.0, mouth=0.8)
    for k, a in enumerate((wini, chispa)):
        a.look(45.6, 51.0, x=0.3)
        a.express(45.6, DUR, happy=1.0, mouth=0.7)
    wini.jump_joy(51.2, height=0.7)
    dino.jump_joy(51.4, height=0.7)
    V.confetti(s, 51.3, 0.4, 0.8, y=3.0, n=18, seed=9)
    wini.wave(56.0, DUR, 'L')
    dino.wave(56.2, DUR, 'R')

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.6, 5.0), (0.0, 1.4, 0.6), 44), ((0.0, 1.6, 5.4), (0.0, 1.5, 0.6), 54)),
        (5.6, 'cut', ((-0.6, 1.9, 6.4), (-0.6, 1.1, 0.6), 44), ((-0.6, 1.9, 6.8), (-0.6, 1.2, 0.6), 56)),
        (15.6, 'cut', ((0.4, 1.8, 5.6), (0.0, 1.6, 0.6), 44), ((0.2, 1.8, 6.0), (0.0, 1.7, 0.6), 54)),
        (19.4, 'cut', ((-0.4, 2.2, 7.0), (-0.4, 1.9, 0.6), 44), ((-0.4, 2.2, 7.6), (-0.4, 2.1, 0.6), 56)),
        (29.0, 'cut', ((0.0, 2.6, 6.6), (0.0, 2.4, 0.6), 44), ((0.0, 2.6, 7.4), (0.0, 2.5, 0.6), 56)),
        (31.0, 'cut', ((0.0, 4.4, 10.6), (0.0, 2.6, -1.2), 48), ((0.0, 4.6, 12.0), (0.0, 2.7, -1.2), 62)),
        (42.6, 'cut', ((0.2, 2.0, 6.2), (0.4, 1.4, 0.8), 44), ((0.2, 2.0, 6.8), (0.4, 1.5, 0.8), 56)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    m.put(0.2, sfx.whoosh(0.8, 0.15))
    for k in range(10):
        m.put(0.2 + k * 0.18, sfx.sweep(900, 1300, 0.12, 0.05, decay=8))
    m.put(1.1, sfx.boing(0.35)); m.put(1.2, sfx.voice('dino', 'gasp', 1, seed=1))
    sfx.music_calm(m, 2.6, 15.6, gain=0.9, seed=81)
    m.put(3.4, sfx.voice('dino', 'sad', 3, seed=2))
    for k in range(3):
        m.put(6.0 + 0.6 * k, sfx.boing(0.1))
    m.put(8.2, sfx.voice('wini', 'talk', 3, seed=3))
    m.put(10.4, sfx.sparkle(0.1)); m.put(11.0, sfx.voice('chispa', 'happy', 4, seed=4))
    for k in range(14):
        m.put(15.8 + k * 0.16, sfx.sweep(900, 1300, 0.12, 0.05, decay=8))
    m.put(16.9, sfx.boing(0.3)); m.put(17.2, sfx.voice('dino', 'sad', 2, seed=5))
    m.put(19.6, sfx.bell(sfx.hz('C6'), 1.0, 0.12)); m.put(19.7, sfx.voice('wini', 'wow', 1, seed=6))
    sfx.music(m, 20.4, 29.4, bpm=118, mood='happy', seed=82, gain=0.55, drums=False)
    m.put(22.6, sfx.sweep(300, 900, 3.0, 0.08, decay=0.4))
    m.put(23.0, sfx.voice('dino', 'happy', 4, seed=7))
    for k in range(3):
        m.put(29.6 + 0.35 * k, sfx.pop(0.4))
    m.put(29.8, sfx.voice('dino', 'gasp', 1, seed=8))
    m.put(30.5, sfx.boing(0.25)); m.put(30.6, sfx.voice('nubi', 'happy', 3, seed=9))
    sfx.music(m, 30.8, 43.0, bpm=124, mood='happy', seed=83, gain=0.75, drums=True)
    m.put(31.2, sfx.whoosh(1.2, 0.12)); m.put(36.5, sfx.whoosh(1.2, 0.12))
    m.put(32.0, sfx.voice('dino', 'laugh', 6, seed=10))
    for k in range(30):
        m.put(45.6 + k * 0.17, sfx.sweep(900, 1300, 0.12, 0.04, decay=8))
    m.put(46.0, sfx.sparkle(0.12))
    m.put(46.8, sfx.voice('dino', 'wow', 1, seed=11))
    m.put(51.2, sfx.tada(0.16)); m.put(51.3, sfx.sparkle(0.14))
    sfx.music(m, 51.2, DUR, bpm=124, mood='happy', seed=84, gain=0.8, drums=True)
    m.put(51.4, sfx.voice('wini', 'happy', 4, seed=12)); m.put(51.6, sfx.voice('dino', 'happy', 4, seed=13))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stv_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
