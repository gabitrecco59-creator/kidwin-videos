"""Cuento: ¡A las escondidas! — Avellana cuenta hasta 5; Lola, Pío y Tito se esconden. Los encuentra uno por uno,
pero el Abuelo Musgo, dormido, parece una piedra con musgo... ¡y gana! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¡A las escondidas!'
HOOK = ['¿Dónde se', 'escondieron?']
END = '¡Te encontré!'


def overlays():
    return [(0.4, 3.4, [TITLE])] + [(4.6 + k * 1.0, 5.45 + k * 1.0, [str(k + 1)]) for k in range(5)]


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=False)
    # hiding spots (hiders sit on the camera side, hidden from Avellana at the back)
    s.prop('bush', x=-2.6, z=0.3, scale=1.4)
    s.prop('rock', x=2.6, z=0.3, scale=2.0)
    s.prop('bush', x=-0.4, z=2.0, scale=1.1)
    ave = s.actor('avellana', x=0.0, z=-1.6, rot=0.0)
    lola = s.actor('lola', x=-1.0, z=-0.6)
    pio = s.actor('pio', x=0.0, z=-0.4)
    tito = s.actor('tito', x=1.0, z=-0.6)
    musgo = s.actor('musgo', x=-1.9, z=-2.9, rot=0.5, scale=0.85)
    musgo.sleep(0.0, 41.2)
    # 0-4: let's play!
    for k, a in enumerate((lola, pio, tito)):
        a.express(0.0, 3.8, happy=1.0, mouth=0.6)
        a.jump_joy(1.0 + 0.2 * k)
    ave.express(0.0, 3.8, happy=1.0, mouth=0.5)
    ave.wave(0.6, 2.6, 'R')
    # 4-9.5: Avellana covers her eyes and counts
    ave.to(3.9, 4.3, armL=95, armR=95)
    ave.express(4.2, 9.6, blink=1.0)
    ave.add(lambda t: {'hop': 0.05 * abs(math.sin((t - 4.5) * math.pi))} if 4.5 < t < 9.5 else {})
    ave.to(9.5, 9.9, armL=-50, armR=-50)
    lola.hops(4.6, [(-1.8, 0.4), (-2.4, 1.0), (-2.7, 1.25)], gap=0.5)
    pio.walk(4.6, 7.4, 2.7, 1.25, speed=12)
    pio.face(7.4, -0.3)
    tito.hops(4.6, [(0.2, 0.9), (-0.4, 2.7)], gap=0.6)
    for a, r in ((lola, 0.3), (pio, -0.3), (tito, 0.0)):
        a.face(7.6, r)
        a.express(7.8, 30.0, mouth=0.25)
    lola.add(lambda t: {'sy': -0.12} if 7.6 < t < 15.0 else {})
    pio.add(lambda t: {'sy': -0.1} if 7.6 < t < 21.0 else {})
    tito.add(lambda t: {'sy': -0.15} if 7.6 < t < 27.0 else {})
    # 9.5: ready! looks around
    ave.look(10.2, 11.2, x=-0.8)
    ave.look(11.3, 12.2, x=0.8)
    ave.express(10.2, 12.4, mouth=0.3)
    # find Lola: ears stick up over the bush
    lola.add(lambda t: {'wob': 0.15 * math.sin(t * 8)} if 11.0 < t < 15.0 else {})
    ave.walk(12.6, 14.4, -2.0, -0.6)
    ave.face(14.5, 0.0)
    ave.look(14.5, 15.2, x=-0.6, y=-0.2)
    lola.hop(15.0, x=-2.0, z=0.9, height=0.9, dur=0.5)
    lola.express(15.0, 17.5, happy=1.0, mouth=0.8)
    ave.express(15.0, 17.0, happy=1.0, mouth=0.8)
    lola.face(15.6, -0.2)
    # find Pío behind the rock: his tuft pokes out
    ave.walk(17.4, 19.8, 2.0, -0.6)
    ave.face(19.9, 0.0)
    pio.add(lambda t: {'wob': 0.3 * math.sin(t * 9)} if 18.0 < t < 20.4 else {})
    pio.walk(20.3, 21.1, 3.2, 0.9)
    pio.express(20.2, 23.0, happy=1.0, mouth=0.8)
    pio.jump_joy(21.3, height=0.5)
    pio.face(22.0, -0.3)
    # Tito jumps out of the small bush and surprises Avellana
    ave.walk(23.2, 25.6, -0.3, 1.1)
    ave.face(25.7, 0.0)
    ave.look(25.8, 26.5, y=-0.5)
    tito.hop(26.6, x=0.7, z=2.2, height=1.1, dur=0.5)
    tito.express(26.6, 29.5, happy=1.0, mouth=0.9)
    ave.hop(26.65, height=0.7, dur=0.4)
    ave.express(26.6, 27.4, mouth=1.0)
    ave.express(27.4, 29.0, happy=1.0, mouth=0.9)
    tito.face(27.3, 0.0)
    # where's Abuelo Musgo?
    ave.walk(29.6, 31.0, 0.6, -0.2)
    lola.walk(29.6, 31.0, 1.7, 0.3)
    pio.walk(29.6, 31.2, -0.4, 0.4)
    tito.hops(29.6, [(1.8, 1.2), (2.6, 0.9)], gap=0.6)
    for a in (ave, lola, pio, tito):
        a.face(31.3, 0.0)
        a.look(32.0, 33.4, x=-0.8)
        a.look(33.5, 34.9, x=0.8)
        a.express(35.0, 38.0, sad=0.6)
        a.add(lambda t, a=a: {'tilt': 0.15 * math.sin((t - 35) * 2.5)} if 35 < t < 38 else {})
    # Pío goes to sit on the "mossy rock"... it's Abuelo Musgo!
    pio.walk(38.0, 40.0, -1.3, -2.0)
    pio.face(40.1, 0.0)
    pio.hop(40.4, x=-1.85, z=-2.9, height=0.9, dur=0.5)
    pio.base['y'] = 0.0
    pio.to(40.4, 40.9, y=1.0)
    musgo.express(41.4, 44.0, mouth=0.6)
    musgo.to(41.4, 42.4, rot=0.2)
    musgo.add(lambda t: {'sy': 0.05 * math.sin((t - 41.4) * 20) * math.exp(-(t - 41.4) * 2)} if 41.4 < t < 43.5 else {})
    pio.express(41.4, 43.5, mouth=1.0)
    pio.hop(42.0, x=-1.0, z=-1.6, height=0.8, dur=0.5)
    pio.to(42.0, 42.5, y=0.0)
    for a in (ave, lola, tito):
        a.express(41.6, 44.0, mouth=1.0)
        a.look(41.6, 44.0, x=-0.6)
    # everyone laughs
    for a in (ave, lola, pio, tito):
        a.express(44.2, DUR, happy=1.0, mouth=0.7)
        a.add(lambda t: {'hop': 0.07 * abs(math.sin((t - 44.2) * 9))} if 44.2 < t < 49 else {})
    musgo.express(44.2, DUR, happy=1.0, mouth=0.6)
    musgo.add(lambda t: {'tilt': 0.06 * math.sin((t - 44.2) * 9)} if 44.2 < t < 49 else {})
    # Musgo's turn to count... and he falls asleep again
    musgo.express(50.0, DUR, blink=1.0)
    musgo.add(lambda t: {'sy': -0.02 * math.sin(t * 2.0)} if t > 51 else {})
    for a, (x, z) in ((ave, (-2.2, 1.2)), (lola, (-3.2, 0.9)), (pio, (2.4, 1.3)), (tito, (3.3, 0.9))):
        a.walk(51.0, 53.0, x, z, speed=12)
        a.face(53.2, 0.0)
        a.express(53.5, DUR, happy=1.0, mouth=0.5)
    lola.wave(57.0, DUR, 'R')
    tito.wave(57.2, DUR, 'L')

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.0, 5.6), (0.0, 1.1, -0.8), 44), ((0.0, 2.0, 6.4), (0.0, 1.2, -0.8), 56)),
        (4.0, 'cut', ((0.0, 2.8, 8.6), (0.0, 0.9, -0.4), 48), ((0.0, 3.0, 9.6), (0.0, 1.0, -0.4), 62)),
        (12.4, 'cut', ((-1.2, 1.7, 4.6), (-2.2, 1.0, 0.2), 46), ((-1.6, 1.7, 4.6), (-2.2, 1.1, 0.2), 56)),
        (17.2, 'cut', ((3.8, 1.8, 4.0), (2.3, 1.0, 0.3), 46), ((3.6, 1.8, 4.2), (2.4, 1.1, 0.3), 56)),
        (23.0, 'cut', ((0.9, 1.7, 6.2), (-0.1, 1.0, 1.4), 46), ((0.8, 1.7, 6.4), (0.0, 1.1, 1.4), 56)),
        (29.4, 'cut', ((0.0, 2.2, 6.6), (0.0, 1.0, 0.0), 46), ((0.0, 2.2, 7.2), (0.0, 1.1, 0.0), 58)),
        (37.8, 'cut', ((-2.8, 2.1, 1.6), (-1.6, 1.0, -2.4), 46), ((-2.6, 2.1, 1.4), (-1.6, 1.1, -2.4), 56)),
        (44.0, 'cut', ((0.0, 2.6, 7.4), (0.0, 1.0, -0.4), 46), ((0.0, 2.6, 8.0), (0.0, 1.1, -0.4), 60)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 4.2, bpm=120, mood='happy', seed=71, gain=0.6, drums=True)
    for k, kind in enumerate(('lola', 'pio', 'tito')):
        m.put(0.9 + 0.2 * k, sfx.voice(kind, 'happy', 3, seed=k))
    m.put(0.7, sfx.voice('avellana', 'talk', 4, seed=4))
    for k in range(5):
        m.put(4.6 + k * 1.0, sfx.bell(sfx.hz(['C5', 'D5', 'E5', 'F5', 'G5'][k]), 0.9, 0.12))
    for k in range(12):
        m.put(4.6 + k * 0.25, sfx.step(0.05))
    m.put(9.8, sfx.voice('avellana', 'ask', 3, seed=5))
    sfx.music(m, 10.0, 30.0, bpm=100, mood='mystery', seed=72, gain=0.4, drums=False)
    m.put(15.0, sfx.boing(0.25)); m.put(15.1, sfx.voice('lola', 'laugh', 5, seed=6))
    m.put(20.3, sfx.voice('pio', 'laugh', 5, seed=7)); m.put(21.3, sfx.boing(0.2))
    m.put(26.6, sfx.boing(0.25)); m.put(26.7, sfx.voice('tito', 'laugh', 5, seed=8))
    for t0 in (15.0, 20.3, 26.6):
        m.put(t0, sfx.tada(0.1))
    m.put(32.4, sfx.voice('avellana', 'ask', 3, seed=9)); m.put(33.8, sfx.voice('lola', 'ask', 2, seed=10))
    m.put(35.2, sfx.voice('pio', 'sad', 2, seed=11))
    m.put(40.9, sfx.boing(0.3))
    m.put(41.5, sfx.voice('musgo', 'wow', 1, seed=12)); m.put(41.7, sfx.voice('pio', 'gasp', 1, seed=13))
    m.put(42.0, sfx.whoosh(0.4, 0.15))
    sfx.music(m, 44.0, DUR, bpm=120, mood='happy', seed=73, gain=0.65, drums=True)
    for k, kind in enumerate(('avellana', 'lola', 'pio', 'tito', 'musgo')):
        m.put(44.2 + 0.2 * k, sfx.voice(kind, 'laugh', 5, seed=20 + k))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'ste_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
