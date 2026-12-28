"""Cuento: Un día en el valle — 1 la mañana: Wini se despierta y desayuna con Pío. 2 el mediodía: juegan a la
pelota con Tito y Lola. 3 la tarde: Avellana trae la merienda y miran el atardecer. 4 la noche: aparecen
la luna y Chispa, y todos a dormir. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V
from st_muneco import lerp_env

DUR = 62.0
TITLE = 'Un día en el valle'
HOOK = ['¿Qué hacemos', 'todo el día?']
END = '¡Buenas noches!'
PARTS = [(4.2, 'la mañana'), (15.4, 'el mediodía'), (30.4, 'la tarde'), (45.4, 'la noche')]
ENV_T = [(13.6, 'morning', 'day'), (28.6, 'day', 'sunset'), (43.6, 'sunset', 'night')]
BED = (0.0, -0.9)
WAKE = 3.0
BREAK = [7.8, 9.0, 10.2]
BALL = [17.0 + 1.25 * k for k in range(8)]
SNACK = 32.0
EAT = [35.0, 36.0, 37.0]
NIGHT = 45.0
SLEEP = 50.0
SPOTS = {'wini': (-0.3, -0.8), 'pio': (0.7, -1.4), 'tito': (1.5, -0.7), 'lola': (-1.4, -1.2), 'avellana': (-2.3, -0.6)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, (t, w) in enumerate(PARTS):
        out.append((t, t + 2.4, [str(k + 1), w]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def hand(a, t, ox=0.55, oy=0.8, oz=0.3):
    st = a.state(t)
    r, sc = st['rot'], st['scale']
    return (st['x'] + (math.cos(r) * ox + math.sin(r) * oz) * sc, tl.ground_h(st['x'], st['z']) + (st['hop'] + oy) * sc,
            st['z'] + (-math.sin(r) * ox + math.cos(r) * oz) * sc)


def build(aspect='h'):
    s = V.scene('morning', aspect)
    for t0, e0, e1 in ENV_T:
        for k in range(9):
            s.envs.append((t0 + 0.3 * k, lerp_env(tl.ENVS[e0], tl.ENVS[e1], k / 8.0)))
    V.meadow(s, variant=0, flowers=True, house=True)
    s.prop('blanket', x=BED[0], z=BED[1], scale=2.0, col=(0.4, 0.55, 0.95))
    wini = s.actor('wini', x=BED[0], z=BED[1] + 0.1, rot=0.0)
    pio = s.actor('pio', x=3.4, z=-0.6, rot=-1.0)
    tito = s.actor('tito', x=-6.6, z=0.8, rot=1.3)
    lola = s.actor('lola', x=6.6, z=0.6, rot=-1.3, scale=0.95)
    ave = s.actor('avellana', x=-6.6, z=-0.4, rot=1.3, scale=0.95)
    chispa = s.actor('chispa', x=3.6, z=0.6, fly=1.4)
    for a, t in ((tito, 15.0), (lola, 15.0), (ave, SNACK - 2.6)):
        a.base['visible'] = 0.0
        a.set(t, visible=1.0)
    chispa.base['visible'] = 0.0
    chispa.set(NIGHT, visible=1.0)
    act = {'wini': wini, 'pio': pio, 'tito': tito, 'lola': lola, 'avellana': ave}

    # breakfast apples, the ball, the snack cookies
    for k, a in enumerate((wini, pio)):
        ap = s.prop('apple', x=0, z=0, y=1.0, scale=0.9)
        ap.base['visible'] = 0.0
        ap.set(BREAK[0] - 0.6, visible=1.0)
        ap.set(BREAK[-1] + 0.6, visible=0.0)
        ap.dyn = True
        ao = ap.state
        ap.state = (lambda ao, a, k: lambda t: dict(ao(t), **dict(zip(('x', 'y', 'z'), hand(a, t, 0.5 if k == 0 else 0.4, 0.75 if k == 0 else 0.6, 0.55 if k == 0 else 0.35))),
                                                    scale=0.9 * max(0.2, 1 - 0.27 * sum(1 for b in BREAK if t > b + 0.2 * k))))(ao, a, k)
    players = [wini, tito, lola, pio]
    ball = s.prop('ball', x=0, z=0, y=1.0, scale=0.55, col=(1.0, 0.4, 0.3))
    ball.base['visible'] = 0.0
    ball.set(BALL[0] - 1.0, visible=1.0)
    ball.set(BALL[-1] + 1.2, visible=0.0)
    ball.dyn = True
    bo = ball.state

    def bst(t):
        s0 = bo(t)
        k = max(0, min(len(BALL) - 2, int((t - BALL[0]) // 1.25)))
        if t < BALL[0]:
            p = hand(players[0], t, 0.0, 1.2, 0.6)
        else:
            a0, a1 = players[k % 4], players[(k + 1) % 4]
            u = min(1.0, (t - BALL[k]) / 1.25)
            p0 = hand(a0, BALL[k], 0.0, 1.2, 0.6)
            p1 = hand(a1, BALL[k + 1], 0.0, 1.2, 0.6)
            p = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + 1.1 * math.sin(math.pi * u), p0[2] + (p1[2] - p0[2]) * u)
        s0['x'], s0['y'], s0['z'] = p
        s0['p1'] = t * 4
        return s0
    ball.state = bst
    eaters = [wini, pio, tito, lola, ave]
    for k, a in enumerate(eaters):
        c = s.prop('cookie', x=0, z=0, y=1.0, scale=1.2, col=(0.88, 0.62, 0.3))
        c.base['visible'] = 0.0
        c.set(SNACK + 0.3 * k, visible=1.0)
        c.set(EAT[-1] + 1.0, visible=0.0)
        c.dyn = True
        co = c.state
        c.state = (lambda co, a, k: lambda t: dict(co(t), **dict(zip(('x', 'y', 'z'), hand(a, t, 0.5, 0.75 if a is not pio else 0.6, 0.4))),
                                                   scale=1.2 * max(0.2, 1 - 0.27 * sum(1 for b in EAT if t > b + 0.15 * k))))(co, a, k)
    moon = s.prop('star', x=-2.4, z=-7.0, y=4.6, scale=1.6, col=(1.0, 0.96, 0.75))
    moon.base['visible'] = 0.0
    moon.set(NIGHT, visible=1.0)

    # 1 morning: Wini wakes up and has breakfast with Pío
    wini.sleep(0.0, WAKE)
    wini.express(WAKE, DUR, happy=1.0, mouth=0.6)
    wini.to(WAKE, WAKE + 0.5, armL=150, armR=150)
    wini.express(WAKE, WAKE + 1.0, mouth=1.0, blink=0.8)
    wini.to(WAKE + 1.2, WAKE + 1.6, armL=0, armR=0)
    pio.walk(4.6, 6.4, 0.9, -0.5)
    pio.face(6.45, -0.9)
    pio.express(0.2, DUR, happy=1.0, mouth=0.6)
    wini.walk(5.6, 6.8, -0.1, -0.2)
    wini.face(6.85, 0.6)
    for k, a in enumerate((wini, pio)):
        a.to(BREAK[0] - 0.6, BREAK[0] - 0.3, armR=60)
        for b in BREAK:
            a.talk(b + 0.2 * k, b + 0.2 * k + 0.5)
        a.to(BREAK[-1] + 0.6, BREAK[-1] + 0.9, armR=0)
    # 2 midday: playing ball with Tito and Lola
    tito.walk(15.0, 16.6, -1.6, 1.0)
    lola.walk(15.0, 16.6, 1.8, 1.1)
    pio.walk(14.6, 16.4, 0.4, 2.2)
    wini.walk(14.6, 16.4, 0.0, 0.0)
    for a, tgt in ((tito, (0.0, 1.0)), (lola, (0.0, 1.0)), (pio, (0.0, 1.0)), (wini, (0.0, 1.0))):
        st = a.state(16.6)
    tito.face(16.7, 1.2)
    lola.face(16.7, -1.2)
    pio.face(16.5, 3.14)
    wini.face(16.5, 0.0)
    for k, tb in enumerate(BALL):
        a = players[k % 4]
        a.hop(tb - 0.05, height=0.35, dur=0.3)
        a.to(tb - 0.1, tb + 0.1, armL=110, armR=110)
        a.to(tb + 0.3, tb + 0.5, armL=0, armR=0)
    for a in players:
        a.express(15.0, DUR, happy=1.0, mouth=0.7)
        a.look(BALL[0], BALL[-1] + 1.0, y=0.7)
    for a in players:
        a.jump_joy(BALL[-1] + 1.0)
    # 3 afternoon: Avellana brings the snack; they watch the sunset
    ave.walk(SNACK - 2.6, SNACK - 0.6, -1.2, 0.3)
    ave.face(SNACK - 0.55, 0.8)
    ave.express(SNACK - 2.6, DUR, happy=1.0, mouth=0.6)
    seats = [(-0.6, 0.4), (0.9, 0.8), (-1.9, 0.9), (1.9, 0.3), (-1.2, 0.3)]
    for a, (x, z) in zip(eaters, seats):
        if a is not ave:
            a.walk(SNACK - 2.0, SNACK - 0.2, x, z)
        a.face(SNACK + 0.1, 3.14, dur=0.6)
    for e in EAT:
        for k, a in enumerate(eaters):
            a.talk(e + 0.15 * k, e + 0.15 * k + 0.5)
    for a in eaters:
        a.look(EAT[-1] + 1.0, NIGHT, x=0.0, y=0.3)
        a.add(lambda t: {'tilt': 0.05 * math.sin((t - 39.0) * 1.6)} if 39.0 < t < 43.5 else {})
    V.hearts(s, 40.0, 0.0, -0.6, n=4, seed=5, y=2.6, dur=3.0)
    # 4 night: moon, Chispa, and to bed
    chispa.to(NIGHT, NIGHT + 3.0, x=0.6, z=0.8, fly=1.5)
    chispa.to(NIGHT + 3.0, NIGHT + 6.0, x=-0.8, z=0.4, fly=1.2)
    chispa.express(NIGHT, DUR, happy=1.0, mouth=0.5)
    beds = [(0.0, -0.8), (0.9, -1.2), (-0.9, -1.2), (0.5, -0.3), (-0.5, -0.3)]
    for k, (a, (x, z)) in enumerate(zip(eaters, beds)):
        a.face(NIGHT + 0.4, 0.0, dur=0.5)
        a.look(NIGHT + 0.6, NIGHT + 3.0, x=-0.5, y=0.8)
        a.walk(NIGHT + 2.6 + 0.2 * k, SLEEP - 0.6 + 0.2 * k, x, z, speed=1.4)
        a.face(SLEEP - 0.5 + 0.2 * k, 0.0)
        a.sleep(SLEEP + 0.3 * k, DUR)
    chispa.to(SLEEP + 2.0, DUR, x=0.0, z=0.4, fly=1.8)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 1.5, 3.4), (0.0, 1.0, -0.8), 62)
        c(6.0, (0.4, 1.4, 3.6), (0.4, 1.0, -0.4), 62)
        c(14.6, (0.0, 2.0, 6.8), (0.0, 1.4, 1.0), 72)
        c(23.0, (0.4, 1.5, 4.8), (0.0, 1.4, 1.0), 66)
        c(SNACK - 1.0, (0.0, 1.6, 5.8), (0.0, 1.0, 0.4), 70)
        c(39.0, (0.0, 1.3, -3.2), (0.0, 1.3, 1.0), 66)
        c(NIGHT, (0.0, 1.6, 4.8), (-0.4, 2.2, -1.0), 70)
        c(SLEEP - 1.0, (0.0, 1.6, 4.0), (0.0, 0.7, -0.6), 66)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.6, 4.2), (0.0, 0.9, -0.8), 50), None),
        (6.0, 'cut', ((0.4, 1.5, 4.4), (0.4, 0.9, -0.4), 50), None),
        (14.6, 'cut', ((0.0, 2.2, 7.6), (0.0, 1.2, 1.0), 50), None),
        (23.0, 'cut', ((0.6, 1.6, 5.6), (0.0, 1.3, 1.0), 50), None),
        (SNACK - 1.0, 'cut', ((0.0, 1.8, 6.6), (0.0, 0.9, 0.4), 50), None),
        (39.0, 'cut', ((0.0, 1.4, -3.6), (0.0, 1.2, 1.0), 50), None),
        (NIGHT, 'cut', ((0.0, 1.8, 5.6), (-0.4, 2.0, -1.0), 50), None),
        (SLEEP - 1.0, 'cut', ((0.0, 1.8, 4.8), (0.0, 0.6, -0.6), 50), None),
        (SLEEP - 0.9, 'move', ((0.0, 1.5, 3.8), (0.0, 0.6, -0.6), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 14.0, gain=0.5, seed=421)
    m.put(WAKE, sfx.voice('wini', 'happy', 3, seed=1))
    for k in range(6):
        m.put(4.6 + 0.4 * k, sfx.sweep(1500, 1900 if k % 2 else 1700, 0.25, 0.03))
    for b in BREAK:
        m.put(b, sfx.shaker(0.05))
    sfx.music(m, 14.0, 29.0, bpm=110, mood='happy', seed=422, gain=0.45, drums=True)
    for tb in BALL:
        m.put(tb, sfx.boing(0.08))
    m.put(BALL[-1] + 1.0, sfx.tada(0.12))
    sfx.music_calm(m, 29.0, 44.0, gain=0.45, seed=423)
    m.put(SNACK, sfx.pop(0.12))
    m.put(SNACK + 0.3, sfx.voice('avellana', 'happy', 3, seed=2))
    for e in EAT:
        m.put(e, sfx.shaker(0.05))
    m.put(40.0, sfx.sparkle(0.07))
    sfx.music_calm(m, 44.0, DUR, gain=0.5, seed=424)
    m.put(NIGHT + 0.2, sfx.sparkle(0.08))
    m.put(NIGHT + 0.6, sfx.voice('chispa', 'laugh', 3, amp=0.1, seed=3))
    m.put(SLEEP + 0.5, sfx.voice('wini', 'sad', 2, amp=0.06, seed=4))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stud_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
