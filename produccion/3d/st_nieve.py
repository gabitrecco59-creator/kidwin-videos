"""Cuento: ¡Está nevando! — un copo cae en la nariz de Wini, estornuda y empieza a nevar. Guerra de bolas de nieve,
aparece un muñeco de nieve, se deslizan y Wini choca con el muñeco. ~60 s."""
import math
import random
import sys
import tl
import sfx
import valley as V

DUR = 60.0
TITLE = '¡Está nevando!'
HOOK = ['¡Está', 'nevando!']
END = '¡Hola, invierno!'


def snowfall(s, t0, t1, n=30, seed=4, box=(-4.5, 4.5, -2.5, 3.0), top=5.0):
    rnd = random.Random(seed)
    for k in range(n):
        x0, z0 = rnd.uniform(box[0], box[1]), rnd.uniform(box[2], box[3])
        ph, sp = rnd.random(), rnd.uniform(0.35, 0.6)
        f = s.prop('flake', x=x0, z=z0, scale=rnd.uniform(0.8, 1.5))
        f.base['visible'] = 0.0
        f.set(t0 + ph * 2.0, visible=1.0)
        f.set(t1, visible=0.0)
        orig = f.state
        def st(t, x0=x0, z0=z0, ph=ph, sp=sp, orig=orig, k=k):
            s0 = orig(t)
            g = tl.ground_h(x0, z0)
            u = (t * sp / top + ph) % 1.0
            s0['y'] = g + top * (1 - u)
            s0['x'] = x0 + 0.25 * math.sin(t * 1.3 + k)
            s0['z'] = z0
            return s0
        f.state = st


def build(aspect='h'):
    s = V.scene('snow', aspect)
    for (x, z) in [(-4.6, -5), (4.4, -6), (0.5, -11), (-7.5, -9), (8, -10), (-2.0, -15)]:
        s.prop('tree', x=x, z=z, p1=4)
    s.prop('house', x=4.0, z=-3.6, rot=-0.5)
    wini = s.actor('wini', x=0.0, z=0.6)
    pio = s.actor('pio', x=-4.8, z=0.8)
    ave = s.actor('avellana', x=4.8, z=0.6, scale=0.95)
    for a in (pio, ave):
        a.base['visible'] = 0.0
        a.set(5.0, visible=1.0)
    # the first flake
    first = s.prop('flake', x=0.0, z=1.55, y=4.0, scale=1.6)
    first.to(0.0, 2.2, 'lin', y=tl.ground_h(0, 0.6) + 1.02)
    first.add(lambda t: {'x': 0.25 * math.sin(t * 2.0) * max(0.0, 1 - t / 2.2)})
    first.set(2.6, visible=0.0)
    wini.look(0.0, 2.4, y=0.9)
    wini.express(0.6, 2.3, mouth=0.4)
    wini.add(lambda t: {'sy': 0.12 * math.sin(min(1, (t - 2.2) / 0.5) * math.pi / 2), 'blink': 1.0} if 2.2 < t < 2.7 else {})
    wini.add(lambda t: {'sy': -0.25 * math.exp(-(t - 2.7) * 6), 'mouth': 0.9 * math.exp(-(t - 2.7) * 3)} if 2.7 < t < 3.8 else {})
    snowfall(s, 2.8, DUR + 1, n=26)
    # 3-10: wonder; friends come running
    wini.look(3.6, 6.0, y=0.8)
    wini.express(3.6, 9.0, happy=1.0, mouth=0.7)
    wini.jump_joy(5.4, height=0.7)
    pio.walk(5.0, 7.4, -1.6, 0.9, speed=12)
    ave.walk(5.0, 7.4, 1.6, 0.8, speed=10)
    pio.face(7.5, 0.4)
    ave.face(7.5, -0.4)
    for a in (pio, ave):
        a.express(5.2, 9.5, happy=1.0, mouth=0.8)
        a.look(7.6, 9.0, y=0.8)
    pio.jump_joy(8.2, height=0.5)
    # 10-20: snowball fight
    b1 = s.prop('flake', scale=4.0)
    b1.base['visible'] = 0.0
    b1.set(10.8, visible=1.0)
    b1.set(12.0, visible=0.0)
    P1 = V.BallPath([(10.8, 1.5, 0.8, 1.1), (11.9, -1.5, 0.9, 0.0)], y_extra={0: 0.8, 1: 0.6})
    P1.attach(b1)
    ave.to(10.2, 10.6, armR=110)
    ave.to(10.8, 11.1, armR=-50)
    ave.express(10.0, 11.0, happy=0.6, mouth=0.4)
    pio.add(lambda t: {'sy': -0.3 * math.exp(-(t - 11.9) * 6) * math.cos((t - 11.9) * 20)} if 11.9 < t < 13 else {})
    pio.express(11.9, 12.8, mouth=1.0, blink=0.8)
    V.splash(s, 11.95, -1.5, 0.9, n=8, col=(1, 1, 1), seed=6, scale=0.7, kind='flake')
    pio.express(12.8, 15.0, happy=1.0, mouth=0.8)
    pio.add(lambda t: {'hop': 0.06 * abs(math.sin((t - 12.8) * 9))} if 12.8 < t < 14.6 else {})
    b2 = s.prop('flake', scale=4.0)
    b2.base['visible'] = 0.0
    b2.set(15.6, visible=1.0)
    b2.set(17.0, visible=0.0)
    P2 = V.BallPath([(15.6, -1.5, 0.9, 1.0), (16.9, 0.9, 1.6, 0.0)], y_extra={0: 0.7, 1: 0.0})
    P2.attach(b2)
    pio.to(15.0, 15.4, armL=90, armR=90)
    pio.to(15.6, 15.9, armL=-60, armR=-60)
    wini.hop(16.2, x=-0.4, z=0.3, height=0.9, dur=0.5)
    wini.express(16.0, 17.2, mouth=1.0)
    V.splash(s, 16.95, 0.9, 1.6, n=6, col=(1, 1, 1), seed=7, scale=0.6, kind='flake')
    for a in (wini, pio, ave):
        a.express(17.4, 20.0, happy=1.0, mouth=0.8)
    # 20-34: a snowman appears (they pat the snow together... poof!)
    man = s.prop('snowman', x=0.0, z=-0.5, scale=1.4)
    man.base['visible'] = 0.0
    man.set(23.5, visible=1.0)
    man.add(lambda t: {'scale': -1.35 * max(0.0, 1 - (t - 23.5) / 0.5)} if 23.5 < t < 24.0 else {})
    for a, (x, z) in ((wini, (-1.3, 0.1)), (pio, (0.0, 0.7)), (ave, (1.3, 0.1))):
        a.walk(20.0, 21.6, x, z)
        a.face(21.7, math.atan2(0 - x, -0.5 - z) * 0.6)
        a.add(lambda t: {'hop': 0.05 * abs(math.sin((t - 21.8) * 8)), 'armL': 30, 'armR': 30} if 21.8 < t < 23.4 else {})
    for a, (x, z) in ((wini, (-2.0, 0.5)), (pio, (1.4, 0.9)), (ave, (2.6, 0.3))):
        a.hop(23.5, x=x, z=z, height=0.5, dur=0.4)
        a.face(24.0, 0.0)
        a.express(23.5, 26.0, mouth=1.0)
        a.jump_joy(26.2, height=0.6)
        a.express(26.0, 34.0, happy=1.0, mouth=0.6)
    V.confetti(s, 24.0, 0.0, -1.0, y=2.6, n=10, seed=9)
    # 34-48: sliding! Wini slides into the snowman, the head wobbles
    pio.set(33.8, x=-4.0, z=1.6)
    pio.to(34.0, 36.4, x=4.2, z=1.6)
    pio.add(lambda t: {'tilt': -0.3, 'happy': 1.0, 'mouth': 0.7, 'armL': 60, 'armR': 60} if 34.0 < t < 36.4 else {})
    ave.set(36.6, x=-4.2, z=1.2)
    ave.to(36.8, 39.2, x=4.0, z=1.2)
    ave.add(lambda t: {'tilt': -0.3, 'happy': 1.0, 'mouth': 0.7, 'armL': 60, 'armR': 60} if 36.8 < t < 39.2 else {})
    wini.set(39.4, x=-4.4, z=-0.4)
    wini.to(39.6, 41.6, 'in', x=-1.05, z=-0.4)
    wini.add(lambda t: {'tilt': -0.3, 'happy': 1.0, 'mouth': 0.7, 'armL': 60, 'armR': 60} if 39.6 < t < 41.6 else {})
    wini.add(lambda t: {'sy': -0.3 * math.exp(-(t - 41.6) * 6) * math.cos((t - 41.6) * 20), 'mouth': 1.0 * math.exp(-(t - 41.6) * 2)} if 41.6 < t < 43.0 else {})
    man.add(lambda t: {'rot': 0.25 * math.sin((t - 41.6) * 12) * math.exp(-(t - 41.6) * 2)} if 41.6 < t < 44.5 else {})
    wini.express(43.0, DUR, happy=1.0, mouth=0.7)
    pio.set(41.8, x=1.9, z=0.9)
    ave.set(41.8, x=2.9, z=0.4)
    for a in (pio, ave):
        a.express(42.0, DUR, happy=1.0, mouth=0.8)
        a.face(42.0, -0.4)
    pio.add(lambda t: {'hop': 0.07 * abs(math.sin((t - 42) * 9))} if 42 < t < 46 else {})
    ave.add(lambda t: {'hop': 0.07 * abs(math.sin((t - 42) * 9))} if 42 < t < 46 else {})
    # 48-60: everyone together by the snowman
    wini.walk(47.0, 48.6, -1.6, 0.5)
    pio.walk(47.0, 48.6, 1.3, 0.8)
    ave.walk(47.0, 48.6, 2.5, 0.3)
    for a in (wini, pio, ave):
        a.face(48.8, 0.0)
        a.dance(49.5, DUR, bpm=116, style=1)
    wini.wave(56.0, DUR, 'L')

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.7, 4.0), (0.0, 1.6, 0.6), 44), ((0.0, 1.7, 4.2), (0.0, 1.7, 0.6), 54)),
        (3.4, 'cut', ((0.0, 2.2, 7.4), (0.0, 1.3, 0.6), 46), ((0.0, 2.2, 8.2), (0.0, 1.4, 0.6), 60)),
        (9.6, 'cut', ((0.0, 2.0, 7.4), (0.0, 1.0, 0.8), 46), ((0.0, 2.0, 8.6), (0.0, 1.1, 0.8), 62)),
        (19.8, 'cut', ((0.0, 2.6, 6.6), (0.0, 1.1, -0.6), 46), ((0.0, 2.6, 7.6), (0.0, 1.2, -0.6), 60)),
        (33.6, 'cut', ((0.0, 2.4, 8.6), (0.0, 1.0, 0.2), 48), ((0.0, 2.6, 10.0), (0.0, 1.1, 0.2), 64)),
        (46.8, 'cut', ((0.0, 2.4, 6.8), (0.0, 1.2, -0.4), 46), ((0.0, 2.4, 7.8), (0.0, 1.3, -0.4), 60)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 9.5, gain=0.8, seed=111)
    m.put(0.3, sfx.bell(sfx.hz('E6'), 1.5, 0.06)); m.put(1.2, sfx.bell(sfx.hz('G6'), 1.5, 0.05))
    m.put(2.2, sfx.voice('wini', 'ask', 2, seed=1))
    m.put(2.7, sfx.sneeze(0.35))
    m.put(3.2, sfx.sparkle(0.12))
    m.put(4.0, sfx.voice('wini', 'wow', 1, seed=2))
    for k in range(10):
        m.put(5.0 + 0.24 * k, sfx.step(0.04))
    m.put(7.6, sfx.voice('pio', 'happy', 3, seed=3)); m.put(7.9, sfx.voice('avellana', 'happy', 3, seed=4))
    sfx.music(m, 9.6, 33.6, bpm=120, mood='happy', seed=112, gain=0.6, drums=True)
    m.put(10.8, sfx.whoosh(0.8, 0.15)); m.put(11.9, sfx.splash(0.3)); m.put(12.0, sfx.voice('pio', 'gasp', 1, seed=5))
    m.put(12.8, sfx.voice('pio', 'laugh', 5, seed=6))
    m.put(15.6, sfx.whoosh(0.9, 0.15)); m.put(16.2, sfx.boing(0.2)); m.put(16.95, sfx.splash(0.25))
    m.put(17.4, sfx.voice('wini', 'laugh', 5, seed=7)); m.put(17.6, sfx.voice('avellana', 'laugh', 5, seed=8))
    m.put(23.5, sfx.pop(0.4)); m.put(23.55, sfx.tada(0.15)); m.put(23.6, sfx.sparkle(0.14))
    for k, kind in enumerate(('wini', 'pio', 'avellana')):
        m.put(26.2 + 0.2 * k, sfx.voice(kind, 'happy', 4, seed=9 + k))
    sfx.music(m, 33.6, 47.0, bpm=128, mood='happy', seed=113, gain=0.7, drums=True)
    m.put(34.0, sfx.whoosh(2.2, 0.14)); m.put(34.2, sfx.voice('pio', 'laugh', 5, seed=12))
    m.put(36.8, sfx.whoosh(2.2, 0.14)); m.put(37.0, sfx.voice('avellana', 'laugh', 5, seed=13))
    m.put(39.6, sfx.whoosh(2.0, 0.14))
    m.put(41.6, sfx.boing(0.35)); m.put(41.7, sfx.voice('wini', 'gasp', 1, seed=14))
    m.put(43.0, sfx.voice('wini', 'laugh', 6, seed=15))
    sfx.music(m, 47.0, DUR, bpm=116, mood='happy', seed=114, gain=0.75, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stn2_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
