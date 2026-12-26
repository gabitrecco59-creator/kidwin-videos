"""Cuento: La torre de bloques — Tito y Pío arman una torre: 1, 2, 3, 4, 5 bloques de colores. Llega Dino
y... ¡ACHÍS! La torre se cae. Todos juntos la arman de nuevo (1 a 5) y le ponen una estrella arriba.
Dino tiene ganas de estornudar otra vez... ¡y se tapa con el brazo! La torre no se cae. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'La torre de bloques'
HOOK = ['¡Uno, dos,', 'tres... ¡ACHÍS!']
END = '¡Achís... con el brazo!'
TX, TZ = 0.3, -0.4
BS = 1.6
BH = 0.36 * BS
BCOL = [(1.0, 0.3, 0.3), (1.0, 0.82, 0.2), (0.35, 0.8, 0.35), (0.3, 0.55, 1.0), (1.0, 0.5, 0.8)]
PILE = [(-2.0, 0.9), (-1.5, 1.2), (-2.4, 1.3), (-1.8, 1.6), (-2.5, 0.6)]
T_B = [4.8 + 2.3 * k for k in range(5)]        # first build
DINO0 = 17.6
SNEEZE = 22.0
SCAT = [(-0.9, 1.2), (1.6, 0.9), (-0.4, 1.9), (1.0, 1.8), (2.2, 0.2)]
IDEA = 26.4
T_R = [29.0 + 1.6 * k for k in range(5)]       # rebuild
STAR = 37.4
SNEEZE2 = 41.6
BUILDERS2 = ['wini', 'lola', 'tito', 'pio', 'dino']
HOME = {'tito': (-0.9, -0.2), 'pio': (1.5, -0.2), 'wini': (-1.6, -1.4), 'lola': (2.3, -1.3)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(T_B):
        out.append((t + 0.1, t + 1.9, [str(k + 1), 'bloque' if k == 0 else 'bloques']))
    out.append((SNEEZE - 0.2, SNEEZE + 1.6, ['¡ACHÍS!']))
    for k, t in enumerate(T_R):
        out.append((t + 0.1, t + 1.4, [str(k + 1), 'bloque' if k == 0 else 'bloques']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def arc(p0, p1, u, h):
    u = max(0.0, min(1.0, u))
    e = u * u * (3 - 2 * u)
    return (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * u + h * math.sin(math.pi * u), p0[2] + (p1[2] - p0[2]) * e)


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=1, flowers=True, house=True)
    gy = tl.ground_h(TX, TZ)
    act = {w: s.actor(w, x=x, z=z, rot=V.face(x, z, TX, TZ, 0.6)) for w, (x, z) in HOME.items()}
    dino = s.actor('dino', x=6.6, z=0.6, rot=-1.3, scale=0.9)
    dino.base['visible'] = 0.0
    dino.set(DINO0, visible=1.0)
    act['dino'] = dino

    def sway(t):
        if 15.0 < t < 17.4:
            return 0.035 * math.sin((t - 15.0) * 9) * (1 - (t - 15.0) / 2.4)
        if SNEEZE - 0.4 < t < SNEEZE:
            return 0.05 * math.sin((t - SNEEZE + 0.4) * 30)
        if SNEEZE2 + 0.1 < t < SNEEZE2 + 1.4:
            return 0.03 * math.sin((t - SNEEZE2) * 12) * (1 - (t - SNEEZE2 - 0.1) / 1.3)
        return 0.0

    for k in range(5):
        b = s.prop('block', x=PILE[k][0], z=PILE[k][1], scale=BS, col=BCOL[k])
        b.dyn = True
        bo = b.state
        pile = (PILE[k][0], tl.ground_h(*PILE[k]), PILE[k][1])
        top = (TX, gy + k * BH, TZ)
        sc = (SCAT[k][0], tl.ground_h(*SCAT[k]), SCAT[k][1])

        def bst(t, k=k, bo=bo, pile=pile, top=top, sc=sc):
            s0 = bo(t)
            f0 = SNEEZE + 0.06 * (4 - k)
            r0 = T_R[k] - 0.6
            if t < T_B[k] - 0.6:
                p, roll = pile, 0.0
            elif t < T_B[k]:
                p, roll = arc(pile, top, (t - T_B[k] + 0.6) / 0.6, 0.9 + 0.3 * k), 0.0
            elif t < f0:
                sw = sway(t) * k
                p, roll = (top[0] + sw, top[1], top[2]), -sw * 0.4
            elif t < f0 + 0.9:
                u = (t - f0) / 0.9
                p = arc(top, sc, u, 0.5)
                roll = (1.5 + 0.5 * k) * math.pi * u * (1 if k % 2 else -1)
            elif t < r0:
                p, roll = sc, 0.0
            elif t < T_R[k]:
                p, roll = arc(sc, top, (t - r0) / 0.6, 0.8 + 0.25 * k), 0.0
            else:
                sw = sway(t) * k
                p, roll = (top[0] + sw, top[1], top[2]), -sw * 0.4
            s0['x'], s0['y'], s0['z'] = p
            if t >= T_B[k] and t < T_B[k] + 0.25 or t >= T_R[k] and t < T_R[k] + 0.25:
                s0['y'] += 0.06 * math.sin((t % 0.25) / 0.25 * math.pi)
            s0['p1'] = roll
            s0['rot'] = 0.0
            return s0
        b.state = bst

    star = s.prop('star', x=TX, z=TZ, y=gy + 5 * BH + 0.35, scale=0.85, col=(1.0, 0.85, 0.15))
    star.base['visible'] = 0.0
    star.set(STAR - 0.6, visible=1.0)
    star.dyn = True
    so = star.state

    def sst(t):
        s0 = so(t)
        d = dino.state(t)
        if t < STAR:
            u = (t - STAR + 0.6) / 0.6
            p = arc((d['x'], tl.ground_h(d['x'], d['z']) + 2.0, d['z']), (TX, gy + 5 * BH + 0.35, TZ), u, 0.6)
        else:
            p = (TX + sway(t) * 5, gy + 5 * BH + 0.35, TZ)
        s0['x'], s0['y'], s0['z'] = p
        s0['p1'] = t * 1.2
        return s0
    star.state = sst

    # 0-4: Tito and Pío look at the blocks
    for w, a in act.items():
        if w != 'dino':
            a.express(0.2, DUR, happy=1.0, mouth=0.5)
    act['tito'].look(0.6, 4.0, x=-0.8, y=-0.4)
    act['pio'].look(0.6, 4.0, x=-0.9, y=-0.3)
    # 4.8-16: 1, 2, 3, 4, 5 (Tito and Pío take turns)
    for k, t in enumerate(T_B):
        w = 'tito' if k % 2 == 0 else 'pio'
        a = act[w]
        a.to(t - 0.7, t - 0.5, armL=120, armR=120)
        a.to(t - 0.2, t, armL=0, armR=0)
        a.hop(t + 0.05, height=0.45, dur=0.4)
        for w2 in ('tito', 'pio', 'wini', 'lola'):
            act[w2].look(t - 0.6, t + 1.4, x=0.0, y=min(0.9, 0.1 + 0.18 * k))
    for w in ('tito', 'pio', 'wini', 'lola'):
        act[w].jump_joy(T_B[4] + 0.6)
    # 17.6: Dino arrives, wants to see... ACHÍS!
    dino.walk(DINO0, DINO0 + 2.6, 2.7, 0.5)
    dino.face(DINO0 + 2.65, V.face(2.7, 0.5, TX, TZ, 0.5))
    dino.express(DINO0, SNEEZE - 1.4, happy=1.0, mouth=0.7)
    dino.look(DINO0 + 2.7, SNEEZE - 1.2, x=-0.5, y=0.6)
    dino.express(SNEEZE - 1.4, SNEEZE - 0.05, blink=1.0, mouth=0.4)
    dino.add(lambda t: {'tilt': 0.0, 'sy': 0.05 * min(1.0, (t - SNEEZE + 1.3) / 1.2)} if SNEEZE - 1.3 < t < SNEEZE else {})
    dino.add(lambda t: {'sy': -0.12 * math.sin(min(1.0, (t - SNEEZE) / 0.35) * math.pi)} if SNEEZE < t < SNEEZE + 0.35 else {})
    dino.express(SNEEZE, SNEEZE + 0.6, mouth=1.0)
    V.splash(s, SNEEZE + 0.05, 1.9, 0.3, n=8, col=(0.85, 0.95, 1.0), seed=5, kind='drop')
    for w in ('tito', 'pio', 'wini', 'lola'):
        a = act[w]
        a.hop(SNEEZE + 0.1, height=0.5, dur=0.4)
        a.express(SNEEZE + 0.1, IDEA, sad=1.0, happy=0.0, mouth=0.7)
        a.look(SNEEZE + 0.2, IDEA - 1.0, x=0.0, y=-0.4)
    dino.express(SNEEZE + 0.8, IDEA + 0.8, sad=1.0, mouth=0.3)
    dino.to(SNEEZE + 0.8, SNEEZE + 1.1, armL=100, armR=100)
    dino.to(IDEA - 0.6, IDEA - 0.3, armL=0, armR=0)
    # 26.4: Wini: let's build it again, all together!
    act['wini'].jump_joy(IDEA)
    act['wini'].to(IDEA + 0.6, IDEA + 0.9, armR=150)
    for w, a in act.items():
        a.express(IDEA + 0.8, DUR, happy=1.0, mouth=0.7, sad=0.0)
        a.look(IDEA, IDEA + 1.6, x=-0.6, y=0.2)
    # 29-37: everyone puts one block, Dino the last one... and the star
    for k, w in enumerate(BUILDERS2):
        a = act[w]
        t = T_R[k]
        sx, sz = SCAT[k]
        a.walk(t - 1.8, t - 0.9, sx + 0.3, sz + 0.3)
        a.to(t - 0.7, t - 0.5, armL=120, armR=120)
        a.to(t - 0.2, t, armL=0, armR=0)
        a.hop(t + 0.05, height=0.35, dur=0.35)
        bx, bz = HOME.get(w, (2.7, 0.5))
        a.walk(t + 0.5, t + 1.4, bx, bz)
        a.face(t + 1.45, V.face(bx, bz, TX, TZ, 0.6))
        for w2, b in act.items():
            if b is not a:
                b.look(t - 0.6, t + 0.6, x=0.0, y=min(0.9, 0.1 + 0.18 * k))
    dino.to(STAR - 0.8, STAR - 0.6, armL=150, armR=150)
    dino.to(STAR, STAR + 0.3, armL=0, armR=0)
    for w, a in act.items():
        a.look(STAR - 0.4, SNEEZE2 - 1.0, x=0.0, y=0.95)
    for w in ('tito', 'pio', 'wini', 'lola'):
        act[w].jump_joy(STAR + 0.3)
    # 41.6: Dino has to sneeze again... into his arm!
    dino.express(SNEEZE2 - 1.6, SNEEZE2, blink=1.0, mouth=0.4)
    for w in ('tito', 'pio', 'wini', 'lola'):
        act[w].look(SNEEZE2 - 1.4, SNEEZE2 + 0.6, x=0.9, y=0.2)
        act[w].express(SNEEZE2 - 1.4, SNEEZE2 + 0.2, sad=0.7, mouth=0.8)
    dino.face(SNEEZE2 - 0.6, 1.6, dur=0.4)
    dino.to(SNEEZE2 - 0.5, SNEEZE2 - 0.2, armL=110)
    dino.add(lambda t: {'sy': -0.1 * math.sin(min(1.0, (t - SNEEZE2) / 0.35) * math.pi)} if SNEEZE2 < t < SNEEZE2 + 0.35 else {})
    dino.to(SNEEZE2 + 0.8, SNEEZE2 + 1.0, armL=0)
    dino.face(SNEEZE2 + 1.0, V.face(2.7, 0.5, TX, TZ, 0.5), dur=0.4)
    dino.express(SNEEZE2 + 1.0, DUR, happy=1.0, mouth=0.8)
    for w in ('tito', 'pio', 'wini', 'lola'):
        act[w].express(SNEEZE2 + 1.0, DUR, happy=1.0, mouth=0.9, sad=0.0)
        act[w].hop(SNEEZE2 + 1.2, height=0.5, dur=0.4)
    V.hearts(s, SNEEZE2 + 1.5, 2.6, 0.5, n=4, seed=7, y=2.4, dur=3.0)
    # 50-62: dance
    V.confetti(s, 50.0, TX, 0.4, y=3.4, n=12, seed=8)
    for j, (w, a) in enumerate(act.items()):
        a.dance(50.4, DUR, bpm=112, style=j % 3)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 1.4, 5.0), (0.0, 1.0, -0.2), 64)
        c(T_B[0] - 0.8, (0.3, 1.3, 4.8), (0.3, 1.4, -0.4), 64)
        c(T_B[3] - 0.8, (0.3, 1.8, 5.4), (0.3, 1.9, -0.4), 64)
        c(DINO0 + 1.4, (1.6, 1.7, 5.6), (1.5, 1.4, 0.0), 66)
        c(SNEEZE - 0.4, (0.8, 1.7, 6.6), (0.6, 1.4, 0.2), 72)
        c(SNEEZE + 1.2, (2.4, 1.5, 4.4), (2.6, 1.4, 0.4), 62)
        c(IDEA - 0.2, (-3.4, 1.6, 3.0), (-1.6, 1.1, -1.4), 64)
        c(T_R[0] - 1.0, (0.3, 1.8, 6.4), (0.3, 1.6, -0.2), 72)
        c(STAR - 1.0, (0.6, 2.6, 5.6), (0.4, 2.6, -0.4), 66)
        c(SNEEZE2 - 1.8, (1.6, 1.8, 5.8), (1.5, 1.6, 0.0), 68)
        c(SNEEZE2 + 0.9, (0.6, 2.0, 6.6), (0.4, 1.8, -0.2), 72)
        c(50.0, (0.4, 2.0, 7.2), (0.4, 1.8, -0.2), 74)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 1.8, 6.8), (0.2, 0.9, -0.3), 50), None),
        (T_B[0] - 0.8, 'cut', ((0.0, 1.4, 5.0), (-0.3, 1.0, -0.2), 50), None),
        (T_B[3] - 0.8, 'cut', ((0.4, 1.9, 5.6), (0.3, 1.5, -0.4), 50), None),
        (DINO0 + 1.4, 'cut', ((1.2, 1.7, 5.6), (1.8, 1.3, 0.0), 50), None),
        (SNEEZE - 0.4, 'cut', ((0.6, 1.8, 7.2), (0.6, 1.2, 0.0), 50), None),
        (SNEEZE + 1.4, 'cut', ((1.6, 1.6, 4.8), (2.4, 1.3, 0.4), 50), None),
        (IDEA - 0.2, 'cut', ((-0.4, 1.5, 3.6), (-1.4, 1.0, -1.3), 50), None),
        (T_R[0] - 1.0, 'cut', ((0.3, 1.9, 7.4), (0.3, 1.3, -0.2), 50), None),
        (STAR - 1.0, 'cut', ((0.8, 2.4, 6.0), (0.4, 2.2, -0.4), 50), None),
        (SNEEZE2 - 1.8, 'cut', ((1.4, 1.7, 5.2), (2.2, 1.4, 0.3), 50), None),
        (SNEEZE2 + 0.9, 'cut', ((0.4, 2.0, 7.4), (0.4, 1.6, -0.2), 50), None),
        (50.0, 'cut', ((0.3, 2.1, 8.0), (0.3, 1.6, -0.2), 50), None),
        (50.1, 'move', ((0.3, 1.9, 7.0), (0.3, 1.6, -0.2), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, SNEEZE - 1.4, gain=0.55, seed=341)
    m.put(0.8, sfx.voice('tito', 'happy', 3, seed=1))
    for k, t in enumerate(T_B):
        m.put(t - 0.6, sfx.whoosh(0.3, 0.06))
        m.put(t, sfx.pop(0.2))
        m.put(t + 0.05, sfx.marimba(392 * 2 ** ([0, 2, 4, 5, 7][k] / 12), 0.5, 0.08))
    m.put(T_B[4] + 0.7, sfx.voice('pio', 'laugh', 4, seed=2))
    m.put(DINO0 + 0.4, sfx.voice('dino', 'happy', 3, seed=3))
    m.put(SNEEZE - 1.3, sfx.sweep(300, 700, 1.2, 0.05))
    m.put(SNEEZE, sfx.crack(0.25))
    m.put(SNEEZE + 0.02, sfx.voice('dino', 'gasp', 2, amp=0.2, seed=4))
    for k in range(5):
        m.put(SNEEZE + 0.9 + 0.06 * (4 - k), sfx.kick(0.12))
    m.put(SNEEZE + 0.4, sfx.voice('lola', 'gasp', 2, seed=5))
    m.put(SNEEZE + 1.4, sfx.voice('dino', 'sad', 3, seed=6))
    sfx.music_calm(m, SNEEZE + 2.0, STAR, gain=0.45, seed=342)
    m.put(IDEA, sfx.sparkle(0.08))
    m.put(IDEA + 0.2, sfx.voice('wini', 'happy', 3, seed=7))
    for k, t in enumerate(T_R):
        m.put(t, sfx.pop(0.18))
        m.put(t + 0.05, sfx.marimba(392 * 2 ** ([0, 2, 4, 5, 7][k] / 12), 0.5, 0.08))
    m.put(STAR, sfx.tada(0.15))
    m.put(STAR + 0.1, sfx.sparkle(0.1))
    m.put(SNEEZE2 - 1.5, sfx.sweep(300, 700, 1.4, 0.05))
    m.put(SNEEZE2 - 1.2, sfx.voice('tito', 'gasp', 2, seed=8))
    m.put(SNEEZE2, sfx.crack(0.12))
    m.put(SNEEZE2 + 1.1, sfx.voice('wini', 'laugh', 4, seed=9))
    m.put(SNEEZE2 + 1.5, sfx.sparkle(0.08))
    m.put(50.0, sfx.tada(0.16))
    sfx.music(m, 50.2, DUR, bpm=112, mood='happy', seed=343, gain=0.55, drums=True)
    m.put(50.6, sfx.voice('dino', 'laugh', 4, seed=10)); m.put(51.0, sfx.voice('pio', 'laugh', 4, seed=11))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stto_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
