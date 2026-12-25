"""Cuento: El circo del valle — Wini presenta: 1) Tito hace malabares con 1, 2 y 3 pelotas; 2) Lola salta
por encima de 3 tambores... ¡y de Dino!; 3) la torre: Dino, Tito arriba y Pío en la punta. ¡Bravo! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El circo del valle'
HOOK = ['¡Pasen y vean', 'el circo!']
END = '¡Bravo!'
ST = (0.3, -0.3)                                  # centre of the stage carpet
WINI = (-2.4, -0.4)
AUD = {'musgo': (-3.9, 0.9), 'pipa': (4.1, 1.0), 'avellana': (4.5, -0.5)}
ACT1, ACT2, ACT3 = 4.6, 18.6, 32.6
JUG = [ACT1 + 1.6, ACT1 + 4.0, ACT1 + 6.4]       # balls join the juggling
DRUMS = [(-0.8, -0.1), (0.2, -0.1), (1.2, -0.1)]
JUMPS = [ACT2 + 2.0 + 1.6 * k for k in range(3)]
BIGJ = ACT2 + 7.8
CLIMB = [ACT3 + 1.0, ACT3 + 3.4, ACT3 + 5.8]
FIN = 45.6
BCOL = [(1.0, 0.3, 0.3), (1.0, 0.82, 0.2), (0.3, 0.55, 1.0)]


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(JUG):
        out.append((t, t + 1.8, [str(k + 1), 'pelota' if k == 0 else 'pelotas']))
    for k, t in enumerate(JUMPS):
        out.append((t, t + 1.2, [str(k + 1), '¡hop!']))
    for k, t in enumerate(CLIMB):
        out.append((t + 0.5, t + 2.2, [str(k + 1), ['Dino', 'Tito', 'Pío'][k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('sunset', aspect)
    V.meadow(s, variant=0, flowers=True, house=True)
    s.prop('blanket', x=ST[0], z=ST[1], scale=3.0, col=(0.9, 0.2, 0.25))
    wini = s.actor('wini', x=WINI[0], z=WINI[1], rot=0.6)
    tito = s.actor('tito', x=ST[0], z=ST[1] + 0.2, rot=0.0)
    lola = s.actor('lola', x=-3.6, z=-1.6, rot=0.6, scale=0.95)
    dino = s.actor('dino', x=4.6, z=-1.6, rot=-0.6, scale=0.9)
    pio = s.actor('pio', x=3.6, z=-2.0, rot=-0.6)
    aud = {w: s.actor(w, x=x, z=z, rot=V.face(x, z, ST[0], ST[1], 0.6), scale=0.95 if w == 'avellana' else 1.0) for w, (x, z) in AUD.items()}
    everyone = dict(aud, wini=wini, tito=tito, lola=lola, dino=dino, pio=pio)

    # --- act 1: juggling balls -------------------------------------------------------------
    for k in range(3):
        b = s.prop('ball', x=0, z=0, y=1.0, scale=0.42, col=BCOL[k], p2=1.0)
        b.base['visible'] = 0.0
        b.set(JUG[k] - 0.4, visible=1.0)
        b.set(ACT2 - 0.6, visible=0.0)
        b.dyn = True
        bo = b.state

        def bst(t, k=k, bo=bo):
            s0 = bo(t)
            st = tito.state(t)
            gy = tl.ground_h(st['x'], st['z'])
            hx, hy = st['x'], gy + 0.75
            n = sum(1 for j in JUG if t >= j)             # balls in the air
            if t < JUG[k]:                                 # tossed in from Wini
                u = (t - JUG[k] + 0.4) / 0.4
                x0, y0 = WINI[0] + 0.5, tl.ground_h(*WINI) + 1.0
                s0['x'] = x0 + (hx - x0) * u
                s0['y'] = y0 + (hy - y0) * u + 0.8 * math.sin(math.pi * u)
                s0['z'] = WINI[1] + (st['z'] + 0.3 - WINI[1]) * u
            elif t > ACT1 + 11.0:                          # caught, held in a pile
                s0['x'], s0['y'], s0['z'] = hx + (k - 1) * 0.22, hy + 0.1, st['z'] + 0.35
            else:
                per = 0.6 * max(1, n)
                ph = ((t - JUG[0]) / per + k / max(1, n)) % 1.0
                side = 1 if int((t - JUG[0]) / per * 2 + k) % 2 else -1
                s0['x'] = hx + side * 0.3 * math.cos(math.pi * ph)
                s0['y'] = hy + 1.1 * math.sin(math.pi * ph)
                s0['z'] = st['z'] + 0.35
            return s0
        b.state = bst
    tito.express(ACT1, ACT2, happy=1.0, mouth=0.7)
    tito.add(lambda t: {'armL': 50 + 30 * math.sin(t * 10), 'armR': 50 - 30 * math.sin(t * 10)} if JUG[0] < t < ACT1 + 11.0 else {})
    tito.look(JUG[0], ACT1 + 11.0, y=0.9)
    tito.hop(ACT1 + 11.2, height=0.4, dur=0.4)
    tito.add(lambda t: {'sy': -0.08 * math.sin(min(1.0, (t - ACT1 + 0.0 - 11.8) / 0.6) * math.pi)} if ACT1 + 11.8 < t < ACT1 + 12.4 else {})
    tito.walk(ACT2 - 1.4, ACT2 - 0.2, -3.2, 0.9)
    tito.face(ACT2 - 0.1, V.face(-3.2, 0.9, ST[0], ST[1], 0.6))

    # --- act 2: Lola jumps over 3 drums... and over Dino --------------------------------------
    drums = []
    for k, (x, z) in enumerate(DRUMS):
        d = s.prop('drum', x=x, z=z, scale=0.9, col=BCOL[k])
        d.base['visible'] = 0.0
        d.set(ACT2 - 0.8, visible=1.0)
        d.set(ACT3 - 0.6, visible=0.0)
        drums.append(d)
    lola.walk(ACT2 - 1.0, ACT2 + 0.6, -2.0, -0.1)
    lola.face(ACT2 + 0.65, 1.5)
    for k, t in enumerate(JUMPS):
        x0 = -2.0 if k == 0 else DRUMS[k - 1][0] + 0.5
        lola.walk(t - 0.5, t - 0.15, DRUMS[k][0] - 0.5, -0.1)
        lola.hop(t - 0.1, height=1.2, dur=0.55)
        lola.walk(t - 0.1, t + 0.45, DRUMS[k][0] + 0.5, -0.1)
    dino.walk(ACT2 + 5.2, ACT2 + 6.6, 2.6, -0.1)
    dino.face(ACT2 + 6.65, -0.4)
    dino.express(ACT2 + 5.2, DUR, happy=1.0, mouth=0.6)
    lola.walk(BIGJ - 0.6, BIGJ - 0.15, 1.8, -0.1)
    lola.hop(BIGJ - 0.1, height=2.6, dur=0.9)
    lola.walk(BIGJ - 0.1, BIGJ + 0.8, 3.4, -0.1)
    dino.add(lambda t: {'sy': -0.2 * math.sin(min(1.0, (t - BIGJ + 0.2) / 1.1) * math.pi)} if BIGJ - 0.2 < t < BIGJ + 0.9 else {})
    lola.face(BIGJ + 0.85, -0.3)
    lola.jump_joy(BIGJ + 1.2)
    lola.express(ACT2, DUR, happy=1.0, mouth=0.8)
    lola.walk(ACT3 - 1.2, ACT3 - 0.2, -3.4, -1.0)
    lola.face(ACT3 - 0.1, V.face(-3.4, -1.0, ST[0], ST[1], 0.6))

    # --- act 3: the tower: Dino, Tito on top, Pío on the very top -----------------------------
    TOW = (0.3, -0.4)
    dino.walk(ACT3 - 1.2, CLIMB[0], TOW[0], TOW[1])
    dino.face(CLIMB[0] + 0.05, 0.0)
    tito.walk(CLIMB[1] - 1.6, CLIMB[1] - 0.4, TOW[0] + 0.7, TOW[1] + 0.3)
    pio.walk(CLIMB[2] - 3.0, CLIMB[2] - 0.4, TOW[0] - 0.7, TOW[1] + 0.3)
    D_TOP, T_TOP = 2.15 * 0.9, 0.95

    def climb_add(t0, x0, z0, h_end, t_down):
        def f(t):
            if t < t0 or t > t_down + 0.8:
                return {}
            if t < t0 + 0.6:
                u = (t - t0) / 0.6
                return {'dx': (TOW[0] - x0) * u, 'dz': (TOW[1] - z0) * u, 'hop': h_end * u + 0.6 * math.sin(math.pi * u)}
            if t < t_down:
                return {'dx': TOW[0] - x0, 'dz': TOW[1] - z0, 'hop': h_end + 0.03 * math.sin(t * 7)}
            u = (t - t_down) / 0.8
            return {'dx': (TOW[0] - x0) * (1 - u) + (0.9 if x0 > TOW[0] else -0.9) * u, 'dz': (TOW[1] - z0) * (1 - u) + 0.6 * u,
                    'hop': h_end * (1 - u) + 0.8 * math.sin(math.pi * u)}
        return f
    tito.add(climb_add(CLIMB[1], TOW[0] + 0.7, TOW[1] + 0.3, D_TOP, FIN - 0.4))
    pio.add(climb_add(CLIMB[2], TOW[0] - 0.7, TOW[1] + 0.3, D_TOP + T_TOP, FIN - 0.6))
    for a in (dino, tito, pio):
        a.add(lambda t: {'tilt': 0.05 * math.sin((t - CLIMB[2]) * 3)} if CLIMB[2] + 0.6 < t < FIN - 0.6 else {})
        a.express(CLIMB[0], DUR, happy=1.0, mouth=0.7)
    dino.to(CLIMB[2] + 1.0, CLIMB[2] + 1.4, armL=140, armR=140)
    pio.to(CLIMB[2] + 1.2, CLIMB[2] + 1.5, armL=150, armR=150)
    # Wini presents each act; the audience cheers
    for t in (ACT1, ACT2, ACT3):
        wini.to(t - 0.8, t - 0.5, armR=150)
        wini.to(t + 0.4, t + 0.7, armR=0)
        wini.hop(t - 0.6, height=0.4, dur=0.4)
    wini.express(0.2, DUR, happy=1.0, mouth=0.7)
    for w, a in aud.items():
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
        for t in (ACT1 + 12.0, BIGJ + 1.0, CLIMB[2] + 1.6, FIN + 0.4):
            a.jump_joy(t)
    # 45.6: everybody bows; ¡Bravo!
    for w in ('wini', 'tito', 'lola', 'dino', 'pio'):
        everyone[w].add(lambda t: {'sy': -0.1 * math.sin(min(1.0, (t - FIN - 1.0) / 0.7) * math.pi)} if FIN + 1.0 < t < FIN + 1.7 else {})
    V.confetti(s, FIN + 0.2, ST[0], 0.2, y=3.4, n=14, seed=4)
    for j, (w, a) in enumerate(everyone.items()):
        a.dance(50.0, DUR, bpm=116, style=j % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (-1.8, 1.4, 4.0), (-2.3, 1.0, -0.4), 62)
        c(ACT1 + 0.4, (0.3, 1.3, 4.2), (0.3, 1.2, -0.1), 62)
        c(ACT1 + 11.6, (0.8, 1.6, 5.8), (0.5, 1.2, 0.4), 70)
        c(ACT2 + 0.6, (0.2, 1.4, 5.2), (0.2, 1.0, -0.1), 68)
        c(BIGJ - 1.0, (2.4, 1.7, 5.4), (2.6, 1.6, -0.1), 68)
        c(ACT3 - 0.4, (0.3, 2.0, 5.8), (0.3, 1.9, -0.4), 70)
        c(CLIMB[2] + 1.2, (0.3, 2.6, 4.6), (0.3, 2.7, -0.4), 66)
        c(FIN - 0.6, (0.4, 1.8, 7.2), (0.4, 1.4, 0.0), 74)
        c(50.0, (0.4, 1.8, 7.4), (0.4, 1.5, 0.0), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 2.0, 7.6), (0.2, 1.0, -0.3), 50), None),
        (ACT1 + 0.4, 'cut', ((0.3, 1.4, 4.4), (0.3, 1.2, -0.1), 50), None),
        (ACT1 + 11.6, 'cut', ((0.4, 1.9, 7.4), (0.3, 1.0, 0.0), 50), None),
        (ACT2 + 0.6, 'cut', ((0.4, 1.5, 6.0), (0.4, 1.1, -0.1), 50), None),
        (BIGJ - 1.0, 'cut', ((1.6, 1.8, 6.2), (2.2, 1.5, -0.1), 50), None),
        (ACT3 - 0.4, 'cut', ((0.3, 2.0, 6.8), (0.3, 1.6, -0.4), 50), None),
        (CLIMB[2] + 1.2, 'cut', ((0.3, 2.6, 5.6), (0.3, 2.4, -0.4), 50), None),
        (FIN - 0.6, 'cut', ((0.4, 2.0, 8.0), (0.4, 1.2, 0.0), 50), None),
        (50.0, 'cut', ((0.4, 2.1, 8.2), (0.4, 1.3, 0.0), 50), None),
        (50.1, 'move', ((0.4, 1.9, 7.2), (0.4, 1.3, 0.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, ACT1, bpm=120, mood='happy', seed=351, gain=0.5, drums=True)
    m.put(0.6, sfx.voice('wini', 'happy', 4, seed=1))
    for t in (ACT1, ACT2, ACT3):
        m.put(t - 0.8, sfx.drumroll(0.8, 0.08))
        m.put(t, sfx.tada(0.12))
    sfx.music_calm(m, ACT1 + 0.5, ACT2 - 0.8, gain=0.4, seed=352)
    for k, t in enumerate(JUG):
        m.put(t - 0.4, sfx.whoosh(0.3, 0.05))
        m.put(t, sfx.bell(523.25 * 2 ** ([0, 4, 7][k] / 12), 0.5, 0.08))
    for k in range(int((ACT1 + 11.0 - JUG[0]) / 0.3)):
        m.put(JUG[0] + 0.3 * k, sfx.pop(0.04))
    m.put(ACT1 + 11.2, sfx.tada(0.14))
    sfx.music_calm(m, ACT2 + 0.5, ACT3 - 0.8, gain=0.4, seed=353)
    for t in JUMPS:
        m.put(t, sfx.boing(0.12))
    m.put(BIGJ, sfx.sweep(400, 1200, 0.9, 0.06))
    m.put(BIGJ + 0.8, sfx.boing(0.14))
    m.put(BIGJ + 1.0, sfx.voice('lola', 'laugh', 4, seed=2))
    sfx.music_calm(m, ACT3 + 0.5, FIN, gain=0.4, seed=354)
    for k, t in enumerate(CLIMB):
        m.put(t + 0.5, sfx.marimba(392 * 2 ** ([0, 4, 7][k] / 12), 0.5, 0.09))
    m.put(CLIMB[2] + 1.2, sfx.voice('pio', 'laugh', 4, seed=3))
    for t in (ACT1 + 12.0, BIGJ + 1.0, CLIMB[2] + 1.6, FIN + 0.4):
        for k in range(8):
            m.put(t + 0.12 * k, sfx.pop(0.05))
    m.put(FIN, sfx.tada(0.18))
    sfx.music(m, 50.0, DUR, bpm=116, mood='happy', seed=355, gain=0.55, drums=True)
    m.put(50.4, sfx.voice('dino', 'laugh', 4, seed=4)); m.put(50.8, sfx.voice('wini', 'laugh', 4, seed=5))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stci_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
