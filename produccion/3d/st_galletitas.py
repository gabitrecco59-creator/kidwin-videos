"""Cuento: Las galletitas de Avellana — Avellana pone 5 galletitas en el mantel (1 a 5) y va a buscar
la leche. Dino se come una a escondidas. Avellana cuenta: 1, 2, 3, 4... ¿y la otra? ¡Dino tiene migas!
Dino pide perdón y trae una galletita gigante para compartir entre todos. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Las galletitas de Avellana'
HOOK = ['¿Quién se comió', 'la galletita?']
END = '¡Compartir es más rico!'
BX, BZ, BS = 0.0, 0.3, 1.9                    # blanket
CK = [(-1.0, 1.0), (-0.5, 1.0), (0.0, 1.0), (0.5, 1.0), (1.0, 1.0)]   # small cookies (world x,z)
T_C = [4.4 + 2.6 * k for k in range(5)]       # each cookie lands
AV = (0.0, -0.95)                             # Avellana's place behind the blanket
DOOR = (3.1, -2.7)
GONE0, BACK0 = 20.2, 25.8                     # Avellana away (milk)
DINO0, EAT0 = 18.6, 22.4
FR0 = 24.4
COUNT = [29.8, 30.6, 31.4, 32.2]
CAUGHT = 34.6
SORRY = 37.0
DGO0, DGONE, DBACK = 40.0, 42.3, 43.2
GPUT = 46.4
GIANT = (0.0, -0.05)
BITES = [48.6, 49.6, 50.6, 51.6, 52.6]
SEATS = {'dino': (-1.95, 1.1), 'lola': (-2.0, -0.3), 'wini': (2.05, 1.15), 'tito': (1.9, -0.3)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(T_C):
        out.append((t + 0.1, t + 2.0, [str(k + 1), 'galletita' if k == 0 else 'galletitas']))
    for k, t in enumerate(COUNT):
        out.append((t, t + 0.75, [str(k + 1), '...']))
    out.append((33.0, 34.6, ['¿y la otra?']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('sunset', aspect)
    V.meadow(s, variant=0, flowers=True, house=True)
    s.prop('pine', x=-3.4, z=-2.8, scale=1.1, col=(0.12, 0.5, 0.25))
    s.prop('star', x=-3.4, z=-2.75, y=tl.ground_h(-3.4, -2.8) + 2.85, scale=0.6)
    s.prop('blanket', x=BX, z=BZ, scale=BS, col=(0.9, 0.25, 0.3))

    av = s.actor('avellana', x=-1.0, z=AV[1], rot=0.0, scale=0.95)
    dino = s.actor('dino', x=-6.4, z=1.6, rot=1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(DINO0, visible=1.0)
    fr = {}
    starts = {'lola': (-6.4, -0.4), 'wini': (6.6, 1.2), 'tito': (6.4, -0.3)}
    for k, (x, z) in starts.items():
        a = s.actor(k, x=x, z=z, rot=1.3 if x < 0 else -1.3, scale=0.95 if k == 'lola' else 1.0)
        a.base['visible'] = 0.0
        a.set(FR0, visible=1.0)
        fr[k] = a
    everyone = dict(fr, avellana=av, dino=dino)

    # --- small cookies ---------------------------------------------------------------------
    cookies = []
    for k, (cx, cz) in enumerate(CK):
        c = s.prop('cookie', x=cx, z=cz, y=0.1, scale=1.25, col=(0.85, 0.6, 0.32))
        c.base['visible'] = 0.0
        c.set(T_C[k] - 0.45, visible=1.0)
        c.dyn = True
        corig = c.state

        def cst(t, k=k, cx=cx, cz=cz, corig=corig):
            s0 = corig(t)
            gy = tl.ground_h(cx, cz) + 0.09
            if t < T_C[k]:                      # falls from Avellana's paws
                u = max(0.0, (t - T_C[k] + 0.45) / 0.45)
                s0['y'] = gy + 0.75 * (1 - u * u)
            else:
                s0['y'] = gy + 0.08 * max(0.0, math.sin((t - T_C[k]) * 18)) * math.exp(-(t - T_C[k]) * 6)
            s0['x'], s0['z'] = cx, cz
            if k == 0 and t > EAT0:              # Dino eats this one: up to his mouth, chomp chomp
                d = dino.state(t)
                sc, r = d['scale'], d['rot']
                mx = d['x'] + math.sin(r) * 0.95 * sc
                mz = d['z'] + math.cos(r) * 0.95 * sc
                my = tl.ground_h(d['x'], d['z']) + (d['hop'] + 1.45) * sc
                u = min(1.0, (t - EAT0) / 0.35)
                u = u * u * (3 - 2 * u)
                s0['x'], s0['z'] = cx + (mx - cx) * u, cz + (mz - cz) * u
                s0['y'] = s0['y'] + (my - s0['y']) * u
                s0['scale'] *= max(0.0, 1 - max(0.0, t - EAT0 - 0.35) / 1.0)
                if t > EAT0 + 1.35:
                    s0['visible'] = 0.0
                return s0
            if k > 0 and t > BITES[k - 1] + 0.6:   # shared at the end
                s0['scale'] *= max(0.3, 1 - (t - BITES[k - 1] - 0.6) * 0.6)
            return s0
        c.state = cst
        cookies.append(c)

    # --- giant cookie: Dino brings it -------------------------------------------------------
    g = s.prop('cookie', x=GIANT[0], z=GIANT[1], y=0.1, scale=3.2, col=(0.88, 0.62, 0.3))
    g.base['visible'] = 0.0
    g.set(DBACK, visible=1.0)
    g.dyn = True
    gorig = g.state

    def gst(t):
        s0 = gorig(t)
        if t < GPUT:
            d = dino.state(t)
            sc = d['scale']
            s0['x'] = d['x']
            s0['z'] = d['z']
            s0['y'] = tl.ground_h(d['x'], d['z']) + (d['hop'] + 2.5) * sc
            s0['rot'] = d['rot']
        elif t < GPUT + 0.6:
            d = dino.state(GPUT)
            u = (t - GPUT) / 0.6
            u = u * u * (3 - 2 * u)
            x0, z0 = d['x'], d['z']
            y0 = tl.ground_h(x0, z0) + 2.5 * d['scale']
            y1 = tl.ground_h(GIANT[0], GIANT[1]) + 0.09
            s0['x'] = x0 + (GIANT[0] - x0) * u
            s0['z'] = z0 + (GIANT[1] - z0) * u
            s0['y'] = y0 + (y1 - y0) * u + 0.3 * math.sin(math.pi * u)
        else:
            s0['x'], s0['z'] = GIANT
            s0['y'] = tl.ground_h(GIANT[0], GIANT[1]) + 0.09
            n = sum(1 for b in BITES if t > b)
            s0['scale'] *= 1 - 0.12 * n
        return s0
    g.state = gst

    # --- crumbs on Dino's face --------------------------------------------------------------
    for k, (ox, oy) in enumerate([(-0.14, 0.0), (0.06, -0.05), (0.17, 0.03)]):
        cr = s.prop('dot', x=0, z=0, y=1.0, scale=1.5, col=(0.95, 0.72, 0.4))
        cr.base['visible'] = 0.0
        cr.set(EAT0 + 0.6, visible=1.0)
        cr.set(SORRY + 2.2, visible=0.0)
        cr.dyn = True

        def crs(t, ox=ox, oy=oy, orig=cr.state):
            s0 = orig(t)
            d = dino.state(t)
            sc, r = d['scale'], d['rot']
            fx, fz = math.sin(r), math.cos(r)
            s0['x'] = d['x'] + (fx * 0.8 + fz * ox) * sc
            s0['z'] = d['z'] + (fz * 0.8 - fx * ox) * sc
            s0['y'] = tl.ground_h(d['x'], d['z']) + (d['hop'] + 1.47 + oy) * sc
            return s0
        cr.state = crs

    # 0-4: Avellana smiles at the camera
    av.express(0.2, GONE0, happy=1.0, mouth=0.6)
    av.wave(0.6, 2.6, 'R')
    # 4-17: one, two, three, four, five cookies
    for k, (cx, cz) in enumerate(CK):
        t = T_C[k]
        av.walk(t - 1.6, t - 0.8, cx, AV[1])
        av.face(t - 0.75, 0.0, dur=0.2)
        av.to(t - 0.7, t - 0.5, armL=90, armR=90)
        av.to(t - 0.3, t - 0.1, armL=-30, armR=-30)
        av.look(t - 0.7, t + 0.6, y=-0.6)
        av.hop(t + 0.15, height=0.25, dur=0.3)
    av.jump_joy(T_C[4] + 0.9)
    # 17-20: off to fetch the milk
    av.walk(17.6, GONE0, DOOR[0], DOOR[1])
    av.set(GONE0, visible=0.0)
    # 18.6-24: Dino tiptoes in... and eats one!
    dino.walk(DINO0, EAT0 - 0.4, SEATS['dino'][0] + 0.55, SEATS['dino'][1] - 0.05, speed=4.5)
    dino.face(EAT0 - 0.35, 1.1, dur=0.25)
    dino.look(DINO0, EAT0 - 0.4, x=0.8, y=-0.3)
    dino.express(DINO0, EAT0, happy=0.6, mouth=0.2)
    dino.look(EAT0 - 0.3, EAT0 + 1.4, x=0.0, y=-0.5)
    dino.talk(EAT0, EAT0 + 1.4)
    dino.express(EAT0 + 1.3, CAUGHT, happy=1.0, mouth=0.4)
    dino.walk(EAT0 + 1.5, EAT0 + 2.2, SEATS['dino'][0], SEATS['dino'][1])
    dino.face(EAT0 + 2.25, V.face(SEATS['dino'][0], SEATS['dino'][1], BX, BZ, 0.55))
    # 24.4: friends arrive
    for j, (k, a) in enumerate(fr.items()):
        sx, sz = SEATS[k]
        a.walk(FR0 + 0.3 * j, FR0 + 3.2 + 0.3 * j, sx, sz)
        a.face(FR0 + 3.3 + 0.3 * j, V.face(sx, sz, BX, BZ, 0.55))
        a.express(FR0, 33.0, happy=1.0, mouth=0.6)
    fr['wini'].hop(FR0 + 3.8, height=0.4, dur=0.4)
    # 25.8: Avellana returns
    av.set(BACK0, visible=1.0)
    av.walk(BACK0, 28.6, AV[0], AV[1])
    av.face(28.65, 0.0)
    av.express(BACK0, 32.8, happy=1.0, mouth=0.6)
    # 29.8-33: counts 1, 2, 3, 4... and the other one?
    for k, t in enumerate(COUNT):
        cx, cz = CK[k + 1]
        av.look(t - 0.1, t + 0.7, x=max(-1.0, min(1.0, cx * 0.9)), y=-0.6)
        av.to(t - 0.1, t + 0.1, armR=100)
        av.to(t + 0.5, t + 0.7, armR=-30)
    av.express(33.0, CAUGHT + 0.4, sad=0.6, mouth=0.5)
    av.look(33.0, 33.8, x=-0.8, y=-0.5)
    av.shake(33.8, 34.6)
    for k, a in fr.items():
        a.look(33.2, 34.4, x=-0.3, y=-0.6)
        a.express(33.0, CAUGHT, sad=0.4, mouth=0.4)
    # 34.6: everyone turns to Dino... crumbs!
    for k, a in dict(fr, avellana=av).items():
        a.look(CAUGHT, SORRY + 1.6, x=-0.9, y=0.0)
        a.express(CAUGHT, CAUGHT + 1.5, sad=0.0, happy=0.0, mouth=0.7)
    dino.express(CAUGHT, SORRY + 1.5, sad=1.0, mouth=0.3)
    dino.face(CAUGHT, 0.2, dur=0.4)
    dino.look(CAUGHT + 0.4, SORRY, x=0.3, y=-0.5)
    dino.add(lambda t: {'sy': -0.06 * math.sin(min(1.0, (t - CAUGHT) / 0.6) * math.pi / 2)} if CAUGHT < t < SORRY + 1.5 else {})
    # 37: Dino says sorry; Avellana forgives him
    dino.talk(SORRY, SORRY + 1.4)
    av.express(SORRY + 1.5, DUR, happy=1.0, mouth=0.6)
    for k, a in fr.items():
        a.express(SORRY + 1.5, DUR, happy=1.0, mouth=0.6)
    V.hearts(s, SORRY + 1.6, -1.0, 0.4, n=3, seed=9, y=1.8, dur=2.4)
    # 40-46: Dino has an idea: runs to the house and brings a GIANT cookie
    dino.jump_joy(SORRY + 1.8)
    dino.express(SORRY + 1.5, DUR, happy=1.0, mouth=0.7)
    dino.walk(DGO0, DGONE, DOOR[0], DOOR[1], speed=6.0)
    dino.set(DGONE, visible=0.0)
    dino.set(DBACK, visible=1.0)
    dino.walk(DBACK, GPUT - 0.3, 0.95, -0.95, speed=4.0)
    dino.to(DBACK, DBACK + 0.3, armL=150, armR=150)
    dino.to(GPUT, GPUT + 0.4, armL=-20, armR=-20)
    dino.face(GPUT - 0.25, -0.3)
    for k, a in everyone.items():
        if k != 'dino':
            a.look(DGO0, DGONE, x=0.9, y=0.2)
            a.look(DBACK, GPUT + 0.6, x=0.6, y=0.3)
    # 47-53: they cheer and share, bite by bite
    for j, (k, a) in enumerate(everyone.items()):
        a.jump_joy(GPUT + 0.9 + 0.15 * j)
        a.look(GPUT + 1.8, 53.0, y=-0.6)
    for j, b in enumerate(BITES):
        k = list(everyone)[j % 5]
        everyone[k].talk(b - 0.1, b + 0.7)
    # 54-62: happy dance
    V.confetti(s, 54.0, 0.0, 0.4, y=3.0, n=12, seed=4)
    V.hearts(s, 54.4, 0.6, 0.3, n=4, seed=8, y=2.0, dur=3.0)
    for j, (k, a) in enumerate(everyone.items()):
        a.dance(54.6, DUR, bpm=112, style=j % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 2.2, 5.6), (0.0, 0.7, 0.0), 66)
        c(T_C[0] - 1.8, (0.0, 2.4, 4.8), (0.0, 0.5, 0.3), 64)
        c(17.4, (1.4, 2.6, 6.6), (1.8, 0.8, -1.4), 70)
        c(DINO0 + 0.4, (-2.2, 1.6, 5.0), (-2.4, 0.8, 1.0), 64)
        c(EAT0 - 0.6, (-1.2, 1.5, 4.4), (-1.3, 0.8, 1.0), 60)
        c(FR0 + 0.8, (0.0, 2.8, 7.4), (0.0, 0.6, 0.0), 72)
        c(COUNT[0] - 0.6, (0.0, 2.4, 4.6), (0.0, 0.5, 0.2), 64)
        c(CAUGHT, (-1.6, 1.4, 4.4), (-1.8, 1.0, 1.0), 58)
        c(SORRY + 1.4, (0.0, 2.6, 7.2), (0.0, 0.8, 0.0), 72)
        c(DBACK + 0.6, (-0.4, 2.2, 5.0), (1.6, 1.2, -1.4), 64)
        c(GPUT + 0.8, (0.0, 3.4, 5.8), (0.0, 0.4, 0.2), 68)
        c(54.0, (0.0, 2.6, 7.6), (0.0, 1.0, 0.0), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.6, 6.8), (0.0, 0.6, 0.0), 50), None),
        (T_C[0] - 1.8, 'cut', ((0.0, 2.2, 4.6), (0.0, 0.6, 0.1), 50), None),
        (17.4, 'cut', ((1.0, 2.4, 7.0), (1.6, 0.8, -1.2), 50), None),
        (DINO0 + 0.4, 'cut', ((-2.8, 1.6, 5.6), (-2.6, 0.8, 0.8), 50), None),
        (EAT0 - 0.6, 'cut', ((-1.1, 1.5, 4.4), (-1.3, 0.8, 1.0), 50), None),
        (FR0 + 0.8, 'cut', ((0.0, 2.6, 7.4), (0.0, 0.6, 0.0), 50), None),
        (COUNT[0] - 0.6, 'cut', ((0.0, 2.3, 4.6), (0.0, 0.6, 0.2), 50), None),
        (CAUGHT, 'cut', ((-1.4, 1.4, 4.2), (-1.8, 1.0, 1.0), 50), None),
        (SORRY + 1.4, 'cut', ((0.0, 2.6, 7.4), (0.0, 0.7, 0.0), 50), None),
        (DBACK + 0.6, 'cut', ((-1.6, 2.4, 5.0), (1.6, 1.1, -1.6), 50), None),
        (GPUT + 0.8, 'cut', ((0.0, 3.4, 6.0), (0.0, 0.4, 0.2), 50), None),
        (53.8, 'cut', ((0.0, 2.8, 8.0), (0.0, 0.9, 0.0), 50), None),
        (53.9, 'move', ((0.0, 2.4, 7.0), (0.0, 0.9, 0.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 18.4, gain=0.6, seed=291)
    m.put(0.8, sfx.voice('avellana', 'happy', 3, seed=1))
    for k, t in enumerate(T_C):
        m.put(t - 0.5, sfx.whoosh(0.2, 0.08))
        m.put(t, sfx.pop(0.22))
        m.put(t + 0.2, sfx.bell(660 + 110 * k, 0.5, 0.06))
    m.put(T_C[4] + 1.0, sfx.voice('avellana', 'laugh', 4, seed=2))
    m.put(17.8, sfx.voice('avellana', 'talk', 4, seed=3))
    # sneaky Dino: plucked tiptoes
    for k in range(int((EAT0 - DINO0) / 0.42)):
        m.put(DINO0 + 0.42 * k, sfx.bell(330 if k % 2 else 392, 0.25, 0.05))
    for k in range(5):
        m.put(EAT0 + 0.25 * k, sfx.shaker(0.07))
        m.put(EAT0 + 0.25 * k + 0.1, sfx.pop(0.08))
    m.put(EAT0 + 1.4, sfx.voice('dino', 'happy', 2, seed=4))
    sfx.music_calm(m, FR0, CAUGHT, gain=0.55, seed=292)
    m.put(FR0 + 0.4, sfx.voice('wini', 'happy', 3, seed=5))
    m.put(FR0 + 1.0, sfx.voice('lola', 'happy', 3, seed=6))
    for k, t in enumerate(COUNT):
        m.put(t, sfx.bell(523.25 + 70 * k, 0.4, 0.07))
        m.put(t + 0.05, sfx.voice('avellana', 'talk', 1, amp=0.12, seed=10 + k))
    m.put(33.1, sfx.voice('avellana', 'sad', 3, seed=15))
    m.put(CAUGHT, sfx.bell(196, 0.9, 0.08))
    m.put(CAUGHT + 0.2, sfx.voice('tito', 'talk', 2, seed=16))
    m.put(SORRY, sfx.voice('dino', 'sad', 4, seed=17))
    m.put(SORRY + 1.6, sfx.sparkle(0.1))
    m.put(SORRY + 1.8, sfx.voice('avellana', 'happy', 3, seed=18))
    sfx.music(m, DGO0, 53.6, bpm=104, mood='happy', seed=293, gain=0.45, drums=False)
    for k in range(int((DGONE - DGO0) / 0.25)):
        m.put(DGO0 + 0.25 * k, sfx.shaker(0.04))
    m.put(DBACK + 0.2, sfx.voice('dino', 'laugh', 4, seed=19))
    m.put(GPUT + 0.5, sfx.pop(0.2))
    m.put(GPUT + 0.9, sfx.tada(0.14))
    for j, b in enumerate(BITES):
        m.put(b, sfx.shaker(0.06))
        m.put(b + 0.12, sfx.pop(0.1))
        m.put(b + 0.4, sfx.voice(['wini', 'lola', 'tito', 'avellana', 'dino'][j], 'happy', 2, amp=0.1, seed=20 + j))
    m.put(54.0, sfx.tada(0.16))
    sfx.music(m, 54.2, DUR, bpm=112, mood='happy', seed=294, gain=0.55, drums=True)
    m.put(54.4, sfx.voice('wini', 'laugh', 4, seed=30)); m.put(54.8, sfx.voice('dino', 'laugh', 4, seed=31))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stga_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
