"""Cuento: Los lunares de Pipa — Pipa se mira en el charco y su caparazón le parece muy simple. Sus amigos
le pintan lunares: 1 rojo (Wini), 2 amarillo (Pío), 3 azul (Lola), 4 verde (Tito), 5 rosa (Avellana)...
¡y Dino le pone una estrella! Pipa se mira otra vez: ¡qué linda! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Los lunares de Pipa'
HOOK = ['¿De qué color', 'es el lunar?']
END = '¡Pipa de colores!'
P0 = (0.7, -0.3)
PUDDLE = (-1.0, 0.5)
LOOK1 = 3.6
IDEA = 7.0
T_D = [9.6 + 3.2 * k for k in range(5)]
WHO = ['wini', 'pio', 'lola', 'tito', 'avellana']
DCOL = [(1.0, 0.25, 0.25), (1.0, 0.85, 0.15), (0.3, 0.5, 1.0), (0.3, 0.8, 0.35), (1.0, 0.5, 0.8)]
DNAME = ['rojo', 'amarillo', 'azul', 'verde', 'rosa']
DOTS = [(0.35, -0.2), (0.05, 0.32), (-0.25, -0.3), (0.42, 0.28), (-0.12, 0.05)]   # (dy, dz) on the shell side
STAR = 25.8
LOOK2 = 30.0
PARADE = 35.4
START = {'wini': (-1.8, -1.3), 'pio': (-0.5, -1.7), 'lola': (2.5, -1.3), 'tito': (3.4, -0.4), 'avellana': (-2.9, -0.5)}
PAINT = {'wini': (0.95, 0.75), 'pio': (1.45, 0.65), 'lola': (0.5, 0.8), 'tito': (1.3, 0.75), 'avellana': (0.75, 0.75)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(T_D):
        out.append((t + 0.2, t + 2.2, [str(k + 1), DNAME[k]]))
    out.append((STAR + 0.2, STAR + 2.2, ['6', '¡una estrella!']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True, house=True)
    s.prop('puddle', x=PUDDLE[0], z=PUDDLE[1], scale=1.2)
    pipa = s.actor('pipa', x=P0[0], z=P0[1], rot=-1.57)
    act = {w: s.actor(w, x=x, z=z, rot=V.face(x, z, P0[0], P0[1], 0.6), scale=0.95 if w in ('lola', 'avellana') else 1.0)
           for w, (x, z) in START.items()}
    dino = s.actor('dino', x=7.0, z=0.4, rot=-1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(STAR - 2.6, visible=1.0)
    everyone = dict(act, pipa=pipa, dino=dino)

    def shell_pt(t, dy, dz, out=1.03):
        st = pipa.state(t)
        r, sc = st['rot'], st['scale']
        u = 1 - (dy / 0.74) ** 2 - (dz / 0.74) ** 2
        lx = 0.5 * math.sqrt(max(0.0, u)) * out
        ly = 0.92 + dy
        lz = -0.30 + dz
        wx = (math.cos(r) * lx + math.sin(r) * lz) * sc
        wz = (-math.sin(r) * lx + math.cos(r) * lz) * sc
        return st['x'] + wx, tl.ground_h(st['x'], st['z']) + (st['hop'] + ly) * sc + st.get('sy', 0.0) * 0, st['z'] + wz

    # paints held by each friend, and the dots they leave
    for k, w in enumerate(WHO):
        a = act[w]
        paint = s.prop('ball', x=0, z=0, y=1.0, scale=0.32, col=DCOL[k], p2=1.0)
        paint.base['visible'] = 0.0
        paint.set(IDEA + 0.3 + 0.2 * k, visible=1.0)
        paint.set(T_D[k] + 0.05, visible=0.0)
        paint.dyn = True
        po = paint.state

        def pst(t, po=po, a=a):
            s0 = po(t)
            st = a.state(t)
            r, sc = st['rot'], st['scale']
            ox, oz = 0.55, 0.3
            s0['x'] = st['x'] + (math.cos(r) * ox + math.sin(r) * oz) * sc
            s0['z'] = st['z'] + (-math.sin(r) * ox + math.cos(r) * oz) * sc
            s0['y'] = tl.ground_h(st['x'], st['z']) + (st['hop'] + 0.8) * sc
            return s0
        paint.state = pst
        dy, dz = DOTS[k]
        dot = s.prop('ball', x=0, z=0, y=1.0, scale=0.3, col=DCOL[k], p2=1.0)
        dot.base['visible'] = 0.0
        dot.set(T_D[k], visible=1.0)
        dot.dyn = True
        do = dot.state

        def dst(t, do=do, dy=dy, dz=dz, t0=T_D[k]):
            s0 = do(t)
            s0['x'], s0['y'], s0['z'] = shell_pt(t, dy, dz)
            s0['scale'] = 0.3 * (1 + 0.4 * math.sin(math.pi * min(1.0, (t - t0) / 0.3)))
            return s0
        dot.state = dst
    star = s.prop('star', x=0, z=0, y=1.0, scale=0.75, col=(1.0, 0.85, 0.15))
    star.base['visible'] = 0.0
    star.set(STAR - 0.6, visible=1.0)
    star.dyn = True
    so = star.state

    def sst(t):
        s0 = so(t)
        top = shell_pt(t, 0.74, 0.0, 0.0)
        top = (top[0], top[1] + 0.12, top[2])
        if t < STAR:
            d = dino.state(t)
            a0 = (d['x'] - 0.3, tl.ground_h(d['x'], d['z']) + 1.4, d['z'] + 0.3)
            u = ease((t - STAR + 0.6) / 0.6)
            s0['x'] = a0[0] + (top[0] - a0[0]) * u
            s0['y'] = a0[1] + (top[1] - a0[1]) * u + 0.6 * math.sin(math.pi * u)
            s0['z'] = a0[2] + (top[2] - a0[2]) * u
        else:
            s0['x'], s0['y'], s0['z'] = top
        s0['p1'] = t * 1.2
        return s0
    star.state = sst

    # 0-7: Pipa looks at herself in the puddle... a bit sad
    pipa.express(0.2, LOOK1, happy=0.6, mouth=0.4)
    pipa.walk(LOOK1 - 2.4, LOOK1, PUDDLE[0] + 1.2, PUDDLE[1] - 0.3, speed=0.8)
    pipa.face(LOOK1 + 0.05, -1.57)
    pipa.look(LOOK1, IDEA, y=-0.8)
    pipa.express(LOOK1 + 0.4, IDEA + 2.4, sad=0.9, mouth=0.3, happy=0.0)
    pipa.walk(IDEA + 0.6, IDEA + 2.4, *P0, speed=0.8)
    pipa.face(IDEA + 2.45, -1.57)
    for w, a in act.items():
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
        a.look(LOOK1, IDEA, x=0.6, y=-0.2)
    # 7: Wini has an idea; everyone brings a paint
    act['wini'].jump_joy(IDEA)
    for w, a in act.items():
        a.express(IDEA, DUR, happy=1.0, mouth=0.7)
    # 9.6-24: one dot each: 1 red ... 5 pink
    for k, w in enumerate(WHO):
        a = act[w]
        t = T_D[k]
        px, pz = P0[0] + 1.45 + (0.25 if w in ('wini', 'tito') else 0.0), P0[1] + 0.35
        a.walk(t - 1.6, t - 0.5, px, pz)
        a.face(t - 0.45, -1.35)
        a.to(t - 0.4, t - 0.05, armR=110)
        a.to(t + 0.4, t + 0.7, armR=0)
        a.hop(t + 0.5, height=0.35, dur=0.35)
        bx, bz = START[w]
        a.walk(t + 1.0, t + 2.2, bx, bz)
        a.face(t + 2.25, V.face(bx, bz, P0[0], P0[1], 0.6))
        pipa.look(t - 0.8, t + 0.4, x=0.6, y=0.2)
        pipa.express(t + 0.1, t + 1.6, happy=1.0, mouth=0.9, sad=0.0)
        for w2, b in act.items():
            if b is not a:
                b.look(t - 0.6, t + 1.0, x=0.0, y=0.0)
    # 25.8: Dino adds a star on top
    dino.walk(STAR - 2.6, STAR - 0.8, P0[0] + 1.6, P0[1] + 0.5)
    dino.face(STAR - 0.75, -1.0)
    dino.express(STAR - 2.6, DUR, happy=1.0, mouth=0.7)
    dino.to(STAR - 0.8, STAR - 0.6, armR=120)
    dino.to(STAR + 0.2, STAR + 0.5, armR=0)
    for w, a in act.items():
        a.jump_joy(STAR + 0.3 + 0.1 * WHO.index(w))
    # 30: Pipa looks again... how pretty!
    pipa.walk(LOOK2 - 2.6, LOOK2, PUDDLE[0] + 1.2, PUDDLE[1] - 0.3, speed=0.8)
    pipa.face(LOOK2 + 0.05, -1.57)
    pipa.look(LOOK2, LOOK2 + 2.0, y=-0.8)
    pipa.express(LOOK2 + 0.6, DUR, happy=1.0, mouth=1.0, sad=0.0)
    pipa.jump_joy(LOOK2 + 1.6)
    V.hearts(s, LOOK2 + 1.8, PUDDLE[0] + 1.2, PUDDLE[1] - 0.3, n=4, seed=3, y=1.8, dur=3.0)
    # 35.4: a proud little parade
    path = [(-2.4, 0.9), (-0.5, 1.6), (1.6, 1.2), (2.4, 0.0)]
    pipa.walk(PARADE, PARADE + 4.0, *path[0], speed=1.0)
    pipa.walk(PARADE + 4.0, PARADE + 7.0, *path[1], speed=1.0)
    pipa.walk(PARADE + 7.0, PARADE + 10.0, *path[2], speed=1.0)
    pipa.face(PARADE + 10.1, -0.9)
    for j, w in enumerate(WHO + ['dino']):
        a = everyone[w]
        lag = 1.1 * (j + 1)
        for i, (x, z) in enumerate(path[:3]):
            a.walk(PARADE + 3.0 * i + lag, PARADE + 3.0 * (i + 1) + lag, x - 0.6 * (j + 1) * 0.5, z + 0.3 * (j % 2), speed=1.6)
    # 50-62: dance
    V.confetti(s, 50.0, 0.6, 0.6, y=3.2, n=12, seed=6)
    for j, (w, a) in enumerate(everyone.items()):
        a.dance(51.0, DUR, bpm=112, style=j % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.4, 1.3, 4.0), (0.3, 0.9, -0.2), 60)
        c(LOOK1 - 0.2, (-0.2, 1.4, 3.6), (-0.1, 0.6, 0.2), 60)
        c(IDEA - 0.4, (0.0, 1.6, 6.0), (0.0, 1.0, 0.4), 70)
        for k, t in enumerate(T_D):
            c(t - 0.9, (P0[0] + 0.2, 1.4, P0[1] + 3.4), (P0[0] + 0.1, 0.9, P0[1]), 58)
        c(STAR - 1.2, (P0[0] + 0.6, 1.6, P0[1] + 4.0), (P0[0] + 0.6, 1.2, P0[1]), 62)
        c(LOOK2 - 0.6, (-0.2, 1.4, 3.6), (-0.1, 0.6, 0.2), 60)
        c(PARADE, (0.0, 1.9, 7.0), (0.0, 0.9, 0.6), 72)
        c(51.0, (0.4, 1.7, 6.0), (0.4, 1.1, 0.6), 70)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 1.6, 6.4), (0.2, 0.9, 0.0), 50), None),
        (LOOK1 - 0.2, 'cut', ((-0.4, 1.4, 3.8), (-0.2, 0.6, 0.2), 50), None),
        (IDEA - 0.4, 'cut', ((0.0, 1.8, 7.0), (0.0, 0.9, 0.4), 50), None),
        (T_D[0] - 0.9, 'cut', ((P0[0] + 0.2, 1.4, P0[1] + 4.0), (P0[0] + 0.2, 0.9, P0[1]), 50), None),
        (T_D[2] - 0.9, 'cut', ((P0[0] - 0.4, 1.5, P0[1] + 4.2), (P0[0] + 0.1, 0.9, P0[1]), 50), None),
        (T_D[4] - 0.9, 'cut', ((P0[0] + 0.6, 1.5, P0[1] + 4.2), (P0[0] + 0.2, 0.9, P0[1]), 50), None),
        (STAR - 1.2, 'cut', ((P0[0] + 0.8, 1.6, P0[1] + 4.6), (P0[0] + 0.7, 1.1, P0[1]), 50), None),
        (LOOK2 - 0.6, 'cut', ((-0.4, 1.4, 3.8), (-0.2, 0.6, 0.2), 50), None),
        (PARADE, 'cut', ((0.0, 2.1, 8.0), (0.0, 0.8, 0.6), 50), None),
        (51.0, 'cut', ((0.2, 2.0, 7.6), (0.2, 1.1, 0.6), 50), None),
        (51.1, 'move', ((0.2, 1.8, 6.6), (0.2, 1.1, 0.6), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, IDEA, gain=0.55, seed=411)
    m.put(LOOK1 + 0.5, sfx.voice('pipa', 'sad', 3, seed=1))
    m.put(IDEA, sfx.sparkle(0.08))
    m.put(IDEA + 0.2, sfx.voice('wini', 'happy', 3, seed=2))
    sfx.music(m, IDEA + 1.0, PARADE, bpm=100, mood='happy', seed=412, gain=0.4, drums=False)
    for k, t in enumerate(T_D):
        m.put(t, sfx.pop(0.18))
        m.put(t + 0.05, sfx.bell(523.25 * 2 ** ([0, 2, 4, 5, 7][k] / 12), 0.6, 0.09))
        m.put(t + 0.3, sfx.voice('pipa', 'laugh', 2, amp=0.11, seed=10 + k))
    m.put(STAR - 2.2, sfx.voice('dino', 'happy', 3, seed=20))
    m.put(STAR, sfx.tada(0.14))
    m.put(STAR + 0.05, sfx.sparkle(0.1))
    m.put(LOOK2 + 0.6, sfx.voice('pipa', 'gasp', 2, seed=21))
    m.put(LOOK2 + 1.6, sfx.voice('pipa', 'laugh', 4, seed=22))
    m.put(LOOK2 + 1.8, sfx.sparkle(0.08))
    sfx.music(m, PARADE, 50.8, bpm=104, mood='happy', seed=413, gain=0.45, drums=True)
    m.put(50.0, sfx.tada(0.15))
    sfx.music(m, 51.0, DUR, bpm=112, mood='happy', seed=414, gain=0.55, drums=True)
    m.put(51.4, sfx.voice('lola', 'laugh', 4, seed=30)); m.put(51.8, sfx.voice('pipa', 'laugh', 4, seed=31))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stlu_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
