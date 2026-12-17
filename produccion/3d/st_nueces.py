"""Cuento: Avellana cuenta nueces — caen 5 nueces del árbol, Avellana las junta y contamos del 1 al 5;
llegan sus amigos y les convida una a cada uno (Pipa llega tarde, ¡pero también hay para ella!). ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Avellana cuenta nueces'
HOOK = ['¿Cuántas', 'nueces hay?']
END = '¡Compartir es lindo!'
NUMS = ['uno', 'dos', 'tres', 'cuatro', 'cinco']
N = 5
TRX, TRZ = -1.9, -1.5                      # nut tree
AX, AZ = 0.3, 0.9                          # Avellana's start
PILE = (1.2, 0.5)                          # where she stacks the nuts
NUT_GROUND = [(-1.0, 0.4), (-2.1, 0.3), (-0.5, -0.4), (-1.5, 1.1), (-2.6, -0.2)]
PILE_OFF = [(-0.2, 0.0, 0.0), (0.2, 0.0, 0.0), (0.0, 0.0, 0.25), (-0.1, 0.33, 0.07), (0.1, 0.33, 0.07)]
FALL = [4.0, 4.5, 5.0, 5.5, 6.0]
T0, STEP = 8.0, 6.0                        # counting: one nut every STEP seconds
GIVE0 = T0 + N * STEP + 1.0               # 39: sharing starts
FRIENDS = [('lola', 2.4, -0.1), ('tito', 3.4, 0.6), ('pio', -0.9, 0.0), ('pipa', -2.0, 0.2)]
NS = 1.7                                   # nut scale


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k in range(N):
        t = T0 + k * STEP + 4.2
        out.append((t, t + 1.6, [str(k + 1), NUMS[k]]))
    out.append((DUR - 9.0, DUR - 0.3, [END]))
    return out


def carry_xyz(actor, t, off=(0.0, 0.62, 0.42)):
    a = actor.state(t)
    r, sc = a['rot'], a['scale']
    ox, oy, oz = off
    x = a['x'] + (math.cos(r) * ox + math.sin(r) * oz) * sc
    z = a['z'] + (-math.sin(r) * ox + math.cos(r) * oz) * sc
    return x, tl.ground_h(a['x'], a['z']) + (a['hop'] + oy) * sc, z


def track(prop, phases):
    """phases: list of (t, kind, data); kind 'at' (x,y,z) | 'fall' (x,z,y0) | 'carry' (actor, off)."""
    prop.dyn = True
    orig = prop.state

    def st(t):
        s0 = orig(t)
        ph = phases[0]
        for p in phases:
            if t >= p[0]:
                ph = p
        if ph[1] == 'at':
            s0['x'], s0['y'], s0['z'] = ph[2]
        elif ph[1] == 'fall':
            x, z, y0 = ph[2]
            g = tl.ground_h(x, z)
            u = t - ph[0]
            T = 0.55
            if u < T:
                y = y0 - (y0 - g) * (u / T) ** 2
            else:
                v = u - T
                y = g + 0.45 * abs(math.sin(v * 7.0)) * math.exp(-v * 5.0)
            s0['x'], s0['y'], s0['z'] = x, y, z
            s0['rot'] = u * 3.0 * math.exp(-u)
        elif ph[1] == 'carry':
            s0['x'], s0['y'], s0['z'] = carry_xyz(ph[2][0], t, ph[2][1])
        return s0
    prop.state = st
    return prop


def pile_pos(k):
    ox, oy, oz = PILE_OFF[k]
    x, z = PILE[0] + ox * NS * 0.9, PILE[1] + oz * NS * 0.9
    return (x, tl.ground_h(PILE[0], PILE[1]) + oy * NS, z)


def build(aspect='h'):
    s = V.scene('morning', aspect)
    V.meadow(s, variant=1, flowers=True)
    s.prop('tree', x=TRX, z=TRZ, p1=0, scale=1.15)
    s.prop('rock', x=PILE[0] + 0.1, z=PILE[1] - 0.7, scale=0.7)
    ave = s.actor('avellana', x=AX, z=AZ, rot=-0.6, scale=0.95)
    friends = []
    for kind, x, z in FRIENDS:
        sx = 5.2 if x > 1 else -5.2
        f = s.actor(kind, x=sx, z=z, rot=-1.3 if x > 1 else 1.3, scale=0.95 if kind != 'pipa' else 1.0)
        f.base['visible'] = 0.0
        friends.append((f, x, z))

    # 0-7: Avellana shakes the tree; nuts fall
    ave.face(0.2, V.face(AX, AZ, TRX, TRZ, 0.4))
    ave.express(0.3, 2.0, happy=1.0)
    ave.walk(1.4, 3.0, TRX + 1.0, TRZ + 1.3, face=False)
    ave.shake(3.1, 3.9, amt=0.2)
    ave.express(3.1, 3.9, mouth=0.6, blink=0.6)
    tree_shake = [p for p in s.props if p.kind == 'tree' and p.base['x'] == TRX][0]
    tree_shake.add(lambda t: {'rot': 0.05 * math.sin(t * 30) * tl.win(t, 3.1, 4.0, 0.1)} if 3.0 < t < 4.1 else {})
    ave.look(4.0, 6.6, y=0.8)
    ave.express(4.1, 6.4, mouth=1.0)
    ave.jump_joy(6.7)
    ave.express(6.6, 8.0, happy=1.0, mouth=0.7)
    nuts = []
    for k in range(N):
        gx, gz = NUT_GROUND[k]
        nut = s.prop('nut', x=TRX, z=TRZ, y=3.0, scale=NS)
        nut.base['visible'] = 0.0
        nut.set(FALL[k], visible=1.0)
        nuts.append(nut)

    # 8-38: fetch each nut and stack it; count
    for k in range(N):
        gx, gz = NUT_GROUND[k]
        t = T0 + k * STEP
        px, pz = (TRX + 1.0, TRZ + 1.3) if k == 0 else (PILE[0] - 0.55, PILE[1] + 0.45)
        ave.face(t, V.face(px, pz, gx + 0.35, gz + 0.35, 0.55), dur=0.25)
        ave.walk(t, t + 1.5, gx + 0.35, gz + 0.35, face=False)
        ave.face(t + 1.5, V.face(gx + 0.35, gz + 0.35, gx, gz, 0.5), dur=0.2)
        ave.hop(t + 1.7, height=0.25, dur=0.3)
        ave.face(t + 2.0, V.face(gx + 0.35, gz + 0.35, PILE[0] - 0.55, PILE[1] + 0.45, 0.55), dur=0.25)
        ave.walk(t + 2.0, t + 3.8, PILE[0] - 0.55, PILE[1] + 0.45, face=False)
        ave.face(t + 3.85, V.face(PILE[0] - 0.55, PILE[1] + 0.45, PILE[0], PILE[1], 0.7), dur=0.2)
        ave.to(t + 2.0, t + 2.2, armL=30, armR=30)
        ave.to(t + 4.0, t + 4.2, armL=-50, armR=-50)
        ave.face(t + 4.4, 0.0, dur=0.3)
        ave.jump_joy(t + 4.5, height=0.6)
        ave.express(t + 4.2, t + 5.8, happy=1.0, mouth=0.8)
        ave.express(t + 0.2, t + 1.6, happy=0.5)

    # 38-52: friends arrive and come up to her one at a time (Pipa comes last, slowly)
    HX, HZ = PILE[0] - 0.4, PILE[1] + 0.75          # Avellana stays in front of the pile
    SPOT_L, SPOT_R = (HX - 0.85, HZ - 0.35), (HX + 0.9, HZ - 0.4)
    ave.walk(37.4, 38.2, HX, HZ, face=False)
    arrive = [GIVE0 - 1.5, GIVE0 - 1.2, GIVE0 - 0.9, GIVE0 + 4.0]
    for j, (f, x, z) in enumerate(friends):
        ta = arrive[j]
        f.set(ta, visible=1.0)
        if f.kind == 'pipa':
            f.walk(ta, ta + 6.5, SPOT_L[0], SPOT_L[1], speed=3.0)
            f.face(ta + 6.6, V.face(SPOT_L[0], SPOT_L[1], HX, HZ, 0.5))
        else:
            f.walk(ta, ta + 2.4, x, z)
            f.face(ta + 2.5, V.face(x, z, HX, HZ, 0.4))
        f.express(ta, ta + 2.5, happy=1.0)
    give = []
    for j, (f, x, z) in enumerate(friends):
        tg = GIVE0 + 1.0 + j * 3.0 if j < 3 else GIVE0 + 11.6
        give.append(tg)
        sx, sz = SPOT_L if x < PILE[0] else SPOT_R
        if f.kind != 'pipa':
            f.walk(tg - 1.2, tg - 0.05, sx, sz)
            f.face(tg, V.face(sx, sz, HX, HZ, 0.6), dur=0.2)
        nk = N - 1 - j                        # take from the top of the pile
        ave.face(tg - 0.6, V.face(HX, HZ, PILE[0], PILE[1], 0.6), dur=0.2)
        ave.face(tg, V.face(HX, HZ, sx, sz, 0.5), dur=0.25)
        ave.to(tg - 0.5, tg - 0.3, armL=30, armR=30)
        ave.to(tg + 0.5, tg + 0.7, armL=-50, armR=-50)
        nuts[nk].phases_extra = [(tg - 0.45, 'carry', (ave, (0.0, 0.62, 0.42))),
                                 (tg + 0.45, 'carry', (f, (0.0, 0.55, 0.45)))]
        f.to(tg + 0.3, tg + 0.5, armL=40, armR=40)
        f.express(tg + 0.4, DUR, happy=1.0, mouth=0.6)
        f.jump_joy(tg + 0.6, height=0.6)
        V.hearts(s, tg + 0.6, sx, sz, n=3, seed=30 + j, y=1.4, dur=2.5)
        if f.kind != 'pipa':
            f.walk(tg + 1.3, tg + 2.4, x, z, face=False)
            f.face(tg + 2.45, 0.0)
    ave.face(give[-1] + 1.2, 0.0)
    # rebuild nut tracks with the extra phases
    for k in range(N):
        gx, gz = NUT_GROUND[k]
        t = T0 + k * STEP
        ph = [(0.0, 'at', (TRX, 3.0, TRZ)), (FALL[k], 'fall', (gx, gz, 3.0)),
              (t + 1.8, 'carry', (ave, (0.0, 0.62, 0.42))), (t + 4.1, 'at', pile_pos(k))]
        ph += getattr(nuts[k], 'phases_extra', [])
        if k == 0:   # the last one is for Avellana
            ph.append((give[-1] + 2.4, 'carry', (ave, (0.0, 0.62, 0.42))))
        track(nuts[k], ph)
    ave.express(give[-1] + 2.6, DUR, happy=1.0, mouth=0.7)
    ave.jump_joy(give[-1] + 2.8, height=0.8)
    V.confetti(s, give[-1] + 2.8, 0.4, 0.4, y=2.6, n=16, seed=9)
    for j, (f, x, z) in enumerate(friends):
        f.dance(give[-1] + 3.6, DUR, bpm=116, style=j % 3)
    ave.dance(give[-1] + 3.6, DUR, bpm=116, style=1)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (-0.9, 1.4, 5.0), (-1.1, 1.3, -0.4), 66)
        PILE_SHOT = ((PILE[0] - 0.25, 1.15, PILE[1] + 4.4), (PILE[0] - 0.25, 0.95, PILE[1] + 0.2), 62)
        for k in range(N):
            gx, gz = NUT_GROUND[k]
            t = T0 + k * STEP
            c(T0 - 0.3 if k == 0 else t + 0.6, (gx + 0.2, 1.15, gz + 4.2), (gx + 0.2, 0.95, gz), 62)
            c(t + 2.9, *PILE_SHOT)
        WIDE = ((0.7, 1.5, 7.4), (0.7, 1.0, 0.4), 70)
        c(GIVE0 - 1.6, *WIDE)
        for j in range(4):
            sx = SPOT_L[0] if FRIENDS[j][1] < PILE[0] else SPOT_R[0]
            cx = (HX + sx) * 0.5
            tc = give[j] - 1.3 if j < 3 else give[j] - 1.0
            c(tc, (cx, 1.15, 5.2), (cx, 0.95, 0.9), 62)
            if j == 2:
                c(give[j] + 2.4, *WIDE)
        c(give[-1] + 1.8, (HX, 1.15, HZ + 3.6), (HX, 1.0, HZ), 62)
        c(give[-1] + 3.4, *WIDE)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((-0.5, 1.8, 5.2), (-1.0, 1.3, -0.6), 48), ((-0.6, 1.9, 6.6), (-1.0, 1.6, -0.6), 64)),
        (T0 - 0.3, 'cut', ((-0.4, 1.9, 6.4), (-0.4, 0.8, 0.2), 46), ((-0.4, 2.1, 8.2), (-0.4, 1.0, 0.2), 66)),
        (T0 + 2 * STEP - 0.3, 'cut', ((0.6, 1.8, 6.1), (0.1, 1.1, 0.3), 50), ((0.5, 1.7, 6.4), (0.0, 0.9, 0.3), 66)),
        (T0 + 4 * STEP - 0.3, 'cut', ((-0.4, 1.9, 6.4), (-0.4, 0.8, 0.2), 46), ((-0.4, 2.1, 8.2), (-0.4, 1.0, 0.2), 66)),
        (GIVE0 - 1.6, 'cut', ((0.7, 1.9, 6.8), (0.7, 0.8, 0.4), 50), ((0.7, 2.1, 9.0), (0.7, 1.0, 0.4), 68)),
        (give[-1] - 1.0, 'cut', ((0.3, 1.3, 4.8), (0.3, 0.7, 0.9), 52), ((-0.8, 1.6, 6.2), (-1.2, 0.9, 0.6), 64)),
        (give[-1] + 2.6, 'cut', ((0.7, 1.9, 6.8), (0.7, 0.9, 0.4), 50), ((0.7, 2.1, 9.0), (0.7, 1.1, 0.4), 68)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, T0 - 0.2, bpm=112, mood='happy', seed=181, gain=0.55, drums=False)
    m.put(0.4, sfx.voice('avellana', 'happy', 3, seed=1))
    m.put(3.1, sfx.rattle(0.9, 0.2))
    for k in range(N):
        m.put(FALL[k] + 0.55, sfx.boing(0.14))
    m.put(4.2, sfx.voice('avellana', 'wow', 2, seed=2))
    m.put(6.7, sfx.voice('avellana', 'laugh', 4, seed=3))
    sfx.music(m, T0 - 0.2, GIVE0 - 1.6, bpm=116, mood='happy', seed=182, gain=0.45, drums=True)
    for k in range(N):
        t = T0 + k * STEP
        m.put(t + 1.75, sfx.pop(0.18))
        m.put(t + 4.15, sfx.marimba(523.25 * 2 ** (k * 2 / 12), 0.6, 0.2))
        m.put(t + 4.2, sfx.voice('avellana', 'happy', 2, seed=10 + k))
        m.put(t + 4.5, sfx.sparkle(0.08))
    sfx.music(m, GIVE0 - 1.6, DUR, bpm=116, mood='happy', seed=183, gain=0.6, drums=True)
    m.put(GIVE0 - 1.2, sfx.voice('lola', 'happy', 3, seed=20)); m.put(GIVE0 - 0.8, sfx.voice('tito', 'happy', 3, seed=21))
    m.put(GIVE0 - 0.4, sfx.voice('pio', 'happy', 3, seed=22))
    kinds = [k for k, _, _ in FRIENDS]
    for j in range(4):
        tg = GIVE0 + 1.0 + j * 3.0 if j < 3 else GIVE0 + 11.6
        m.put(tg + 0.45, sfx.pop(0.2)); m.put(tg + 0.7, sfx.voice(kinds[j], 'laugh', 3, seed=30 + j))
        m.put(tg + 0.7, sfx.sparkle(0.07))
    m.put(GIVE0 + 4.2, sfx.voice('pipa', 'ask', 2, amp=0.12, seed=40))
    tl_ = GIVE0 + 11.6 + 2.8
    m.put(tl_, sfx.tada(0.15)); m.put(tl_ + 0.1, sfx.voice('avellana', 'laugh', 5, seed=41))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stnu_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
