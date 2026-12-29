"""Cuento: Grande y chiquito — los opuestos del valle: Dino es grande y Pío chiquito; Lola salta arriba y se
agacha abajo; Tito corre rápido y el Abuelo Musgo camina lento; Wini toca el tambor fuerte... y suave. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Grande y chiquito'
HOOK = ['¿Grande', 'o chiquito?']
END = '¡Qué divertido!'
WATCH = {'tito': (-2.7, -1.3, 0.5), 'lola': (-3.8, -2.0, 0.7), 'wini': (2.7, -1.3, -0.5), 'musgo': (3.9, -2.0, -0.7),
         'dino': (-0.9, -0.3, 0.15), 'pio': (0.7, -0.1, -0.15)}
BIG, SMALL = 5.0, 8.4
UP, DOWN = 17.0, 20.6
FAST, SLOW = 27.8, 31.6
DRUM = (0.25, 0.35)
LOUD, SOFT = 41.9, 45.8
HITS = [(LOUD, 1.0), (SOFT, 0.22), (49.0, 1.0), (49.5, 1.0), (50.0, 1.0)]
FINAL = 51.2


def overlays():
    return [(0.3, 3.4, [TITLE]), (BIG + 0.1, BIG + 2.7, ['grande']), (SMALL + 0.1, SMALL + 2.7, ['chiquito']),
            (UP + 0.2, UP + 2.8, ['arriba']), (DOWN + 0.1, DOWN + 2.7, ['abajo']),
            (FAST + 0.3, FAST + 2.9, ['rápido']), (SLOW + 0.6, SLOW + 3.2, ['lento']),
            (LOUD + 0.1, LOUD + 2.7, ['fuerte']), (SOFT + 0.1, SOFT + 2.7, ['suave']),
            (DUR - 8.0, DUR - 0.3, [END])]


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=2, flowers=True, house=False)
    act = {}
    for w, (x, z, r) in WATCH.items():
        act[w] = s.actor(w, x=x, z=z, rot=r, scale=0.95 if w in ('lola', 'pio') else 1.0)
    dino, pio, lola, tito, musgo, wini = (act[k] for k in ('dino', 'pio', 'lola', 'tito', 'musgo', 'wini'))
    for a in act.values():
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
    dr = s.prop('drum', x=DRUM[0], z=DRUM[1], scale=1.6, col=(0.9, 0.3, 0.3))
    dr.base['visible'] = 0.0
    dr.set(39.4, visible=1.0)
    dr.dyn = True
    do = dr.state

    def dst(t):
        s0 = do(t)
        q = 0.0
        for th, amt in HITS:
            if th <= t < th + 0.5:
                q = max(q, amt * math.exp(-(t - th) * 8) * math.cos((t - th) * 40))
        s0['p1'] = q
        s0['scale'] *= min(1.0, max(0.01, (t - 39.4) / 0.4))
        return s0
    dr.state = dst

    # 1 grande y chiquito: Dino and Pío
    for w in ('tito', 'lola', 'wini', 'musgo'):
        act[w].look(BIG, 14.0, x=0.6 if WATCH[w][0] < 0 else -0.6, y=0.1)
    dino.to(BIG - 0.3, BIG, armL=140, armR=140)
    dino.hop(BIG, height=0.25, dur=0.45)
    dino.hop(BIG + 0.9, height=0.25, dur=0.45)
    dino.to(BIG + 2.0, BIG + 2.3, armL=-50, armR=-50)
    dino.talk(BIG + 0.2, BIG + 1.6)
    pio.look(BIG, BIG + 2.6, x=-0.6, y=0.9)
    pio.hop(SMALL, height=0.18, dur=0.3)
    pio.hop(SMALL + 0.5, height=0.18, dur=0.3)
    pio.talk(SMALL + 0.1, SMALL + 1.2)
    pio.to(SMALL, SMALL + 0.3, armL=60, armR=60)
    pio.to(SMALL + 1.8, SMALL + 2.1, armL=-60, armR=-60)
    dino.look(SMALL, 14.0, x=0.6, y=-0.6)
    pio.look(11.0, 14.0, x=-0.5, y=0.9)
    pio.hop(11.6, height=1.1, dur=0.7)
    pio.hop(12.6, height=1.3, dur=0.75)
    dino.talk(13.4, 14.4)
    dino.jump_joy(13.6)
    # 2 arriba y abajo: Lola
    dino.walk(14.4, 15.6, -1.4, -2.2)
    pio.walk(14.4, 15.6, 1.3, -2.1)
    dino.face(15.7, 0.4)
    pio.face(15.7, -0.4)
    lola.walk(14.3, 16.2, 0.0, 0.1)
    lola.face(16.3, 0.0)
    for a in (dino, pio, tito, wini, musgo):
        a.look(16.4, 26.0, x=0.0, y=0.3)
    lola.to(UP - 0.3, UP, armL=160, armR=160)
    lola.hop(UP, height=1.6, dur=0.95)
    lola.to(UP + 1.2, UP + 1.5, armL=-55, armR=-55)
    lola.to(DOWN - 0.2, DOWN + 0.2, sy=0.55)
    lola.express(DOWN, DOWN + 2.4, blink=0.6)
    lola.to(DOWN + 2.4, DOWN + 2.7, sy=1.0)
    for k, t in enumerate((23.6, 24.5, 25.4)):
        lola.hop(t, height=1.0, dur=0.6)
        lola.to(t + 0.62, t + 0.75, sy=0.7)
        lola.to(t + 0.78, t + 0.88, sy=1.0)
    lola.walk(26.2, 27.4, -3.6, -1.9)
    lola.face(27.5, 0.6)
    # 3 rápido y lento: Tito and the Abuelo
    tito.walk(26.4, 27.4, -4.4, 1.5)
    tito.walk(FAST, FAST + 1.1, 4.6, 1.0, speed=18.0)
    tito.face(FAST + 1.15, -0.6)
    tito.walk(29.3, 30.3, 2.6, 0.2)
    tito.face(30.35, -0.3)
    for a in (dino, pio, lola, wini):
        a.look(FAST - 0.2, FAST + 1.4, x=0.9, y=0.0)
    musgo.walk(29.6, 31.2, 4.6, 2.0)
    musgo.walk(SLOW, 38.6, 1.8, 2.0, speed=3.0)
    musgo.walk(38.9, 40.8, 3.4, -0.4, speed=4.0)
    musgo.face(40.9, -0.6)
    for a in (dino, pio, lola, wini):
        a.look(SLOW, 38.6, x=0.5, y=-0.1)
    tito.walk(34.4, 35.4, -1.2, 1.4, speed=18.0)
    tito.face(35.5, 0.9)
    tito.jump_joy(36.0)
    tito.talk(36.6, 37.8)
    musgo.talk(37.8, 38.8)
    tito.hop(38.6, height=0.4, dur=0.4)
    tito.walk(39.0, 40.3, -2.4, -1.0)
    tito.face(40.35, 0.5)
    # 4 fuerte y suave: Wini and the drum
    wini.walk(38.8, 40.6, DRUM[0] - 1.25, DRUM[1] + 0.1)
    wini.face(40.7, 1.4)
    for w, a in act.items():
        if w != 'wini':
            a.look(40.6, 50.6, x=0.0, y=-0.1)
    for th, amt in HITS:
        hi = 150 if amt > 0.5 else 40
        wini.to(th - 0.35, th - 0.12, armL=hi, armR=hi)
        wini.to(th - 0.12, th, armL=-30, armR=-30)
    for w, a in act.items():
        if w != 'wini':
            a.hop(LOUD + 0.05, height=0.45, dur=0.35)
            a.express(LOUD, LOUD + 1.2, mouth=1.0, blink=-0.4)
            a.add(lambda t: {'tilt': 0.08 * math.sin((t - SOFT) * 2.2)} if SOFT < t < SOFT + 2.8 else {})
            a.express(SOFT + 0.2, SOFT + 2.6, blink=0.7)
    V.splash(s, LOUD, DRUM[0], DRUM[1], kind='star', col=(1.0, 0.85, 0.3), scale=1.2)
    V.splash(s, 49.0, DRUM[0], DRUM[1], kind='star', col=(1.0, 0.6, 0.8), scale=1.0, seed=4)
    for w, a in act.items():
        a.talk(50.3, 51.2)
    # 5 everybody together
    final = {'lola': (-2.7, 0.0), 'tito': (-1.5, 0.9), 'dino': (-0.4, -0.6), 'wini': (0.9, 0.5), 'pio': (2.0, 1.0),
             'musgo': (3.0, -0.2)}
    for k, (w, (x, z)) in enumerate(final.items()):
        a = act[w]
        a.walk(FINAL, FINAL + 1.6, x, z, speed=9.0 if w != 'musgo' else 4.0)
        a.face(FINAL + 1.7, 0.0, dur=0.4)
        a.dance(FINAL + 2.2, DUR - 1.0, bpm=118, style=k % 3)
    V.confetti(s, FINAL + 2.4, 0.2, 0.0, n=18, seed=6)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 2.4, 11.0), (0.0, 1.2, -0.2), 70)
        c(BIG - 0.6, (-0.1, 1.6, 6.0), (-0.1, 1.4, -0.2), 70)
        c(11.0, (0.9, 0.6, 2.8), (-0.6, 2.0, -0.3), 72)
        c(14.4, (0.0, 2.0, 7.0), (0.0, 1.8, 0.0), 72)
        c(26.6, (0.0, 1.8, 9.0), (0.0, 1.0, 1.0), 72)
        c(SLOW - 0.4, (3.6, 1.6, 7.0), (3.4, 0.9, 1.6), 66)
        c(34.0, (0.4, 1.4, 6.0), (0.0, 0.9, 1.6), 70)
        c(38.8, (0.0, 2.4, 11.0), (0.0, 1.2, -0.2), 70)
        c(40.8, (0.4, 1.6, 4.8), (-0.2, 1.0, 0.3), 68)
        c(FINAL, (0.0, 2.4, 11.0), (0.0, 1.2, -0.2), 70)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.0, 8.4), (0.0, 1.1, -0.2), 50), None),
        (BIG - 0.6, 'cut', ((-0.1, 1.6, 4.8), (-0.1, 1.3, -0.2), 50), None),
        (11.0, 'cut', ((0.9, 0.6, 2.6), (-0.7, 2.0, -0.3), 52), None),
        (14.4, 'cut', ((0.0, 2.0, 8.0), (0.0, 1.4, -0.2), 50), None),
        (16.6, 'cut', ((0.0, 1.6, 5.4), (0.0, 1.8, 0.0), 54), None),
        (26.6, 'cut', ((0.0, 1.6, 8.8), (0.0, 1.0, 1.0), 50), None),
        (SLOW - 0.4, 'cut', ((3.8, 1.7, 6.6), (3.8, 0.9, 1.6), 50), None),
        (SLOW - 0.3, 'move', ((1.8, 1.7, 6.6), (1.8, 0.9, 1.6), 50), None, 38.4),
        (38.8, 'cut', ((0.0, 2.0, 8.0), (0.0, 1.2, -0.2), 50), None),
        (40.8, 'cut', ((0.5, 1.5, 4.2), (-0.2, 0.9, 0.3), 50), None),
        (FINAL, 'cut', ((0.0, 2.0, 7.8), (0.0, 1.2, 0.0), 50), None),
        (FINAL + 0.1, 'move', ((0.0, 1.8, 6.6), (0.0, 1.2, 0.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 14.0, gain=0.45, seed=441)
    m.put(BIG, sfx.kick(0.25))
    m.put(BIG + 0.9, sfx.kick(0.25))
    m.put(BIG + 0.2, sfx.voice('dino', 'happy', 3, seed=1))
    m.put(SMALL, sfx.voice('pio', 'happy', 2, amp=0.1, seed=2))
    m.put(SMALL + 0.5, sfx.step(0.05))
    m.put(11.6, sfx.boing(0.07))
    m.put(12.6, sfx.boing(0.08))
    sfx.music(m, 14.2, 27.0, bpm=112, mood='happy', seed=442, gain=0.4, drums=False)
    m.put(UP, sfx.sweep(400, 1600, 0.9, 0.1))
    m.put(DOWN, sfx.sweep(1200, 300, 0.6, 0.08))
    for t in (23.6, 24.5, 25.4):
        m.put(t, sfx.boing(0.06))
    m.put(FAST, sfx.whoosh(0.5, 0.2))
    for k in range(10):
        m.put(FAST + 0.11 * k, sfx.step(0.06))
    sfx.music_calm(m, 29.0, 39.0, gain=0.4, seed=443)
    for k in range(8):
        m.put(SLOW + 0.85 * k, sfx.step(0.07))
    m.put(34.4, sfx.whoosh(0.4, 0.15))
    m.put(36.6, sfx.voice('tito', 'laugh', 3, seed=3))
    m.put(37.8, sfx.voice('musgo', 'happy', 3, amp=0.12, seed=4))
    m.put(39.4, sfx.pop(0.12))
    for th, amt in HITS:
        m.put(th, sfx.kick(0.5 if amt > 0.5 else 0.06))
    m.put(LOUD + 0.1, sfx.voice('pio', 'wow', 2, amp=0.1, seed=5))
    m.put(50.3, sfx.voice('wini', 'laugh', 3, seed=6))
    sfx.music(m, FINAL, DUR, bpm=118, mood='happy', seed=444, gain=0.5, drums=True)
    m.put(FINAL + 2.4, sfx.tada(0.1))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stop_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
