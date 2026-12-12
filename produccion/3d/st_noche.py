"""Cuento: Buenas noches, valle — atardece, todos bostezan, Chispa ilumina el camino a casa y se duermen.
Tranquilo, para el final del video largo. ~66 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 66.0
TITLE = 'Buenas noches, valle'


def lerp_env(a, b, u):
    out = {}
    for k in a:
        if isinstance(a[k], tuple):
            out[k] = tuple(x + (y - x) * u for x, y in zip(a[k], b[k]))
        elif k == 'ground':
            out[k] = a[k]
        else:
            out[k] = a[k] + (b[k] - a[k]) * u
    return out


def build(aspect='h'):
    s = V.scene('sunset', aspect)
    # sunset -> night in steps (each step re-renders the background once)
    for k in range(1, 9):
        u = k / 8
        s.envs.append((10.0 + k * 1.2, lerp_env(tl.ENVS['sunset'], tl.ENVS['night'], u)))
    V.meadow(s, variant=0, clouds=False)
    moon = s.prop('moon', x=-6.0, z=-28.0, y=4.0, scale=1.6)
    moon.to(10.0, 22.0, y=10.0)
    for (x, z, sc) in [(-3.0, 1.4, 1.0), (3.0, 1.6, 1.0)]:
        s.prop('mushroom', x=x, z=z, scale=sc, col=(0.95, 0.3, 0.3))

    wini = s.actor('wini', x=-1.8, z=0.6, rot=0.4)
    lola = s.actor('lola', x=0.2, z=0.9, rot=0.0)
    pio = s.actor('pio', x=1.9, z=0.6, rot=-0.4)
    chispa = s.actor('chispa', x=-5.0, z=-1.0, fly=1.4)
    chispa.base['visible'] = 0.0
    chispa.set(14.5, visible=1.0)

    # --- 0-10: yawns
    def yawn(a, t0):
        a.express(t0, t0 + 1.6, fade=0.4, mouth=1.0, blink=0.8)
        a.add(lambda t, t0=t0: {'sy': 0.1 * math.sin(min(1, max(0, (t - t0) / 1.6)) * math.pi), 'armL': 60 * math.sin(min(1, max(0, (t - t0) / 1.6)) * math.pi),
                                'armR': 60 * math.sin(min(1, max(0, (t - t0) / 1.6)) * math.pi)} if t0 < t < t0 + 1.6 else {})
    for a in (wini, lola, pio):
        a.express(0.0, 9.0, happy=0.6, mouth=0.3)
    yawn(wini, 2.0)
    yawn(lola, 4.2)
    yawn(pio, 6.0)
    pio.add(lambda t: {'tilt': 0.25 * math.sin(min(1, (t - 8.0) / 0.8) * math.pi / 2) - (0.25 if t > 9.0 else 0) * min(1, (t - 9.0) / 0.2)} if 8.0 < t < 9.4 else {})
    pio.express(8.0, 9.0, blink=1.0)
    pio.hop(9.2, height=0.3, dur=0.3)
    pio.express(9.2, 10.4, mouth=0.8)
    # --- 10-14: night falls; they look around (dark)
    for a in (wini, lola, pio):
        a.look(11.0, 14.0, x=-0.4, y=0.2)
        a.express(11.0, 14.0, sad=0.4)
    # --- 14-22: Chispa arrives glowing
    chispa.to(14.5, 17.0, x=-0.2, z=1.6, fly=1.5)
    chispa.express(17.0, 19.0, happy=1.0, mouth=0.5)
    for a in (wini, lola, pio):
        a.look(15.0, 17.0, x=-0.6, y=0.3)
        a.express(16.5, 20.0, happy=1.0, mouth=0.6)
    wini.wave(17.4, 19.2, 'L')
    # --- 22-40: follow Chispa home (to the pumpkin house at (3.8, -3.8))
    path = [(1.0, 0.0), (2.0, -1.4), (3.0, -2.4)]
    chispa.to(21.0, 24.0, x=path[0][0], z=path[0][1] + 0.8)
    chispa.to(24.0, 28.0, x=path[1][0], z=path[1][1] + 0.6)
    chispa.to(28.0, 32.0, x=path[2][0], z=path[2][1] + 0.6)
    for k, a in enumerate((wini, lola, pio)):
        d = 0.6 + 0.6 * k
        a.walk(22.0 + d, 26.0 + d, path[0][0] - 1.0 - 0.8 * k, path[0][1] + 0.4 + 0.3 * k, speed=7)
        a.walk(26.2 + d, 30.2 + d, path[1][0] - 0.9 - 0.7 * k, path[1][1] + 0.5 + 0.3 * k, speed=7)
        a.walk(30.4 + d, 34.0 + d, path[2][0] - 0.8 - 0.8 * k, path[2][1] + 0.6 + 0.3 * k, speed=7)
    # --- 36-58: settle down to sleep under the stars
    for a, (x, z, r) in ((wini, (1.4, -1.1, 0.15)), (lola, (2.6, -0.7, 0.0)), (pio, (3.7, -1.1, -0.15))):
        a.walk(36.0, 38.0, x, z, speed=6)
        a.face(38.2, r, dur=0.6)
    chispa.to(36.0, 39.0, x=2.6, z=-0.3, fly=2.2)
    for k, a in enumerate((pio, lola, wini)):
        t0 = 41.0 + 2.2 * k
        yawn(a, t0)
        a.sleep(t0 + 1.4, DUR + 1)
        a.to(t0 + 1.4, t0 + 2.4, armL=-50 if a.kind != 'wini' else -30, armR=-50 if a.kind != 'wini' else -30)
    chispa.express(48.0, DUR, happy=1.0, mouth=0.2)
    chispa.to(50.0, 56.0, fly=2.0, z=-0.9, x=2.6)
    # Chispa's glow dims slowly
    chispa.add(lambda t: {'ex2': -0.5 * min(1.0, max(0.0, (t - 54.0) / 6.0))})
    chispa.sleep(58.0, DUR + 1)

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.0, 6.8), (0.0, 1.2, 0.4), 46), ((0.0, 2.0, 7.4), (0.0, 1.3, 0.4), 58)),
        (14.0, 'cut', ((-1.4, 2.0, 6.0), (-0.8, 1.5, 0.6), 46), ((-0.8, 2.0, 6.4), (-0.6, 1.5, 0.6), 58)),
        (21.0, 'cut', ((-1.0, 3.2, 8.0), (1.2, 1.0, -1.2), 48), ((-0.4, 3.0, 7.6), (1.0, 1.0, -1.0), 60)),
        (36.0, 'cut', ((2.4, 2.4, 4.6), (2.5, 1.0, -1.0), 46), ((2.5, 2.4, 5.0), (2.5, 1.1, -1.0), 58)),
        (50.0, 'cut', ((2.5, 3.4, 6.4), (2.6, 1.0, -1.2), 46), ((2.5, 3.4, 6.8), (2.6, 1.1, -1.2), 58)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, DUR, gain=1.0, seed=11)
    for t0, kind in ((2.0, 'wini'), (4.2, 'lola'), (6.0, 'pio')):
        m.put(t0, sfx.sweep(sfx.VOICE[kind] * 1.1, sfx.VOICE[kind] * 0.6, 1.2, 0.08, decay=1.2))
    m.put(9.2, sfx.voice('pio', 'gasp', 1, seed=1))
    m.put(14.6, sfx.sparkle(0.1)); m.put(17.0, sfx.voice('chispa', 'happy', 3, seed=2))
    m.put(17.5, sfx.voice('wini', 'happy', 3, seed=3))
    for k in range(40):
        m.put(22.6 + k * 0.32, sfx.step(0.035))
    for t0, kind in ((41.0, 'pio'), (43.2, 'lola'), (45.4, 'wini')):
        m.put(t0, sfx.sweep(sfx.VOICE[kind] * 1.1, sfx.VOICE[kind] * 0.6, 1.2, 0.07, decay=1.2))
    for k in range(5):
        m.put(50 + k * 3.0, sfx.bell(sfx.hz(['E6', 'G6', 'C7', 'G6', 'E6'][k]), 2.0, 0.04))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stz_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
