"""Cuento: Las flores de Pipa — Pipa planta cinco semillas, pero no crecen. Wini llama a Nubi, que
las riega, y crecen cinco flores de colores: rojo, amarillo, azul, rosa y violeta. ¡Fiesta! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Las flores de Pipa'
HOOK = ['¿De qué color', 'será la flor?']
END = '¡Gracias, Nubi!'
SEEDS = [(-2.0, 0.5), (-1.0, 0.7), (0.0, 0.8), (1.0, 0.7), (2.0, 0.5)]
COLS = [(1.0, 0.2, 0.2), (1.0, 0.85, 0.1), (0.25, 0.45, 1.0), (1.0, 0.5, 0.75), (0.6, 0.3, 0.95)]
NAMES = ['rojo', 'amarillo', 'azul', 'rosa', 'violeta']
PLANT = [2.0, 3.6, 5.2, 6.8, 8.4]          # Pipa drops each seed
NUBI0 = 15.0
RAIN0, RAIN1 = 18.0, 24.0
GROW0, GSTEP = 22.6, 3.4                    # flower k grows at GROW0 + k*GSTEP
FS = 3.6                                    # flower scale


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k in range(5):
        t = GROW0 + k * GSTEP + 0.4
        out.append((t, t + 2.6, [str(k + 1), NAMES[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=False, house=True)
    pipa = s.actor('pipa', x=-3.0, z=1.2, rot=1.3)
    wini = s.actor('wini', x=-4.8, z=1.6, rot=1.2)
    nubi = s.actor('nubi', x=-6.0, z=0.0, fly=1.8)
    lola = s.actor('lola', x=5.4, z=1.4, rot=-1.2, scale=0.95)
    pio = s.actor('pio', x=6.0, z=1.0, rot=-1.2)
    for a, t in ((wini, 9.8), (nubi, NUBI0), (lola, 38.6), (pio, 38.9)):
        a.base['visible'] = 0.0
        a.set(t, visible=1.0)

    # seeds (little nuts) and the flowers that will grow
    for k, (x, z) in enumerate(SEEDS):
        sd = s.prop('nut', x=x, z=z + 0.1, scale=1.5)
        sd.base['visible'] = 0.0
        sd.set(PLANT[k], visible=1.0)
        sd.set(GROW0 + k * GSTEP, visible=0.0)
        fl = s.prop('flower', x=x, z=z, scale=0.02, col=COLS[k])
        fl.base['visible'] = 0.0
        tg = GROW0 + k * GSTEP
        fl.set(tg, visible=1.0)
        fl.to(tg, tg + 0.5, 'out', scale=FS * 1.15)
        fl.to(tg + 0.5, tg + 0.8, scale=FS)
        fl.add(lambda t, k=k: {'rot': 0.12 * math.sin(t * 2.0 + k)} if t > GROW0 else {})
        V.confetti(s, tg + 0.35, x, z, y=1.4, n=6, seed=20 + k, dur=1.4)

    # 0-9: Pipa plants five seeds, slowly
    pipa.express(0.2, 9.5, happy=1.0, mouth=0.4)
    for k, (x, z) in enumerate(SEEDS):
        t = PLANT[k]
        pipa.walk(t - 1.4, t - 0.1, x - 0.3, z + 0.75, speed=3.0)
        pipa.hop(t - 0.05, height=0.15, dur=0.25)
    pipa.walk(9.0, 11.6, 2.9, 1.5, speed=3.0)
    pipa.face(11.7, V.face(2.9, 1.5, 0.0, 0.8, 0.5))
    # 9.5-15: nothing grows... Wini comes; "they need water!"
    pipa.look(9.8, 12.4, x=-0.4, y=-0.4)
    pipa.express(10.4, 14.8, sad=0.8, mouth=0.2)
    wini.walk(9.8, 12.0, 3.8, 0.8)
    wini.face(12.1, V.face(3.8, 0.8, 2.9, 1.5, 0.5))
    wini.look(12.0, 13.0, x=-0.6, y=-0.4)
    wini.express(13.0, 15.0, mouth=1.0, happy=0.8)
    wini.to(13.0, 13.3, armR=110)
    wini.wave(13.2, 15.2, 'R')
    wini.look(13.2, 16.4, x=-0.8, y=0.6)
    # 15-24: Nubi floats over and waters the row
    nubi.to(NUBI0, RAIN0, x=SEEDS[0][0], z=SEEDS[0][1] - 0.2, fly=2.0)
    nubi.express(NUBI0, DUR, happy=1.0, mouth=0.6)
    nubi.to(RAIN0, RAIN1, x=SEEDS[-1][0], z=SEEDS[-1][1] - 0.2, fly=2.0)
    nubi.to(RAIN1 + 0.4, RAIN1 + 2.4, x=0.0, z=-1.0, fly=2.6)
    V.rain(s, nubi, RAIN0, RAIN1, n=14, top=0.9, spread=0.85)
    for a in (pipa, wini):
        a.look(NUBI0 + 0.5, RAIN1, x=-0.3, y=0.7)
        a.express(NUBI0 + 0.5, 22.0, happy=0.8, mouth=0.6)
    # 22.6-40: five flowers pop up, one by one
    for k, (x, z) in enumerate(SEEDS):
        tg = GROW0 + k * GSTEP
        for a in (pipa, wini):
            a.look(tg - 0.2, tg + 2.6, x=max(-1.0, min(1.0, (x - (2.9 if a is pipa else 3.8)) * 0.4)), y=0.0)
        pipa.hop(tg + 0.4, height=0.2, dur=0.3)
        wini.express(tg + 0.3, tg + 2.6, mouth=1.0, happy=1.0)
    pipa.express(GROW0, DUR, happy=1.0, mouth=0.7)
    wini.jump_joy(GROW0 + 4 * GSTEP + 1.4)
    # 38.6-48: friends come to see; hearts
    lola.walk(38.6, 41.0, 1.6, -0.6)
    pio.walk(38.9, 41.4, -1.4, -0.5)
    for a, x, z in ((lola, 1.6, -0.6), (pio, -1.4, -0.5)):
        a.face(41.5, 0.0)
        a.express(39.0, DUR, happy=1.0, mouth=0.8)
    lola.jump_joy(41.8)
    pio.jump_joy(42.0)
    V.hearts(s, 43.0, 0.0, 0.7, n=6, seed=3, y=1.8, dur=3.0)
    nubi.to(43.0, 45.0, x=0.0, z=-1.4, fly=2.9)
    # 48-62: the flower party
    wini.dance(48.0, DUR, bpm=116, style=0)
    lola.dance(48.0, DUR, bpm=116, style=1)
    pio.dance(48.0, DUR, bpm=116, style=2)
    pipa.add(lambda t: {'tilt': 0.15 * math.sin((t - 48) * 6.0), 'hop': 0.06 * abs(math.sin((t - 48) * 6))} if t > 48.0 else {})
    nubi.add(lambda t: {'tilt': 0.1 * math.sin((t - 48) * 3.0)} if t > 48.0 else {})
    V.confetti(s, 48.2, 0.0, 0.6, y=3.0, n=16, seed=9)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov, move=None):
            if move is None:
                sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
            else:
                sh.append((t, 'move', (pos, tgt, fov), (pos, tgt, fov), move))
        c(0.0, (-2.6, 0.8, 4.6), (-2.6, 0.75, 0.8), 64)
        c(0.1, (1.8, 0.8, 4.8), (1.8, 0.75, 0.8), 64, move=9.0)
        c(9.6, (3.2, 0.85, 5.0), (3.3, 0.8, 1.1), 64)
        c(NUBI0, (-0.4, 1.4, 7.0), (-0.4, 1.4, 0.6), 70)
        for k, (x, z) in enumerate(SEEDS):
            c(GROW0 + k * GSTEP - 0.3, (x, 0.75, z + 3.6), (x, 0.7, z), 62)
        c(38.4, (0.4, 1.1, 6.0), (0.4, 1.0, 0.4), 70)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((-3.0, 1.4, 5.2), (-2.4, 0.7, 0.8), 48), None),
        (0.1, 'move', ((-1.0, 1.4, 5.6), (-0.6, 0.7, 0.8), 48), None, 9.6),
        (9.6, 'cut', ((1.0, 1.8, 7.4), (1.0, 0.9, 0.6), 50), None),
        (NUBI0, 'cut', ((0.6, 1.4, 8.4), (0.6, 1.6, 0.4), 52), None),
        (GROW0 - 0.3, 'cut', ((-1.4, 1.2, 4.6), (-1.5, 0.8, 0.6), 50), None),
        (GROW0 + 2 * GSTEP - 0.3, 'cut', ((0.6, 1.2, 4.8), (0.5, 0.8, 0.7), 50), None),
        (GROW0 + 4 * GSTEP - 0.3, 'cut', ((1.6, 1.2, 4.6), (1.6, 0.8, 0.6), 50), None),
        (38.4, 'cut', ((0.8, 1.8, 7.6), (0.8, 1.0, 0.2), 52), None),
        (48.0, 'move', ((0.8, 1.6, 8.0), (0.8, 1.4, 0.0), 52), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 9.6, bpm=104, mood='happy', seed=231, gain=0.5, drums=False)
    m.put(0.4, sfx.voice('pipa', 'happy', 3, seed=1))
    for k, t in enumerate(PLANT):
        m.put(t, sfx.pop(0.12))
    sfx.music_calm(m, 9.6, NUBI0, gain=0.6, seed=232)
    m.put(10.6, sfx.voice('pipa', 'sad', 3, amp=0.12, seed=2))
    m.put(13.0, sfx.voice('wini', 'wow', 2, seed=3)); m.put(13.6, sfx.voice('wini', 'talk', 4, seed=4))
    sfx.music(m, NUBI0, 38.4, bpm=112, mood='happy', seed=233, gain=0.45, drums=True)
    m.put(NUBI0 + 0.4, sfx.voice('nubi', 'happy', 3, seed=5))
    t = RAIN0
    while t < RAIN1:
        m.put(t, sfx.whoosh(0.9, 0.03)); t += 0.8
    notes = [523.25, 587.33, 659.25, 698.46, 783.99]
    for k in range(5):
        tg = GROW0 + k * GSTEP
        m.put(tg + 0.3, sfx.pop(0.2))
        m.put(tg + 0.35, sfx.marimba(notes[k], 0.8, 0.22))
        m.put(tg + 0.45, sfx.sparkle(0.08))
        m.put(tg + 0.8, sfx.voice('wini' if k % 2 == 0 else 'pipa', 'wow', 2, seed=10 + k))
    m.put(GROW0 + 4 * GSTEP + 1.4, sfx.tada(0.15))
    sfx.music(m, 38.4, DUR, bpm=116, mood='happy', seed=234, gain=0.6, drums=True)
    m.put(39.2, sfx.voice('lola', 'wow', 2, seed=20)); m.put(39.6, sfx.voice('pio', 'wow', 2, seed=21))
    m.put(43.0, sfx.sparkle(0.1))
    m.put(48.2, sfx.voice('wini', 'laugh', 4, seed=22)); m.put(48.5, sfx.voice('pipa', 'laugh', 4, seed=23))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stfl_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
