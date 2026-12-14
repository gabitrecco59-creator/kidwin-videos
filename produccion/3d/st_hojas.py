"""Cuento: Las hojas de colores — caen hojas roja, amarilla, naranja, marrón y verde sobre la casita de Pipa;
un viento se las lleva y todos saltan en una montaña de hojas. ~62 s."""
import math
import random
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Las hojas de colores'
HOOK = ['¿De qué color', 'es?']
END = '¡Colores del otoño!'
COLS = [((0.95, 0.22, 0.2), 'roja'), ((1.0, 0.85, 0.2), 'amarilla'), ((1.0, 0.55, 0.12), 'naranja'),
        ((0.55, 0.33, 0.18), 'marrón'), ((0.35, 0.75, 0.3), 'verde')]
TL = [0.2, 6.0, 11.0, 16.0, 21.0]          # leaf fall starts
FALL = 2.6
PX, PZ = 0.4, 0.8                          # Pipa
PILE = (-1.4, -0.6)


def overlays():
    out = [(0.2, 2.8, [TITLE])]
    for k, ((c, name), t) in enumerate(zip(COLS, TL)):
        out.append((t + FALL, t + FALL + 2.2, [f'¡{name.capitalize()}!']))
    out.append((DUR - 5.0, DUR - 0.3, [END]))
    return out


def falling_leaf(s, t0, x1, y1, z1, col, seed, dur=FALL, hide_at=None, after=None):
    rnd = random.Random(seed)
    x0 = x1 + rnd.uniform(-1.0, 1.0)
    lf = s.prop('leaf', x=x0, z=z1, y=y1 + 4.0, scale=2.3, col=col, p2=0.75)
    lf.base['visible'] = 0.0
    lf.set(t0, visible=1.0)
    if hide_at:
        lf.set(hide_at, visible=0.0)
    orig = lf.state
    def st(t, orig=orig):
        s0 = orig(t)
        u = min(1.0, max(0.0, (t - t0) / dur))
        e = 1 - (1 - u) ** 1.5
        s0['x'] = x0 + (x1 - x0) * e + 0.5 * math.sin(u * 9) * (1 - u)
        s0['y'] = y1 + 4.0 * (1 - e)
        s0['z'] = z1
        s0['p1'] = 0.6 * math.sin(u * 11) * (1 - u)
        if after:
            s0 = after(t, s0)
        return s0
    lf.state = st
    return lf


def build(aspect='h'):
    s = V.scene('morning', aspect)
    for (x, z, v) in [(-3.2, -3.0, 0), (3.4, -3.4, 1), (-6.0, -8.0, 0), (6.0, -9.0, 1), (0.6, -12, 0), (-9, -5, 1)]:
        s.prop('tree', x=x, z=z, p1=v)
    pipa = s.actor('pipa', x=PX, z=PZ, rot=-0.5)
    ave = s.actor('avellana', x=2.4, z=0.6, rot=-0.4, scale=0.9)
    tito = s.actor('tito', x=-4.4, z=0.8)
    tito.base['visible'] = 0.0
    tito.set(34.0, visible=1.0)
    g = tl.ground_h(PX, PZ)
    # leaves land stacked on Pipa's shell, then a gust blows them away at 27
    gust = 27.0
    for k, ((col, name), t) in enumerate(zip(COLS, TL)):
        def blow(t, s0, k=k):
            if t < gust:
                return s0
            u = t - gust
            s0['x'] += 4.0 * u
            s0['y'] += 1.5 * u + 0.3 * math.sin(u * 6 + k)
            s0['p1'] = u * 8
            return s0
        falling_leaf(s, t, PX - 0.05 + 0.06 * k, g + 1.62 + 0.07 * k, PZ - 0.28, col, seed=k, hide_at=gust + 2.5, after=blow)
    # Pipa & Avellana react to each leaf
    pipa.look(0.0, 2.6, y=0.9)
    for k, t in enumerate(TL):
        land = t + FALL
        pipa.add(lambda tt, land=land: {'sy': -0.12 * math.exp(-(tt - land) * 7) * math.cos((tt - land) * 22)} if land < tt < land + 0.8 else {})
        pipa.express(land, land + 2.0, happy=1.0, mouth=0.7)
        ave.express(land + 0.2, land + 2.0, happy=1.0, mouth=0.6)
        ave.look(t, land, x=-0.3, y=0.6)
        if k % 2 == 0:
            ave.hop(land + 0.3, height=0.35, dur=0.35)
    pipa.express(0.6, 2.4, mouth=0.9)
    # the gust
    for a in (pipa, ave):
        a.express(gust, gust + 2.5, mouth=1.0)
        a.look(gust + 0.3, gust + 2.5, x=0.8, y=0.3)
        a.shake(gust, gust + 1.0, 0.15)
    ave.express(gust + 2.6, gust + 5.0, sad=0.8)
    pipa.express(gust + 2.6, gust + 5.0, sad=0.8)
    # a pile of leaves; Tito arrives and jumps in
    rnd = random.Random(7)
    pile = []
    tj = 38.5
    for k in range(18):
        col = COLS[k % 5][0]
        a_ = rnd.uniform(0, 2 * math.pi)
        r = math.sqrt(rnd.random()) * 0.75
        x, z = PILE[0] + r * math.cos(a_), PILE[1] + r * math.sin(a_) * 0.7
        y = tl.ground_h(x, z) + 0.05 + 0.35 * (1 - r / 0.75) * rnd.random()
        vx, vy, vz = rnd.uniform(-2, 2), rnd.uniform(2.5, 4.5), rnd.uniform(-1, 1.5)
        lf = s.prop('leaf', x=x, z=z, y=y, scale=2.1, col=col, p1=rnd.uniform(0, 3), p2=rnd.uniform(0.4, 1.2))
        lf.base['visible'] = 0.0
        lf.set(gust + 4.0, visible=1.0)
        orig = lf.state
        def st(t, x=x, y=y, z=z, vx=vx, vy=vy, vz=vz, k=k, orig=orig):
            s0 = orig(t)
            for tb in (tj, 47.0, 52.0):
                if t > tb:
                    u = t - tb
                    if u < 1.6:
                        s0['x'] = x + vx * u * 0.6
                        s0['z'] = z + vz * u * 0.4
                        s0['y'] = y + max(-0.0, vy * u - 4.0 * u * u) * (1.0 if u < 1.2 else max(0, 1.6 - u) / 0.4)
                        s0['p1'] = k + u * 9
            return s0
        lf.state = st
    tito.hops(34.2, [(-3.4, 0.6), (-2.6, 0.3)], gap=0.6)
    tito.face(35.6, 0.4)
    tito.express(35.4, 38.0, happy=1.0, mouth=0.7)
    tito.hop(tj - 0.4, x=PILE[0], z=PILE[1], height=1.2, dur=0.45)
    tito.express(tj, 46.0, happy=1.0, mouth=0.9)
    tito.add(lambda t: {'hop': 0.07 * abs(math.sin((t - tj) * 9))} if tj + 0.4 < t < tj + 3 else {})
    for a in (pipa, ave):
        a.look(tj - 0.5, tj + 2.0, x=-0.6)
        a.express(tj, 46.0, happy=1.0, mouth=0.8)
    # Avellana jumps in too, then everybody
    ave.walk(43.0, 45.4, PILE[0] + 1.0, PILE[1] + 0.5)
    ave.hop(46.6, x=PILE[0] + 0.4, z=PILE[1] + 0.2, height=1.0, dur=0.45)
    tito.hop(51.6, height=1.1, dur=0.45)
    pipa.to(47.5, 51.5, x=PILE[0] + 1.6, z=PILE[1] + 1.2)
    for a in (tito, ave, pipa):
        a.express(52.0, DUR, happy=1.0, mouth=0.7)
    tito.dance(54.0, DUR, bpm=120, style=2)
    ave.dance(54.0, DUR, bpm=120, style=1)
    pipa.add(lambda t: {'tilt': 0.1 * math.sin((t - 54) * 6.28)} if t > 54 else {})

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.9, 1.6, 4.4), (0.4, 1.4, 0.6), 46), ((0.9, 1.6, 4.6), (0.4, 1.5, 0.6), 56)),
        (5.4, 'cut', ((1.0, 2.0, 5.6), (1.2, 1.2, 0.6), 46), ((1.2, 2.0, 6.4), (1.2, 1.3, 0.6), 58)),
        (26.6, 'cut', ((0.6, 2.4, 7.2), (0.6, 1.2, 0.4), 46), ((0.6, 2.4, 8.2), (0.6, 1.3, 0.4), 62)),
        (33.6, 'cut', ((-0.4, 2.4, 6.6), (-0.6, 0.9, -0.2), 46), ((-0.6, 2.4, 7.4), (-0.8, 1.0, -0.2), 62)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 26.8, bpm=104, mood='calm' if False else 'happy', seed=131, gain=0.4, drums=False)
    scale = ['C6', 'D6', 'E6', 'G6', 'A6']
    for k, t in enumerate(TL):
        m.put(t, sfx.sweep(1200, 700, FALL, 0.03, decay=0.6))
        m.put(t + FALL, sfx.bell(sfx.hz(scale[k]), 1.2, 0.12))
        m.put(t + FALL + 0.2, sfx.voice('pipa', 'happy', 2, seed=k))
        m.put(t + FALL + 0.5, sfx.voice('avellana', 'happy', 2, seed=10 + k))
    m.put(0.8, sfx.voice('pipa', 'wow', 1, seed=20))
    m.put(27.0, sfx.whoosh(2.6, 0.3)); m.put(27.5, sfx.whoosh(2.0, 0.2))
    m.put(28.0, sfx.voice('pipa', 'gasp', 1, seed=21)); m.put(28.2, sfx.voice('avellana', 'gasp', 1, seed=22))
    m.put(30.2, sfx.voice('pipa', 'sad', 2, seed=23))
    sfx.music(m, 33.6, DUR, bpm=120, mood='happy', seed=132, gain=0.7, drums=True)
    for k in range(2):
        m.put(34.2 + 0.6 * k, sfx.boing(0.1))
    m.put(35.6, sfx.voice('tito', 'happy', 3, seed=24))
    for tb in (38.5, 47.0, 52.0):
        m.put(tb, sfx.whoosh(0.7, 0.25)); m.put(tb, sfx.rattle(0.6, 0.2))
        m.put(tb + 0.3, sfx.voice('tito' if tb != 47.0 else 'avellana', 'laugh', 6, seed=int(tb)))
    m.put(52.4, sfx.tada(0.14))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'sth2_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
