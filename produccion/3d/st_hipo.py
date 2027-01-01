"""Cuento: Dino tiene hipo — ¡hip! ¡hip! Los amigos prueban 1 agua (la lluvia de Nubi), 2 ¡Bu! (el susto de
Tito) y 3 aguantar el aire... ¡hip! Al final Pío le hace cosquillas, Dino se ríe... ¡y se le va el hipo! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Dino tiene hipo'
HOOK = ['¡Hip!', '¿Qué le pasa a Dino?']
END = '¡Chau, hipo!'
DINO = (0.0, -0.3)
HIC = [4.6, 6.0, 7.4, 8.8, 16.6, 18.0, 27.2, 28.6, 36.6, 38.0, 39.4]
WATER = (10.4, 16.0)
RAIN = (12.0, 15.0)
BU = 24.0
HOLD = (30.4, 36.2)
COUNT = [32.6, 33.8, 35.0]
TICKLE = (42.0, 47.0)
GONE = 48.6
DANCE = (51.6, 61.0)
LATE_HIC = 59.4


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for t in HIC[:3]:
        out.append((t, t + 1.2, ['¡hip!']))
    out += [(8.6, 10.2, ['Dino tiene hipo']), (WATER[0], WATER[0] + 2.2, ['1', 'agua']),
            (16.6, 17.8, ['¡hip!']), (20.4, 22.6, ['2', 'un susto']), (BU, BU + 1.6, ['¡Bu!']),
            (27.2, 28.4, ['¡hip!']), (HOLD[0], HOLD[0] + 2.0, ['3', 'aguantar el aire'])]
    for k, t in enumerate(COUNT):
        out.append((t, t + 1.1, [str(k + 1)]))
    out += [(36.6, 37.8, ['¡hip!']), (TICKLE[0] - 0.6, TICKLE[0] + 1.8, ['¡Cosquillas!']),
            (GONE + 0.2, GONE + 2.6, ['¡Se fue el hipo!']), (DUR - 8.0, DUR - 0.3, [END])]
    return out


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True, house=True)
    dino = s.actor('dino', x=DINO[0], z=DINO[1], rot=0.0)
    wini = s.actor('wini', x=-2.7, z=0.2, rot=0.7)
    lola = s.actor('lola', x=2.3, z=0.2, rot=-0.7, scale=0.95)
    tito = s.actor('tito', x=1.9, z=-1.7, rot=-0.5)
    pio = s.actor('pio', x=7.0, z=0.6, rot=-1.57, scale=0.95)
    nubi = s.actor('nubi', x=DINO[0], z=DINO[1] + 0.2, fly=7.0)
    pio.base['visible'] = 0.0
    pio.set(39.8, visible=1.0)
    nubi.base['visible'] = 0.0
    nubi.set(WATER[0] - 0.1, visible=1.0)
    friends = [wini, lola, tito]
    for a in friends + [dino]:
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
    for a in friends:
        a.look(0.5, DUR, x=0.5 if a.state(0)['x'] < 0 else -0.5, y=0.1)
    dino.talk(3.0, 4.4)
    # hiccups
    for t in HIC:
        dino.hop(t, height=0.35, dur=0.3)
        dino.express(t, t + 0.4, mouth=0.9, blink=0.6)
        dino.to(t, t + 0.12, armL=90, armR=90)
        dino.to(t + 0.3, t + 0.5, armL=-50, armR=-50)
        for a in friends:
            a.hop(t + 0.05, height=0.12, dur=0.25)
    # 1 water: Nubi's rain in Dino's mouth
    nubi.express(WATER[0], DUR, happy=1.0, mouth=0.6)
    nubi.to(WATER[0], RAIN[0], fly=2.2)
    V.rain(s, nubi, RAIN[0], RAIN[1], n=12, top=0.9, spread=0.5, seed=3)
    dino.look(WATER[0], RAIN[1], x=0.0, y=0.9)
    dino.express(RAIN[0], RAIN[1], mouth=1.0, blink=0.5)
    dino.talk(RAIN[1] + 0.2, RAIN[1] + 1.0)
    nubi.to(RAIN[1] + 0.2, RAIN[1] + 2.0, x=-2.8, z=-2.2, fly=3.0)
    for a in friends:
        a.jump_joy(RAIN[1] + 0.4)
    wini.talk(WATER[0] - 0.2, WATER[0] + 0.8)
    # 2 the fright: Tito sneaks behind Dino and jumps out
    tito.talk(20.2, 21.2)
    tito.walk(21.2, 23.2, 0.0, -1.6, speed=4.0)
    tito.add(lambda t: {'sy': -0.15} if 21.2 < t < 23.6 else {})
    tito.face(23.3, -1.57, dur=0.3)
    tito.walk(BU - 0.3, BU + 0.1, -1.05, 0.05)
    tito.face(BU + 0.15, 1.1, dur=0.2)
    tito.hop(BU - 0.1, height=0.6, dur=0.4)
    tito.to(BU - 0.1, BU + 0.1, armL=160, armR=160)
    tito.express(BU, BU + 1.2, mouth=1.0, happy=0.2)
    tito.to(BU + 1.2, BU + 1.5, armL=-40, armR=-40)
    dino.hop(BU + 0.1, height=0.8, dur=0.5)
    dino.express(BU + 0.1, BU + 1.4, mouth=1.0, blink=-0.6, happy=-0.5)
    dino.talk(BU + 1.6, BU + 2.4)
    tito.walk(BU + 2.0, BU + 3.6, 1.9, -1.4)
    tito.face(BU + 3.05, -0.5, dur=0.3)
    # 3 hold your breath
    lola.talk(HOLD[0] - 0.2, HOLD[0] + 1.0)
    lola.to(HOLD[0], HOLD[0] + 0.3, armR=120)
    lola.to(HOLD[0] + 1.4, HOLD[0] + 1.7, armR=-55)
    dino.to(31.0, 32.0, scale=1.16)
    dino.express(31.0, 36.0, mouth=-0.6, blink=0.4)
    dino.add(lambda t: {'sy': 0.04 * math.sin((t - 31.0) * 6.0)} if 32.0 < t < 36.0 else {})
    dino.to(36.0, 36.3, scale=1.0)
    for t in COUNT:
        for a in friends:
            a.hop(t, height=0.2, dur=0.3)
            a.talk(t, t + 0.5)
    # sad Dino
    dino.express(39.8, TICKLE[0], sad=1.0, happy=-1.0, mouth=-0.2)
    # Pío tickles
    pio.express(39.8, DUR, happy=1.0, mouth=0.8)
    pio.walk(39.9, 41.8, 1.15, -0.25)
    pio.face(41.85, -1.2, dur=0.3)
    pio.to(TICKLE[0], TICKLE[0] + 0.3, armL=90, armR=90)
    pio.add(lambda t: {'armL': 30 * math.sin(t * 18), 'armR': 30 * math.sin(t * 18 + 1)} if TICKLE[0] < t < TICKLE[1] else {})
    pio.to(TICKLE[1], TICKLE[1] + 0.3, armL=-50, armR=-50)
    dino.express(TICKLE[0], DUR, happy=1.0, mouth=0.9)
    dino.shake(TICKLE[0] + 0.2, TICKLE[1])
    dino.add(lambda t: {'tilt': 0.15 * math.sin((t - TICKLE[0]) * 7)} if TICKLE[0] < t < TICKLE[1] else {})
    for a in friends:
        a.talk(TICKLE[0] + 0.5, TICKLE[1] - 0.5)
        a.add(lambda t: {'tilt': 0.08 * math.sin((t - TICKLE[0]) * 5)} if TICKLE[0] + 0.5 < t < TICKLE[1] else {})
    # no more hiccups!
    dino.look(GONE - 0.4, GONE + 1.0, x=0.0, y=0.3)
    for a in friends + [pio, dino]:
        a.jump_joy(GONE + 0.4)
    V.confetti(s, GONE + 0.5, 0.0, 0.0, n=18, seed=16)
    for k, a in enumerate([dino, wini, lola, tito, pio]):
        a.face(DANCE[0] - 0.5, 0.0, dur=0.4)
        a.dance(DANCE[0], DANCE[1], bpm=116, style=k % 3)
        a.look(DANCE[0], DUR, x=0.0, y=0.2)
    pio.hop(LATE_HIC, height=0.35, dur=0.3)
    pio.express(LATE_HIC, LATE_HIC + 0.5, mouth=1.0, blink=0.6)
    V.hearts(s, 54.0, 0.0, 0.0, n=5, seed=17, y=3.0, dur=3.0)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 2.2, 8.6), (0.0, 1.2, -0.2), 70)
        c(4.2, (0.0, 1.6, 5.0), (0.0, 1.4, -0.3), 66)
        c(WATER[0] - 0.2, (0.0, 2.0, 6.8), (0.0, 2.0, -0.3), 70)
        c(20.2, (0.8, 1.7, 6.2), (0.9, 1.2, -1.0), 70)
        c(BU - 0.4, (-0.6, 1.5, 4.8), (-0.5, 1.3, -0.6), 66)
        c(HOLD[0] - 0.2, (0.0, 1.7, 4.4), (0.0, 1.6, -0.3), 66)
        c(39.8, (0.6, 1.9, 7.4), (0.4, 1.2, -0.2), 72)
        c(TICKLE[0] - 0.2, (0.3, 1.5, 5.0), (0.5, 1.2, -0.3), 66)
        c(GONE, (0.0, 2.2, 8.6), (0.0, 1.2, -0.2), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.9, 7.0), (0.0, 1.1, -0.2), 50), None),
        (4.2, 'cut', ((0.0, 1.6, 4.4), (0.0, 1.4, -0.3), 50), None),
        (WATER[0] - 0.2, 'cut', ((0.0, 1.9, 6.6), (0.0, 1.8, -0.3), 50), None),
        (20.2, 'cut', ((0.0, 1.9, 7.0), (0.0, 1.1, -0.4), 50), None),
        (BU - 0.4, 'cut', ((-0.3, 1.5, 4.4), (-0.5, 1.2, -0.2), 50), None),
        (HOLD[0] - 0.2, 'cut', ((0.0, 1.7, 3.9), (0.0, 1.6, -0.3), 50), None),
        (39.8, 'cut', ((0.4, 1.9, 7.0), (0.4, 1.1, -0.2), 50), None),
        (TICKLE[0] - 0.2, 'cut', ((0.2, 1.5, 4.4), (0.4, 1.2, -0.3), 50), None),
        (GONE, 'cut', ((0.0, 1.9, 7.2), (0.0, 1.2, -0.2), 50), None),
        (GONE + 0.1, 'move', ((0.0, 1.8, 6.2), (0.0, 1.2, -0.2), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 40.0, gain=0.38, seed=491)
    for t in HIC + [LATE_HIC]:
        m.put(t, sfx.sweep(350, 950, 0.12, 0.12))
        m.put(t + 0.02, sfx.pop(0.06))
    m.put(WATER[0] + 0.3, sfx.voice('nubi', 'happy', 2, seed=1))
    for k in range(6):
        m.put(RAIN[0] + 0.5 * k, sfx.shaker(0.025))
    m.put(BU, sfx.voice('tito', 'happy', 1, amp=0.2, seed=2))
    m.put(BU + 0.1, sfx.boing(0.1))
    m.put(31.0, sfx.sweep(300, 600, 1.0, 0.05))
    for k, t in enumerate(COUNT):
        m.put(t, sfx.bell(sfx.hz(['C5', 'E5', 'G5'][k]), 0.8, 0.08))
    m.put(36.0, sfx.whoosh(0.5, 0.15))
    m.put(TICKLE[0] + 0.2, sfx.voice('dino', 'laugh', 5, seed=3))
    m.put(TICKLE[0] + 1.2, sfx.voice('pio', 'laugh', 3, seed=4))
    m.put(GONE + 0.4, sfx.tada(0.12))
    sfx.music(m, GONE, DUR, bpm=116, mood='happy', seed=492, gain=0.5, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'sthi_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
