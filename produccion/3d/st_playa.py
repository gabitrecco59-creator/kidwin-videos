"""Cuento: El castillo de arena — en la playa, Lola hace un castillo y Dino le trae una estrella de mar;
una ola (¡con el Abuelo Musgo surfeando!) lo tira. Lola se pone triste, pero entre todos hacen
uno más grande. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El castillo de arena'
HOOK = ['¡Un castillo', 'de arena!']
END = '¡Juntos es mejor!'
CX, CZ = 0.4, -0.5                     # castle
LX, LZ = -1.1, 0.45                  # Lola
SAND = (0.93, 0.80, 0.55)
STEPS1 = [(5.0, 0.6), (8.0, 1.0), (11.0, 1.4)]
STEPS2 = [(36.6, 0.6), (39.6, 1.1), (42.6, 1.6), (45.4, 2.0)]
WAVE0, CRASH, WAVE1 = 21.6, 24.3, 27.2
STAR_ON1 = 17.8
STAR_ON2 = 46.4


def build(aspect='h'):
    s = V.scene('beach', aspect)
    # sea, a few trees and clouds
    s.prop('puddle', x=0.0, z=-12.0, scale=9.5)
    for (x, z, v) in [(-6.5, -2.5, 0), (6.8, -3.2, 2), (-9.0, -6.0, 2), (9.5, -7.0, 0)]:
        s.prop('tree', x=x, z=z, p1=v)
    s.prop('cloud', x=-4, z=-26, y=9.5, scale=2.0)
    s.prop('cloud', x=5, z=-30, y=12, scale=2.4)
    s.prop('rock', x=-3.4, z=-1.4, scale=1.1)
    s.prop('rock', x=3.6, z=-0.8, scale=0.8)
    s.prop('ball', x=-2.9, z=1.4, scale=0.9, col=(1.0, 0.35, 0.35))

    castle = s.prop('castle', x=CX, z=CZ, scale=0.05, col=SAND)
    castle.base['visible'] = 0.0
    castle.set(STEPS1[0][0], visible=1.0)
    for t, sc in STEPS1:
        castle.to(t, t + 0.35, kind='io', scale=sc)
    castle.set(CRASH, visible=0.0)
    mound = s.prop('rock', x=CX, z=CZ, scale=1.7, col=SAND, p1=1.0)
    mound.base['visible'] = 0.0
    mound.set(CRASH, visible=1.0)
    mound.set(STEPS2[0][0], visible=0.0)
    castle2 = s.prop('castle', x=CX, z=CZ, scale=0.05, col=SAND)
    castle2.base['visible'] = 0.0
    castle2.set(STEPS2[0][0], visible=1.0)
    for t, sc in STEPS2:
        castle2.to(t, t + 0.35, kind='io', scale=sc)

    lola = s.actor('lola', x=LX, z=LZ, rot=0.5, scale=0.95)
    wini = s.actor('wini', x=-5.0, z=0.8, rot=1.2)
    dino = s.actor('dino', x=5.2, z=0.9, rot=-1.2)
    musgo = s.actor('musgo', x=CX, z=-5.2, rot=0.0, scale=0.9)
    for a, t in ((wini, 13.4), (dino, 12.8), (musgo, WAVE0)):
        a.base['visible'] = 0.0
        a.set(t, visible=1.0)

    # 0-12: Lola builds, three pats -> three levels
    lola.express(0.2, 12.0, happy=1.0, mouth=0.5)
    for t, sc in STEPS1:
        lola.shake(t - 0.7, t - 0.1, amt=0.12)
        lola.to(t - 0.7, t - 0.6, armL=40, armR=40)
        lola.to(t - 0.1, t, armL=-40, armR=-40)
        V.splash(s, t, CX, CZ + 0.7, n=6, col=SAND, seed=int(t * 10), scale=0.6)
    lola.jump_joy(11.8)
    lola.face(13.0, 0.2)

    # 13-19: Dino brings a starfish, Wini comes to see
    dino.walk(12.8, 15.4, 2.1, 0.5)
    dino.face(15.5, V.face(2.1, 0.5, CX, CZ, 0.5))
    dino.express(12.8, 19.0, happy=1.0, mouth=0.6)
    wini.walk(13.4, 16.0, -3.0, 0.5)
    wini.face(16.1, V.face(-3.0, 0.5, CX, CZ, 0.5))
    wini.express(13.4, 20.0, happy=1.0, mouth=0.5)
    star = s.prop('star', x=5.0, z=0.9, y=1.0, scale=0.42, col=(1.0, 0.55, 0.3))
    star.dyn = True
    sorig = star.state
    cast_top = 0.95 * STEPS1[-1][1]
    cast2_top = 0.95 * STEPS2[-1][1]

    def star_state(t):
        s0 = sorig(t)
        if t < STAR_ON1 - 0.6:                        # carried by Dino
            a = dino.state(t)
            r = a['rot']
            s0['x'] = a['x'] + math.sin(r) * 0.55
            s0['z'] = a['z'] + math.cos(r) * 0.55
            s0['y'] = tl.ground_h(a['x'], a['z']) + (a['hop'] + 0.75) * a['scale']
        elif t < STAR_ON1:                            # arc to the top of the castle
            a = dino.state(STAR_ON1 - 0.6)
            r = a['rot']
            x0, z0 = a['x'] + math.sin(r) * 0.55, a['z'] + math.cos(r) * 0.55
            y0 = (a['hop'] + 0.75) * a['scale']
            u = (t - (STAR_ON1 - 0.6)) / 0.6
            s0['x'] = x0 + (CX - x0) * u
            s0['z'] = z0 + (CZ - z0) * u
            s0['y'] = y0 + (cast_top - y0) * u + 0.6 * math.sin(math.pi * u)
        elif t < CRASH:
            s0['x'], s0['z'], s0['y'] = CX, CZ, cast_top
        elif t < CRASH + 0.9:                         # knocked away by the wave
            u = (t - CRASH) / 0.9
            s0['x'] = CX + (2.6 - CX) * u
            s0['z'] = CZ + (1.1 - CZ) * u
            s0['y'] = cast_top * (1 - u) + 1.4 * math.sin(math.pi * u)
            s0['rot'] = u * 6.0
        elif t < 44.0:
            s0['x'], s0['z'], s0['y'] = 2.6, 1.1, 0.0
        elif t < STAR_ON2 - 0.6:                      # carried by Lola
            a = lola.state(t)
            r = a['rot']
            s0['x'] = a['x'] + math.sin(r) * 0.45
            s0['z'] = a['z'] + math.cos(r) * 0.45
            s0['y'] = tl.ground_h(a['x'], a['z']) + (a['hop'] + 0.8) * a['scale']
        elif t < STAR_ON2:
            a = lola.state(STAR_ON2 - 0.6)
            r = a['rot']
            x0, z0 = a['x'] + math.sin(r) * 0.45, a['z'] + math.cos(r) * 0.45
            y0 = (a['hop'] + 0.8) * a['scale']
            u = (t - (STAR_ON2 - 0.6)) / 0.6
            s0['x'] = x0 + (CX - x0) * u
            s0['z'] = z0 + (CZ - z0) * u
            s0['y'] = y0 + (cast2_top - y0) * u + 0.6 * math.sin(math.pi * u)
        else:
            s0['x'], s0['z'], s0['y'] = CX, CZ, cast2_top
            s0['rot'] = 0.3 * math.sin((t - STAR_ON2) * 2.0)
        return s0
    star.state = star_state
    star.base['visible'] = 0.0
    star.set(12.8, visible=1.0)
    dino.to(STAR_ON1 - 0.8, STAR_ON1 - 0.5, armL=70, armR=70)
    dino.to(STAR_ON1, STAR_ON1 + 0.3, armL=-30, armR=-30)
    for a in (lola, dino, wini):
        a.jump_joy(STAR_ON1 + 0.5, height=0.7)
        a.express(STAR_ON1, 21.0, happy=1.0, mouth=0.8)

    # 21.6-27: a wave comes... with the Abuelo Musgo surfing on it!
    wave = s.prop('wave', x=CX, z=-5.2, scale=2.0)
    wave.base['visible'] = 0.0
    wave.set(WAVE0, visible=1.0)
    wave.to(WAVE0, CRASH, kind='in', z=CZ - 0.5)
    wave.to(CRASH + 0.2, WAVE1, kind='io', z=-5.4, scale=0.8)
    wave.set(WAVE1, visible=0.0)
    musgo.to(WAVE0, CRASH, kind='in', z=CZ - 0.6)
    musgo.to(CRASH, CRASH + 0.5, kind='out', x=CX + 1.0, z=CZ - 1.0)
    musgo.add(lambda t: {'fly': 1.75 + 0.06 * math.sin(t * 9), 'tilt': 0.12 * math.sin(t * 5)} if WAVE0 <= t < CRASH else ({'fly': 1.75 * (1 - (t - CRASH) / 0.5) + 0.4 * math.sin(math.pi * (t - CRASH) / 0.5)} if CRASH <= t < CRASH + 0.5 else {}))
    musgo.express(WAVE0, CRASH, happy=1.0, mouth=1.0)
    for a in (lola, dino, wini):
        a.look(22.4, CRASH, y=0.2)
        a.express(22.8, CRASH + 0.6, mouth=1.0)
    wini.walk(23.0, 23.8, -3.3, 1.0, face=False)
    dino.walk(23.0, 23.8, 2.3, 1.1, face=False)
    lola.walk(23.2, 23.9, LX - 0.2, LZ + 0.4, face=False)
    V.splash(s, CRASH, CX, CZ + 0.4, n=16, seed=40)
    V.splash(s, CRASH + 0.05, CX, CZ + 0.6, n=10, col=SAND, seed=41, scale=0.8)
    for a in (lola, dino, wini):
        a.shake(CRASH, CRASH + 0.5, amt=0.1)
    musgo.shake(CRASH + 0.2, CRASH + 1.2, amt=0.15)
    musgo.express(CRASH + 0.2, 26.0, blink=0.5, mouth=0.6)

    # 25-34: Lola is sad; the Abuelo says sorry; friends hug her
    lola.express(CRASH + 0.6, 33.2, sad=1.0, mouth=0.3)
    lola.add(lambda t: {'sy': -0.08 * tl.win(t, CRASH + 0.8, 33.0, 0.4)} if CRASH + 0.6 < t < 33.4 else {})
    lola.face(CRASH + 1.0, 0.0)
    musgo.look(26.0, 27.0, x=-0.6)
    musgo.express(26.0, 33.0, sad=0.8, mouth=0.2)
    musgo.walk(27.2, 30.0, -0.3, 0.1, speed=3.0)
    musgo.face(30.1, V.face(-0.3, 0.1, LX - 0.2, LZ + 0.4, 0.6))
    musgo.talk(30.4, 32.0, amt=0.7)
    wini.walk(30.6, 31.8, LX - 1.3, LZ + 0.3)
    wini.face(31.9, V.face(LX - 1.3, LZ + 0.3, LX - 0.2, LZ + 0.4, 0.6))
    dino.walk(30.8, 32.0, 0.9, 0.9)
    dino.face(32.1, V.face(0.9, 0.9, LX - 0.2, LZ + 0.4, 0.6))
    V.hearts(s, 32.4, LX - 0.2, LZ + 0.4, n=4, seed=3, y=1.4, dur=2.4)
    lola.express(33.2, DUR, happy=1.0, mouth=0.7)
    lola.jump_joy(33.6, height=0.6)
    musgo.express(33.2, DUR, happy=1.0, mouth=0.5)

    # 35-47: all together, a bigger castle; Lola puts the star on top
    lola.walk(34.6, 35.6, LX, LZ)
    wini.walk(34.6, 35.6, -2.7, -0.3)
    dino.walk(34.6, 35.6, 2.1, 0.2)
    musgo.walk(34.6, 36.2, CX + 0.9, CZ - 1.2, speed=3.0)
    for a, (x, z) in ((lola, (LX, LZ)), (wini, (-2.7, -0.3)), (dino, (2.1, 0.2)), (musgo, (CX + 0.9, CZ - 1.2))):
        a.face(36.0, V.face(x, z, CX, CZ, 0.5))
    for k, (t, sc) in enumerate(STEPS2):
        pats = (wini, dino, musgo) if k == 3 else (lola, wini, dino, musgo)
        for a in pats:
            a.hop(t - 0.7, height=0.3, dur=0.35)
            a.shake(t - 0.35, t, amt=0.1)
        V.splash(s, t, CX, CZ + 0.9, n=6, col=SAND, seed=60 + k, scale=0.6)
    for a in (lola, wini, dino):
        a.express(36.0, DUR, happy=1.0, mouth=0.7)
    lola.walk(42.6, 43.8, 2.2, 1.4)
    lola.hop(44.0, height=0.3, dur=0.3)
    lola.walk(44.2, 45.6, LX, LZ)
    lola.face(45.7, V.face(LX, LZ, CX, CZ, 0.4))
    lola.to(45.8, 46.0, armL=100, armR=100)
    lola.to(46.6, 46.9, armL=-40, armR=-40)

    # 47-62: celebrate
    for a in (lola, wini, dino, musgo):
        a.jump_joy(47.0, height=0.8 if a is not musgo else 0.4)
    V.confetti(s, 47.2, CX, CZ + 0.6, y=3.2, n=18, seed=5)
    V.hearts(s, 48.2, CX, CZ + 0.6, n=5, seed=6, y=2.4, dur=3.0)
    lola.dance(49.0, DUR, bpm=116, style=1)
    wini.dance(49.0, DUR, bpm=116, style=0)
    dino.dance(49.0, DUR, bpm=116, style=2)
    musgo.add(lambda t: {'tilt': 0.12 * math.sin((t - 49) * 3.0), 'sy': 0.05 * math.sin((t - 49) * 6.0)} if t > 49.0 else {})

    V.cams(s, aspect, [
        (0.0, 'cut', ((-0.3, 1.6, 5.2), (-0.3, 1.0, -0.2), 48), ((-0.4, 1.3, 5.0), (-0.4, 1.1, -0.2), 64)),
        (12.6, 'cut', ((0.0, 1.9, 7.4), (0.0, 0.8, -0.4), 50), ((0.0, 1.5, 8.0), (0.0, 1.1, -0.2), 72)),
        (WAVE0 - 0.6, 'cut', ((0.3, 1.7, 8.2), (0.3, 1.0, -2.0), 50), ((0.3, 1.5, 8.8), (0.3, 1.3, -1.8), 74)),
        (CRASH + 0.7, 'cut', ((-0.1, 1.4, 4.6), (-0.3, 0.8, 0.0), 48), ((-0.8, 1.2, 4.8), (-0.8, 1.0, 0.2), 64)),
        (30.4, 'cut', ((-0.4, 1.9, 7.0), (-0.4, 0.8, -0.2), 50), ((-0.6, 1.5, 7.4), (-0.6, 1.1, 0.0), 72)),
        (45.4, 'cut', ((0.1, 1.9, 6.4), (0.1, 1.3, -0.4), 50), ((0.0, 1.6, 6.8), (0.0, 1.5, -0.4), 68)),
        (47.6, 'move', ((0.2, 2.0, 7.6), (0.2, 1.0, -0.3), 52), ((0.2, 1.6, 8.0), (0.2, 1.3, 0.0), 74), DUR),
    ])
    return s


def overlays():
    return [(0.3, 3.4, [TITLE]), (DUR - 8.0, DUR - 0.3, [END])]


def audio(path):
    m = sfx.Mix(DUR)
    t = 0.0
    while t < DUR:                              # sea
        m.put(t, sfx.whoosh(2.4, 0.03))
        t += 3.2
    sfx.music(m, 0.0, WAVE0, bpm=108, mood='happy', seed=201, gain=0.5, drums=True)
    m.put(0.4, sfx.voice('lola', 'happy', 3, seed=1))
    for k, (tt, sc) in enumerate(STEPS1):
        m.put(tt - 0.6, sfx.step(0.08)); m.put(tt - 0.3, sfx.step(0.08))
        m.put(tt, sfx.pop(0.18))
        m.put(tt + 0.05, sfx.marimba(523.25 * 2 ** (k * 4 / 12), 0.5, 0.18))
    m.put(11.9, sfx.voice('lola', 'laugh', 4, seed=2))
    m.put(13.2, sfx.voice('dino', 'happy', 3, seed=3)); m.put(14.0, sfx.voice('wini', 'happy', 3, seed=4))
    m.put(STAR_ON1, sfx.sparkle(0.12)); m.put(STAR_ON1 + 0.5, sfx.tada(0.12))
    m.put(WAVE0, sfx.whoosh(2.8, 0.12))
    m.put(WAVE0 + 0.4, sfx.voice('musgo', 'laugh', 4, seed=5))
    m.put(23.0, sfx.voice('lola', 'gasp', 1, seed=6)); m.put(23.2, sfx.voice('wini', 'gasp', 1, seed=7))
    m.put(CRASH, sfx.splash(0.4)); m.put(CRASH + 0.1, sfx.crack(0.15))
    m.put(CRASH + 0.4, sfx.boing(0.12))
    sfx.music_calm(m, CRASH + 0.8, 34.0, gain=0.7, seed=202)
    m.put(26.0, sfx.voice('lola', 'sad', 3, amp=0.14, seed=8))
    m.put(30.4, sfx.voice('musgo', 'sad', 4, amp=0.13, seed=9))
    m.put(32.4, sfx.sparkle(0.08))
    m.put(33.6, sfx.voice('lola', 'happy', 2, seed=10))
    sfx.music(m, 34.0, DUR, bpm=116, mood='happy', seed=203, gain=0.55, drums=True)
    for k, (tt, sc) in enumerate(STEPS2):
        m.put(tt, sfx.pop(0.18))
        m.put(tt + 0.05, sfx.marimba(523.25 * 2 ** (k * 3 / 12), 0.5, 0.18))
    m.put(STAR_ON2, sfx.sparkle(0.12))
    m.put(47.0, sfx.tada(0.16)); m.put(47.1, sfx.voice('lola', 'laugh', 5, seed=11))
    m.put(47.3, sfx.voice('dino', 'laugh', 4, seed=12)); m.put(47.5, sfx.voice('wini', 'laugh', 4, seed=13))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stpl_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
