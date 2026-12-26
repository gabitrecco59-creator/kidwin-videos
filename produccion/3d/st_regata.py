"""Cuento: La carrera de barquitos — Tito, Pío y Avellana ponen sus barquitos en el estanque. El Abuelo
Musgo cuenta 3, 2, 1... ¡a soplar! El de Pío da vueltas, el de Tito va adelante... llega Dino, sopla
fuerte y los tres cruzan la meta juntos. ¡Empate! Una estrella para cada uno: 1, 2, 3 y 4. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'La carrera de barquitos'
HOOK = ['¿Quién', 'llega primero?']
END = '¡Todos ganamos!'
PX, PZ, PS = 4.5, -1.8, 2.8
LANES = [-0.95, -1.75, -2.55]
X0, XF = 2.5, 6.6
WHO = ['tito', 'pio', 'avellana']
BCOL = [(0.95, 0.3, 0.3), (1.0, 0.82, 0.2), (0.3, 0.55, 1.0)]
PUT = 4.6
COUNT = [6.8, 7.6, 8.4]
GO = 9.2
DINO0 = 17.4
BLOWD = 21.0
FINISH = 23.2
STARS = [30.0 + 1.4 * k for k in range(4)]
ROUND = 40.0
SHORE = {'tito': (1.55, -0.95), 'pio': (1.55, -1.75), 'avellana': (1.55, -2.55)}
FINSH = {'tito': (7.5, -0.5), 'pio': (8.2, -1.3), 'avellana': (7.4, -2.3), 'dino': (2.4, 0.5)}
MUSGO = (8.0, -3.8)


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(COUNT):
        out.append((t, t + 0.75, [str(3 - k), '...']))
    out.append((GO, GO + 1.4, ['¡A soplar!']))
    out.append((FINISH + 0.2, FINISH + 2.6, ['¡Empate!']))
    for k, t in enumerate(STARS):
        out.append((t + 0.2, t + 1.2, [str(k + 1), 'estrella' if k == 0 else 'estrellas']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def blows(k):
    if k == 0:
        return [GO + 0.3 + 1.6 * j for j in range(7)]          # Tito: little puffs
    if k == 1:
        return [GO + 0.6, GO + 3.6]                           # Pío: two huge ones
    return [GO + 0.8 + 2.6 * j for j in range(4)]             # Avellana: steady


def race_x(k, t):
    """boat k's x along its lane during the race."""
    if t < GO:
        return X0
    x = X0
    if k == 0:
        for b in blows(0):
            x += 0.32 * ease((t - b) / 0.9)
    elif k == 1:
        x += 0.5 * ease((t - blows(1)[0]) / 1.2)
        x += 0.25 * ease((t - blows(1)[1]) / 1.2)
    else:
        for b in blows(2):
            x += 0.42 * ease((t - b) / 1.4)
    if t > BLOWD:
        x += (XF + 0.2 - x) * ease((t - BLOWD) / (FINISH - BLOWD))
    return x


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True, house=False)
    s.prop('puddle', x=PX, z=PZ, scale=PS)
    wy = tl.ground_h(PX, PZ) + 0.02
    for k in range(9):                                     # finish line: red and white beads
        z = -0.55 - 2.4 * k / 8
        s.prop('dot', x=XF, z=z, y=wy + 0.45, scale=2.6, col=(0.95, 0.2, 0.25) if k % 2 else (1, 1, 1))
    for z in (-0.4, -3.1):
        s.prop('mushroom', x=XF, z=z, scale=0.9)
    act = {}
    for k, w in enumerate(WHO):
        act[w] = s.actor(w, x=0.6 + 0.5 * k, z=0.5 - 0.1 * k, rot=0.0, scale=0.95 if w == 'avellana' else 1.0)
    musgo = s.actor('musgo', x=MUSGO[0], z=MUSGO[1], rot=-0.35, scale=0.95)
    dino = s.actor('dino', x=-5.4, z=0.6, rot=1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(DINO0, visible=1.0)
    for a in list(act.values()) + [musgo, dino]:
        a.base['y'] = 0.0

    boats = []
    for k, w in enumerate(WHO):
        b = s.prop('boat', x=0, z=0, y=1.0, scale=1.3, col=BCOL[k])
        b.dyn = True
        bo = b.state
        a = act[w]

        def bst(t, k=k, bo=bo, a=a):
            s0 = bo(t)
            lz = LANES[k]
            if t < PUT:                                        # held
                st = a.state(t)
                s0['x'] = st['x'] + 0.5
                s0['z'] = st['z'] + 0.25
                s0['y'] = tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.35) * st['scale']
                s0['rot'] = 0.0
                return s0
            if t < PUT + 0.5:
                st = a.state(PUT)
                u = (t - PUT) / 0.5
                x0, z0 = st['x'] + 0.5, st['z'] + 0.25
                s0['x'], s0['z'] = x0 + (X0 - x0) * u, z0 + (lz - z0) * u
                s0['y'] = wy + 0.4 * (1 - u) + 0.2 * math.sin(math.pi * u)
                s0['rot'] = 0.0
                return s0
            if t < ROUND:
                x = race_x(k, t)
                z = lz
                rot = 0.05 * math.sin(t * 2.0 + k)
                if k == 1 and blows(1)[0] < t:          # Pío's boat spins round and round
                    b0, b1 = blows(1)
                    rot += 2.5 * math.pi * ease((t - b0) / 3.6) + (1.75 * math.pi * ease((t - b1) / 3.0) if t > b1 else 0.0)
                    z += 0.15 * math.sin((t - b0) * 3) * (1 - ease((t - b1 - 2.0) / 2.0))
                if t > BLOWD:
                    rot = rot % (2 * math.pi)
                    rot = rot * (1 - ease((t - BLOWD) / 0.8))
                s0['x'], s0['z'] = x, z
                s0['y'] = wy + 0.03 * math.sin(t * 2.4 + k)
                if BLOWD < t < FINISH + 0.6:
                    s0['y'] += 0.06 * math.sin((t - BLOWD) * 9)
                s0['rot'] = rot
                return s0
            ang = (t - ROUND) * 0.55 + k * 2 * math.pi / 3           # sailing in a circle at the end
            s0['x'] = PX + 1.6 * math.cos(ang)
            s0['z'] = PZ + 1.0 * math.sin(ang)
            s0['y'] = wy + 0.03 * math.sin(t * 2.4 + k)
            s0['rot'] = -ang + math.pi
            u = ease((t - ROUND) / 1.5)
            if u < 1:
                x1, z1 = XF + 0.2, LANES[k]
                s0['x'] = x1 + (s0['x'] - x1) * u
                s0['z'] = z1 + (s0['z'] - z1) * u
            return s0
        b.state = bst
        boats.append(b)

    # 0-4.6: each one shows a boat, then puts it on the water
    for k, w in enumerate(WHO):
        a = act[w]
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
        a.hop(1.0 + 0.4 * k, height=0.4, dur=0.4)
        a.walk(2.6, PUT - 0.1, *SHORE[w])
        a.face(PUT, 1.57, dur=0.25)
    V.splash(s, PUT + 0.5, X0, LANES[1], n=10, seed=3, scale=0.7)
    # 6.8: Musgo counts 3, 2, 1
    musgo.express(0.2, DUR, happy=1.0, mouth=0.5)
    for t in COUNT:
        musgo.hop(t, height=0.25, dur=0.3)
        musgo.talk(t, t + 0.4)
    musgo.to(GO - 0.3, GO, armL=130, armR=130)
    musgo.to(GO + 0.8, GO + 1.1, armL=0, armR=0)
    for w in WHO:
        act[w].look(COUNT[0] - 0.3, GO, x=0.6, y=0.2)
    # 9.2-21: blow!
    for k, w in enumerate(WHO):
        a = act[w]
        for b in blows(k):
            big = 0.16 if k == 1 else 0.08
            a.express(b - 0.5, b - 0.05, mouth=0.15, happy=0.3)
            a.add(lambda t, b=b, big=big: {'sy': big * math.sin(math.pi * min(1, max(0, (t - b + 0.5) / 0.45)))} if b - 0.5 < t < b else {})
            a.express(b, b + 0.6, mouth=0.6, blink=0.6)
        a.look(GO, FINISH + 0.5, x=0.4, y=-0.3)
    act['pio'].express(GO + 2.0, BLOWD, sad=0.6, mouth=0.4)
    act['pio'].shake(GO + 4.6, GO + 5.6)
    # 17.4: Dino arrives and blows... a lot!
    dino.walk(DINO0, DINO0 + 3.0, 1.2, -1.75)
    dino.face(DINO0 + 3.05, 1.57, dur=0.3)
    dino.express(DINO0, DUR, happy=1.0, mouth=0.7)
    dino.express(BLOWD - 0.9, BLOWD - 0.05, mouth=0.15, happy=0.2)
    dino.add(lambda t: {'sy': 0.2 * math.sin(math.pi * min(1, max(0, (t - BLOWD + 0.9) / 0.8)))} if BLOWD - 0.9 < t < BLOWD else {})
    dino.express(BLOWD, BLOWD + 1.2, mouth=1.0, blink=0.7)
    V.splash(s, BLOWD + 0.3, X0 + 1.0, LANES[1], n=14, seed=5, scale=1.0)
    for w in WHO:
        act[w].hop(BLOWD + 0.2, height=0.45, dur=0.4)
        act[w].look(BLOWD + 0.2, FINISH + 1.0, x=0.7, y=-0.1)
    # 23.2: a tie! Everyone runs to the finish line
    musgo.jump_joy(FINISH + 0.1)
    V.confetti(s, FINISH + 0.1, XF, -1.6, y=2.6, n=10, seed=6)
    for k, w in enumerate(WHO):
        a = act[w]
        a.jump_joy(FINISH + 0.2 + 0.15 * k)
        fx, fz = FINSH[w]
        a.walk(FINISH + 1.4 + 0.3 * k, FINISH + 4.8 + 0.3 * k, fx, fz, speed=4.0)
        a.face(FINISH + 4.9 + 0.3 * k, V.face(fx, fz, MUSGO[0], MUSGO[1], 0.6))
    dino.walk(FINISH + 1.4, FINISH + 3.4, *FINSH['dino'])
    dino.face(FINISH + 3.5, 0.6)
    # 30: a star for each one (and one for Dino)
    stars = []
    for k, w in enumerate(WHO + ['dino']):
        st = s.prop('star', x=0, z=0, y=1.0, scale=0.55, col=(1.0, 0.85, 0.15))
        st.base['visible'] = 0.0
        st.set(STARS[k] - 0.6, visible=1.0)
        st.dyn = True
        so = st.state
        tgt = act.get(w, dino)

        def sst(t, so=so, k=k, tgt=tgt):
            s0 = so(t)
            m = musgo.state(t)
            a = tgt.state(t)
            top = 2.55 * 0.9 if tgt is dino else 1.45
            p1 = (a['x'], tl.ground_h(a['x'], a['z']) + (a['hop'] + top) * a['scale'] + 0.35, a['z'])
            p0 = (m['x'], tl.ground_h(m['x'], m['z']) + 1.4, m['z'])
            u = ease((t - STARS[k] + 0.6) / 0.6)
            s0['x'] = p0[0] + (p1[0] - p0[0]) * u
            s0['y'] = p0[1] + (p1[1] - p0[1]) * u + 0.8 * math.sin(math.pi * u)
            s0['z'] = p0[2] + (p1[2] - p0[2]) * u
            s0['p1'] = t * 1.4
            return s0
        st.state = sst
    for k, w in enumerate(WHO + ['dino']):
        a = act.get(w, dino)
        a.hop(STARS[k] + 0.05, height=0.4, dur=0.4)
        a.look(STARS[k] - 0.4, STARS[k] + 1.2, y=0.9)
    musgo.to(STARS[0] - 0.6, STARS[0] - 0.4, armR=110)
    musgo.to(STARS[3] + 0.4, STARS[3] + 0.7, armR=0)
    V.hearts(s, 36.4, 7.6, -1.2, n=4, seed=7, y=2.2, dur=3.0)
    # 40-62: the boats sail in a circle; everyone dances on the shore
    for j, (w, a) in enumerate(list(act.items()) + [('dino', dino), ('musgo', musgo)]):
        a.dance(44.0, DUR, bpm=110, style=j % 3)
    V.confetti(s, 50.0, PX, PZ + 1.0, y=3.0, n=10, seed=9)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (1.2, 1.3, 4.0), (1.1, 0.8, 0.4), 62)
        c(PUT - 0.6, (0.4, 1.6, 1.6), (2.6, 0.5, -1.8), 66)
        c(COUNT[0] - 0.3, (7.0, 1.4, 0.2), (7.9, 0.9, -3.7), 62)
        c(GO - 0.1, (0.2, 1.8, 0.8), (3.4, 0.3, -1.8), 66)
        c(GO + 4.4, (3.6, 1.6, 1.6), (3.4, 0.3, -1.8), 66)
        c(DINO0 + 2.6, (0.0, 1.6, 1.2), (1.4, 1.2, -1.6), 66)
        c(BLOWD + 0.4, (5.2, 2.2, 2.6), (5.6, 0.2, -1.8), 70)
        c(FINISH + 1.2, (4.6, 2.0, 5.6), (5.0, 0.4, -1.6), 74)
        c(STARS[0] - 0.8, (6.6, 1.8, 2.6), (7.7, 1.2, -1.6), 66)
        c(STARS[3] - 0.8, (2.4, 1.7, 4.2), (2.4, 1.4, 0.5), 64)
        c(ROUND, (4.5, 2.6, 4.6), (4.5, 0.2, -1.8), 72)
        c(48.0, (6.6, 1.8, 2.6), (7.7, 1.2, -1.6), 66)
        c(54.0, (4.5, 2.6, 5.2), (4.5, 0.4, -1.6), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((2.6, 1.6, 5.6), (2.6, 0.7, -0.6), 50), None),
        (PUT - 0.6, 'cut', ((0.4, 1.7, 2.6), (2.8, 0.4, -1.8), 50), None),
        (COUNT[0] - 0.3, 'cut', ((6.4, 1.5, 0.4), (7.8, 0.9, -3.6), 50), None),
        (GO - 0.1, 'cut', ((4.4, 2.6, 4.6), (4.2, 0.2, -1.8), 50), None),
        (DINO0 + 2.6, 'cut', ((0.2, 1.8, 2.8), (1.6, 1.0, -1.6), 50), None),
        (BLOWD + 0.4, 'cut', ((4.6, 2.6, 4.6), (4.6, 0.2, -1.8), 50), None),
        (FINISH + 1.4, 'cut', ((5.4, 2.0, 5.0), (6.6, 0.5, -1.4), 50), None),
        (STARS[0] - 0.8, 'cut', ((5.6, 1.9, 3.2), (7.6, 1.1, -1.8), 50), None),
        (STARS[3] - 0.8, 'cut', ((1.6, 1.8, 4.6), (2.4, 1.3, 0.4), 50), None),
        (ROUND, 'cut', ((4.5, 2.8, 6.4), (4.8, 0.4, -1.6), 50), None),
        (ROUND + 0.1, 'move', ((4.5, 2.4, 5.6), (4.8, 0.4, -1.6), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, COUNT[0], gain=0.55, seed=361)
    m.put(1.0, sfx.voice('tito', 'happy', 3, seed=1))
    m.put(1.4, sfx.voice('pio', 'happy', 2, seed=2))
    m.put(PUT + 0.5, sfx.pop(0.12))
    for k, t in enumerate(COUNT):
        m.put(t, sfx.bell(392 + 98 * k, 0.6, 0.09))
        m.put(t + 0.05, sfx.voice('musgo', 'talk', 1, amp=0.12, seed=3 + k))
    m.put(GO, sfx.tada(0.14))
    sfx.music(m, GO + 0.2, BLOWD - 0.6, bpm=104, mood='happy', seed=362, gain=0.4, drums=False)
    for k in range(3):
        for b in blows(k):
            m.put(b, sfx.whoosh(0.5 if k == 1 else 0.3, 0.08 if k == 1 else 0.05))
    m.put(GO + 2.0, sfx.voice('pio', 'sad', 3, amp=0.12, seed=6))
    m.put(DINO0 + 0.4, sfx.voice('dino', 'happy', 3, seed=7))
    m.put(BLOWD - 0.8, sfx.sweep(200, 500, 0.8, 0.05))
    m.put(BLOWD, sfx.whoosh(1.2, 0.14))
    m.put(BLOWD + 0.3, sfx.voice('avellana', 'gasp', 2, seed=8))
    m.put(FINISH, sfx.tada(0.18))
    m.put(FINISH + 0.3, sfx.voice('tito', 'laugh', 4, seed=9))
    sfx.music_calm(m, FINISH + 1.0, ROUND, gain=0.45, seed=363)
    for k, t in enumerate(STARS):
        m.put(t, sfx.bell(659.25 * 2 ** ([0, 2, 4, 7][k] / 12), 0.7, 0.09))
        m.put(t + 0.05, sfx.sparkle(0.06))
    m.put(36.4, sfx.sparkle(0.08))
    sfx.music(m, ROUND + 0.2, DUR, bpm=110, mood='happy', seed=364, gain=0.55, drums=True)
    m.put(44.4, sfx.voice('dino', 'laugh', 4, seed=10)); m.put(44.8, sfx.voice('avellana', 'laugh', 4, seed=11))
    m.put(50.0, sfx.tada(0.12))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'strg_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
