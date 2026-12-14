"""Cuento: Chispa enciende las estrellas — de noche no hay estrellas grandes; Chispa vuela y prende 10,
contamos del 1 al 10 y forman un corazón en el cielo. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

N = 10
T0, STEP = 8.0, 3.2
DUR = T0 + N * STEP + 22.0 - 0.0
DUR = 62.0
TITLE = 'Chispa enciende las estrellas'
HOOK = ['¿Dónde están', 'las estrellas?']
END = '¡10 estrellas!'
NUMS = ['uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez']
SKY = (0.0, 6.4, -5.0)


def heart_pts():
    pts = []
    for k in range(N):
        t = math.pi + 2 * math.pi * k / N      # start at the bottom tip and go around
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((SKY[0] + 0.15 * x, SKY[1] + 0.15 * y, SKY[2]))
    return pts


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k in range(N):
        t = T0 + k * STEP
        out.append((t + 0.1, t + STEP - 0.3, [str(k + 1), NUMS[k]]))
    out.append((T0 + N * STEP + 0.5, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('night', aspect)
    V.meadow(s, variant=0, clouds=False, flowers=True)
    wini = s.actor('wini', x=-1.1, z=1.3, rot=0.2)
    pio = s.actor('pio', x=0.8, z=1.6, rot=-0.2)
    chispa = s.actor('chispa', x=-4.5, z=1.0, fly=1.2)
    chispa.base['visible'] = 0.0
    chispa.set(3.0, visible=1.0)
    pts = heart_pts()
    for k, (x, y, z) in enumerate(pts):
        st = s.prop('star', x=x, z=z, y=y, scale=0.9, col=(1.0, 0.88, 0.35), p2=0.4)
        t = T0 + k * STEP
        st.base['visible'] = 0.0
        st.set(t, visible=1.0)
        st.add(lambda tt, t=t, k=k: {'scale': -0.85 * max(0.0, 1 - (tt - t) / 0.35), 'p1': 0.4 * math.sin(tt * 1.5 + k),
                                     'p2': 0.5 * max(0.0, 1 - (tt - t) / 0.8) + (0.25 * (0.5 + 0.5 * math.sin(tt * 3 + k)) if tt > T0 + N * STEP else 0)})
    # 0-3: no stars; Wini looks up, sad
    for a in (wini, pio):
        a.look(0.0, 3.0, y=0.9)
        a.express(0.8, 3.2, sad=1.0)
    # 3-8: Chispa arrives
    chispa.to(3.0, 5.6, x=-0.2, z=1.9, fly=1.4)
    chispa.express(5.0, 7.5, happy=1.0, mouth=0.6)
    for a in (wini, pio):
        a.look(3.2, 5.6, x=-0.6, y=0.3)
        a.express(5.4, 7.6, happy=1.0, mouth=0.6)
    wini.wave(5.6, 7.2, 'L')
    # 8-40: Chispa flies to each spot and a star pops
    for k, (x, y, z) in enumerate(pts):
        t = T0 + k * STEP
        chispa.to(t - 1.6, t - 0.1, x=x, z=z + 0.6, fly=y - 1.35)
        a = wini if k % 2 == 0 else pio
        a.hop(t + 0.15, height=0.45, dur=0.4)
        a.express(t, t + 1.4, happy=1.0, mouth=0.8)
    for a in (wini, pio):
        a.look(8.0, 41.0, y=0.9)
    # 40-62: the heart shines; Chispa comes back; everyone happy
    tend = T0 + N * STEP
    chispa.to(tend + 0.5, tend + 3.0, x=0.0, z=2.0, fly=1.8)
    chispa.express(tend + 2.5, DUR, happy=1.0, mouth=0.5)
    for k, a in enumerate((wini, pio)):
        a.jump_joy(tend + 0.4 + 0.2 * k, height=0.7)
        a.express(tend + 1.0, DUR, happy=1.0, mouth=0.6)
        a.look(tend + 1.0, tend + 6.0, y=0.9)
    wini.to(tend + 6.0, tend + 7.0, x=-0.5, z=1.7)
    pio.to(tend + 6.0, tend + 7.0, x=0.5, z=1.8)
    wini.face(tend + 7.0, 0.0)
    pio.face(tend + 7.0, 0.0)
    wini.wave(tend + 10.0, DUR, 'L')
    pio.wave(tend + 10.2, DUR, 'R')

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.3, 7.4), (0.0, 3.7, -2.0), 58), ((0.0, 1.2, 8.4), (0.0, 4.2, -2.0), 76)),
        (tend + 6.0, 'cut', ((0.0, 1.6, 8.0), (0.0, 3.4, -1.0), 56), ((0.0, 1.5, 9.0), (0.0, 3.8, -1.0), 74)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, DUR, gain=0.9, seed=121)
    m.put(1.0, sfx.voice('wini', 'sad', 3, seed=1))
    m.put(3.2, sfx.sparkle(0.1)); m.put(5.4, sfx.voice('chispa', 'happy', 3, seed=2))
    scale = ['C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C6', 'D6', 'E6']
    for k in range(N):
        t = T0 + k * STEP
        m.put(t - 1.4, sfx.sweep(900, 1400, 0.9, 0.04, decay=2))
        m.put(t, sfx.pop(0.3))
        m.put(t + 0.05, sfx.bell(sfx.hz(scale[k]), 1.6, 0.12))
        m.put(t + 0.3, sfx.voice('wini' if k % 2 == 0 else 'pio', 'happy', 2, seed=10 + k))
    tend = T0 + N * STEP
    m.put(tend + 0.3, sfx.tada(0.15)); m.put(tend + 0.4, sfx.sparkle(0.16))
    for k in range(5):
        m.put(tend + 2.0 + 2.5 * k, sfx.bell(sfx.hz(['E6', 'G6', 'C7', 'G6', 'E6'][k]), 2.0, 0.05))
    m.put(tend + 10.0, sfx.voice('wini', 'happy', 3, seed=30)); m.put(tend + 10.4, sfx.voice('pio', 'happy', 3, seed=31))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stst_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
