"""Cuento: La fiesta de fin de año — Los amigos preparan la fiesta: luces, globos y una torta. Bailan
esperando... el Abuelo Musgo avisa: ¡ya casi! Cuentan todos juntos 5, 4, 3, 2, 1... ¡Feliz Año Nuevo!
Fuegos de colores en el cielo, abrazos y a bailar. ~62 s."""
import math
import sys
import random
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'La fiesta de fin de año'
HOOK = ['5, 4, 3, 2, 1...', '¡Feliz Año Nuevo!']
END = '¡Feliz Año Nuevo!'
CAST = {'wini': (-0.3, 0.0), 'lola': (-1.6, 0.3), 'tito': (1.7, 0.4), 'pio': (-0.9, 0.95), 'avellana': (0.6, 1.0),
        'dino': (-3.0, -0.4), 'musgo': (3.0, -0.3)}
PREP = [4.4, 7.2, 10.0]                            # balloons, lights, cake
DANCE0 = 13.4
ALMOST = 21.8
COUNT = [24.6 + 1.0 * k for k in range(5)]
NEW = 29.8
BURSTS = [(30.0, -2.4, 5.4, -4.5), (31.2, 1.8, 5.8, -5.0), (32.4, -0.2, 6.2, -5.5),
          (33.6, 3.0, 5.4, -4.5), (34.8, -3.2, 5.8, -5.0), (36.2, 0.8, 5.2, -4.5), (37.6, -1.4, 5.6, -5.0)]
BCOL = [(1, 0.3, 0.3), (1, 0.85, 0.2), (0.4, 0.9, 0.4), (0.4, 0.6, 1.0), (1, 0.5, 0.85), (1, 0.6, 0.2), (0.7, 0.5, 1.0)]
HUG = 39.6
PARTY = 44.0


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(COUNT):
        out.append((t, t + 0.8, [str(5 - k), '...']))
    out.append((NEW, NEW + 3.6, ['¡Feliz', 'Año Nuevo!']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def build(aspect='h'):
    s = V.scene('night', aspect)
    V.meadow(s, variant=1, flowers=False, house=True)
    act = {w: s.actor(w, x=x, z=z, rot=V.face(x, z, x * 0.3, 4.0, 0.3), scale=0.9 if w == 'dino' else (0.95 if w in ('lola', 'avellana', 'musgo') else 1.0))
           for w, (x, z) in CAST.items()}

    # garland of glowing lights between two trees, appears when Lola hangs it
    for x in (-3.4, 3.4):
        s.prop('tree', x=x, z=-1.6, p1=2, scale=1.1)
    for k in range(8):
        u = (k + 0.5) / 8
        x = -3.2 + 6.4 * u
        l = s.prop('star', x=x, z=-1.5, y=tl.ground_h(x, -1.5) + 2.6 - 0.5 * math.sin(math.pi * u), scale=0.32, col=BCOL[k % 7])
        l.base['visible'] = 0.0
        l.set(PREP[1] + 0.12 * k, visible=1.0)
    # balloons tied by Tito
    for k in range(4):
        bx, bz = [(-2.0, -0.9), (-1.3, -1.1), (1.4, -1.0), (2.1, -0.8)][k]
        b = s.prop('balloon', x=bx, z=bz, scale=0.7, col=BCOL[k + 1])
        b.base['visible'] = 0.0
        b.set(PREP[0] + 0.3 * k, visible=1.0)
        b.add(lambda t, k=k: {'p1': 0.2 * math.sin(t * 1.5 + k)})
    # the cake
    cake = s.prop('cake', x=0.9, z=-0.9, scale=1.6)
    cake.base['visible'] = 0.0
    cake.set(PREP[2], visible=1.0)

    # fireworks: a rocket trail, then a burst of glowing sparks
    rng = random.Random(7)
    for j, (tb, bx, by, bz) in enumerate(BURSTS):
        r = s.prop('star', x=bx, z=bz, y=0.5, scale=1.2, col=(1, 0.95, 0.7))
        r.base['visible'] = 0.0
        r.set(tb - 0.9, visible=1.0)
        r.set(tb, visible=0.0)
        r.dyn = True
        ro = r.state
        r.state = (lambda ro, tb, bx, by, bz: lambda t: dict(ro(t), y=tl.ground_h(bx, bz) + by * ease((t - tb + 0.9) / 0.9), p1=t * 8))(ro, tb, bx, by, bz)
        n = 8
        for k in range(n):
            ang = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
            el = rng.uniform(-0.6, 0.8)
            dx, dy, dz = math.cos(ang) * math.cos(el), math.sin(el) + 0.2, math.sin(ang) * math.cos(el) * 0.5
            p = s.prop('star', x=bx, z=bz, y=by, scale=2.2, col=BCOL[j % 7])
            p.base['visible'] = 0.0
            p.set(tb, visible=1.0)
            p.set(tb + 1.5, visible=0.0)
            p.dyn = True
            po = p.state

            def pst(t, po=po, tb=tb, bx=bx, by=by, bz=bz, dx=dx, dy=dy, dz=dz):
                s0 = po(t)
                u = t - tb
                d = 2.6 * (1 - math.exp(-u * 3))
                s0['x'] = bx + dx * d
                s0['y'] = tl.ground_h(bx, bz) + by + dy * d - 0.5 * u * u
                s0['z'] = bz + dz * d
                s0['scale'] = 2.2 * max(0.0, 1 - u / 1.5)
                s0['p1'] = t * 5
                return s0
            p.state = pst

    w = act
    # 0-4: getting ready
    for k, a in act.items():
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
    # 4.4 balloons (Tito), 7.2 lights (Lola), 10 the cake (Avellana)
    w['tito'].walk(PREP[0] - 0.8, PREP[0], 1.6, -0.3)
    w['tito'].to(PREP[0], PREP[0] + 0.3, armL=140, armR=140)
    w['tito'].hop(PREP[0] + 1.0, height=0.4, dur=0.4)
    w['tito'].walk(PREP[0] + 1.6, PREP[0] + 2.6, *CAST['tito'])
    w['lola'].to(PREP[1] - 0.3, PREP[1], armL=150, armR=150)
    w['lola'].hop(PREP[1] + 0.2, height=0.5, dur=0.4)
    w['lola'].to(PREP[1] + 1.4, PREP[1] + 1.7, armL=0, armR=0)
    w['avellana'].walk(PREP[2] - 1.2, PREP[2] - 0.1, 1.45, -0.5)
    w['avellana'].to(PREP[2] - 0.2, PREP[2], armL=80, armR=80)
    w['avellana'].to(PREP[2] + 0.5, PREP[2] + 0.8, armL=0, armR=0)
    w['avellana'].walk(PREP[2] + 1.0, PREP[2] + 2.2, *CAST['avellana'])
    for t, x in zip(PREP, (1.6, 0.0, 0.0)):
        for k, a in act.items():
            a.look(t - 0.4, t + 1.6, x=max(-1.0, min(1.0, (x - CAST[k][0]) * 0.4)), y=0.4 if t == PREP[1] else 0.0)
    # 13.4: dancing, waiting for midnight
    for j, (k, a) in enumerate(act.items()):
        a.dance(DANCE0, ALMOST - 0.2, bpm=108, style=j % 3)
    # 21.8: the Abuelo: almost!
    w['musgo'].to(ALMOST, ALMOST + 0.3, armL=140, armR=140)
    w['musgo'].talk(ALMOST, ALMOST + 1.0)
    w['musgo'].to(ALMOST + 1.2, ALMOST + 1.5, armL=0, armR=0)
    for k, a in act.items():
        if k != 'musgo':
            a.look(ALMOST + 0.1, ALMOST + 1.6, x=0.9, y=0.0)
        a.look(ALMOST + 1.8, COUNT[0], x=0.0, y=0.7)
    # 24.6: 5, 4, 3, 2, 1
    for t in COUNT:
        for k, a in act.items():
            a.hop(t, height=0.3, dur=0.3)
            a.to(t, t + 0.15, armL=60, armR=60)
            a.to(t + 0.3, t + 0.5, armL=0, armR=0)
    # 29.8: Happy New Year!
    for j, (k, a) in enumerate(act.items()):
        a.jump_joy(NEW + 0.1 * j)
        a.express(NEW, DUR, happy=1.0, mouth=1.0)
        a.look(NEW + 0.4, HUG, x=0.0, y=1.0)
    V.confetti(s, NEW, 0.0, 0.6, y=3.4, n=10, seed=3)
    # 39.6: hugs
    for k, a in act.items():
        x, z = CAST[k]
        tx, tz = x * 0.75, 0.6 + (z - 0.6) * 0.75
        a.walk(HUG, HUG + 1.2, tx, tz)
        a.face(HUG + 1.25, V.face(tx, tz, 0.0, 0.6, 0.6))
        a.look(HUG + 1.3, PARTY, x=0.0, y=0.0)
    V.hearts(s, HUG + 1.6, 0.0, 0.6, n=5, seed=6, y=2.4, dur=3.0)
    # 44-62: party!
    V.confetti(s, PARTY, 0.0, 0.6, y=3.4, n=10, seed=8)
    for j, (k, a) in enumerate(act.items()):
        a.dance(PARTY + 0.4, DUR, bpm=120, style=(j + 1) % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 1.8, 6.6), (0.0, 1.6, -0.2), 72)
        c(PREP[0] - 0.6, (1.8, 2.2, 5.8), (1.6, 1.4, -0.8), 66)
        c(PREP[1] - 0.6, (0.0, 2.6, 5.8), (0.0, 2.2, -1.5), 70)
        c(PREP[2] - 1.0, (1.3, 1.8, 5.0), (1.1, 1.0, -0.8), 64)
        c(DANCE0, (0.0, 1.8, 6.8), (0.0, 1.4, 0.2), 74)
        c(ALMOST - 0.2, (2.2, 1.5, 3.6), (2.6, 1.1, -0.1), 62)
        c(COUNT[0] - 0.3, (0.0, 1.5, 4.6), (0.0, 1.2, 0.6), 66)
        c(NEW, (0.0, 1.2, 6.6), (0.0, 4.4, -4.8), 74)
        c(34.0, (0.0, 1.4, 5.0), (0.0, 1.6, 0.4), 68)
        c(36.0, (0.0, 1.2, 6.6), (0.0, 4.4, -4.8), 74)
        c(HUG + 1.0, (0.0, 1.8, 5.6), (0.0, 1.3, 0.6), 70)
        c(PARTY, (0.0, 2.0, 7.0), (0.0, 1.5, 0.4), 74)
        c(52.0, (-1.2, 1.5, 4.4), (-1.2, 1.2, 0.6), 64)
        c(56.0, (1.2, 1.5, 4.4), (1.2, 1.2, 0.6), 64)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 1.9, 7.4), (0.0, 1.3, -0.3), 50), None),
        (PREP[0] - 0.6, 'cut', ((2.0, 2.4, 6.4), (1.6, 1.2, -0.8), 50), None),
        (PREP[1] - 0.6, 'cut', ((0.0, 2.6, 5.8), (0.0, 1.9, -1.5), 50), None),
        (PREP[2] - 1.0, 'cut', ((1.4, 1.9, 5.6), (1.1, 0.9, -0.8), 50), None),
        (DANCE0, 'cut', ((0.0, 1.9, 7.6), (0.0, 1.2, 0.0), 50), None),
        (ALMOST - 0.2, 'cut', ((1.8, 1.6, 4.4), (2.5, 1.0, -0.1), 50), None),
        (COUNT[0] - 0.3, 'cut', ((0.0, 1.7, 6.0), (0.0, 1.1, 0.4), 50), None),
        (NEW, 'cut', ((0.0, 1.2, 7.8), (0.0, 4.4, -4.8), 50), None),
        (34.0, 'cut', ((0.0, 1.5, 5.6), (0.0, 1.5, 0.4), 50), None),
        (36.0, 'cut', ((0.0, 1.2, 7.8), (0.0, 4.4, -4.8), 50), None),
        (HUG + 1.0, 'cut', ((0.0, 1.9, 6.4), (0.0, 1.1, 0.4), 50), None),
        (PARTY, 'cut', ((0.0, 2.1, 8.2), (0.0, 1.4, 0.0), 50), None),
        (PARTY + 0.1, 'move', ((0.0, 1.8, 7.0), (0.0, 1.4, 0.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, DANCE0, gain=0.5, seed=401)
    m.put(0.6, sfx.voice('wini', 'happy', 3, seed=1))
    for k in range(4):
        m.put(PREP[0] + 0.3 * k, sfx.pop(0.1))
    m.put(PREP[1], sfx.sparkle(0.1))
    for k in range(8):
        m.put(PREP[1] + 0.12 * k, sfx.bell(880 * 2 ** ([0, 2, 4, 7, 9, 12, 9, 7][k] / 12), 0.3, 0.04))
    m.put(PREP[2], sfx.tada(0.1))
    m.put(PREP[2] + 0.3, sfx.voice('avellana', 'happy', 3, seed=2))
    sfx.music(m, DANCE0, ALMOST, bpm=108, mood='happy', seed=402, gain=0.5, drums=True)
    m.put(ALMOST, sfx.voice('musgo', 'talk', 4, seed=3))
    for k, t in enumerate(COUNT):
        m.put(t, sfx.bell(392 + 66 * k, 0.5, 0.1))
        m.put(t, sfx.kick(0.12))
    m.put(NEW, sfx.tada(0.2))
    m.put(NEW + 0.2, sfx.voice('lola', 'laugh', 4, seed=4))
    m.put(NEW + 0.4, sfx.voice('dino', 'laugh', 4, seed=5))
    for j, (tb, bx, by, bz) in enumerate(BURSTS):
        m.put(tb - 0.9, sfx.sweep(300, 1200, 0.9, 0.04))
        m.put(tb, sfx.crack(0.16))
        m.put(tb + 0.05, sfx.sparkle(0.08))
    sfx.music_calm(m, NEW + 1.0, PARTY, gain=0.45, seed=403)
    m.put(HUG + 1.6, sfx.sparkle(0.08))
    m.put(PARTY, sfx.tada(0.16))
    sfx.music(m, PARTY + 0.2, DUR, bpm=120, mood='happy', seed=404, gain=0.6, drums=True)
    m.put(PARTY + 0.5, sfx.voice('tito', 'laugh', 4, seed=6)); m.put(PARTY + 0.9, sfx.voice('pio', 'laugh', 4, seed=7))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stan_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
