"""Cuento: Las burbujas de Tito — Tito sopla burbujas; Pío y Lola las revientan saltando; una burbuja gigante
se lleva a Pío por el aire, Chispa la pincha y Lola lo atrapa. ~62 s."""
import math
import random
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Las burbujas de Tito'
HOOK = ['¡Burbujas!']
END = '¡Burbujas para todos!'
TX, TZ = -1.6, 0.4          # Tito
PX, PZ = 0.6, 0.9           # Pío
BIG0, BIG1 = 20.0, 36.0     # giant bubble carries Pío


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=2, flowers=True)
    tito = s.actor('tito', x=TX, z=TZ, rot=0.6)
    pio = s.actor('pio', x=PX, z=PZ, rot=-0.3)
    lola = s.actor('lola', x=2.0, z=0.2, rot=-0.5)
    chispa = s.actor('chispa', x=5.0, z=-1.0, fly=3.0)
    for a, t in ((pio, 5.5), (lola, 5.5)):
        a.base['visible'] = 0.0
        a.set(t, visible=1.0)
    chispa.base['visible'] = 0.0
    chispa.set(30.0, visible=1.0)
    gx, gz = TX + 0.75, TZ + 0.55            # mouth (approx, world)
    gy = tl.ground_h(TX, TZ) + 0.7
    # 0-3: one bubble grows and pops in Tito's face
    hb = s.prop('bubble', x=gx, z=gz, y=gy - 0.25, scale=0.2)
    hb.add(lambda t: {'scale': min(2.4, t * 1.0) if t < 2.6 else 0.0, 'y': -0.25 * min(2.4, t * 1.0)})
    hb.set(2.6, visible=0.0)
    tito.express(0.2, 2.6, mouth=0.5, blink=0.3)
    tito.add(lambda t: {'sy': -0.25 * math.exp(-(t - 2.6) * 6) * math.cos((t - 2.6) * 22), 'blink': math.exp(-(t - 2.6) * 3)} if 2.6 < t < 3.8 else {})
    tito.express(3.8, 5.0, happy=1.0, mouth=0.8)
    # 5-20: stream of bubbles; Pío and Lola pop them by jumping
    rnd = random.Random(3)
    pops = []
    for k in range(14):
        b0 = 5.0 + k * 1.0
        life = rnd.uniform(2.4, 3.4)
        dx, dz = rnd.uniform(1.0, 3.6), rnd.uniform(-0.6, 0.6)
        b = s.prop('bubble', x=gx, z=gz, y=gy, scale=rnd.uniform(1.0, 1.8))
        b.base['visible'] = 0.0
        b.set(b0, visible=1.0)
        b.set(b0 + life, visible=0.0)
        pops.append(b0 + life)
        orig = b.state
        def st(t, b0=b0, life=life, dx=dx, dz=dz, k=k, orig=orig):
            s0 = orig(t)
            u = max(0.0, (t - b0) / life)
            s0['x'] = gx + dx * u + 0.15 * math.sin(t * 3 + k)
            s0['z'] = gz + dz * u
            s0['y'] = gy + 1.8 * u + 0.1 * math.sin(t * 2 + k)
            return s0
        b.state = st
        b.dyn = True
    tito.express(5.0, 19.0, mouth=0.5)
    tito.add(lambda t: {'sy': 0.06 * math.sin(t * 6.28)} if 5.0 < t < 19.0 else {})
    pio.walk(5.5, 7.0, PX, PZ)
    lola.hops(5.6, [(2.2, 0.0), (1.9, 0.3)], gap=0.6)
    for k, tp in enumerate(sorted(pops)):
        if tp > 19.5:
            continue
        a = pio if k % 2 == 0 else lola
        a.hop(tp - 0.35, height=0.7, dur=0.4)
        a.express(tp - 0.4, tp + 0.8, happy=1.0, mouth=0.8)
        a.to(tp - 0.4, tp - 0.15, armL=110, armR=110)
        a.to(tp + 0.1, tp + 0.4, armL=-55, armR=-55)
    for a in (pio, lola):
        a.look(7.0, 19.5, y=0.6)
    # 20-36: a giant bubble swallows Pío and lifts him
    big = s.prop('bubble', x=PX, z=PZ, y=tl.ground_h(PX, PZ), scale=0.3, p1=1.0)
    big.base['visible'] = 0.0
    big.set(BIG0 - 2.0, visible=1.0)
    big.set(BIG1, visible=0.0)
    big.dyn = True
    rise = lambda t: 0.0 if t < BIG0 else min(1.0, (t - BIG0) / 4.0)
    bo = big.state
    def bst(t, bo=bo):
        s0 = bo(t)
        u = (t - (BIG0 - 2.0)) / 2.0
        if t < BIG0:     # flies from Tito to Pío, growing
            s0['x'] = gx + (PX - gx) * max(0.0, u)
            s0['z'] = gz + (PZ - gz) * max(0.0, u)
            s0['scale'] = 0.1 + 1.3 * max(0.0, u)
            s0['y'] = tl.ground_h(PX, PZ) + 0.6 * (1 - max(0.0, u)) - 0.2
        else:
            r = rise(t)
            s0['x'] = PX + 0.4 * math.sin((t - BIG0) * 0.8)
            s0['z'] = PZ
            s0['scale'] = 1.4
            s0['y'] = tl.ground_h(PX, PZ) - 0.2 + 1.8 * r
        return s0
    big.state = bst
    pio.base['y'] = 0.0
    pio.add(lambda t: {'hop': 1.8 * rise(t), 'tilt': 0.15 * math.sin((t - BIG0) * 1.6)} if BIG0 < t < BIG1 else {})
    pio.add(lambda t: {'x': 0.0} if False else {})
    pio.express(BIG0, BIG0 + 2.0, mouth=1.0)
    pio.express(BIG0 + 2.0, BIG1, happy=1.0, mouth=0.6)
    pio.wave(BIG0 + 3.0, BIG0 + 8.0, 'L')
    for a in (tito, lola):
        a.look(BIG0, BIG1 + 1.0, x=0.2, y=0.8)
        a.express(BIG0, BIG0 + 2.5, mouth=1.0)
        a.express(BIG0 + 4.0, BIG1 - 2.0, sad=0.6)
    tito.walk(BIG0 + 1.0, BIG0 + 3.0, PX - 1.2, PZ + 0.2)
    lola.walk(BIG0 + 1.0, BIG0 + 3.0, PX + 1.1, PZ + 0.1)
    # Chispa pokes the bubble: pop! Pío falls, Lola catches him
    chispa.to(30.0, 35.6, x=PX + 0.2, z=PZ + 0.4, fly=2.2)
    chispa.express(33.0, 37.0, happy=0.5, mouth=0.5)
    lola.walk(BIG1 - 1.2, BIG1 - 0.2, PX + 0.35, PZ + 0.25)
    lola.to(BIG1 - 0.6, BIG1 - 0.2, armL=40, armR=40)
    pio.add(lambda t: {'hop': 1.8 * max(0.0, 1 - ((t - BIG1) / 0.45) ** 2) * (1 if t < BIG1 + 0.45 else 0)} if BIG1 <= t < BIG1 + 0.45 else {})
    pio.add(lambda t: {'hop': 0.55 * math.exp(-(t - BIG1 - 0.45) * 1.0)} if BIG1 + 0.45 <= t < BIG1 + 6.0 else {})
    pio.to(BIG1, BIG1 + 0.45, x=PX + 0.25, z=PZ + 0.45)
    pio.express(BIG1, BIG1 + 1.0, mouth=1.0)
    for a in (pio, lola, tito):
        a.express(BIG1 + 1.0, DUR, happy=1.0, mouth=0.6)
    V.hearts(s, BIG1 + 1.0, PX + 0.3, PZ + 0.4, n=4, y=1.8)
    # 45-62: everyone with bubbles
    tito.walk(44.0, 45.5, TX, TZ)
    tito.face(45.6, 0.6)
    for k in range(12):
        b0 = 46.0 + k * 1.2
        bx, bz = rnd.uniform(-3.0, 3.0), rnd.uniform(-1.0, 1.0)
        b = s.prop('bubble', x=bx, z=bz, y=0.5, scale=rnd.uniform(1.2, 2.2))
        b.base['visible'] = 0.0
        b.set(b0, visible=1.0)
        b.add(lambda t, b0=b0, k=k: {'y': (t - b0) * 0.6 + 0.1 * math.sin(t * 2 + k)})
    for k, a in enumerate((tito, pio, lola)):
        a.dance(47.0, DUR, bpm=116, style=k % 3)
    chispa.to(44.0, 47.0, x=0.0, z=-0.5, fly=2.6)

    V.cams(s, aspect, [
        (0.0, 'cut', ((-0.4, 1.4, 3.6), (-1.0, 1.0, 0.4), 46), ((-0.6, 1.4, 3.8), (-1.0, 1.1, 0.4), 56)),
        (4.8, 'cut', ((0.2, 2.4, 7.6), (0.2, 1.4, 0.2), 46), ((0.2, 2.4, 8.4), (0.2, 1.6, 0.2), 62)),
        (BIG0 - 2.2, 'cut', ((0.6, 2.4, 7.4), (0.6, 2.0, 0.4), 46), ((0.6, 2.4, 8.4), (0.6, 2.2, 0.4), 62)),
        (BIG1 + 2.0, 'cut', ((0.2, 2.5, 8.0), (0.2, 1.3, 0.0), 46), ((0.2, 2.5, 8.8), (0.2, 1.4, 0.0), 62)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    m.put(0.2, sfx.sweep(200, 500, 2.4, 0.08, decay=0.3))
    m.put(2.6, sfx.pop(0.6)); m.put(2.65, sfx.splash(0.2))
    m.put(3.8, sfx.voice('tito', 'laugh', 5, seed=1))
    sfx.music(m, 4.8, BIG0 - 2.2, bpm=120, mood='happy', seed=151, gain=0.5, drums=True)
    rnd = random.Random(3)
    for k in range(14):
        b0 = 5.0 + k * 1.0
        life = rnd.uniform(2.4, 3.4)
        rnd.uniform(1.0, 3.6); rnd.uniform(-0.6, 0.6); rnd.uniform(1.0, 1.8)
        m.put(b0, sfx.sweep(600, 900, 0.3, 0.04, decay=3))
        m.put(b0 + life, sfx.pop(0.3))
    m.put(5.8, sfx.voice('pio', 'happy', 3, seed=2)); m.put(6.0, sfx.voice('lola', 'happy', 3, seed=3))
    sfx.music_calm(m, BIG0 - 2.2, BIG1 + 2.0, gain=0.9, seed=152)
    m.put(BIG0, sfx.sweep(300, 700, 3.0, 0.08, decay=0.5)); m.put(BIG0 + 0.1, sfx.voice('pio', 'gasp', 1, seed=4))
    m.put(BIG0 + 3.0, sfx.voice('pio', 'laugh', 5, seed=5))
    m.put(BIG0 + 5.0, sfx.voice('lola', 'sad', 2, seed=6))
    m.put(30.2, sfx.sparkle(0.1)); m.put(32.0, sfx.voice('chispa', 'happy', 3, seed=7))
    m.put(BIG1, sfx.pop(0.7)); m.put(BIG1 + 0.05, sfx.voice('pio', 'gasp', 1, seed=8))
    m.put(BIG1 + 0.45, sfx.boing(0.25)); m.put(BIG1 + 0.6, sfx.tada(0.14))
    m.put(BIG1 + 1.2, sfx.voice('lola', 'happy', 3, seed=9))
    sfx.music(m, BIG1 + 2.0, DUR, bpm=116, mood='happy', seed=153, gain=0.8, drums=True)
    for k in range(12):
        m.put(46.0 + k * 1.2, sfx.sweep(600, 900, 0.3, 0.04, decay=3))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stbu_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
