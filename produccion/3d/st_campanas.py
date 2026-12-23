"""Cuento: Las campanitas — cinco campanitas de colores cuelgan de una guirnalda; cada amigo toca la suya:
do, re, mi, fa, sol. Dino no tiene... el Abuelo Musgo le trae una campana grande, y tocan todos juntos. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Las campanitas'
HOOK = ['¡Din, don,', 'din, don!']
END = '¡Din, don, dan!'
BXS = [-3.6, -2.1, -0.6, 0.9, 2.4]
BZ = 0.0
PL, PR = -4.8, 3.6                          # garland posts (small pines)
BS = 1.25                                   # bell scale
BCOL = [(1.0, 0.25, 0.25), (1.0, 0.85, 0.15), (0.3, 0.8, 0.35), (0.3, 0.5, 1.0), (1.0, 0.5, 0.8)]
NOTES = ['do', 're', 'mi', 'fa', 'sol']
FREQ = [523.25, 587.33, 659.25, 698.46, 783.99]
WHO = ['lola', 'pio', 'wini', 'tito', 'avellana']
SOLO = [4.6, 7.6, 10.6, 13.6, 16.6]
RUN = [19.6 + 0.45 * k for k in range(5)] + [19.6 + 0.45 * (5 + k) for k in range(4)]
RUNI = [0, 1, 2, 3, 4, 3, 2, 1, 0]
DINO0 = 24.4
MUSGO0 = 29.0
MU = (5.0, 0.9)                             # where the Abuelo stops, big bell on his shell
BIGRING = 35.6
MEL0 = 38.4
MEL = [(0.0, 0), (0.5, 2), (1.0, 4), (1.5, 2), (2.0, 0), (2.5, 2), (3.0, 4), (3.5, 4), (4.0, 'B'),
       (4.5, 3), (5.0, 2), (5.5, 1), (6.0, 0), (6.5, 1), (7.0, 2), (7.5, 0), (8.0, 'B'),
       (8.5, 4), (9.0, 3), (9.5, 2), (10.0, 1), (10.5, 0), (11.0, 'B')]
HOME = {k: (BXS[i] + (0.38 if i == 0 else 0.0), 0.55) for i, k in enumerate(WHO)}


def garland(x):
    yl = tl.ground_h(PL, BZ) + 3.05
    yr = tl.ground_h(PR, BZ) + 3.05
    u = (x - PL) / (PR - PL)
    return yl + (yr - yl) * u - 0.3 * math.sin(math.pi * u)


def bell_y(i):
    return garland(BXS[i]) - 0.74 * BS


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(SOLO):
        out.append((t + 0.3, t + 2.2, [str(k + 1), NOTES[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def hits_for(i):
    hs = [SOLO[i] + 0.3]
    hs += [RUN[j] + 0.25 for j, b in enumerate(RUNI) if b == i]
    hs += [MEL0 + dt + 0.2 for dt, b in MEL if b == i]
    return hs


def swing(t, hs, amp=0.45):
    v = 0.0
    for h in hs:
        if t > h:
            u = t - h
            if u < 3.0:
                v += amp * math.exp(-u * 2.2) * math.sin(u * 9.0)
    return v


def build(aspect='h'):
    s = V.scene('night', aspect)
    V.meadow(s, variant=0, flowers=False, house=True)
    s.prop('pine', x=-1.2, z=-4.2, scale=1.6, col=(0.12, 0.5, 0.25))
    for x in (PL, PR):
        s.prop('pine', x=x, z=BZ - 0.2, scale=1.22, col=(0.14, 0.55, 0.28))
    for k in range(26):
        u = k / 25.0
        x = PL + (PR - PL) * u
        s.prop('dot', x=x, z=BZ, y=garland(x), scale=2.2)
    for k in range(4):                              # little lights on the garland
        x = (BXS[k] + BXS[k + 1]) / 2
        s.prop('ball', x=x, z=BZ + 0.05, y=garland(x) - 0.12, scale=0.28,
               col=[(1, 0.3, 0.3), (1, 0.9, 0.2), (0.4, 0.9, 1.0)][k % 3], p2=1.0)
    bells = []
    for i, x in enumerate(BXS):
        b = s.prop('bell', x=x, z=BZ, y=bell_y(i), scale=BS, col=BCOL[i])
        hs = hits_for(i)
        b.add(lambda t, hs=hs: {'p1': swing(t, hs)})
        bells.append(b)
    big = s.prop('bell', x=MU[0], z=MU[1], y=1.0, scale=1.45, col=(1.0, 0.8, 0.25))
    big.base['visible'] = 0.0
    big.set(MUSGO0, visible=1.0)
    bighits = [BIGRING + 0.3] + [MEL0 + dt + 0.2 for dt, b in MEL if b == 'B']
    big.dyn = True
    gorig = big.state

    def gst(t):                                    # rides on the Abuelo's shell
        s0 = gorig(t)
        m = musgo.state(t)
        s0['x'], s0['z'] = m['x'] - 0.12, m['z']
        s0['y'] = tl.ground_h(m['x'], m['z']) + 1.3 * m['scale'] + 0.02 * math.sin(t * 9) * (t < 32.8)
        s0['p1'] = swing(t, bighits, 0.3)
        return s0
    big.state = gst

    act = {k: s.actor(k, x=HOME[k][0], z=HOME[k][1], rot=0.0, scale=0.95 if k in ('lola', 'avellana') else 1.0) for k in WHO}
    dino = s.actor('dino', x=7.0, z=1.6, rot=-1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(DINO0, visible=1.0)
    musgo = s.actor('musgo', x=8.6, z=1.2, rot=-1.3, scale=0.95)
    musgo.base['visible'] = 0.0
    musgo.set(MUSGO0, visible=1.0)

    # note props rising from the bells
    nk = 0
    for i in range(5):
        for h in hits_for(i)[:1]:
            n = s.prop('note', x=BXS[i] + 0.3, z=BZ + 0.3, y=bell_y(i) + 0.5, scale=0.5, col=BCOL[i])
            n.base['visible'] = 0.0
            n.set(h, visible=1.0)
            n.set(h + 1.6, visible=0.0)
            n.add(lambda t, h=h, k=nk: {'y': 0.8 * max(0.0, t - h), 'x': 0.2 * math.sin((t - h) * 4 + k)})
            nk += 1

    # 0-4: look at the bells
    for k, a in act.items():
        a.look(0.4, 4.0, y=1.0)
        a.express(0.4, 4.2, happy=1.0, mouth=0.6)
    # 4-19: each one rings its bell: do, re, mi, fa, sol
    for i, k in enumerate(WHO):
        a = act[k]
        t = SOLO[i]
        a.hop(t, height=0.55, dur=0.5)
        a.to(t, t + 0.2, armL=120, armR=120)
        a.to(t + 0.5, t + 0.7, armL=-40, armR=-40)
        a.express(t + 0.3, t + 2.2, happy=1.0, mouth=0.9)
        for k2, b in act.items():
            if b is not a:
                b.look(t - 0.2, t + 1.8, x=max(-1.0, min(1.0, (BXS[i] - HOME[k2][0]) * 0.5)), y=0.5)
    # 19.6-24: a quick run up and down
    for j, i in enumerate(RUNI):
        act[WHO[i]].hop(RUN[j], height=0.45, dur=0.4)
    for k, a in act.items():
        a.express(19.4, 24.0, happy=1.0, mouth=0.8)
    # 24.4: Dino arrives... there's no bell for him
    dino.walk(DINO0, DINO0 + 2.2, 3.7, 1.3)
    dino.face(DINO0 + 2.3, -0.5)
    dino.look(DINO0 + 2.4, 28.0, x=-0.8, y=0.5)
    dino.express(DINO0, DINO0 + 2.4, happy=1.0, mouth=0.7)
    dino.express(DINO0 + 2.6, BIGRING - 0.6, sad=1.0, mouth=0.3)
    for k, a in act.items():
        a.look(DINO0 + 0.6, 28.2, x=0.8)
        a.express(DINO0 + 2.6, MUSGO0 + 1.0, sad=0.5, mouth=0.3)
    # 29: the Abuelo Musgo brings a big golden bell
    musgo.walk(MUSGO0, 32.8, MU[0], MU[1], speed=3.0)
    musgo.face(32.9, -0.35)
    musgo.express(MUSGO0, DUR, happy=1.0, mouth=0.5)
    for k, a in act.items():
        a.look(MUSGO0 + 0.4, 34.0, x=0.9)
        a.express(MUSGO0 + 1.0, DUR, happy=1.0, mouth=0.7)
    dino.look(MUSGO0 + 0.4, 34.0, x=0.7)
    dino.walk(33.6, 34.8, MU[0] - 1.45, MU[1] + 0.35)
    dino.face(34.85, 0.3)
    dino.hop(BIGRING - 0.1, height=0.5, dur=0.45)
    dino.express(BIGRING, DUR, happy=1.0, mouth=0.9)
    # 38.4-50: the bell song, all together
    for dt, b in MEL:
        if b == 'B':
            dino.hop(MEL0 + dt - 0.1, height=0.4, dur=0.35)
        else:
            act[WHO[b]].hop(MEL0 + dt - 0.1, height=0.4, dur=0.35)
    musgo.add(lambda t: {'tilt': 0.08 * math.sin((t - MEL0) * math.pi * 2)} if MEL0 < t < MEL0 + 11.5 else {})
    # 50-62: celebrate
    V.confetti(s, 50.2, -0.6, 1.2, y=3.0, n=10, seed=5)
    V.hearts(s, 50.6, 1.0, 1.2, n=3, seed=6, y=2.0, dur=3.0)
    for j, (k, a) in enumerate(act.items()):
        a.dance(51.0, DUR, bpm=116, style=j % 3)
    dino.dance(51.0, DUR, bpm=116, style=2)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        L3 = ((-2.1, 1.8, 5.6), (-2.1, 1.3, 0.3), 66)
        R3 = ((1.65, 1.8, 5.6), (1.65, 1.3, 0.3), 66)
        DM = ((4.3, 1.5, 5.6), (4.3, 1.5, 0.8), 64)
        WIDE = ((0.7, 1.6, 11.0), (0.7, 1.3, 0.0), 74)
        c(0.0, (-0.6, 1.5, 8.6), (-0.6, 1.2, 0.0), 74)
        for i, t in enumerate(SOLO):
            c(t - 0.4, (BXS[i], 2.0, 4.8), (BXS[i], 1.5, 0.3), 62)
        A = ((-3.6, 1.8, 5.0), (-3.6, 1.4, 0.3), 64)
        B = ((2.4, 1.8, 5.0), (2.4, 1.4, 0.3), 64)
        c(19.4, *A)
        sh.append((19.5, 'move', B, B, 21.6))
        sh.append((21.7, 'move', A, A, 23.8))
        c(DINO0 + 1.0, (3.2, 1.5, 5.2), (3.6, 1.3, 0.6), 64)
        c(MUSGO0 + 1.4, (4.8, 1.5, 6.4), (4.8, 1.4, 0.8), 66)
        c(33.0, *DM)
        c(MEL0 - 0.3, *L3)
        c(40.6, *R3)
        c(42.0, *DM)
        c(43.6, *L3)
        c(45.9, *DM)
        c(47.6, *R3)
        c(49.0, *DM)
        c(50.0, *L3)
        c(52.5, (2.9, 1.7, 6.0), (2.9, 1.3, 0.4), 68)
        c(55.0, *R3)
        c(57.5, *DM)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((-0.6, 1.8, 8.4), (-0.6, 1.6, 0.0), 50), None),
        (SOLO[0] - 0.4, 'cut', ((-2.85, 1.8, 5.2), (-2.85, 1.4, 0.3), 50), None),
        (SOLO[2] - 0.4, 'cut', ((-0.6, 1.8, 5.0), (-0.6, 1.4, 0.3), 50), None),
        (SOLO[3] - 0.4, 'cut', ((1.65, 1.8, 5.2), (1.65, 1.4, 0.3), 50), None),
        (19.4, 'cut', ((-0.6, 1.8, 8.4), (-0.6, 1.6, 0.0), 50), None),
        (DINO0 + 1.0, 'cut', ((2.6, 1.5, 6.0), (3.2, 1.4, 0.6), 50), None),
        (MUSGO0 + 1.4, 'cut', ((4.0, 1.6, 7.0), (4.4, 1.4, 0.8), 50), None),
        (MEL0 - 0.6, 'cut', ((0.1, 1.8, 9.6), (0.1, 1.6, 0.0), 50), None),
        (44.0, 'cut', ((3.8, 1.6, 6.2), (4.1, 1.5, 0.8), 50), None),
        (49.6, 'cut', ((0.1, 1.9, 9.6), (0.1, 1.7, 0.0), 50), None),
        (49.7, 'move', ((0.1, 1.7, 8.6), (0.1, 1.7, 0.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 4.2, gain=0.6, seed=281)
    m.put(0.6, sfx.sparkle(0.08))
    for i, t in enumerate(SOLO):
        m.put(t + 0.3, sfx.bell(FREQ[i], 1.6, 0.14))
        m.put(t + 0.6, sfx.voice(WHO[i], 'happy', 2, amp=0.1, seed=i))
    for j, i in enumerate(RUNI):
        m.put(RUN[j] + 0.25, sfx.bell(FREQ[i], 1.0, 0.11))
    m.put(24.2, sfx.voice('wini', 'laugh', 4, seed=10))
    sfx.music_calm(m, DINO0, MEL0 - 0.6, gain=0.6, seed=282)
    m.put(DINO0 + 0.4, sfx.voice('dino', 'happy', 3, seed=11))
    m.put(DINO0 + 3.0, sfx.voice('dino', 'sad', 3, amp=0.13, seed=12))
    m.put(MUSGO0 + 0.6, sfx.voice('musgo', 'happy', 3, seed=13))
    m.put(33.2, sfx.sparkle(0.1))
    m.put(BIGRING + 0.3, sfx.bell(261.63, 2.4, 0.2))
    m.put(BIGRING + 0.6, sfx.voice('dino', 'laugh', 4, seed=14))
    for dt, b in MEL:
        if b == 'B':
            m.put(MEL0 + dt + 0.2, sfx.bell(261.63, 1.8, 0.16))
        else:
            m.put(MEL0 + dt + 0.2, sfx.bell(FREQ[b], 1.0, 0.12))
    for k in range(int(11.5 / 0.5)):
        m.put(MEL0 + k * 0.5, sfx.shaker(0.03))
    m.put(50.2, sfx.tada(0.16))
    sfx.music(m, 50.4, DUR, bpm=116, mood='happy', seed=283, gain=0.55, drums=True)
    m.put(50.6, sfx.voice('lola', 'laugh', 4, seed=15)); m.put(50.9, sfx.voice('pio', 'laugh', 4, seed=16))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stca_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
