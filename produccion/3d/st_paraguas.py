"""Cuento: El paraguas de Lola — Llueve. Lola abre su paraguas (1). Llegan mojados Pío (2), Tito (3) y
Avellana (4) y se apretujan. Llega Wini... ¡no entra! Lola hace girar el paraguas y crece, crece...
¡entramos los 5! Para de llover y saltan en los charcos. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V
from st_charcos import rain_area
from st_muneco import lerp_env

DUR = 62.0
TITLE = 'El paraguas de Lola'
HOOK = ['¿Entramos', 'todos?']
END = '¡Hay lugar para todos!'
RAIN0, RAIN1 = 3.6, 37.0
OPEN = 4.4
L = (0.2, -0.2)
ARR = {'pio': 7.6, 'tito': 11.2, 'avellana': 14.8}
SMALL = {'pio': (0.85, 0.15), 'tito': (-0.45, 0.15), 'avellana': (0.45, -0.85)}
START = {'pio': (8.6, 1.2), 'tito': (-8.6, 1.0), 'avellana': (8.6, -1.6), 'wini': (-8.8, -0.6)}
WINI0 = 18.4
BUMP = 21.0
GROW = 24.0
UMB_BIG = (0.45, -0.2)
BIG = {'lola': (0.2, -0.15), 'pio': (1.05, 0.35), 'tito': (-0.55, 0.45), 'avellana': (-0.7, -0.75), 'wini': (1.2, -0.75)}
SUN = 37.2
CLOSE = 39.4
PUDDLES = [(-1.8, 1.4), (1.2, 1.6), (2.8, 0.4), (-3.0, 0.1)]
JUMP = [42.0, 43.2, 44.4, 45.6, 46.8]


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    out.append((OPEN + 0.4, OPEN + 2.2, ['1', 'Lola']))
    for k, (w, t) in enumerate(ARR.items()):
        out.append((t + 1.6, t + 3.4, [str(k + 2), {'pio': 'Pío', 'tito': 'Tito', 'avellana': 'Avellana'}[w]]))
    out.append((BUMP + 0.2, BUMP + 2.0, ['¡No entra!']))
    out.append((GROW + 2.0, GROW + 4.0, ['5', '¡todos!']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('cloudy', aspect)
    for k in range(9):
        s.envs.append((SUN + k * 0.35, lerp_env(tl.ENVS['cloudy'], tl.ENVS['day'], k / 8.0)))
    V.meadow(s, variant=1, flowers=True, house=True)
    for x, z in PUDDLES:
        s.prop('puddle', x=x, z=z, scale=0.9)
    lola = s.actor('lola', x=L[0], z=L[1], rot=0.0, scale=0.95)
    act = {'lola': lola}
    for w, (x, z) in START.items():
        act[w] = s.actor(w, x=x, z=z, rot=(1.3 if x < 0 else -1.3), scale=0.95 if w == 'avellana' else 1.0)
    nubi = s.actor('nubi', x=-5.0, z=-1.6, fly=2.6)
    rain_area(s, RAIN0, RAIN1, n=28, seed=7)

    # --- the umbrella: Lola's hand; grows a little with each friend; then BIG, planted in the ground
    um = s.prop('umbrella', x=L[0], z=L[1], y=1.0, scale=0.01, col=(0.95, 0.35, 0.55))
    um.dyn = True
    uo = um.state
    SC = [1.3, 1.42, 1.54, 1.66]
    T_SC = [OPEN, ARR['pio'] + 1.4, ARR['tito'] + 1.4, ARR['avellana'] + 1.4]

    def ust(t):
        s0 = uo(t)
        st = lola.state(t)
        sc = 0.01
        for k, t0 in enumerate(T_SC):
            if t >= t0:
                prev = SC[k - 1] if k else 0.3
                sc = prev + (SC[k] - prev) * min(1.0, (t - t0) / 0.35)
        hx, hy = st['x'] + 0.28 * st['scale'], tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.85) * st['scale']
        hz = st['z'] + 0.05
        s0['rot'] = 0.0
        if t >= GROW:
            u = min(1.0, (t - GROW) / 1.6)
            u = u * u * (3 - 2 * u)
            big = 2.5
            sc = SC[-1] + (big - SC[-1]) * u
            gx, gz = UMB_BIG
            gy = tl.ground_h(gx, gz)
            hx, hy, hz = hx + (gx - hx) * u, hy + (gy - hy) * u, hz + (gz - hz) * u
            s0['rot'] = (t - GROW) * 4.0 * (1 - u) + 0.0
        if t >= CLOSE:
            u = min(1.0, (t - CLOSE) / 0.8)
            sc = 2.5 + (0.01 - 2.5) * u
            if u >= 1.0:
                s0['visible'] = 0.0
        s0['x'], s0['y'], s0['z'], s0['scale'] = hx, hy, hz, max(0.01, sc)
        return s0
    um.state = ust

    # 0-4: clouds; Nubi floats over; Lola opens her umbrella
    nubi.to(0.4, RAIN0, x=-0.4, z=-1.8, fly=2.8)
    nubi.express(0.4, DUR, happy=1.0, mouth=0.5)
    nubi.to(RAIN0 + 1.0, RAIN1, x=1.4, z=-2.4, fly=3.0)
    lola.express(0.2, DUR, happy=1.0, mouth=0.6)
    lola.look(0.4, RAIN0, y=0.8)
    lola.to(OPEN - 0.4, OPEN, armR=150)
    lola.hop(OPEN + 0.05, height=0.3, dur=0.35)
    lola.look(OPEN + 0.2, OPEN + 2.0, y=0.9)
    # 7.6-17: Pío, Tito and Avellana run in, wet and shivering
    for w, t in ARR.items():
        a = act[w]
        sx, sz = SMALL[w]
        a.express(t - 1.6, t + 1.2, sad=0.8, mouth=0.4)
        a.add(lambda tt, t=t: {'sy': 0.05 * math.sin(tt * 30)} if t - 1.6 < tt < t + 1.0 else {})
        a.walk(t - 2.2, t + 1.0, sx, sz, speed=5.0)
        a.face(t + 1.05, V.face(sx, sz, L[0], L[1], 0.7))
        a.express(t + 1.2, DUR, happy=1.0, mouth=0.7)
        a.hop(t + 1.5, height=0.25, dur=0.3)
        lola.look(t - 0.8, t + 1.2, x=0.8 if sx > L[0] else -0.8, y=0.0)
        for w2, b in act.items():
            if w2 not in (w, 'wini') and w2 in ('lola',) + tuple(k for k, tt in ARR.items() if tt < t):
                b.add(lambda tt, t=t: {'dx': 0.06 * math.sin((tt - t - 1.0) * 6) * (1 - (tt - t - 1.0) / 0.8)} if t + 1.0 < tt < t + 1.8 else {})
    # 18.4: Wini arrives... and doesn't fit!
    wini = act['wini']
    wini.express(WINI0, GROW + 1.0, sad=0.8, mouth=0.4)
    wini.add(lambda t: {'sy': 0.05 * math.sin(t * 28)} if WINI0 < t < GROW + 1.0 else {})
    wini.walk(WINI0 - 0.8, BUMP - 0.2, -1.2, 0.3, speed=5.0)
    wini.add(lambda t: {'dx': 0.25 * math.sin(min(1.0, (t - BUMP + 0.2) / 0.3) * math.pi)} if BUMP - 0.2 < t < BUMP + 0.1 else {})
    wini.add(lambda t: {'dx': -0.6 * min(1.0, (t - BUMP - 0.1) / 0.4)} if BUMP + 0.1 < t < GROW + 1.0 else {})
    wini.hop(BUMP + 0.1, height=0.5, dur=0.4)
    for w in ('lola', 'pio', 'tito', 'avellana'):
        act[w].look(WINI0 + 0.4, GROW, x=-0.8, y=0.0)
        act[w].express(BUMP + 0.3, GROW, sad=0.6, mouth=0.4)
    # 24: Lola spins the umbrella... it grows and grows!
    lola.to(GROW - 0.6, GROW - 0.3, armL=150, armR=150)
    lola.express(GROW - 0.6, DUR, happy=1.0, mouth=0.9, sad=0.0)
    V.confetti(s, GROW + 0.2, UMB_BIG[0], UMB_BIG[1], y=3.2, n=6, seed=4)
    for w, (bx, bz) in BIG.items():
        a = act[w]
        a.walk(GROW + 1.0, GROW + 2.4, bx, bz)
        a.face(GROW + 2.45, 0.0)
        a.express(GROW + 1.0, DUR, happy=1.0, mouth=0.8, sad=0.0)
        a.look(GROW + 0.2, GROW + 1.8, y=0.9)
    for j, w in enumerate(BIG):
        act[w].hop(GROW + 2.8 + 0.2 * j, height=0.4, dur=0.4)
    # 28-37: snug under the big umbrella; they sway while it rains
    for j, w in enumerate(BIG):
        act[w].add(lambda t, j=j: {'tilt': 0.07 * math.sin((t - 28.0) * 2.8 + j)} if 28.0 < t < 36.6 else {})
    nubi.to(31.0, 33.0, x=0.6, z=-1.0, fly=2.2)
    nubi.to(34.0, 36.0, x=2.6, z=-3.4, fly=3.2)
    V.hearts(s, 32.0, 0.6, -0.4, n=4, seed=5, y=3.4, dur=3.0)
    # 37.2: the sun comes out; Lola closes the umbrella
    for w in BIG:
        act[w].look(SUN, CLOSE + 0.6, y=0.9)
    lola.to(CLOSE - 0.3, CLOSE, armL=0, armR=0)
    # 42-48: puddle jumping!
    order = ['tito', 'pio', 'avellana', 'lola', 'wini']
    for k, w in enumerate(order):
        a = act[w]
        px, pz = PUDDLES[k % 4]
        t = JUMP[k]
        a.walk(t - 1.4, t - 0.15, px - 0.1, pz - 0.1, speed=4.0)
        a.hop(t, height=0.6, dur=0.45)
        V.splash(s, t + 0.45, px, pz, n=8, seed=10 + k, scale=0.8)
    # 50-62: dance
    V.confetti(s, 50.0, 0.0, 0.6, y=3.2, n=10, seed=8)
    for j, (w, a) in enumerate(act.items()):
        a.dance(50.4, DUR, bpm=112, style=j % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.2, 1.6, 4.6), (0.2, 1.6, -0.4), 64)
        c(ARR['pio'] - 0.4, (0.6, 1.6, 4.6), (0.5, 1.4, -0.2), 64)
        c(WINI0 + 0.8, (-0.6, 1.7, 5.4), (-0.4, 1.4, -0.2), 66)
        c(GROW - 0.2, (0.4, 2.2, 7.4), (0.4, 2.0, -0.3), 72)
        c(28.0, (0.5, 1.7, 5.6), (0.5, 1.6, -0.3), 68)
        c(SUN, (0.4, 2.0, 7.0), (0.4, 1.8, -0.3), 72)
        c(JUMP[0] - 0.6, (-1.0, 1.5, 5.0), (-0.6, 0.8, 0.8), 66)
        c(JUMP[3] - 0.6, (1.6, 1.5, 5.0), (1.2, 0.8, 0.8), 66)
        c(50.0, (0.0, 1.8, 7.6), (0.0, 1.3, 0.2), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 1.8, 7.0), (0.2, 1.4, -0.4), 50), None),
        (OPEN - 0.6, 'cut', ((0.4, 1.6, 4.6), (0.3, 1.5, -0.3), 50), None),
        (ARR['pio'] - 1.0, 'cut', ((0.4, 1.7, 5.6), (0.3, 1.3, -0.3), 50), None),
        (WINI0 + 0.4, 'cut', ((-0.6, 1.7, 6.0), (-0.6, 1.3, -0.2), 50), None),
        (GROW - 0.2, 'cut', ((0.4, 2.2, 8.0), (0.4, 1.9, -0.3), 50), None),
        (28.0, 'cut', ((0.5, 1.6, 5.6), (0.5, 1.5, -0.3), 50), None),
        (SUN, 'cut', ((0.4, 2.0, 7.6), (0.4, 1.7, -0.3), 50), None),
        (JUMP[0] - 0.8, 'cut', ((0.0, 1.8, 6.8), (0.0, 0.8, 0.6), 50), None),
        (50.0, 'cut', ((0.0, 2.0, 8.0), (0.0, 1.2, 0.2), 50), None),
        (50.1, 'move', ((0.0, 1.8, 7.0), (0.0, 1.2, 0.2), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, RAIN0, gain=0.55, seed=371)
    for k in range(int((RAIN1 - RAIN0) / 0.16)):
        m.put(RAIN0 + 0.16 * k, sfx.pop(0.012 + 0.01 * (k % 3)))
    m.put(OPEN, sfx.whoosh(0.3, 0.07))
    m.put(OPEN + 0.1, sfx.pop(0.16))
    m.put(OPEN + 0.4, sfx.voice('lola', 'happy', 3, seed=1))
    sfx.music_calm(m, OPEN + 0.8, GROW - 0.6, gain=0.35, seed=372)
    for k, (w, t) in enumerate(ARR.items()):
        m.put(t - 1.4, sfx.voice(w, 'sad', 2, amp=0.12, seed=10 + k))
        m.put(t + 1.4, sfx.bell(523.25 * 2 ** ([2, 4, 5][k] / 12), 0.6, 0.08))
        m.put(t + 1.6, sfx.voice(w, 'laugh', 3, amp=0.12, seed=20 + k))
    m.put(OPEN + 0.3, sfx.bell(523.25, 0.6, 0.08))
    m.put(WINI0 + 0.5, sfx.voice('wini', 'sad', 3, seed=30))
    m.put(BUMP, sfx.boing(0.16))
    m.put(BUMP + 0.3, sfx.voice('wini', 'gasp', 2, seed=31))
    m.put(GROW - 0.4, sfx.sweep(300, 1200, 1.6, 0.06))
    m.put(GROW + 0.2, sfx.sparkle(0.12))
    m.put(GROW + 1.6, sfx.tada(0.15))
    m.put(GROW + 2.8, sfx.bell(783.99, 0.8, 0.09))
    sfx.music(m, GROW + 2.0, SUN, bpm=96, mood='happy', seed=373, gain=0.4, drums=False)
    m.put(SUN, sfx.sparkle(0.1))
    m.put(CLOSE, sfx.whoosh(0.3, 0.06))
    for k, t in enumerate(JUMP):
        m.put(t + 0.45, sfx.pop(0.14))
        m.put(t + 0.5, sfx.voice(['tito', 'pio', 'avellana', 'lola', 'wini'][k], 'laugh', 3, amp=0.12, seed=40 + k))
    sfx.music_calm(m, SUN + 0.6, 50.0, gain=0.4, seed=374)
    m.put(50.0, sfx.tada(0.16))
    sfx.music(m, 50.2, DUR, bpm=112, mood='happy', seed=375, gain=0.55, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stpa_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
