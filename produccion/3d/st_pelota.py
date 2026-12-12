"""Cuento: La pelota saltarina — Tito, Avellana, Pipa y el Abuelo Musgo.
Una pelota cae del cielo, se escapa rebotando por el valle y termina en un charco. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'La pelota saltarina'
HOOK = ['¡La pelota', 'se escapa!']
END = '¡A jugar!'


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1)
    s.prop('rock', x=-4.6, z=0.8, scale=1.2)
    s.prop('mushroom', x=2.2, z=-3.6, scale=1.3, col=(0.95, 0.25, 0.25))
    s.prop('mushroom', x=2.6, z=-3.3, scale=0.8, col=(0.95, 0.25, 0.25))
    pud = (-2.4, -1.6)
    s.prop('puddle', x=pud[0], z=pud[1], scale=1.1)

    tito = s.actor('tito', x=-1.6, z=1.6, rot=0.3)
    ave = s.actor('avellana', x=1.9, z=0.5, rot=-0.4)
    pipa = s.actor('pipa', x=3.7, z=-1.0, rot=-1.2)
    musgo = s.actor('musgo', x=0.6, z=-4.4, rot=0.2, scale=0.9)

    # ball path: (t, x, z, arc height to next)
    keys = [
        (0.0, -0.6, 2.0, 0.0),     # placeholder (offscreen above)
    ]
    ball = s.prop('ball', x=-0.6, z=2.0, scale=0.6, col=(1.0, 0.35, 0.35))
    P = V.BallPath([
        (0.6, -0.4, 1.7, 1.4), (1.25, -0.6, 1.5, 0.8), (1.75, -0.75, 1.4, 0.35), (2.1, -0.85, 1.35, 0.0),
        (5.2, -0.85, 1.35, 0.9),            # Tito kicks at 5.2
        (6.4, 1.3, 0.8, 0.0),               # lands near Avellana; she catches
        (7.0, 1.6, 0.75, 0.0),
        (9.6, 1.6, 0.75, 3.2),              # Avellana throws it high
        (11.0, 2.8, -0.2, 1.0),             # lands, bounces toward Pipa
        (12.0, 3.75, -1.1, 1.2),            # bonk on Pipa's shell
        (13.2, 2.0, -3.6, 1.2),             # bounce on the mushroom
        (14.4, 0.6, -4.3, 1.4),             # bonk on Musgo's shell
        (15.8, -1.0, -3.2, 0.8),
        (16.8, -1.9, -2.2, 0.35),
        (17.5, -2.4, -1.7, 0.0),            # into the puddle (floats)
        (30.0, -2.4, -1.7, 0.0),
        (31.0, -1.6, -0.4, 1.6),            # Tito throws to Avellana (circle game)
        (32.4, 1.2, -0.5, 1.8),             # Avellana -> Musgo
        (33.8, 0.4, -2.6, 1.8),             # Musgo -> Pipa (head bonk)
        (35.2, 2.5, -1.6, 1.8),             # Pipa shell bonk -> Tito
        (36.6, -1.6, -0.4, 1.6),
        (38.0, 1.2, -0.5, 1.8),
        (39.4, 0.4, -2.6, 1.8),
        (40.8, 2.5, -1.6, 2.6),
        (42.6, -0.2, 0.6, 4.5),             # big high throw
        (44.6, -0.2, 0.6, 0.0),             # lands on Tito's head (y_extra) and he catches it
        (DUR, -0.2, 0.6, 0.0),
    ], radius=0.27, y_extra={0: 6.0, 4: 0.0, 9: 1.45, 10: 0.95, 11: 1.55, 15: 0.0, 16: 0.9, 17: 1.4, 18: 1.6,
                             19: 1.25, 20: 0.9, 21: 1.4, 22: 1.6, 23: 1.25, 24: 1.2, 25: 1.2, 26: 1.2})
    P.keys.insert(0, (0.0, -0.4, 1.7, 0.0))
    P.y_extra = {0: 7.0, 1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.9, 7: 0.9, 8: 0.9, 9: 0.0,
                 10: 1.45, 11: 0.75, 12: 1.45, 13: 0.0, 14: 0.0, 15: -0.05, 16: -0.05, 17: 0.9, 18: 1.0,
                 19: 1.35, 20: 1.2, 21: 0.9, 22: 1.0, 23: 1.35, 24: 1.2, 25: 1.25, 26: 1.25, 27: 1.1}
    P.attach(ball)

    # --- 0-5: ball falls, Tito looks
    tito.look(0.4, 2.4, y=0.6)
    tito.express(1.0, 2.6, mouth=0.9)
    tito.hops(2.6, [(-1.3, 1.5)], gap=0.6)
    tito.face(3.3, 0.6)
    tito.express(3.3, 4.8, happy=1.0, mouth=0.5)
    tito.to(4.6, 5.1, armR=60, armL=-20)
    tito.to(5.3, 5.6, armR=-30, armL=-30)
    # --- 5-10: Avellana catches & throws
    ave.look(5.2, 6.5, x=-0.5)
    ave.to(6.0, 6.4, armL=60, armR=60)
    ave.express(6.4, 9.4, happy=1.0, mouth=0.4)
    ave.hop(7.2, height=0.3, dur=0.3)
    ave.to(9.0, 9.4, armL=110, armR=110)
    ave.to(9.8, 10.2, armL=-50, armR=-50)
    ave.look(9.6, 11.0, y=0.9)
    tito.look(9.6, 11.0, y=0.9)
    ave.express(10.8, 12.0, mouth=0.9)
    # --- chase
    tito.hops(11.2, [(-0.2, 0.4), (0.8, -0.6), (1.4, -1.6), (0.6, -2.4), (-0.6, -2.2), (-1.5, -1.6)], gap=0.85, height=0.6)
    ave.look(11.0, 13.0, x=0.6, y=0.2)
    ave.look(13.0, 16.5, x=-0.4, y=0.1)
    ave.face(12.5, -0.3)
    ave.walk(19.0, 21.0, -0.9, -0.4)
    ave.face(21.1, -0.4)
    pipa.look(11.0, 12.6, x=-0.5, y=0.5)
    pipa.express(12.0, 13.2, mouth=0.9)
    pipa.add(lambda t: {'sy': -0.12 * math.exp(-(t - 12.0) * 7) * math.cos((t - 12.0) * 30)} if 12.0 < t < 13 else {})
    musgo.look(13.4, 15.5, x=0.6, y=0.4)
    musgo.express(14.4, 16.0, mouth=0.6)
    musgo.add(lambda t: {'sy': -0.08 * math.exp(-(t - 14.4) * 6) * math.cos((t - 14.4) * 25)} if 14.4 < t < 15.5 else {})
    musgo.blink_at(15.6, 16.4)
    # --- Tito dives into the puddle
    tito.hop(17.6, x=-2.35, z=-1.75, height=1.0, dur=0.6)
    tito.express(17.6, 18.3, mouth=1.0)
    V.splash(s, 18.2, -2.4, -1.7, n=12, seed=3)
    tito.express(18.3, 21.0, mouth=0.9, looky=-0.2)
    tito.add(lambda t: {'hop': -0.18 * min(1, (t - 18.2) / 0.2)} if 18.2 < t < 29.8 else {})
    tito.express(21.0, 28.0, happy=1.0, mouth=0.7)
    tito.add(lambda t: {'hop': 0.06 * abs(math.sin((t - 21) * 9))} if 21.0 < t < 27.5 else {})
    for a in (ave, pipa, musgo):
        a.look(18.2, 20.5, x=-0.5)
        a.express(19.0, 27.0, happy=1.0, mouth=0.7)
    ave.add(lambda t: {'hop': 0.08 * abs(math.sin((t - 21) * 10))} if 21.5 < t < 26.5 else {})
    # positions for circle game
    tito.hop(29.0, x=-1.6, z=-0.4, height=0.8, dur=0.55, face=False)
    tito.face(29.8, 0.4)
    ave.walk(27.5, 29.5, 1.2, -0.5, speed=8.0)
    ave.face(29.6, -0.5)
    musgo.walk(26.0, 31.0, 0.4, -2.6, speed=5.0)
    musgo.face(31.2, 0.3)
    pipa.to(27.0, 31.5, x=2.5, z=-1.6, rot=-0.9)
    # catches / throws: arms up at receive times
    for (a, tr) in ((ave, 32.4), (musgo, 33.8), (pipa, 35.2), (tito, 36.6), (ave, 38.0), (musgo, 39.4), (pipa, 40.8)):
        if a.kind in ('tito', 'avellana'):
            a.to(tr - 0.3, tr, armL=70, armR=70)
            a.to(tr + 0.2, tr + 0.5, armL=-40, armR=-40)
        a.add(lambda t, tr=tr: {'sy': -0.12 * math.exp(-(t - tr) * 8) * math.cos((t - tr) * 25)} if tr < t < tr + 0.8 else {})
        a.express(tr - 0.2, tr + 0.6, happy=0.8, mouth=0.5)
    tito.to(30.6, 30.9, armL=80, armR=80)
    tito.to(31.1, 31.4, armL=-30, armR=-30)
    tito.hop(41.4, x=-0.2, z=0.6, height=0.6, dur=0.45, face=False)
    tito.face(42.0, 0.0)
    for a in (tito, ave, pipa, musgo):
        a.look(41.0, 44.4, y=0.9)
    # finale: ball lands on Tito's head, everyone jumps
    tito.to(44.3, 44.6, armL=100, armR=100)
    tito.add(lambda t: {'sy': -0.2 * math.exp(-(t - 44.6) * 7) * math.cos((t - 44.6) * 22)} if 44.6 < t < 45.8 else {})
    tito.express(44.6, 46.0, mouth=1.0)
    for k, a in enumerate((tito, ave, musgo)):
        a.jump_joy(46.4 + 0.2 * k)
    pipa.express(46.4, 50, happy=1, mouth=0.7)
    for a in (tito, ave, pipa, musgo):
        a.express(48.0, DUR, happy=0.8, mouth=0.4)
    tito.dance(50.0, DUR, bpm=120, style=0)
    ave.dance(50.0, DUR, bpm=120, style=2)
    musgo.add(lambda t: {'tilt': 0.08 * math.sin((t - 50) * 6.28)} if t > 50 else {})
    pipa.add(lambda t: {'hop': 0.1 * abs(math.sin((t - 50) * 6.28))} if t > 50 else {})
    V.confetti(s, 46.5, 0.0, -1.0, y=3.0, n=18)

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 1.5, 6.4), (-0.6, 1.4, 1.2), 44), ((-0.6, 1.4, 5.4), (-0.6, 1.3, 1.3), 50)),
        (4.4, 'cut', ((0.4, 2.0, 7.6), (0.3, 0.9, 0.9), 44), ((0.4, 1.8, 7.2), (0.4, 1.0, 0.9), 54)),
        (10.6, 'cut', ((-1.0, 3.0, 7.8), (1.0, 0.9, -1.8), 48), ((4.6, 1.9, 3.0), (3.3, 1.1, -1.2), 56)),
        (12.9, 'cut', None, ((2.4, 2.0, -0.4), (0.9, 1.0, -4.0), 56)),
        (15.4, 'cut', None, ((0.2, 2.4, 3.6), (-1.6, 0.7, -1.8), 56)),
        (18.6, 'cut', ((-1.6, 1.4, 3.0), (-2.3, 0.6, -1.6), 46), ((-1.8, 1.4, 2.6), (-2.3, 0.7, -1.6), 52)),
        (22.5, 'cut', ((0.0, 2.4, 6.6), (-0.4, 0.9, -1.6), 46), ((-0.4, 2.4, 6.4), (-0.8, 0.9, -1.8), 58)),
        (29.0, 'cut', ((0.4, 3.0, 6.4), (0.4, 0.9, -1.3), 48), ((0.4, 3.6, 6.8), (0.5, 1.0, -1.3), 60)),
        (44.0, 'cut', ((-0.2, 1.9, 4.6), (-0.2, 1.5, 0.4), 46), ((-0.2, 1.8, 4.4), (-0.2, 1.4, 0.5), 52)),
        (46.2, 'cut', ((0.2, 2.6, 6.6), (0.3, 1.2, -0.8), 48), ((0.2, 2.8, 7.4), (0.3, 1.2, -0.8), 60)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 46.0, bpm=126, mood='happy', seed=31, gain=0.5, drums=True)
    sfx.music(m, 46.0, DUR, bpm=120, mood='happy', seed=32, gain=0.8, drums=True)
    for t0 in (0.6, 1.25, 1.75, 2.1, 6.4, 11.0, 13.2, 15.8, 16.8):
        m.put(t0, sfx.boing(0.22))
    m.put(1.0, sfx.voice('tito', 'wow', 1, seed=1))
    m.put(3.5, sfx.voice('tito', 'happy', 3, seed=2))
    m.put(5.2, sfx.pop(0.3)); m.put(5.25, sfx.whoosh(0.4, 0.15))
    m.put(6.6, sfx.voice('avellana', 'happy', 3, seed=3))
    m.put(9.6, sfx.whoosh(0.6, 0.2)); m.put(9.8, sfx.sweep(400, 1200, 0.9, 0.12, decay=1.0))
    m.put(10.9, sfx.voice('avellana', 'gasp', 1, seed=4)); m.put(11.1, sfx.voice('tito', 'gasp', 1, seed=5))
    m.put(12.0, sfx.boing(0.3)); m.put(12.1, sfx.voice('pipa', 'wow', 1, seed=6))
    m.put(14.4, sfx.boing(0.3)); m.put(14.6, sfx.voice('musgo', 'ask', 2, seed=7))
    for k in range(6):
        m.put(11.2 + 0.85 * k, sfx.boing(0.08))
    m.put(17.6, sfx.voice('tito', 'gasp', 1, seed=8)); m.put(18.2, sfx.splash(0.45))
    m.put(19.2, sfx.voice('tito', 'ask', 2, seed=9))
    m.put(21.0, sfx.voice('tito', 'laugh', 6, seed=10)); m.put(21.6, sfx.voice('avellana', 'laugh', 6, seed=11))
    m.put(22.4, sfx.voice('pipa', 'laugh', 5, seed=12)); m.put(23.0, sfx.voice('musgo', 'laugh', 4, seed=13))
    for t0 in (30.8, 32.4, 33.8, 35.2, 36.6, 38.0, 39.4, 40.8):
        m.put(t0, sfx.boing(0.18)); m.put(t0, sfx.pop(0.12))
    m.put(42.6, sfx.sweep(300, 1400, 1.4, 0.12, decay=0.8))
    m.put(44.6, sfx.boing(0.35)); m.put(44.7, sfx.voice('tito', 'wow', 1, seed=14))
    m.put(46.4, sfx.tada(0.14)); m.put(46.5, sfx.sparkle(0.12))
    for k, kind in enumerate(('tito', 'avellana', 'musgo', 'pipa')):
        m.put(46.5 + 0.2 * k, sfx.voice(kind, 'happy', 4, seed=20 + k))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stp_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
