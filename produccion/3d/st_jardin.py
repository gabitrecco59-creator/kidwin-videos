"""Cuento: El jardín de Lola — Lola planta 5 semillas: 1, 2, 3, 4, 5. ¿Y ahora? ¡Agua! Nubi las riega y crecen
flores roja, amarilla, azul, rosa y violeta... ¡y una se vuelve gigante! Los amigos vienen a verlas. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El jardín de Lola'
HOOK = ['¿Qué crece', 'en el jardín?']
END = '¡Qué lindo jardín!'
ROW_Z = 0.9
ROW_X = [-1.6, -0.8, 0.0, 0.8, 1.6]
SEED = [4.6 + 1.6 * k for k in range(5)]
WAIT = 13.4
NUBI_IN = 16.4
RAIN = (18.4, 25.6)
GROW = [26.4 + 1.4 * k for k in range(5)]
COLS = [(1.0, 0.3, 0.3), (1.0, 0.85, 0.2), (0.35, 0.55, 1.0), (1.0, 0.5, 0.8), (0.65, 0.4, 0.95)]
WORDS = ['roja', 'amarilla', 'azul', 'rosa', 'violeta']
FRIENDS_IN = 33.6
GIANT = 38.6
SMELL = 44.0
DANCE = (49.6, 61.0)
LOLA_END = (-0.4, -0.4)


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(SEED):
        out.append((t + 0.3, t + 1.5, [str(k + 1)]))
    out += [(12.4, 14.6, ['5 semillas']), (15.0, 17.4, ['¿Y ahora?']), (RAIN[0] + 0.2, RAIN[0] + 2.6, ['¡Agua!'])]
    for k, t in enumerate(GROW):
        out.append((t + 0.3, t + 1.4, [WORDS[k]]))
    out += [(GIANT + 0.6, GIANT + 3.0, ['¡Gigante!']), (DUR - 8.0, DUR - 0.3, [END])]
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=False, house=True)
    s.prop('puddle', x=0.0, z=ROW_Z, scale=2.1, col=(0.5, 0.34, 0.2), p2=1.0)
    lola = s.actor('lola', x=-3.0, z=0.25, rot=1.57, scale=0.95)
    nubi = s.actor('nubi', x=ROW_X[0], z=ROW_Z, fly=7.0)
    nubi.base['visible'] = 0.0
    nubi.set(NUBI_IN - 0.05, visible=1.0)
    wini = s.actor('wini', x=-6.8, z=-1.0, rot=1.57)
    tito = s.actor('tito', x=7.0, z=-0.6, rot=-1.57)
    pio = s.actor('pio', x=7.0, z=0.6, rot=-1.57, scale=0.95)
    chispa = s.actor('chispa', x=1.6, z=ROW_Z, fly=7.0)
    for a in (wini, tito, pio, chispa):
        a.base['visible'] = 0.0
        a.set(FRIENDS_IN - 0.05 if a is not chispa else GIANT + 1.5, visible=1.0)
    # seeds and flowers
    for k, x in enumerate(ROW_X):
        sd = s.prop('ball', x=x, z=ROW_Z, y=None, scale=0.2, col=(0.45, 0.3, 0.15))
        sd.base['visible'] = 0.0
        sd.set(SEED[k] + 0.3, visible=1.0)
        sd.set(SEED[k] + 1.2, visible=0.0)
        sd.dyn = True
        so = sd.state

        def sst(t, so=so, x=x, t0=SEED[k] + 0.3):
            s0 = so(t)
            g = tl.ground_h(x, ROW_Z)
            s0['y'] = g + 0.5 * (1 - ease((t - t0) / 0.4)) - 0.2 * ease((t - t0 - 0.4) / 0.5)
            return s0
        sd.state = sst
        fl = s.prop('flower', x=x, z=ROW_Z, scale=0.01, col=COLS[k])
        fl.base['visible'] = 0.0
        fl.set(GROW[k], visible=1.0)
        fl.dyn = True
        fo = fl.state

        def fst(t, fo=fo, k=k):
            s0 = fo(t)
            u = ease((t - GROW[k]) / 0.7)
            sc = 3.2 * u * (1 + 0.15 * math.sin(math.pi * min(1.0, (t - GROW[k]) / 0.7)))
            if k == 4:
                sc *= 1 + 1.9 * ease((t - GIANT) / 2.0)
            s0['scale'] = max(0.01, sc)
            s0['rot'] = 0.04 * math.sin(t * 1.3 + k)
            return s0
        fl.state = fst
    # 0-13: Lola plants five seeds
    lola.express(0.2, DUR, happy=1.0, mouth=0.6)
    lola.walk(0.4, SEED[0] - 0.4, ROW_X[0], 0.25)
    for k, x in enumerate(ROW_X):
        t = SEED[k]
        if k:
            lola.walk(t - 0.9, t - 0.1, x, 0.25)
        lola.face(t - 0.05, 0.0, dur=0.25)
        lola.to(t, t + 0.3, sy=0.78, armL=40, armR=40)
        lola.to(t + 0.7, t + 0.9, sy=1.0, armL=-55, armR=-55)
        lola.look(t, t + 0.9, x=0.0, y=-0.7)
    lola.walk(11.8, WAIT, *LOLA_END)
    lola.face(WAIT + 0.05, 0.0, dur=0.3)
    # 13-18: waiting... nothing
    lola.look(WAIT + 0.3, NUBI_IN, x=0.2, y=-0.6)
    lola.express(14.6, NUBI_IN + 0.6, sad=1.0, happy=-1.0, mouth=-0.2)
    lola.add(lambda t: {'tilt': 0.1 * math.sin((t - 14.6) * 2.0)} if 14.6 < t < 16.4 else {})
    # 16-26: Nubi waters the garden
    nubi.express(NUBI_IN, DUR, happy=1.0, mouth=0.6)
    nubi.to(NUBI_IN, RAIN[0], fly=1.9)
    nubi.to(RAIN[0], RAIN[1], x=ROW_X[-1])
    nubi.to(RAIN[1] + 0.2, RAIN[1] + 2.4, x=2.8, z=-1.6, fly=2.8)
    V.rain(s, nubi, RAIN[0], RAIN[1], n=14, top=0.9, spread=0.7, seed=6)
    lola.look(NUBI_IN, RAIN[1], x=0.3, y=0.8)
    lola.hop(NUBI_IN + 1.0, height=0.3, dur=0.35)
    for t in GROW:
        lola.look(t - 0.2, t + 1.0, x=0.3 if ROW_X[GROW.index(t)] > LOLA_END[0] else -0.3, y=-0.3)
        lola.hop(t + 0.5, height=0.25, dur=0.3)
        V.splash(s, t + 0.5, ROW_X[GROW.index(t)], ROW_Z - 0.3, kind='star', col=COLS[GROW.index(t)], scale=0.4, seed=GROW.index(t) + 3)
    lola.jump_joy(GROW[-1] + 1.4)
    # 33-44: the friends come; one flower grows giant
    for a, (x, z), r in ((wini, (-2.6, -0.8), 0.6), (tito, (2.9, -0.5), -0.6), (pio, (1.0, -1.0), -0.3)):
        a.walk(FRIENDS_IN, FRIENDS_IN + 2.4, x, z)
        a.face(FRIENDS_IN + 2.45, r, dur=0.4)
        a.express(FRIENDS_IN, DUR, happy=1.0, mouth=0.7)
        a.look(FRIENDS_IN + 2.4, GIANT, x=0.0, y=-0.3)
        a.talk(FRIENDS_IN + 2.6, FRIENDS_IN + 3.6)
    for a in (lola, wini, tito, pio):
        a.look(GIANT + 0.2, SMELL, x=0.5 if a.state(GIANT)['x'] < 1.6 else -0.5, y=0.9)
        a.to(GIANT + 0.4, GIANT + 0.8, armL=140, armR=140)
        a.hop(GIANT + 1.0, height=0.35, dur=0.35)
        a.to(GIANT + 2.6, GIANT + 3.0, armL=-40, armR=-40)
    chispa.express(GIANT + 1.5, DUR, happy=1.0, mouth=0.5)
    chispa.to(GIANT + 1.5, GIANT + 3.6, fly=2.6, z=ROW_Z + 0.3)
    chispa.to(GIANT + 3.6, DUR, ex2=1.0)
    V.hearts(s, GIANT + 3.0, 1.6, ROW_Z, n=4, seed=5, y=3.4, dur=3.0)
    # 44-49: smelling the flowers
    for a, k in ((lola, 1), (wini, 0), (tito, 3), (pio, 2)):
        x = ROW_X[k]
        a.walk(SMELL, SMELL + 1.4, x, ROW_Z - 0.75)
        a.face(SMELL + 1.45, 0.0, dur=0.3)
        a.add(lambda t: {'tilt': -0.1 * math.sin(math.pi * min(1.0, (t - SMELL - 1.8) / 2.0))} if SMELL + 1.8 < t < SMELL + 3.8 else {})
        a.express(SMELL + 1.8, SMELL + 3.6, blink=0.9)
    V.hearts(s, SMELL + 2.6, 0.0, ROW_Z, n=5, seed=6, y=2.4, dur=2.6)
    # 49-62: dance in the garden
    for k, (a, (x, z)) in enumerate(((lola, (-0.8, -0.6)), (wini, (-2.4, -0.4)), (tito, (2.8, -0.2)), (pio, (0.6, -0.9)))):
        a.walk(DANCE[0] - 1.0, DANCE[0], x, z)
        a.face(DANCE[0] + 0.05, 0.0, dur=0.3)
        a.dance(DANCE[0] + 0.3, DANCE[1], bpm=116, style=k % 3)
    nubi.to(DANCE[0], DANCE[0] + 2.0, x=-2.6, z=-2.4, fly=2.6)
    V.confetti(s, DANCE[0] + 0.5, 0.0, 0.0, n=16, seed=15)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 2.0, 8.4), (0.0, 1.0, 0.2), 70)
        c(SEED[0] - 0.6, (-1.2, 1.4, 5.0), (-1.2, 0.7, 0.6), 66)
        c(SEED[2] - 0.4, (0.6, 1.4, 5.0), (0.8, 0.7, 0.6), 66)
        c(WAIT - 0.4, (-0.4, 1.5, 4.4), (-0.4, 1.3, -0.4), 66)
        c(NUBI_IN, (0.0, 2.0, 8.0), (0.0, 1.6, 0.4), 72)
        c(GROW[0] - 0.4, (0.0, 1.2, 5.6), (0.0, 0.8, 0.9), 70)
        c(FRIENDS_IN, (0.0, 2.0, 8.6), (0.0, 1.1, 0.0), 72)
        c(GIANT - 0.2, (0.8, 1.5, 7.0), (1.3, 2.4, 0.6), 72)
        c(SMELL, (0.0, 2.0, 8.0), (0.0, 1.1, 0.4), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.9, 7.2), (0.0, 0.9, 0.2), 50), None),
        (SEED[0] - 0.6, 'cut', ((-1.2, 1.2, 4.4), (-1.2, 0.6, 0.6), 50), None),
        (SEED[0] - 0.5, 'move', ((1.2, 1.2, 4.4), (1.2, 0.6, 0.6), 50), None, SEED[-1] + 0.8),
        (WAIT - 0.4, 'cut', ((-0.4, 1.5, 3.6), (-0.4, 1.3, -0.4), 50), None),
        (NUBI_IN, 'cut', ((0.0, 1.8, 7.0), (0.0, 1.5, 0.4), 50), None),
        (GROW[0] - 0.4, 'cut', ((0.0, 1.0, 4.6), (0.0, 0.7, 0.9), 54), None),
        (FRIENDS_IN, 'cut', ((0.0, 1.9, 7.4), (0.0, 1.1, 0.0), 50), None),
        (GIANT - 0.2, 'cut', ((0.6, 1.3, 6.0), (1.3, 2.3, 0.6), 56), None),
        (SMELL, 'cut', ((0.0, 1.6, 6.0), (0.0, 1.0, 0.4), 50), None),
        (DANCE[0], 'cut', ((0.0, 2.0, 7.6), (0.0, 1.2, 0.0), 50), None),
        (DANCE[0] + 0.1, 'move', ((0.0, 1.8, 6.6), (0.0, 1.2, 0.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 16.0, gain=0.42, seed=481)
    notes = ['C5', 'D5', 'E5', 'F5', 'G5']
    for k, t in enumerate(SEED):
        m.put(t + 0.3, sfx.pop(0.08))
        m.put(t + 0.35, sfx.bell(sfx.hz(notes[k]), 0.8, 0.07))
    m.put(15.0, sfx.voice('lola', 'ask', 2, seed=1))
    m.put(NUBI_IN + 0.3, sfx.voice('nubi', 'happy', 2, seed=2))
    for k in range(int((RAIN[1] - RAIN[0]) / 0.5)):
        m.put(RAIN[0] + 0.5 * k, sfx.shaker(0.025))
    sfx.music(m, 25.8, 44.0, bpm=108, mood='happy', seed=482, gain=0.42, drums=False)
    for k, t in enumerate(GROW):
        m.put(t, sfx.sweep(500, 1400, 0.5, 0.05))
        m.put(t + 0.4, sfx.sparkle(0.06))
    m.put(GIANT, sfx.sweep(200, 1600, 2.0, 0.08))
    m.put(GIANT + 2.0, sfx.tada(0.12))
    m.put(FRIENDS_IN + 2.6, sfx.voice('wini', 'happy', 3, seed=3))
    m.put(SMELL + 2.0, sfx.voice('pio', 'happy', 2, seed=4))
    sfx.music(m, DANCE[0] - 0.5, DUR, bpm=116, mood='happy', seed=483, gain=0.5, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stja_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
