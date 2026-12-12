"""Ep 13 (3D Short): ¿Qué hay en el huevo?  — Wini, Pío y Lola encuentran un huevo; nace Dino.
Vertical 720x1280 rendered, 24 fps, ~46 s, no words (cute chirps)."""
import math
import sys
import tl
import sfx

FPS, DUR = 24, 46.0
TITLE = "¿Qué hay en el huevo?"
import valley as V


def ang(x0, z0, x1, z1, cheat=0.5):
    # face the target, cheated toward the camera (+z) so faces stay visible
    return math.atan2(x1 - x0, z1 - z0) * cheat


def build(aspect='v'):
    s = V.scene('day', aspect)
    # scenery
    for (x, z, v) in [(-4.5, -6, 0), (4.8, -8, 1), (-1.5, -12, 2), (6.5, -13, 0), (-7, -11, 1), (2.5, -16, 2)]:
        s.prop('tree', x=x, z=z, p1=v)
    s.prop('house', x=3.6, z=-3.8, rot=-0.5)
    s.prop('bush', x=-3.4, z=-2.5)
    s.prop('cloud', x=-4, z=-26, y=9.5, scale=2.0)
    s.prop('cloud', x=5, z=-30, y=12, scale=2.4)
    for (x, z, c) in [(-2.4, 2.0, (1, .55, .7)), (2.2, 2.6, (1, 1, 1)), (-1.0, 3.2, (1, .9, .35)),
                      (1.2, 1.9, (1, .55, .7)), (-3.0, 0.6, (1, 1, 1)), (3.2, 0.8, (1, .9, .35))]:
        s.prop('flower', x=x, z=z, col=c)

    egg = s.prop('egg', x=0, z=0, scale=1.8, col=(0.55, 0.85, 0.75))
    def wob(t):
        a = 0.0
        for (t0, d, amp) in [(0.3, 0.5, 0.12), (1.3, 0.6, 0.16), (2.3, 0.5, 0.12), (6.1, 0.6, 0.2), (10.6, 0.5, 0.08),
                             (17.6, 0.5, 0.1), (18.6, 0.5, 0.14), (19.5, 0.9, 0.2)]:
            if t0 <= t < t0 + d:
                u = (t - t0) / d
                a += amp * math.sin(u * math.pi * 6) * math.sin(u * math.pi)
        return {'p2': a}
    egg.add(wob)
    egg.set(18.0, p1=0.001)          # crack line appears
    egg.to(20.6, 20.9, 'out', p1=1.0)  # cap pops off

    wini = s.actor('wini', x=-4.2, z=0.6)
    wini.base['visible'] = 0.0
    wini.set(2.9, visible=1.0)
    pio = s.actor('pio', x=4.5, z=0.9)
    lola = s.actor('lola', x=-2.8, z=-4.5, scale=0.95)
    lola.base['visible'] = 0.0
    lola.set(12.9, visible=1.0)
    pio.base['visible'] = 0.0
    pio.set(7.9, visible=1.0)
    dino = s.actor('dino', x=0, z=0.05, scale=0.55)
    dino.base['visible'] = 0.0
    dino.base['y'] = -0.35
    dino.set(20.6, visible=1.0)

    # --- S2: Wini arrives
    t = wini.hops(3.1, [(-3.3, 0.6), (-2.4, 0.6), (-1.6, 0.6)], gap=0.62)
    wini.face(t, ang(-1.6, 0.6, 0, 0))
    wini.look(4.6, 6.0, x=0.2, y=-0.2)
    wini.to(5.2, 5.9, tilt=-0.18)
    wini.to(6.1, 6.3, tilt=0.0)
    wini.hop(6.25, x=-2.3, z=0.8, height=0.75, dur=0.45)
    wini.express(6.2, 7.6, mouth=0.9)
    wini.express(7.8, 8.6, happy=0.0)

    # --- S3: Pío arrives
    pio.walk(8.0, 10.0, 1.4, 0.7)
    pio.face(10.0, ang(1.4, 0.7, 0, 0))
    pio.to(10.3, 10.8, armL=60, armR=60)
    pio.to(11.4, 11.8, armL=-60, armR=-60)
    pio.express(10.9, 12.6, happy=1.0, mouth=0.5)
    pio.add(lambda t: {'hop': 0.08 * abs(math.sin((t - 11.0) * 14))} if 11.0 < t < 12.4 else {})

    # --- S4: Lola arrives (wide)
    lola.hops(13.1, [(-2.0, -3.3), (-1.3, -2.2), (-0.9, -1.5)], gap=0.6)
    lola.face(15.1, ang(-0.9, -1.5, 0, 0))
    lola.add(lambda t: {'wob': 0.12 * math.sin(t * 9)} if 15.3 < t < 16.6 else {})
    lola.look(15.3, 16.6, x=0.1, y=-0.3)
    wini.walk(14.0, 15.4, -1.4, 0.5)
    wini.face(15.4, ang(-1.4, 0.5, 0, 0))
    pio.face(14.5, ang(1.4, 0.7, 0, 0))

    # --- S5: cracking, everyone watches; pop!
    for a in (wini, pio, lola):
        a.look(17.6, 20.5, y=-0.25)
        a.express(17.6, 20.4, mouth=0.3)
    for a, (x, z) in ((wini, (-1.9, 0.9)), (pio, (1.9, 1.0)), (lola, (-1.2, -2.0))):
        a.hop(20.62, x=x, z=z, height=0.6, dur=0.42)
        a.express(20.6, 22.0, mouth=1.0)

    # --- S6: Dino rises and looks around
    dino.to(22.6, 23.6, 'back', y=0.45)
    dino.look(24.0, 24.6, x=-0.7)
    dino.look(24.7, 25.3, x=0.7)
    dino.to(25.4, 25.8, tilt=0.15)
    dino.to(26.0, 26.3, tilt=0.0)
    dino.express(25.4, 26.4, happy=1.0, mouth=0.6)
    dino.hop(26.6, x=0, z=1.3, height=0.9, dur=0.5)
    dino.to(26.6, 27.1, y=0.0)

    # --- S7: joy, sneeze, rainbow
    wini.face(27.6, 0.25)
    pio.face(27.6, -0.25)
    lola.face(27.6, 0.0)
    for k, a in enumerate((wini, pio, lola)):
        a.jump_joy(28.2 + 0.18 * k)
    dino.express(29.5, 31.0, ex2=0.0)
    dino.add(lambda t: {'sy': 0.15 * math.sin(min(1, (t - 30.0) / 0.5) * math.pi / 2)} if 30.0 < t < 30.55 else {})
    dino.add(lambda t: {'sy': -0.22 * math.exp(-(t - 30.55) * 6), 'tilt': 0.1 * math.exp(-(t - 30.55) * 4)} if t >= 30.55 and t < 31.6 else {})
    dino.express(30.0, 30.5, blink=1.0)
    rain = s.prop('rainbow', x=0, z=-4.5, y=0.0, scale=0.8, p1=0.0)
    rain.base['visible'] = 0.0
    rain.set(30.6, visible=1.0)
    rain.to(30.7, 32.2, 'io', p1=1.0)
    for a in (wini, pio, lola, dino):
        a.look(31.0, 33.5, y=0.7)
        a.express(31.0, 33.5, mouth=0.8)

    # --- S8: dance party
    dino.face(34.0, 0.0)
    wini.dance(34.5, 43.0, bpm=120, style=0)
    pio.dance(34.5, 43.0, bpm=120, style=2)
    lola.dance(34.5, 43.0, bpm=120, style=1)
    dino.dance(34.5, 43.0, bpm=120, style=0)
    for k in range(6):
        n = s.prop('note', x=-2.5 + k, z=-1.0 + (k % 2) * 0.6, y=1.5, scale=0.7,
                   col=[(1, .4, .6), (1, .8, .2), (.4, .7, 1), (.6, .9, .4), (1, .5, .2), (.8, .5, 1)][k])
        n.base['visible'] = 0.0
        n.set(35.0, visible=1.0)
        n.add(lambda t, k=k: {'y': 0.6 * ((t * 0.5 + k * 0.37) % 1.0) * 3 if t > 35 else 0, 'rot': t * 2})
        n.set(43.2, visible=0.0)

    # --- S9: goodbye wave
    wini.to(43.2, 43.6, rot=0.0)
    wini.set(43.0, x=-1.3, z=0.9)
    wini.wave(43.4, 46.0, 'L')
    dino.wave(43.6, 46.0, 'R')
    dino.express(43.2, 46.0, happy=1.0, mouth=0.4)
    wini.express(43.2, 46.0, mouth=0.5)

    # cameras (h = 16:9 for the TV video, v = 9:16 Short)
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.5, 5.6), (0.0, 1.0, 0.0), 40), ((0.0, 1.3, 4.6), (0, 0.95, 0), 46)),
        (3.0, 'cut', ((-0.8, 1.9, 7.4), (-1.2, 1.0, 0.0), 42), ((-0.6, 1.9, 7.6), (-0.9, 1.0, 0.2), 50)),
        (8.0, 'cut', ((1.2, 1.8, 7.0), (0.8, 1.0, 0.2), 42), ((1.6, 1.6, 6.8), (0.7, 0.95, 0.3), 50)),
        (13.0, 'cut', ((0.0, 2.6, 8.2), (0.0, 1.0, -0.5), 44), ((0, 2.8, 9.4), (0, 1.0, -0.5), 52)),
        (17.5, 'cut', ((0.0, 2.3, 7.4), (0.0, 1.0, -0.3), 44), ((0, 2.4, 8.4), (0, 1.0, -0.3), 52)),
        (17.6, 'move', ((0.0, 1.7, 4.8), (0.0, 1.15, 0.0), 40), ((0, 1.7, 5.2), (0, 1.15, 0), 48), 20.5),
        (20.5, 'cut', ((0.0, 2.3, 7.4), (0.0, 1.1, -0.3), 44), ((0, 2.4, 8.4), (0, 1.1, -0.3), 52)),
        (22.4, 'cut', ((0.0, 1.45, 3.7), (0.0, 1.2, 0.2), 38), ((0, 1.45, 4.3), (0, 1.15, 0.2), 46)),
        (27.4, 'cut', ((0.0, 2.4, 8.8), (0.0, 1.8, -1.2), 46), ((0, 2.6, 10.0), (0, 1.9, -1.2), 54)),
        (34.0, 'cut', ((0.0, 2.2, 8.0), (0.0, 1.3, -0.2), 44), ((0, 2.2, 9.0), (0, 1.3, -0.2), 52)),
        (34.2, 'move', ((1.0, 1.9, 6.8), (0.0, 1.2, 0.0), 42), ((1.2, 1.9, 7.6), (0, 1.2, 0), 50), 42.8),
        (43.0, 'cut', ((-0.3, 1.8, 6.4), (-0.5, 1.2, 0.6), 40), ((-0.3, 1.8, 7.4), (-0.4, 1.2, 0.6), 48)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 20.5, bpm=96, mood='mystery', seed=4, gain=0.55, drums=False)
    for t0 in (0.3, 1.3, 2.3, 6.1, 10.6, 17.6, 18.6, 19.5):
        m.put(t0, sfx.rattle(0.5), 0.9)
    for t0 in (3.1, 3.72, 4.34):
        m.put(t0, sfx.boing(0.15)); m.put(t0 + 0.42, sfx.step(0.1))
    m.put(4.9, sfx.voice('wini', 'ask', 3, seed=1))
    m.put(6.2, sfx.voice('wini', 'gasp', 1, seed=2)); m.put(6.25, sfx.boing(0.25))
    for k in range(10):
        m.put(8.0 + k * 0.2, sfx.step(0.06))
    m.put(10.2, sfx.voice('pio', 'ask', 3, seed=3))
    m.put(11.0, sfx.voice('pio', 'laugh', 5, seed=4))
    for t0 in (13.1, 13.7, 14.3):
        m.put(t0, sfx.boing(0.12))
    m.put(15.4, sfx.voice('lola', 'talk', 4, seed=5))
    m.put(18.0, sfx.crack(0.4)); m.put(18.9, sfx.crack(0.35)); m.put(19.8, sfx.crack(0.45))
    m.put(18.6, sfx.drumroll(2.0, 0.12))
    m.put(20.6, sfx.pop(0.5)); m.put(20.6, sfx.tada(0.14))
    m.put(20.7, sfx.voice('wini', 'gasp', 1, seed=6)); m.put(20.75, sfx.voice('pio', 'gasp', 1, seed=7))
    m.put(20.8, sfx.voice('lola', 'gasp', 1, seed=8))
    sfx.music(m, 22.4, 34.3, bpm=110, mood='happy', seed=9, gain=0.45, drums=False)
    m.put(22.7, sfx.sweep(300, 900, 0.8, 0.15, decay=1.5))
    m.put(24.0, sfx.voice('dino', 'ask', 2, seed=10)); m.put(24.8, sfx.voice('dino', 'ask', 2, seed=11))
    m.put(25.5, sfx.voice('dino', 'happy', 3, seed=12))
    m.put(26.6, sfx.boing(0.25))
    for k, kind in enumerate(('wini', 'pio', 'lola')):
        m.put(28.2 + 0.18 * k, sfx.voice(kind, 'happy', 4, seed=13 + k))
        m.put(28.2 + 0.18 * k, sfx.boing(0.12))
    m.put(30.0, sfx.sneeze(0.35))
    m.put(30.7, sfx.sparkle(0.14)); m.put(31.2, sfx.sparkle(0.1))
    m.put(31.1, sfx.voice('wini', 'wow', 1, seed=17)); m.put(31.3, sfx.voice('pio', 'wow', 1, seed=18))
    sfx.music(m, 34.3, DUR, bpm=120, mood='happy', seed=21, gain=0.75, drums=True)
    m.put(43.4, sfx.voice('wini', 'happy', 4, seed=22)); m.put(44.0, sfx.voice('dino', 'happy', 3, seed=23))
    m.save(path)


if __name__ == '__main__':
    s = build(sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == 'stills' else 'v')
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[3:]]
        for t in ts:
            tl.still(s, t, f'sth_{t:05.1f}.png', s.W // 2, s.H // 2)
    elif len(sys.argv) > 1 and sys.argv[1] == 'write':
        n = s.write('ep13.bin', DUR, FPS)
        print('frames', n)
        audio('ep13.wav')
