"""Cuento: Los sombreros de fiesta — Avellana abre un baúl y salen volando sombreros de colores: 1 rojo para Wini,
2 azul para Lola, 3 amarillo para Tito, 4 verde para Pío, 5 rosa para Dino. ¿Y Avellana? ¡Sale uno dorado!
Bailan con los sombreros, el viento se lleva el de Pío... ¡y vuelve! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Los sombreros de fiesta'
HOOK = ['¿Qué hay', 'en el baúl?']
END = '¡A festejar!'
CHEST = (0.55, 1.1)
SPOT = {'wini': (-2.0, -0.3), 'lola': (-3.5, 0.2), 'tito': (2.9, 0.3), 'pio': (1.5, -0.1), 'dino': (1.0, -2.3),
        'avellana': (-0.4, 1.1)}
START = {'wini': (-6.4, -0.6), 'lola': (-7.2, 0.4), 'tito': (6.8, 0.6), 'pio': (6.2, 0.0), 'dino': (6.8, -2.6)}
# local head spot (x, y, z), lean, hat scale
HEAD = {'wini': (0.45, 1.84, 0.0, 0.44, 1.6), 'lola': (0.0, 2.22, 0.28, 0.0, 1.2), 'tito': (0.0, 1.19, -0.25, 0.0, 1.4),
        'pio': (0.0, 1.55, -0.3, 0.0, 1.4), 'dino': (0.0, 2.33, 0.3, 0.0, 1.3), 'avellana': (0.0, 2.2, 0.22, 0.0, 1.3)}
ORDER = ['wini', 'lola', 'tito', 'pio', 'dino']
COLS = [(1.0, 0.3, 0.3), (0.35, 0.55, 1.0), (1.0, 0.85, 0.2), (0.35, 0.85, 0.4), (1.0, 0.5, 0.8)]
WORDS = ['rojo', 'azul', 'amarillo', 'verde', 'rosa']
OPEN = 6.0
HATS = [7.4 + 2.2 * k for k in range(5)]
FLY = 0.9
NOHAT = 19.0
GOLD = 23.8
DANCE = (30.6, 43.0)
WIND = 44.4
WIND_END = 48.4
FINAL = 50.6


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(HATS):
        out.append((t + FLY, t + FLY + 1.8, [str(k + 1), WORDS[k]]))
    out += [(19.6, 22.6, ['¿Y Avellana?']), (GOLD + 1.0, GOLD + 3.4, ['6', '¡dorado!']), (29.2, 31.6, ['¡A bailar!']),
            (WIND + 0.1, WIND + 2.7, ['¡Uy, el viento!']), (DUR - 8.0, DUR - 0.3, [END])]
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def head(a, w, t):
    st = a.state(t)
    hx, hy, hz, lean, sc = HEAD[w]
    r, s = st['rot'], st['scale']
    x = st['x'] + (math.cos(r) * hx + math.sin(r) * hz) * s
    z = st['z'] + (-math.sin(r) * hx + math.cos(r) * hz) * s
    y = tl.ground_h(st['x'], st['z']) + (st['hop'] + hy * st['sy']) * s
    return x, y, z, r, lean


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True, house=False)
    act = {}
    for w in ORDER:
        x, z = START[w]
        act[w] = s.actor(w, x=x, z=z, rot=1.4 if x < 0 else -1.4, scale=0.95 if w in ('lola', 'pio') else 1.0)
    ave = s.actor('avellana', x=SPOT['avellana'][0], z=SPOT['avellana'][1], rot=0.6, scale=0.95)
    act['avellana'] = ave
    ch = s.prop('chest', x=CHEST[0], z=CHEST[1], scale=2.6, col=(0.6, 0.36, 0.16))
    ch.dyn = True
    co = ch.state

    def cst(t):
        s0 = co(t)
        s0['p1'] = ease((t - OPEN) / 0.5)
        s0['rot'] = 0.0
        if GOLD - 0.8 < t < GOLD:
            s0['y'] = tl.ground_h(*CHEST) + 0.05 * abs(math.sin((t - GOLD) * 22))
        return s0
    ch.state = cst
    cy = tl.ground_h(*CHEST) + 0.7

    def make_hat(w, col, t0, k):
        hp = s.prop('hat', x=CHEST[0], z=CHEST[1], y=cy, scale=HEAD[w][4], col=col)
        hp.base['visible'] = 0.0
        hp.set(t0 - 0.05, visible=1.0)
        hp.dyn = True
        ho = hp.state
        a = act[w]

        def hst(t):
            s0 = ho(t)
            hx, hy, hz, r, lean = head(a, w, t)
            u = ease((t - t0) / FLY)
            s0['x'] = CHEST[0] + (hx - CHEST[0]) * u
            s0['z'] = CHEST[1] + (hz - CHEST[1]) * u
            s0['y'] = cy + (hy - cy) * u + 1.6 * math.sin(math.pi * u)
            s0['rot'] = r
            s0['p1'] = lean * u + 6.283 * (1 - u) * (1 if k % 2 else -1)
            if w == 'pio' and WIND < t < WIND_END:
                v = (t - WIND) / (WIND_END - WIND)
                e = math.sin(math.pi * v)
                s0['x'] += 1.7 * math.sin(math.pi * v) * (1 - 0.3 * v)
                s0['y'] += 1.5 * e + 0.35 * math.sin(3 * math.pi * v)
                s0['z'] += -0.7 * math.sin(2 * math.pi * v)
                s0['p1'] = 0.9 * math.sin(4 * math.pi * v)
            return s0
        hp.state = hst
    for k, w in enumerate(ORDER):
        make_hat(w, COLS[k], HATS[k], k)
    make_hat('avellana', (1.0, 0.78, 0.2), GOLD, 1)

    # 0-6: the friends arrive; Avellana shows the chest
    for k, w in enumerate(ORDER):
        a = act[w]
        a.walk(0.4 + 0.25 * k, 4.2 + 0.25 * k, *SPOT[w])
        a.face(4.3 + 0.25 * k, -0.25 * SPOT[w][0] / 2.4, dur=0.5)
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
        a.look(4.6, OPEN + 1.0, x=0.5 if SPOT[w][0] < 0 else -0.5, y=-0.2)
    ave.express(0.2, DUR, happy=1.0, mouth=0.6)
    ave.face(3.6, 0.0)
    ave.to(4.6, 5.0, armR=100)
    ave.talk(4.6, 5.8)
    ave.to(5.6, 5.9, armR=-50)
    ave.look(5.0, OPEN + 1.0, x=0.6, y=-0.4)
    # 7-18: a hat for each friend
    for k, w in enumerate(ORDER):
        a, t = act[w], HATS[k]
        for w2, b in act.items():
            if w2 != w and w2 != 'avellana':
                b.look(t, t + FLY, x=0.3 if SPOT[w][0] > SPOT[w2][0] else -0.3, y=0.4)
        a.look(t, t + FLY, x=0.2 if SPOT[w][0] < CHEST[0] else -0.2, y=0.8)
        a.jump_joy(t + FLY + 0.05)
        a.to(t + FLY + 0.6, t + FLY + 0.9, armL=120, armR=120)
        a.to(t + FLY + 1.7, t + FLY + 2.0, armL=-40, armR=-40)
    # 19-23: and Avellana? she has none
    for w, a in act.items():
        if w != 'avellana':
            a.look(NOHAT, GOLD, x=-0.6 if SPOT[w][0] > SPOT['avellana'][0] else 0.6, y=0.0)
    ave.express(NOHAT, GOLD, sad=1.0, happy=-1.0, mouth=-0.3)
    ave.face(NOHAT + 0.2, 1.2, dur=0.6)
    ave.look(NOHAT + 0.8, GOLD, x=0.0, y=-0.6)
    ave.face(GOLD + 0.2, 0.0, dur=0.4)
    ave.look(GOLD, GOLD + FLY, x=0.3, y=0.9)
    ave.jump_joy(GOLD + FLY + 0.1)
    V.splash(s, GOLD, CHEST[0], CHEST[1], kind='star', col=(1.0, 0.85, 0.3), scale=1.0)
    V.hearts(s, GOLD + 1.4, -0.4, 1.1, n=4, seed=3, y=2.9, dur=2.6)
    for w, a in act.items():
        if w != 'avellana':
            a.to(GOLD + 1.2, GOLD + 1.5, armL=120, armR=120)
            a.hop(GOLD + 1.3, height=0.3, dur=0.35)
            a.to(GOLD + 3.4, GOLD + 3.7, armL=-40, armR=-40)
    # 30-43: dance with the hats
    for k, (w, a) in enumerate(act.items()):
        a.face(DANCE[0] - 0.6, 0.0, dur=0.5)
        a.dance(DANCE[0], DANCE[1], bpm=120, style=k % 3)
    V.confetti(s, DANCE[0] + 1.5, 0.0, -0.2, n=18, seed=7)
    V.confetti(s, DANCE[0] + 7.0, 0.4, -0.4, n=18, seed=8)
    # 44-48: the wind takes Pío's hat... and brings it back
    pio = act['pio']
    for w, a in act.items():
        a.add(lambda t, w=w: {'tilt': 0.12 * math.sin((t - WIND) * 3.0)} if WIND < t < WIND + 1.8 else {})
        a.look(WIND + 0.4, WIND_END, x=0.6 if w != 'dino' else -0.3, y=0.9)
    pio.express(WIND + 0.2, WIND_END - 0.2, sad=0.6, mouth=1.0)
    pio.to(WIND + 0.3, WIND + 0.6, armL=150, armR=150)
    pio.hop(WIND + 1.2, height=0.45, dur=0.4)
    pio.hop(WIND + 2.3, height=0.45, dur=0.4)
    pio.to(WIND_END - 0.6, WIND_END - 0.3, armL=-40, armR=-40)
    pio.jump_joy(WIND_END + 0.1)
    for w, a in act.items():
        a.talk(WIND_END + 0.3, WIND_END + 1.6)
    # 50-62: everybody waves
    for k, (w, a) in enumerate(act.items()):
        a.look(FINAL, DUR, x=0.0, y=0.2)
        a.wave(FINAL + 0.3 + 0.2 * k, FINAL + 2.6 + 0.2 * k)
        a.hop(FINAL + 4.0 + 0.15 * k, height=0.3, dur=0.35)
    V.hearts(s, FINAL + 3.0, 0.0, 0.0, n=5, seed=9, y=3.0, dur=3.0)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 2.1, 8.6), (-0.2, 1.2, -0.5), 70)
        c(5.4, (0.2, 1.4, 4.2), (0.2, 0.9, 1.0), 66)
        c(HATS[0] - 0.3, (-1.2, 2.0, 6.4), (-1.6, 1.4, -0.2), 72)
        c(HATS[2] - 0.3, (1.6, 2.0, 6.4), (2.0, 1.2, -0.1), 72)
        c(HATS[4] - 0.3, (0.8, 2.2, 6.6), (1.0, 1.6, -1.2), 72)
        c(NOHAT, (-0.5, 1.6, 4.0), (-0.3, 1.4, 1.0), 66)
        c(GOLD + 2.6, (0.0, 2.1, 8.6), (-0.2, 1.2, -0.5), 70)
        c(DANCE[0] + 6.0, (-1.6, 1.8, 6.4), (-1.6, 1.3, -0.2), 70)
        c(DANCE[0] + 9.0, (1.8, 1.9, 6.4), (1.8, 1.4, -0.3), 70)
        c(WIND, (1.0, 1.6, 6.8), (1.5, 1.9, -0.1), 74)
        c(FINAL, (0.0, 2.1, 8.6), (-0.2, 1.2, -0.5), 70)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.0, 7.4), (0.0, 1.2, -0.5), 50), None),
        (5.4, 'cut', ((0.2, 1.4, 4.0), (0.2, 0.9, 1.0), 50), None),
        (HATS[0] - 0.3, 'cut', ((0.0, 2.0, 7.0), (0.0, 1.3, -0.5), 50), None),
        (NOHAT, 'cut', ((-0.5, 1.6, 3.8), (-0.3, 1.4, 1.0), 50), None),
        (GOLD + 2.6, 'cut', ((0.0, 2.0, 7.0), (0.0, 1.3, -0.5), 50), None),
        (DANCE[0], 'cut', ((-1.4, 1.8, 6.6), (0.0, 1.3, -0.5), 50), None),
        (DANCE[0] + 0.1, 'move', ((1.4, 1.8, 6.6), (0.0, 1.3, -0.5), 50), None, DANCE[1]),
        (WIND, 'cut', ((0.6, 1.4, 6.2), (1.4, 2.3, -0.1), 52), None),
        (FINAL, 'cut', ((0.0, 2.0, 7.0), (0.0, 1.3, -0.5), 50), None),
        (FINAL + 0.1, 'move', ((0.0, 1.8, 6.0), (0.0, 1.3, -0.5), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 6.0, gain=0.45, seed=431)
    m.put(4.6, sfx.voice('avellana', 'happy', 3, seed=1))
    m.put(OPEN, sfx.pop(0.12))
    sfx.music(m, 6.5, 19.0, bpm=104, mood='happy', seed=432, gain=0.4, drums=False)
    for k, t in enumerate(HATS):
        m.put(t, sfx.sweep(500, 1400, 0.6, 0.05))
        m.put(t + FLY, sfx.boing(0.09))
        m.put(t + FLY + 0.1, sfx.voice(ORDER[k], 'happy', 2, seed=10 + k))
    m.put(NOHAT + 0.6, sfx.voice('avellana', 'sad', 2, amp=0.07, seed=2))
    m.put(GOLD, sfx.sparkle(0.09))
    m.put(GOLD + FLY, sfx.tada(0.12))
    sfx.music(m, DANCE[0] - 1.0, DANCE[1] + 0.6, bpm=120, mood='happy', seed=433, gain=0.5, drums=True)
    for k in range(8):
        m.put(WIND + 0.4 * k, sfx.sweep(300, 700 if k % 2 else 500, 0.5, 0.03))
    m.put(WIND_END, sfx.boing(0.1))
    m.put(WIND_END + 0.3, sfx.voice('pio', 'laugh', 3, seed=4))
    sfx.music_calm(m, FINAL - 1.5, DUR, gain=0.5, seed=434)
    m.put(FINAL + 4.0, sfx.tada(0.1))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stsom_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
