"""Juego: ¡Contamos globos! — aparecen 10 globos uno por uno, contamos del 1 al 10 y salen volando. ~46 s."""
import math
import sys
import tl
import sfx
import valley as V

N = 10
T0 = 4.0
STEP = 3.0
DUR = T0 + N * STEP + 6.0
TITLE = '¡Contamos globos!'
NUMS = ['uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez']
COLS = [(1, .35, .4), (1, .6, .2), (1, .85, .2), (.45, .85, .4), (.35, .65, 1), (.65, .45, .95), (1, .45, .7),
        (.3, .8, .8), (1, .7, .3), (.6, .9, .3)]


def overlays():
    out = [(0.4, T0 - 0.3, ['¡Contamos', 'globos!'])]
    for k in range(N):
        t = T0 + k * STEP
        out.append((t + 0.1, t + STEP - 0.3, [f'{k + 1}', NUMS[k]]))
    return out


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True)
    pio = s.actor('pio', x=-3.7, z=1.3, rot=0.5)
    lola = s.actor('lola', x=3.7, z=1.3, rot=-0.5)
    xs = [-2.7 + 0.6 * k for k in range(N)]
    for k in range(N):
        t = T0 + k * STEP
        b = s.prop('balloon', x=xs[k], z=-0.2 - 0.35 * (k % 2), scale=1.0, col=COLS[k])
        b.base['visible'] = 0.0
        b.set(t, visible=1.0)
        b.add(lambda tt, t=t, k=k: {'scale': -0.8 * max(0.0, 1 - (tt - t) / 0.3) if tt < t + 0.3 else 0.0,
                                    'p1': 0.35 * math.sin(tt * 1.6 + k),
                                    'y': max(0.0, tt - (T0 + N * STEP + 0.8)) ** 2 * 1.4})
    for k in range(N):
        t = T0 + k * STEP
        a = pio if k % 2 == 0 else lola
        a.hop(t + 0.3, height=0.45, dur=0.4)
        a.express(t + 0.2, t + 1.2, happy=1.0, mouth=0.8)
        for b in (pio, lola):
            b.look(t, t + 2.0, x=(xs[k] - b.value(t, 'x')) * 0.18, y=0.7)
    tend = T0 + N * STEP
    pio.jump_joy(tend + 0.2)
    lola.jump_joy(tend + 0.35)
    for a in (pio, lola):
        a.look(tend + 0.8, DUR, y=0.9)
        a.express(tend + 0.8, DUR, happy=1.0, mouth=0.7)
    pio.wave(tend + 2.5, DUR, 'L')
    lola.wave(tend + 2.6, DUR, 'R')
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.3, 8.0), (0.0, 1.8, -0.2), 44), ((0.0, 2.3, 10.5), (0.0, 1.9, -0.2), 60)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, DUR, bpm=112, mood='happy', seed=61, gain=0.4, drums=True, melody=False)
    scale = ['C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C6', 'D6', 'E6']
    for k in range(N):
        t = T0 + k * STEP
        m.put(t, sfx.pop(0.3))
        m.put(t + 0.05, sfx.bell(sfx.hz(scale[k]), 1.4, 0.12))
        m.put(t + 0.35, sfx.voice('pio' if k % 2 == 0 else 'lola', 'happy', 2, seed=k))
    tend = T0 + N * STEP
    m.put(tend + 0.2, sfx.tada(0.16))
    m.put(tend + 0.8, sfx.sweep(300, 1200, 2.0, 0.1, decay=0.6))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stk_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
