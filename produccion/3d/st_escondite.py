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
    # hiding spots: the hiders crouch BEHIND them (ears and tufts poke out)
    BL, RK, BC = (-2.3, -0.4), (2.3, -0.4), (0.2, -1.7)
    MX, MZ = 1.4, -2.9                               # Abuelo Musgo, asleep: "a mossy rock"
    s.prop('bush', x=BL[0], z=BL[1], scale=1.6)
    s.prop('rock', x=RK[0], z=RK[1], scale=2.3)
    s.prop('bush', x=BC[0], z=BC[1], scale=1.3)
    ave = s.actor('avellana', x=0.3, z=1.4, rot=0.0)
    lola = s.actor('lola', x=-1.7, z=0.3)
    pio = s.actor('pio', x=-0.8, z=0.1)
    tito = s.actor('tito', x=1.3, z=0.3)
    musgo = s.actor('musgo', x=MX, z=MZ, rot=-0.4, scale=0.85)
    musgo.sleep(0.0, 41.2)
    LH, PH, TH = (BL[0] - 0.1, BL[1] - 0.85), (RK[0] + 0.1, RK[1] - 0.85), (BC[0], BC[1] - 0.75)
    # 0-4: let's play!
    for k, a in enumerate((lola, pio, tito)):
        a.express(0.0, 3.8, happy=1.0, mouth=0.6)
        a.jump_joy(1.0 + 0.2 * k)
    ave.express(0.0, 3.8, happy=1.0, mouth=0.5)
    ave.wave(0.6, 2.6, 'R')
    # 4-9.5: Avellana covers her eyes and counts; the others run to hide
    ave.to(3.9, 4.3, armL=95, armR=95)
    ave.express(4.2, 9.6, blink=1.0)
    ave.add(lambda t: {'hop': 0.05 * abs(math.sin((t - 4.5) * math.pi))} if 4.5 < t < 9.5 else {})
    ave.to(9.5, 9.9, armL=-50, armR=-50)
    lola.hops(4.6, [(-2.3, 0.4), (-3.2, -0.6), LH], gap=0.55)
    pio.walk(4.6, 7.0, 3.3, -0.4, speed=12)
    pio.walk(7.0, 7.6, PH[0], PH[1], speed=12)
    tito.hops(4.6, [(1.0, -0.8), (TH[0] + 0.6, TH[1]), TH], gap=0.6)
    for a in (lola, pio, tito):
        a.face(7.8, 0.0)
        a.express(7.8, 30.0, mouth=0.25)
    lola.add(lambda t: {'sy': -0.22} if 7.8 < t < 15.0 else {})
    pio.add(lambda t: {'sy': -0.15} if 7.8 < t < 20.2 else {})
    tito.add(lambda t: {'sy': -0.3} if 7.8 < t < 26.6 else {})
    # 9.5: ready! looks around
    ave.look(10.2, 11.2, x=-0.8)
    ave.look(11.3, 12.2, x=0.8)
    ave.express(10.2, 12.4, mouth=0.3)
    # find Lola: her ears wiggle above the bush
    lola.add(lambda t: {'wob': 0.15 * math.sin(t * 8)} if 11.0 < t < 15.0 else {})
    ave.walk(12.6, 14.4, BL[0] + 0.9, BL[1] + 0.9)
    ave.face(14.5, V.face(BL[0] + 0.9, BL[1] + 0.9, BL[0], BL[1], 0.5))
    ave.look(14.5, 15.2, y=0.3)
    lola.hop(15.0, x=BL[0] - 0.9, z=BL[1] + 0.6, height=1.0, dur=0.55)
    lola.express(15.0, 17.5, happy=1.0, mouth=0.8)
    ave.express(15.0, 17.0, happy=1.0, mouth=0.8)
    lola.face(15.7, 0.3)
    # find Pío behind the rock: his tuft pokes out
    ave.walk(17.4, 19.8, RK[0] - 0.9, RK[1] + 0.9)
    ave.face(19.9, V.face(RK[0] - 0.9, RK[1] + 0.9, RK[0], RK[1], 0.5))
    pio.add(lambda t: {'wob': 0.3 * math.sin(t * 9)} if 18.0 < t < 20.4 else {})
    pio.walk(20.3, 21.1, RK[0] + 0.9, RK[1] + 0.7)
    pio.express(20.2, 23.0, happy=1.0, mouth=0.8)
    pio.jump_joy(21.3, height=0.5)
    pio.face(22.0, -0.3)
    # Tito jumps out of the middle bush and surprises Avellana
    ave.walk(23.2, 25.6, BC[0] - 1.1, BC[1] + 0.45)
    ave.face(25.7, V.face(BC[0] - 1.1, BC[1] + 0.45, BC[0], BC[1], 0.6))
    ave.look(25.8, 26.5, y=0.3)
    tito.hop(26.6, x=BC[0] + 0.9, z=BC[1] + 0.6, height=1.3, dur=0.55)
    tito.express(26.6, 29.5, happy=1.0, mouth=0.9)
    ave.hop(26.65, height=0.7, dur=0.4)
    ave.express(26.6, 27.4, mouth=1.0)
    ave.express(27.4, 29.0, happy=1.0, mouth=0.9)
    tito.face(27.3, 0.0)
    # where's Abuelo Musgo?
    G = {ave: (-0.6, 0.6), lola: (-1.8, 0.8), pio: (0.3, 0.8), tito: (-2.8, 0.9)}
    for a, (x, z) in G.items():
        a.walk(29.6, 31.0, x, z)
        a.face(31.3, 0.0)
        a.look(32.0, 33.4, x=-0.8)
        a.look(33.5, 34.9, x=0.8)
        a.express(35.0, 38.0, sad=0.6)
        a.add(lambda t: {'tilt': 0.15 * math.sin((t - 35) * 2.5)} if 35 < t < 38 else {})
    # Pío goes to sit on the "mossy rock"... it's Abuelo Musgo!
    pio.walk(38.0, 40.0, MX - 0.9, MZ + 0.6)
    pio.face(40.1, 0.0)
    pio.hop(40.4, x=MX, z=MZ, height=0.9, dur=0.5)
    pio.base['y'] = 0.0
    pio.to(40.4, 40.9, y=0.95)
    musgo.express(41.4, 44.0, mouth=0.6)
    musgo.to(41.4, 42.4, rot=-0.3)
    musgo.add(lambda t: {'sy': 0.05 * math.sin((t - 41.4) * 20) * math.exp(-(t - 41.4) * 2)} if 41.4 < t < 43.5 else {})
    pio.express(41.4, 43.5, mouth=1.0)
    pio.hop(42.0, x=MX - 0.9, z=MZ + 1.0, height=0.8, dur=0.5)
    pio.to(42.0, 42.5, y=0.0)
    for a in (ave, lola, tito):
        a.express(41.6, 44.0, mouth=1.0)
        a.look(41.6, 44.0, x=0.6)
    # everyone laughs
    for a in (ave, lola, pio, tito):
        a.express(44.2, DUR, happy=1.0, mouth=0.7)
        a.add(lambda t: {'hop': 0.07 * abs(math.sin((t - 44.2) * 9))} if 44.2 < t < 49 else {})
    musgo.express(44.2, DUR, happy=1.0, mouth=0.6)
    musgo.add(lambda t: {'tilt': 0.06 * math.sin((t - 44.2) * 9)} if 44.2 < t < 49 else {})
    # Musgo's turn to count... and he falls asleep again; the others peek out
    musgo.express(50.0, DUR, blink=1.0)
    musgo.add(lambda t: {'sy': -0.02 * math.sin(t * 2.0)} if t > 51 else {})
    for a, (x, z) in ((ave, (BL[0] + 0.5, BL[1] - 0.8)), (lola, (BL[0] - 0.5, BL[1] - 0.8)),
                      (pio, (RK[0] + 0.3, RK[1] - 0.85)), (tito, (RK[0] - 0.6, RK[1] - 0.8))):
        a.walk(51.0, 53.0, x, z, speed=12)
        a.face(53.2, 0.0)
        a.express(53.5, DUR, happy=1.0, mouth=0.5)
        a.add(lambda t: {'sy': -0.12} if 53.2 < t < 56.0 else {})
    lola.wave(57.0, DUR, 'R')
    tito.wave(57.2, DUR, 'L')
    ave.wave(57.4, DUR, 'R')

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.7, 6.6), (-0.1, 0.9, 0.0), 46), ((0.0, 1.6, 7.2), (0.0, 1.1, 0.4), 64)),
        (4.0, 'cut', ((0.0, 2.6, 8.4), (0.0, 0.6, -0.8), 48), ((0.0, 2.4, 9.4), (0.0, 0.9, -0.6), 70)),
        (9.4, 'cut', ((0.3, 1.2, 4.4), (0.3, 0.8, 1.4), 46), ((0.3, 1.1, 4.6), (0.3, 1.0, 1.4), 62)),
        (12.4, 'cut', ((-2.9, 1.5, 3.4), (-1.9, 0.8, -0.1), 50), ((-2.7, 1.4, 3.8), (-1.9, 1.0, -0.1), 62)),
        (17.2, 'cut', ((2.9, 1.5, 3.4), (1.9, 0.8, -0.1), 50), ((2.7, 1.4, 3.8), (1.9, 1.0, -0.1), 62)),
        (23.0, 'cut', ((0.2, 1.5, 3.0), (0.0, 0.8, -1.3), 50), ((0.2, 1.4, 3.4), (0.0, 1.0, -1.3), 62)),
        (29.4, 'cut', ((-0.8, 1.9, 6.6), (-0.8, 0.9, -0.2), 46), ((0.6, 1.6, 7.4), (0.6, 1.1, 0.0), 70)),
        (37.8, 'cut', ((2.8, 2.5, 0.6), (1.1, 0.8, -2.6), 46), ((2.6, 1.9, 0.9), (1.1, 1.0, -2.6), 60)),
        (44.0, 'cut', ((0.0, 2.4, 7.8), (0.0, 0.8, -1.0), 48), ((0.0, 2.0, 8.6), (0.0, 1.0, -0.8), 70)),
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
