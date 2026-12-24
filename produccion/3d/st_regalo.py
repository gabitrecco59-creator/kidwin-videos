"""Cuento: El regalo de Pipa — Pipa, la caracolita, trae despacito un regalo enorme. Los amigos adivinan
qué hay adentro (¿una pelota? ¿una zanahoria? ¿una flor? ¿una manzana? ¿una nuez?) y Pipa dice que no.
3, 2, 1... ¡se abre y salen globos de colores, uno para cada uno! 1 a 6. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El regalo de Pipa'
HOOK = ['¿Qué hay', 'en el regalo?']
END = '¡Gracias, Pipa!'
GX, GZ, GS = 0.3, 0.1, 1.9                  # the gift
PIPA_END = (-1.3, 0.15)
ARRIVE = 9.4
FRIENDS = ['avellana', 'lola', 'wini', 'pio', 'tito']
SEAT = {'avellana': (-2.9, -0.85), 'lola': (-1.9, -1.25), 'wini': (0.3, -1.75), 'pio': (1.95, -1.25), 'tito': (2.9, 0.1)}
HEAD = {'avellana': 1.35, 'lola': 1.75, 'wini': 1.75, 'pio': 1.05, 'tito': 0.95}
GUESS = [('wini', 'ball', (1.0, 0.35, 0.35)), ('lola', 'carrot', None), ('tito', 'flower', (1.0, 0.5, 0.8)),
         ('pio', 'apple', None), ('avellana', 'nut', None)]
T_G = [11.6, 14.8, 18.0, 21.2, 24.4]
COUNT = [28.4, 29.2, 30.0]
OPEN = 30.8
BCOL = [(1.0, 0.25, 0.25), (1.0, 0.85, 0.15), (0.3, 0.8, 0.35), (0.3, 0.5, 1.0), (1.0, 0.5, 0.8), (1.0, 0.55, 0.15)]
BNAME = ['rojo', 'amarillo', 'verde', 'azul', 'rosa', 'naranja']
OWNER = ['avellana', 'lola', 'wini', 'pio', 'tito', 'pipa']
T_A = [33.4 + 0.85 * k for k in range(6)]     # each balloon reaches its friend
HUG = 40.4


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(COUNT):
        out.append((t, t + 0.75, [str(3 - k), '...']))
    for k, t in enumerate(T_A):
        out.append((t + 0.2, t + 0.95, [str(k + 1), BNAME[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True, house=True)
    pipa = s.actor('pipa', x=-5.8, z=0.15, rot=1.3)
    fr = {}
    for k in FRIENDS:
        x, z = SEAT[k]
        fr[k] = s.actor(k, x=x, z=z, rot=V.face(x, z, GX, GZ, 0.6), scale=0.95 if k in ('lola', 'avellana') else 1.0)
    everyone = dict(fr, pipa=pipa)

    # --- the gift: Pipa pushes it in, slowly ---------------------------------------------------
    g = s.prop('gift', x=GX, z=GZ, scale=GS, col=(0.95, 0.3, 0.35))
    g.dyn = True
    gorig = g.state

    def gst(t):
        s0 = gorig(t)
        if t < ARRIVE:
            p = pipa.state(t)
            s0['x'] = min(GX, p['x'] + 1.6)
            s0['z'] = GZ
            s0['rot'] = 0.05 * math.sin(t * 5)
        else:
            s0['x'], s0['z'] = GX, GZ
        s0['y'] = tl.ground_h(s0['x'], s0['z'])
        jig = 0.0
        for tg in T_G:                                   # it wiggles when someone guesses
            if tg + 0.4 < t < tg + 1.2:
                jig = 0.08 * math.sin((t - tg) * 30)
        s0['rot'] = s0.get('rot', 0.0) + jig
        s0['p1'] = 0.0 if t < OPEN else min(1.0, (t - OPEN) * 2.5)
        return s0
    g.state = gst

    # --- thought bubbles for each guess --------------------------------------------------------
    for j, (who, kind, col) in enumerate(GUESS):
        a = fr[who]
        t = T_G[j]
        h = HEAD[who]
        for k, (dy, sc) in enumerate([(0.15, 0.16), (0.38, 0.26)]):
            b = s.prop('bubble', x=0, z=0, y=1.0, scale=sc)
            b.base['visible'] = 0.0
            b.set(t + 0.2 + 0.15 * k, visible=1.0)
            b.set(t + 2.6, visible=0.0)
            V.follow(b, a, off=(0.25 + 0.1 * k, h + dy, 0.1))
        kw = dict(scale={'ball': 0.55, 'carrot': 0.9, 'flower': 1.6, 'apple': 0.8, 'nut': 1.9}[kind])
        if col:
            kw['col'] = col
        ic = s.prop(kind, x=0, z=0, y=1.0, **kw)
        ic.base['visible'] = 0.0
        ic.set(t + 0.55, visible=1.0)
        ic.set(t + 2.6, visible=0.0)
        V.follow(ic, a, off=(0.5, h + 0.62, 0.15))
        iorig = ic.state

        def ist(tt, iorig=iorig, t=t):
            s0 = iorig(tt)
            u = min(1.0, max(0.0, (tt - t - 0.55) / 0.25))
            s0['scale'] *= 0.3 + 0.7 * u + 0.15 * math.sin(min(1.0, u) * math.pi)
            s0['rot'] = 0.6 * math.sin(tt * 2.0)
            return s0
        ic.state = ist

    # --- balloons ----------------------------------------------------------------------------
    def hand_pos(who, t):
        a = everyone[who].state(t)
        r, sc = a['rot'], a['scale']
        ox, oy, oz = (0.42, 0.62, 0.15) if who != 'pipa' else (0.15, 0.85, 0.35)
        wx = (math.cos(r) * ox + math.sin(r) * oz) * sc
        wz = (-math.sin(r) * ox + math.cos(r) * oz) * sc
        return (a['x'] + wx, tl.ground_h(a['x'], a['z']) + (a['hop'] + oy) * sc, a['z'] + wz)

    for k in range(6):
        b = s.prop('balloon', x=GX, z=GZ, y=1.0, scale=0.62, col=BCOL[k])
        b.base['visible'] = 0.0
        b.set(OPEN + 0.25 * k, visible=1.0)
        b.dyn = True
        borig = b.state
        ang = -2.2 + 0.88 * k

        def bst(t, k=k, borig=borig, ang=ang):
            s0 = borig(t)
            t0 = OPEN + 0.25 * k
            gy = tl.ground_h(GX, GZ) + 0.75 * GS
            # rising out of the box and spreading
            u = min(1.0, max(0.0, (t - t0) / 1.6))
            ue = 1 - (1 - u) ** 2
            rx = GX + 0.9 * math.cos(ang) * ue
            rz = GZ + 0.35 * math.sin(ang) * ue
            ry = gy - 0.9 + 1.9 * ue
            a0, a1 = T_A[k] - 0.8, T_A[k]
            if t < a0:
                x, y, z = rx, ry + 0.06 * math.sin(t * 3 + k), rz
            else:
                hx, hy, hz = hand_pos(OWNER[k], t)
                w = min(1.0, (t - a0) / (a1 - a0))
                w = w * w * (3 - 2 * w)
                x, y, z = rx + (hx - rx) * w, ry + (hy - ry) * w, rz + (hz - rz) * w
                if t > a1:
                    y += 0.05 * math.sin(t * 2.6 + k)
            s0['x'], s0['y'], s0['z'] = x, y, z
            s0['p1'] = 0.25 * math.sin(t * 1.7 + k)
            return s0
        b.state = bst

    # 0-9: Pipa crawls in, slowly, pushing the big gift
    pipa.walk(0.6, ARRIVE - 0.3, PIPA_END[0], PIPA_END[1], speed=0.9)
    pipa.face(ARRIVE - 0.2, 0.55, dur=0.4)
    pipa.express(0.6, DUR, happy=1.0, mouth=0.5)
    for k, a in fr.items():
        a.look(0.8, ARRIVE + 0.5, x=-0.8, y=-0.2)
        a.express(0.8, DUR, happy=1.0, mouth=0.6)
    for j, k in enumerate(FRIENDS):
        fr[k].hop(ARRIVE + 0.2 + 0.18 * j, height=0.35, dur=0.4)
    # 11.6-27: who guesses what?
    for j, (who, kind, col) in enumerate(GUESS):
        t = T_G[j]
        a = fr[who]
        a.talk(t, t + 0.8)
        a.look(t + 0.2, t + 2.6, x=0.3, y=0.6)
        a.to(t + 0.1, t + 0.3, armR=60)
        a.to(t + 2.2, t + 2.4, armR=0)
        for k2, b in everyone.items():
            if b is not a:
                bx, bz = (SEAT[k2] if k2 in SEAT else PIPA_END)
                sx, sz = SEAT[who]
                b.look(t, t + 2.6, x=max(-1.0, min(1.0, (sx - bx) * 0.5)), y=0.1)
        pipa.shake(t + 1.6, t + 2.5)
        pipa.talk(t + 1.6, t + 2.4)
        a.express(t + 2.0, t + 2.9, sad=0.5, mouth=0.3)
    # 27.6: let's open it! 3, 2, 1...
    pipa.jump_joy(27.4)
    for k, a in everyone.items():
        a.look(COUNT[0] - 0.4, OPEN + 1.4, x=0.0, y=-0.3)
    for t in COUNT:
        for k, a in everyone.items():
            a.add(lambda tt, t=t: {'sy': 0.06 * math.sin((tt - t) / 0.75 * math.pi)} if t < tt < t + 0.75 else {})
    # 30.8: balloons!
    for k, a in everyone.items():
        a.express(OPEN, OPEN + 2.0, happy=1.0, mouth=1.0)
        a.look(OPEN + 0.3, T_A[0] - 0.4, y=0.8)
    for k in range(6):
        who = OWNER[k]
        a = everyone[who]
        a.look(T_A[k] - 1.0, T_A[k] + 0.2, y=0.6)
        if who != 'pipa':
            a.to(T_A[k] - 0.4, T_A[k], armR=120)
            a.hop(T_A[k] + 0.05, height=0.4, dur=0.4)
        else:
            a.jump_joy(T_A[k] + 0.05)
    # 40.4: everyone hugs Pipa: thank you!
    for j, k in enumerate(FRIENDS):
        sx, sz = SEAT[k]
        px, pz = PIPA_END
        tx = px + (sx - px) * 0.45
        tz = pz + (sz - pz) * 0.45
        fr[k].walk(HUG + 0.1 * j, HUG + 1.6 + 0.1 * j, tx, tz)
        fr[k].face(HUG + 1.7 + 0.1 * j, V.face(tx, tz, px, pz, 0.5))
        fr[k].look(HUG + 1.8, 46.0, x=0.0, y=-0.3)
    pipa.look(HUG + 1.0, 46.0, y=0.5)
    V.hearts(s, HUG + 2.0, PIPA_END[0], PIPA_END[1], n=4, seed=3, y=1.4, dur=3.0)
    # 46-62: balloon dance
    V.confetti(s, 50.0, 0.0, 0.0, y=3.2, n=12, seed=6)
    for j, (k, a) in enumerate(everyone.items()):
        a.dance(46.6, DUR, bpm=112, style=j % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (-4.4, 1.2, 3.8), (-5.0, 0.6, 0.15), 62)
        P1 = ((-0.6, 1.4, 4.4), (-0.6, 0.7, 0.15), 64)
        sh.append((0.4, 'move', P1, P1, ARRIVE - 0.9))
        c(ARRIVE - 0.8, (0.0, 2.0, 6.6), (0.0, 0.8, -0.4), 72)
        for j, (who, kind, col) in enumerate(GUESS):
            sx, sz = SEAT[who]
            h = HEAD[who]
            c(T_G[j] - 0.2, (sx * 0.85, h + 0.5, sz + 3.6), (sx, h * 0.6 + 0.5, sz), 60)
        c(27.2, (0.0, 2.0, 6.6), (0.0, 0.8, -0.4), 72)
        c(OPEN - 0.5, (0.3, 1.6, 4.6), (0.3, 1.5, 0.0), 66)
        c(T_A[0] - 0.4, (-1.2, 1.9, 5.0), (-1.6, 1.4, -0.4), 66)
        c(T_A[3] - 0.4, (1.6, 1.9, 5.0), (1.8, 1.4, -0.4), 66)
        c(T_A[5] - 0.4, (-0.6, 1.5, 4.2), (-0.7, 1.2, 0.5), 62)
        c(HUG + 1.4, (-0.6, 1.8, 5.0), (-0.7, 1.0, 0.2), 66)
        c(46.4, (0.0, 2.2, 7.4), (0.0, 1.4, -0.4), 74)
        c(52.0, (-1.4, 1.9, 4.8), (-1.4, 1.4, 0.0), 66)
        c(56.0, (0.0, 2.2, 7.4), (0.0, 1.4, -0.4), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 2.0, 7.6), (0.2, 0.7, -0.4), 50), None),
        (3.6, 'cut', ((-3.8, 1.2, 4.0), (-2.8, 0.5, 0.4), 50), None),
        (ARRIVE - 0.8, 'cut', ((0.2, 2.0, 7.0), (0.2, 0.7, -0.4), 50), None),
        (T_G[0] - 0.2, 'cut', ((0.3, 2.3, 2.6), (0.3, 1.6, -1.75), 50), None),
        (T_G[1] - 0.2, 'cut', ((-1.2, 2.6, 2.2), (-1.9, 1.5, -1.25), 50), None),
        (T_G[2] - 0.2, 'cut', ((3.0, 1.3, 3.6), (2.9, 0.9, 0.1), 50), None),
        (T_G[3] - 0.2, 'cut', ((2.1, 1.7, 2.8), (1.95, 1.1, -1.25), 50), None),
        (T_G[4] - 0.2, 'cut', ((-2.2, 1.9, 3.4), (-2.8, 1.25, 0.1), 50), None),
        (27.2, 'cut', ((0.2, 2.0, 7.0), (0.2, 0.7, -0.4), 50), None),
        (OPEN - 0.5, 'cut', ((0.3, 1.7, 5.0), (0.3, 1.3, 0.0), 50), None),
        (T_A[0] - 0.4, 'cut', ((0.2, 2.2, 7.8), (0.2, 1.3, -0.4), 50), None),
        (HUG + 1.4, 'cut', ((-0.4, 1.8, 5.2), (-0.6, 1.1, 0.0), 50), None),
        (46.4, 'cut', ((0.2, 2.3, 8.4), (0.2, 1.4, -0.4), 50), None),
        (46.5, 'move', ((0.2, 2.0, 7.4), (0.2, 1.3, -0.4), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 11.0, gain=0.6, seed=301)
    for k in range(int((ARRIVE - 0.6) / 0.7)):
        m.put(0.6 + 0.7 * k, sfx.marimba(196.0 if k % 2 else 164.8, 0.4, 0.06))
    m.put(1.2, sfx.voice('pipa', 'happy', 3, seed=1))
    m.put(ARRIVE + 0.3, sfx.voice('wini', 'happy', 3, seed=2))
    m.put(ARRIVE + 0.6, sfx.voice('lola', 'happy', 2, seed=3))
    sfx.music_calm(m, 11.0, 27.4, gain=0.45, seed=302)
    for j, (who, kind, col) in enumerate(GUESS):
        t = T_G[j]
        m.put(t, sfx.voice(who, 'talk', 3, seed=10 + j))
        m.put(t + 0.55, sfx.pop(0.14))
        m.put(t + 0.6, sfx.sparkle(0.05))
        m.put(t + 1.6, sfx.voice('pipa', 'talk', 2, amp=0.13, seed=20 + j))
        m.put(t + 1.7, sfx.boing(0.08))
    m.put(27.4, sfx.voice('pipa', 'laugh', 4, seed=30))
    for k, t in enumerate(COUNT):
        m.put(t, sfx.bell(392 + 98 * k, 0.6, 0.09))
    m.put(OPEN - 0.6, sfx.drumroll(0.6, 0.08))
    m.put(OPEN, sfx.tada(0.16))
    m.put(OPEN + 0.1, sfx.sparkle(0.12))
    for k in range(6):
        m.put(OPEN + 0.25 * k, sfx.pop(0.12))
        m.put(T_A[k], sfx.bell(523.25 * 2 ** ([0, 2, 4, 5, 7, 9][k] / 12), 0.7, 0.09))
        m.put(T_A[k] + 0.15, sfx.voice(OWNER[k], 'happy', 2, amp=0.12, seed=40 + k))
    sfx.music(m, OPEN + 0.4, 46.0, bpm=100, mood='happy', seed=303, gain=0.4, drums=False)
    m.put(HUG + 2.0, sfx.sparkle(0.08))
    m.put(HUG + 2.2, sfx.voice('pipa', 'laugh', 4, seed=50))
    m.put(50.0, sfx.tada(0.14))
    sfx.music(m, 46.2, DUR, bpm=112, mood='happy', seed=304, gain=0.55, drums=True)
    m.put(46.8, sfx.voice('wini', 'laugh', 4, seed=51)); m.put(47.2, sfx.voice('tito', 'laugh', 4, seed=52))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stre_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
