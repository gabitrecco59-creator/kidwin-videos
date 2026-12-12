"""Cuento: La gran carrera — Tito, Pipa y el Abuelo Musgo corren. Tito va tan adelante que se duerme;
los lentos lo pasan; Tito se despierta, corre... ¡y llegan los tres juntos! Empate y fiesta. ~60 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 60.0
TITLE = 'La gran carrera'
HOOK = ['¿Quién', 'ganará?']
END = '¡Ganamos todos!'
X0, X1, ZT = -4.6, 4.4, 0.6


def overlays():
    return [(0.3, 3.0, [TITLE]), (4.8, 5.6, ['3']), (5.8, 6.6, ['2']), (6.8, 7.6, ['1']), (7.8, 9.0, ['¡Ya!']),
            (44.2, 47.0, ['¡Empate!'])]


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=False)
    for z in (-0.5, 1.7):
        for k, c in enumerate([(1, .4, .5), (1, .85, .2), (.4, .7, 1)]):
            s.prop('balloon', x=X1 + 0.15 * k, z=z + 0.12 * k, scale=0.8, col=c)
    for z in (-0.5, 1.7):
        s.prop('flower', x=X0, z=z, scale=1.6, col=(1, 1, 1))
    s.prop('mushroom', x=1.5, z=-1.5, scale=1.5, col=(0.95, 0.25, 0.25))
    tito = s.actor('tito', x=X0, z=-0.4, rot=0.9)
    pipa = s.actor('pipa', x=X0, z=0.6, rot=1.2)
    musgo = s.actor('musgo', x=X0, z=1.6, rot=1.0, scale=0.8)
    lola = s.actor('lola', x=X0 + 1.0, z=-1.9, rot=-0.3)

    # 0-3 hook: Tito zooms across (practice run) and back
    tito.hops(0.1, [(-2.6, -0.4), (-0.6, -0.4), (1.4, -0.4)], gap=0.45, height=0.7, dur=0.38)
    tito.express(0.1, 3.4, happy=1.0, mouth=0.7)
    tito.set(3.0, x=X0, z=-0.4)
    for a in (pipa, musgo, lola):
        a.look(0.2, 2.5, x=0.7)
        a.express(0.4, 2.8, mouth=0.9)
    # 3-8: lineup + countdown by Lola
    for a in (tito, pipa, musgo):
        a.express(3.2, 7.8, mouth=0.2)
        a.look(3.2, 7.8, x=0.3)
    lola.to(4.6, 5.0, armR=90)
    for k in range(3):
        lola.hop(4.8 + k, height=0.25, dur=0.3)
    lola.to(7.6, 7.9, armL=110, armR=110)
    lola.express(7.8, 9.5, happy=1.0, mouth=0.9)
    lola.to(9.0, 9.4, armL=-55, armR=-55)
    # 8-14: GO
    t = tito.hops(8.0, [(-3.4, -0.4), (-2.2, -0.4), (-1.0, -0.4), (0.2, -0.4), (1.2, -0.5)], gap=0.5, height=0.6, dur=0.4)
    tito.express(8.0, 11.0, happy=1.0, mouth=0.6)
    pipa.to(8.0, 44.6, 'lin', x=X1 + 0.1)
    musgo.walk(8.0, 44.6, X1 + 0.05, 1.6, face=False, speed=4.5)
    pipa.express(8.0, 30.0, mouth=0.15)
    musgo.express(8.0, 30.0, mouth=0.15)
    pipa.add(lambda t: {'sy': 0.04 * math.sin(t * 5)} if 8.0 < t < 44.6 else {})
    # 11-20: Tito looks back, laughs, lies down by the mushroom and falls asleep
    tito.face(11.0, -0.6)
    tito.express(11.4, 13.8, happy=1.0, mouth=0.8)
    tito.add(lambda t: {'hop': 0.06 * abs(math.sin((t - 11.4) * 10))} if 11.4 < t < 13.6 else {})
    tito.walk(14.0, 15.0, 1.4, -0.9, face=False)
    tito.face(14.2, 0.2)
    tito.add(lambda t: {'sy': 0.12 * math.sin(min(1.0, (t - 15.2) / 1.2) * math.pi)} if 15.2 < t < 16.4 else {})
    tito.express(15.2, 16.4, mouth=1.0, blink=0.7)
    tito.sleep(16.4, 36.0)
    # 20-34: slow ones pass him; time passes (sun moves lower)
    s.envs.append((22.0, dict(tl.ENVS['morning'])))
    s.envs.append((28.0, dict(tl.ENVS['sunset'])))
    pipa.express(24.0, 30.0, happy=0.5)
    musgo.express(24.0, 30.0, happy=0.5)
    pipa.look(26.0, 29.0, x=-0.6)
    musgo.look(26.5, 29.5, x=-0.6)
    # 34-44: Tito wakes, panics, races
    tito.express(36.0, 38.0, mouth=1.0)
    tito.look(36.2, 37.8, x=0.9)
    tito.shake(36.6, 37.4, 0.2)
    tito.hops(38.0, [(2.0, -0.5), (2.8, -0.4), (3.6, -0.4), (X1 + 0.1, -0.4)], gap=0.62, height=0.6, dur=0.42)
    tito.express(38.0, 44.0, mouth=0.8)
    tito.face(38.0, 0.9)
    # photo finish ~44.5, everyone jumps
    for a in (tito, pipa, musgo, lola):
        a.express(44.6, DUR, happy=1.0, mouth=0.7)
    lola.set(30.0, x=X1 + 1.3, z=-1.6)
    lola.face(44.3, 0.0)
    lola.jump_joy(44.5)
    tito.jump_joy(44.8)
    pipa.add(lambda t: {'hop': 0.15 * abs(math.sin((t - 44.8) * 7))} if 44.8 < t < 47.5 else {})
    musgo.add(lambda t: {'hop': 0.1 * abs(math.sin((t - 44.8) * 7))} if 44.8 < t < 47.5 else {})
    V.confetti(s, 44.6, X1, 0.4, y=3.0, n=20, seed=13)
    for a in (tito, pipa, musgo):
        a.face(45.5, 0.0)
    V.hearts(s, 48.0, X1 - 0.6, 0.5, n=5, y=2.2)
    tito.dance(49.0, DUR, bpm=120, style=2)
    lola.dance(49.0, DUR, bpm=120, style=1)
    pipa.add(lambda t: {'tilt': 0.1 * math.sin((t - 49) * 6.28)} if t > 49 else {})
    musgo.add(lambda t: {'tilt': 0.08 * math.sin((t - 49) * 6.28)} if t > 49 else {})

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 4.0, 9.4), (-1.0, 0.8, 0.4), 46), ((-1.6, 2.2, 7.4), (-1.6, 1.0, 0.6), 60)),
        (3.0, 'cut', ((-3.0, 2.8, 6.4), (-3.8, 0.9, 0.4), 46), ((-3.6, 1.9, 6.8), (-3.8, 1.0, 0.2), 56)),
        (8.0, 'cut', ((0.0, 4.4, 10.2), (0.0, 0.8, 0.4), 46), ((-1.0, 2.6, 8.2), (-0.6, 1.0, 0.4), 62)),
        (14.0, 'cut', ((2.4, 2.4, 3.8), (1.3, 0.8, -0.8), 44), ((2.2, 2.4, 4.0), (1.3, 0.9, -0.8), 56)),
        (20.0, 'cut', ((0.0, 4.4, 10.2), (0.0, 0.8, 0.4), 46), ((0.8, 2.4, 6.8), (0.8, 0.9, 0.2), 62)),
        (34.0, 'cut', ((2.8, 2.8, 5.4), (1.3, 0.8, -0.5), 44), ((2.6, 2.8, 5.6), (1.3, 0.9, -0.5), 56)),
        (38.0, 'cut', ((1.0, 4.0, 8.6), (2.4, 0.8, 0.4), 46), ((2.6, 2.4, 7.4), (3.2, 1.0, 0.4), 60)),
        (44.2, 'cut', ((3.0, 3.4, 7.4), (4.2, 0.9, 0.2), 46), ((3.4, 2.4, 7.2), (3.6, 1.2, 0.2), 60)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    for k in range(3):
        m.put(0.1 + k * 0.45, sfx.boing(0.15))
    m.put(0.1, sfx.whoosh(1.2, 0.15))
    m.put(0.6, sfx.voice('tito', 'laugh', 5, seed=1))
    m.put(3.4, sfx.voice('lola', 'talk', 3, seed=2))
    for k in range(3):
        m.put(4.8 + k, sfx.bell(sfx.hz('C5'), 0.8, 0.12))
    m.put(7.8, sfx.bell(sfx.hz('C6'), 1.2, 0.16)); m.put(7.85, sfx.voice('lola', 'happy', 2, seed=3))
    sfx.music(m, 8.0, 14.0, bpm=140, mood='happy', seed=91, gain=0.6, drums=True)
    for k in range(5):
        m.put(8.0 + 0.5 * k, sfx.boing(0.1))
    m.put(11.6, sfx.voice('tito', 'laugh', 6, seed=4))
    m.put(15.2, sfx.sweep(sfx.VOICE['tito'] * 1.1, sfx.VOICE['tito'] * 0.6, 1.2, 0.08, decay=1.2))
    sfx.music_calm(m, 16.0, 34.0, gain=0.9, seed=92)
    for k in range(9):
        m.put(17.5 + k * 1.8, sfx.sweep(200, 150, 0.6, 0.04, decay=2))     # snores
    m.put(26.2, sfx.voice('pipa', 'happy', 2, seed=5)); m.put(26.8, sfx.voice('musgo', 'happy', 2, seed=6))
    m.put(36.0, sfx.voice('tito', 'gasp', 1, seed=7))
    sfx.music(m, 37.6, 44.4, bpm=150, mood='happy', seed=93, gain=0.7, drums=True)
    for k in range(4):
        m.put(38.0 + 0.62 * k, sfx.boing(0.12))
    m.put(43.0, sfx.drumroll(1.5, 0.1))
    m.put(44.5, sfx.tada(0.18)); m.put(44.6, sfx.sparkle(0.14))
    for k, kind in enumerate(('lola', 'tito', 'pipa', 'musgo')):
        m.put(44.6 + 0.2 * k, sfx.voice(kind, 'happy', 4, seed=10 + k))
    sfx.music(m, 46.0, DUR, bpm=120, mood='happy', seed=94, gain=0.8, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'str_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
