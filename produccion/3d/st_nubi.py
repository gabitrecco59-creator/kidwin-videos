"""Cuento: Nubi está triste — Nubi se pone gris y llueve; Lola, Pío y Wini la animan con un abrazo.
Sale el sol, aparece el arcoíris y la lluvia hace crecer las flores. ~64 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 64.0
TITLE = 'Nubi está triste'
HOOK = ['¿Por qué', 'llora Nubi?']
END = '¡Gracias, Nubi!'


def build(aspect='h'):
    s = V.scene('cloudy', aspect)
    s.envs.append((35.0, dict(tl.ENVS['day'])))
    V.meadow(s, variant=0, flowers=False)
    flowers = []
    for k, (x, z) in enumerate([(-1.2, 1.6), (-0.4, 1.9), (0.4, 1.8), (1.2, 1.5), (-2.0, 1.2), (2.0, 1.1)]):
        f = s.prop('flower', x=x, z=z, scale=0.6, col=V.FLOWER_COLS[k % 3])
        f.to(53.5 + 0.25 * k, 55.0 + 0.25 * k, 'back', scale=1.7)
        flowers.append(f)

    nubi = s.actor('nubi', x=0.0, z=-0.4, fly=1.2)
    wini = s.actor('wini', x=-0.9, z=0.4, rot=0.3)
    lola = s.actor('lola', x=-4.6, z=0.6)
    pio = s.actor('pio', x=4.6, z=0.6)
    lola.base['visible'] = 0.0
    lola.set(9.5, visible=1.0)
    pio.base['visible'] = 0.0
    pio.set(17.0, visible=1.0)

    # --- 0-3: Nubi turns grey and rains on Wini
    nubi.express(0.0, 0.6, happy=0.6, mouth=0.4)
    nubi.to(0.8, 1.6, ex2=1.0)
    nubi.express(1.2, 33.2, fade=0.4, sad=1.0, looky=-0.5)
    V.rain(s, nubi, 1.6, 36.0, n=16, top=0.9, spread=0.85)
    wini.look(1.0, 3.0, y=0.9)
    wini.express(2.0, 3.4, mouth=0.9)
    wini.shake(2.2, 2.8, 0.12)
    # Wini steps aside, worried
    wini.hop(3.6, x=-1.8, z=0.8, height=0.4, dur=0.4)
    wini.face(4.2, 0.6)
    wini.look(4.4, 9.0, x=0.4, y=0.5)
    wini.express(4.4, 9.0, sad=0.8)
    wini.hop(9.2, x=-2.8, z=1.2, height=0.35, dur=0.35)
    wini.face(9.7, 0.7)
    wini.to(5.0, 5.6, tilt=-0.15)
    wini.to(8.6, 9.0, tilt=0.0)
    # --- 10-18: Lola brings a flower
    lola.hops(9.6, [(-3.4, 0.2), (-2.3, 0.1), (-1.2, 0.2)], gap=0.6)
    lola.face(11.4, 0.7)
    gift = V.follow(s.prop('flower', scale=1.4, col=(1, .55, .7)), lola, off=(0.32, 0.95, 0.42))
    gift.base['visible'] = 0.0
    gift.set(9.5, visible=1.0)
    gift.set(16.6, visible=0.0)
    lola.to(12.0, 12.4, armL=40, armR=40)
    lola.express(12.0, 14.6, happy=0.8, mouth=0.3)
    nubi.add(lambda t: {'tilt': 0.14 * math.sin((t - 13.6) * 12) * math.exp(-(t - 13.6) * 1.5)} if 13.6 < t < 16 else {})
    lola.to(15.2, 15.6, armL=-55, armR=-55)
    lola.express(15.2, 17.0, ex2=0.7, sad=1.0)   # ears droop
    lola.hop(16.4, x=-2.4, z=0.9, height=0.35, dur=0.35)
    # --- 18-26: Pío dances
    pio.walk(17.0, 18.8, 1.5, 0.4)
    pio.face(18.9, -0.6)
    pio.dance(19.2, 25.0, bpm=130, style=2)
    nubi.express(21.5, 25.0, ex2=-0.35, sad=-0.6)
    nubi.express(25.2, 27.0, mouth=0.0)
    pio.hop(25.4, x=2.3, z=0.9, height=0.35, dur=0.35)
    pio.face(26.0, -0.5)
    # --- 26-34: Wini's idea: group hug
    wini.jump_joy(26.4, height=0.5)
    wini.express(26.4, 27.6, happy=1.0)
    for a, (x, z) in ((wini, (-1.05, 0.1)), (lola, (0.0, -1.1)), (pio, (1.05, 0.15))):
        a.walk(28.0, 29.6, x, z)
    wini.face(29.7, 1.1)
    lola.face(29.7, 0.0)
    pio.face(29.7, -1.1)
    for a in (wini, lola, pio):
        a.to(29.8, 30.4, armL=95, armR=95)
        a.express(30.0, 34.5, happy=1.0, mouth=0.2)
        a.add(lambda t: {'sy': 0.04 * math.sin((t - 30) * 5)} if 30 < t < 34 else {})
        a.look(30.0, 34.5, y=0.8)
    nubi.to(28.0, 30.0, fly=0.45, z=0.0)
    # --- 34-40: Nubi turns white, sun, rainbow
    nubi.to(33.0, 35.0, ex2=0.0)
    nubi.express(34.6, DUR, happy=1.0, mouth=0.6)
    rain_bow = s.prop('rainbow', x=0, z=-5.0, y=0.0, scale=0.85, p1=0.0)
    rain_bow.base['visible'] = 0.0
    rain_bow.set(35.5, visible=1.0)
    rain_bow.to(35.6, 37.4, p1=1.0)
    nubi.to(35.0, 36.5, fly=1.2, z=-0.4)
    for a, (x, z) in ((wini, (-1.9, 0.6)), (lola, (0.0, 0.9)), (pio, (1.9, 0.6))):
        a.to(34.8, 35.3, armL=-40, armR=-40)
        a.walk(35.4, 36.6, x, z, face=False)
    wini.face(36.7, 0.3)
    lola.face(36.7, 0.0)
    pio.face(36.7, -0.3)
    # --- 40-52: joy
    nubi.spin(39.0, 1.2, 1)
    nubi.to(39.0, 40.2, fly=1.7)
    for k, a in enumerate((wini, lola, pio)):
        a.jump_joy(39.4 + 0.2 * k)
        a.jump_joy(41.2 + 0.2 * k, height=0.6)
    V.hearts(s, 40.0, 0.0, -0.2, n=6, y=2.2)
    for a in (wini, lola, pio):
        a.dance(43.0, 51.5, bpm=120, style=1)
    nubi.add(lambda t: {'tilt': 0.15 * math.sin((t - 43) * 3.14)} if 43 < t < 51.5 else {})
    # --- 52-64: gentle rain makes flowers grow
    nubi.to(51.6, 53.0, x=0.0, z=1.5, fly=1.75)
    for a, (x, z) in ((wini, (-2.5, 0.5)), (lola, (2.5, 0.5)), (pio, (-3.5, -0.4))):
        a.walk(51.4, 52.8, x, z)
    wini.face(53.0, 0.5)
    lola.face(53.0, -0.5)
    pio.face(53.0, 0.6)
    nubi.express(52.6, 56.0, blink=0.6)
    V.rain(s, nubi, 53.0, 56.5, n=10, top=0.8, spread=1.3, seed=9)
    for a in (wini, lola, pio):
        a.look(53.0, 57.0, y=-0.6)
        a.express(55.0, DUR, happy=1.0, mouth=0.6)
    wini.wave(58.0, DUR, 'L')
    lola.wave(58.2, DUR, 'R')
    nubi.express(57.5, DUR, mouth=0.7)

    V.cams(s, aspect, [
        (0.0, 'cut', ((-0.4, 1.9, 5.4), (-0.4, 1.6, -0.2), 44), ((-0.4, 1.8, 5.2), (-0.4, 1.6, -0.2), 54)),
        (3.4, 'cut', ((-0.4, 2.2, 7.4), (-0.6, 1.3, -0.2), 46), ((-0.6, 2.2, 7.4), (-0.8, 1.4, -0.2), 58)),
        (13.2, 'cut', ((1.5, 1.9, 4.8), (-0.5, 1.6, -0.1), 44), ((1.2, 1.9, 4.8), (-0.5, 1.6, -0.1), 54)),
        (16.8, 'cut', ((0.2, 2.2, 7.6), (0.2, 1.3, -0.1), 46), ((0.4, 2.2, 7.6), (0.6, 1.3, -0.1), 58)),
        (28.0, 'cut', ((0.0, 2.9, 6.2), (0.0, 1.3, -0.2), 46), ((0.0, 2.9, 6.6), (0.0, 1.4, -0.2), 58)),
        (33.0, 'cut', ((0.0, 2.0, 4.6), (0.0, 2.0, -0.3), 46), ((0.0, 2.0, 4.6), (0.0, 2.0, -0.3), 54)),
        (35.4, 'cut', ((0.0, 2.6, 9.2), (0.0, 2.0, -1.6), 50), ((0.0, 2.6, 10.0), (0.0, 2.1, -1.8), 60)),
        (51.6, 'cut', ((0.0, 2.4, 8.2), (0.0, 1.5, 0.6), 46), ((0.0, 2.4, 9.0), (0.0, 1.6, 0.6), 58)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    m.put(0.1, sfx.voice('nubi', 'happy', 2, seed=1))
    m.put(1.0, sfx.sweep(700, 300, 0.8, 0.1, decay=1.0))
    sfx.music_calm(m, 1.5, 26.0, gain=0.9, seed=5)
    rng_ts = [1.7 + 0.11 * k for k in range(int((35.5 - 1.7) / 0.11))]
    for k, t0 in enumerate(rng_ts):
        if k % 3 == 0:
            m.put(t0, sfx.pop(0.025))
    m.put(2.1, sfx.voice('wini', 'gasp', 1, seed=2))
    m.put(5.2, sfx.voice('wini', 'ask', 3, seed=3))
    m.put(6.5, sfx.voice('nubi', 'sad', 3, seed=4))
    for k in range(3):
        m.put(9.6 + 0.6 * k, sfx.boing(0.1))
    m.put(12.2, sfx.voice('lola', 'happy', 3, seed=5))
    m.put(13.8, sfx.voice('nubi', 'sad', 2, seed=6))
    m.put(15.4, sfx.voice('lola', 'sad', 2, seed=7))
    m.put(18.9, sfx.voice('pio', 'happy', 3, seed=8))
    sfx.music(m, 19.2, 25.0, bpm=130, mood='happy', seed=9, gain=0.5, drums=True)
    m.put(22.0, sfx.voice('nubi', 'talk', 2, seed=10))
    m.put(25.6, sfx.voice('pio', 'sad', 2, seed=11))
    m.put(26.4, sfx.bell(sfx.hz('C6'), 1.0, 0.12)); m.put(26.5, sfx.voice('wini', 'wow', 1, seed=12))
    sfx.music_calm(m, 27.5, 35.0, gain=1.0, seed=6)
    m.put(30.2, sfx.voice('wini', 'happy', 3, seed=13)); m.put(30.6, sfx.voice('lola', 'happy', 3, seed=14))
    m.put(31.0, sfx.voice('pio', 'happy', 3, seed=15))
    m.put(33.6, sfx.sparkle(0.12)); m.put(35.6, sfx.sparkle(0.14)); m.put(36.2, sfx.tada(0.12))
    m.put(34.8, sfx.voice('nubi', 'wow', 1, seed=16))
    sfx.music(m, 37.0, 52.0, bpm=120, mood='happy', seed=17, gain=0.75, drums=True)
    for k, kind in enumerate(('wini', 'lola', 'pio')):
        m.put(39.4 + 0.2 * k, sfx.voice(kind, 'happy', 4, seed=18 + k))
    m.put(39.0, sfx.whoosh(0.8, 0.12))
    sfx.music_calm(m, 52.0, DUR, gain=1.0, seed=8)
    for k in range(6):
        m.put(53.6 + 0.25 * k, sfx.bell(sfx.hz(['C6', 'D6', 'E6', 'G6', 'A6', 'C7'][k]), 0.9, 0.08))
    m.put(58.0, sfx.voice('wini', 'happy', 3, seed=22)); m.put(58.4, sfx.voice('nubi', 'happy', 3, seed=23))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stn_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
