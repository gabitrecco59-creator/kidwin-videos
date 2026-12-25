"""Cuento: ¿Dónde está Chispa? — De noche, Chispa juega a las escondidas. Wini cuenta 1, 2, 3 y la
buscan: ¿detrás del arbusto? no. ¿Detrás de la piedra? ¡Pipa durmiendo! ¿Detrás del otro arbusto? no.
Una lucecita titila en una flor gigante... ¡Acá está! Y llama a 5 luciérnagas amigas. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¿Dónde está Chispa?'
HOOK = ['¿Dónde se', 'escondió?']
END = '¡Te encontramos!'
COUNT = [4.6, 5.6, 6.6]
GO = 7.8
SPOTS = [('bush', (-2.9, -2.6), 'lola'), ('rock', (-0.4, -3.2), 'tito'), ('bush', (2.4, -2.8), 'wini')]
T_S = [9.0, 13.2, 18.2]
BLINK = [24.0, 25.0, 26.0]
FLOWER = (4.4, -1.0)
TIPTOE = 27.4
FOUND = 32.0
FF0 = 36.0
FIREFLY_T = [FF0 + 0.8 * k for k in range(5)]
HOME = {'wini': (0.0, 1.3), 'lola': (-1.3, 1.4), 'tito': (1.3, 1.4)}
NEAR = {'wini': (3.2, 0.5), 'lola': (2.4, 0.0), 'tito': (4.0, 0.8), 'pipa': (1.5, -0.3)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(COUNT):
        out.append((t, t + 0.9, [str(k + 1), '...']))
    for k, t in enumerate(T_S):
        out.append((t + 0.6, t + 2.8, [str(k + 1), '¿acá?']))
    for k, t in enumerate(FIREFLY_T):
        out.append((t + 0.2, t + 0.75, [str(k + 1), 'luciérnaga' if k == 0 else 'luciérnagas']))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def build(aspect='h'):
    s = V.scene('night', aspect)
    V.meadow(s, variant=2, flowers=True, house=True)
    for kind, (x, z), who in SPOTS:
        s.prop(kind, x=x, z=z, scale=1.25 if kind == 'bush' else 1.3)
    fl = s.prop('flower', x=FLOWER[0], z=FLOWER[1], scale=9.0, col=(1.0, 0.55, 0.8))
    fl.add(lambda t: {'rot': 0.25 * math.sin(t * 0.7)} if FOUND < t else {})
    act = {w: s.actor(w, x=x, z=z, rot=0.0) for w, (x, z) in HOME.items()}
    chispa = s.actor('chispa', x=-1.6, z=2.0, fly=0.9)
    pipa = s.actor('pipa', x=-0.5, z=-4.1, rot=1.0)
    everyone = dict(act, chispa=chispa, pipa=pipa)

    # 0-4: Chispa flies around her friends, giggling
    chispa.to(0.3, 2.0, x=0.6, z=2.2, fly=1.1)
    chispa.to(2.0, 3.8, x=1.8, z=1.9, fly=0.9)
    chispa.express(0.2, DUR, happy=1.0, mouth=0.7)
    for w, a in act.items():
        a.express(0.2, DUR, happy=1.0, mouth=0.5)
        a.look(0.3, 2.0, x=-0.2, y=0.5)
        a.look(2.0, 4.0, x=0.6, y=0.4)
    # 4-7.8: Wini counts 1, 2, 3 with his eyes covered; Chispa hides in the big flower
    act['wini'].to(4.0, 4.3, armL=160, armR=160)
    act['wini'].express(4.1, GO, blink=1.0)
    act['wini'].to(GO - 0.3, GO, armL=0, armR=0)
    for t in COUNT:
        act['wini'].hop(t, height=0.2, dur=0.3)
    chispa.to(4.0, 6.6, x=FLOWER[0], z=FLOWER[1] - 0.45, fly=0.75)
    chispa.set(6.8, visible=0.0)
    chispa.set(BLINK[0] - 0.2, visible=1.0)
    for w in ('lola', 'tito'):
        act[w].look(4.2, 6.8, x=0.9, y=0.2)
        act[w].to(4.4, 4.7, armL=160)
        act[w].to(6.8, 7.1, armL=0)
    # dim glow while hiding; three blinks
    chispa.add(lambda t: {'dx': -1.45 * max(0.0, 1 - abs(min((t - b for b in BLINK if t >= b - 0.3), default=9.0) - 0.1) / 0.45)} if BLINK[0] - 0.4 < t < BLINK[-1] + 0.8 else {})
    chispa.add(lambda t: {'ex2': -1.0} if BLINK[0] - 0.3 < t < FOUND else {})
    chispa.add(lambda t: {'ex2': max(0.0, 2.4 * (1 - abs(min((t - b for b in BLINK if t >= b - 0.2), default=9.0)) / 0.35))}
               if BLINK[0] - 0.3 < t < BLINK[-1] + 0.5 else {})
    # 7.8-22: search: three spots
    for k, (kind, (x, z), who) in enumerate(SPOTS):
        a = act[who]
        t = T_S[k]
        px, pz = x + (0.9 if x < 0 else -0.9), z + 0.45
        a.walk(t - 1.4, t + 0.3, px, pz)
        a.face(t + 0.35, -1.7 if x < px else 1.7, dur=0.25)
        a.look(t + 0.5, t + 1.8, x=0.0, y=-0.2)
        a.add(lambda tt, t=t, x=x, px=px: {'dx': (-0.25 if x < px else 0.25) * math.sin(min(1.0, (tt - t - 0.4) / 0.6) * math.pi)}
              if t + 0.4 < tt < t + 1.6 else {})
        for w2, b in act.items():
            if b is not a:
                b.look(t, t + 2.6, x=max(-1.0, min(1.0, (x - HOME[w2][0]) * 0.4)), y=-0.1)
        if kind == 'bush':
            a.face(t + 1.8, 0.0, dur=0.3)
            a.shake(t + 2.0, t + 2.8)
            a.express(t + 2.0, t + 3.0, sad=0.6, mouth=0.3)
        if k < 2:
            a.walk(t + 3.0, t + 4.4, *HOME[who])
            a.face(t + 4.45, 0.0)
    # the rock: Pipa was sleeping there!
    t = T_S[1]
    pipa.sleep(0.0, t + 1.0)
    pipa.express(t + 1.0, DUR, happy=1.0, mouth=0.6)
    pipa.look(t + 1.2, t + 3.0, x=0.6, y=0.2)
    act['tito'].hop(t + 1.0, height=0.7, dur=0.45)
    act['tito'].express(t + 1.0, t + 2.0, mouth=1.0)
    act['tito'].face(t + 2.2, 0.0)
    pipa.walk(t + 2.6, 21.6, -1.7, -1.0, speed=0.8)
    pipa.face(21.7, 0.3)
    # 22-27: where is she? ...a light, blinking!
    for w, a in act.items():
        a.walk(21.0, 22.6, *HOME[w])
        a.face(22.7, 0.0)
        a.look(22.8, 23.8, x=0.0, y=0.0)
        a.express(22.8, BLINK[0], sad=0.5, mouth=0.3)
    for k, b in enumerate(BLINK):
        for w, a in dict(act, pipa=pipa).items():
            a.look(b + 0.1, TIPTOE, x=0.9, y=0.0)
    for w, a in act.items():
        a.express(BLINK[0] + 0.1, DUR, happy=1.0, mouth=0.8)
    # 27.4: tiptoe to the big flower
    for w, (x, z) in NEAR.items():
        a = everyone[w]
        a.walk(TIPTOE, FOUND - 0.6, x, z, speed=0.9 if w == 'pipa' else 1.4)
        a.face(FOUND - 0.5, V.face(x, z, FLOWER[0], FLOWER[1], 0.6))
    # 32: Chispa pops out!
    chispa.to(FOUND, FOUND + 0.8, x=FLOWER[0] - 0.6, z=FLOWER[1] + 1.0, fly=1.3)
    chispa.jump_joy(FOUND + 0.9)
    for w in ('wini', 'lola', 'tito', 'pipa'):
        everyone[w].hop(FOUND + 0.15, height=0.6, dur=0.45)
        everyone[w].look(FOUND + 0.3, FF0, x=0.3, y=0.7)
    V.confetti(s, FOUND + 0.2, FLOWER[0] - 0.6, FLOWER[1] + 1.0, y=2.6, n=8, seed=3)
    # 36-44: five firefly friends come
    flies = []
    for k in range(5):
        f = s.prop('star', x=0, z=0, y=1.0, scale=0.2, col=(1.0, 0.9, 0.35))
        f.base['visible'] = 0.0
        f.set(FIREFLY_T[k] - 1.2, visible=1.0)
        f.dyn = True
        fo = f.state
        sx = [-5.5, 6.5, -5.0, 7.0, 0.5][k]
        sz = [-3.0, -2.0, 2.5, 2.0, -6.0][k]

        def fst(t, fo=fo, k=k, sx=sx, sz=sz):
            s0 = fo(t)
            cx, cz, cy = 3.0, 0.2, 2.4
            ang = (t - FF0) * 0.9 + k * 2 * math.pi / 5
            rx, rz, ry = cx + 1.4 * math.cos(ang), cz + 0.7 * math.sin(ang), cy + 0.2 * math.sin(t * 3 + k)
            t0, t1 = FIREFLY_T[k] - 1.2, FIREFLY_T[k]
            if t < t1:
                u = (t - t0) / (t1 - t0)
                u = u * u * (3 - 2 * u)
                x, y, z = sx + (rx - sx) * u, 2.8 + (ry - 2.8) * u, sz + (rz - sz) * u
            else:
                x, y, z = rx, ry, rz
            s0['x'], s0['y'], s0['z'] = x, y, z
            s0['p1'] = t * 2
            s0['scale'] = 0.2 + 0.05 * math.sin(t * 7 + k)
            return s0
        f.state = fst
        flies.append(f)
    for w in ('wini', 'lola', 'tito', 'pipa'):
        everyone[w].look(FF0, 50.0, x=0.0, y=0.9)
    chispa.to(FF0 + 4.0, FF0 + 6.0, x=3.0, z=0.4, fly=1.2)
    V.hearts(s, 45.0, 3.0, 0.4, n=4, seed=8, y=2.0, dur=3.0)
    # 50-62: a glowing dance
    for j, w in enumerate(('wini', 'lola', 'tito', 'pipa')):
        everyone[w].dance(50.2, DUR, bpm=108, style=j % 3)
    chispa.add(lambda t: {'dx': 0.4 * math.sin((t - 50.2) * 2.2)} if t > 50.2 else {})

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.0, 1.5, 5.8), (0.0, 1.2, 1.4), 66)
        c(4.0, (0.0, 1.3, 4.2), (0.0, 0.9, 1.3), 60)
        c(5.2, (3.4, 1.7, 2.8), (4.3, 1.7, -0.9), 62)
        c(GO - 0.2, (0.0, 2.4, 6.6), (0.0, 0.8, -1.2), 74)
        c(T_S[0] - 0.4, (-4.0, 1.6, 0.6), (-2.5, 0.8, -2.4), 62)
        c(T_S[1] - 0.4, (-1.8, 1.5, 0.2), (-0.1, 0.7, -3.2), 62)
        c(T_S[2] - 0.4, (3.6, 1.7, 0.6), (2.0, 0.8, -2.6), 62)
        c(21.2, (0.0, 1.6, 5.8), (0.0, 1.0, 0.9), 70)
        c(BLINK[0] - 0.3, (3.0, 1.9, 3.2), (3.6, 1.9, -1.0), 64)
        c(TIPTOE + 0.2, (1.6, 1.6, 6.0), (2.8, 1.1, 0.2), 70)
        c(FOUND - 0.3, (3.0, 1.8, 5.2), (3.6, 1.8, -0.3), 66)
        c(FF0 - 0.6, (2.6, 1.2, 5.8), (2.9, 2.0, 0.2), 72)
        c(45.0, (3.0, 1.7, 5.2), (3.0, 1.6, 0.4), 66)
        c(50.0, (2.4, 1.6, 7.0), (2.8, 1.5, 0.2), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 1.6, 6.4), (0.2, 1.1, 1.0), 50), None),
        (4.0, 'cut', ((0.8, 1.3, 4.6), (0.2, 0.9, 1.3), 50), None),
        (5.2, 'cut', ((2.4, 1.6, 3.8), (4.2, 1.6, -0.9), 50), None),
        (GO - 0.2, 'cut', ((0.0, 2.4, 6.4), (0.0, 0.8, -1.2), 50), None),
        (T_S[0] - 0.4, 'cut', ((-4.4, 1.6, 0.6), (-2.5, 0.7, -2.4), 50), None),
        (T_S[1] - 0.4, 'cut', ((-2.0, 1.5, 0.0), (-0.1, 0.6, -3.2), 50), None),
        (T_S[2] - 0.4, 'cut', ((3.8, 1.7, 0.4), (2.0, 0.8, -2.6), 50), None),
        (21.2, 'cut', ((0.0, 1.8, 6.4), (0.0, 0.9, 0.8), 50), None),
        (BLINK[0] - 0.3, 'cut', ((2.6, 1.9, 3.0), (4.2, 1.8, -1.0), 50), None),
        (TIPTOE + 0.2, 'cut', ((0.4, 1.8, 6.2), (2.6, 0.9, 0.0), 50), None),
        (FOUND - 0.3, 'cut', ((2.4, 1.8, 5.0), (3.6, 1.5, -0.4), 50), None),
        (FF0 - 0.6, 'cut', ((1.4, 1.3, 6.4), (2.8, 1.7, 0.0), 50), None),
        (45.0, 'cut', ((2.2, 1.6, 5.4), (3.0, 1.3, 0.2), 50), None),
        (50.0, 'cut', ((1.4, 1.8, 7.0), (2.6, 1.4, 0.0), 50), None),
        (50.1, 'move', ((1.6, 1.6, 6.2), (2.6, 1.4, 0.0), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, GO, gain=0.55, seed=331)
    m.put(0.6, sfx.voice('chispa', 'laugh', 4, seed=1))
    m.put(2.2, sfx.sparkle(0.07))
    for k, t in enumerate(COUNT):
        m.put(t, sfx.bell(392 + 98 * k, 0.6, 0.09))
        m.put(t + 0.05, sfx.voice('wini', 'talk', 1, amp=0.12, seed=2 + k))
    m.put(4.6, sfx.whoosh(0.4, 0.06))
    m.put(GO, sfx.voice('wini', 'happy', 3, seed=6))
    sfx.music_calm(m, GO + 0.4, BLINK[0] - 0.4, gain=0.4, seed=332)
    for k, t in enumerate(T_S):
        m.put(t + 0.4, sfx.shaker(0.05))
        if k == 1:
            m.put(t + 1.0, sfx.boing(0.12))
            m.put(t + 1.2, sfx.voice('pipa', 'laugh', 3, seed=10))
            m.put(t + 1.0, sfx.voice('tito', 'gasp', 2, seed=11))
        else:
            m.put(t + 2.0, sfx.voice(SPOTS[k][2], 'sad', 2, amp=0.12, seed=12 + k))
    for t in BLINK:
        m.put(t, sfx.bell(1046.5, 0.5, 0.08))
    m.put(BLINK[0] + 0.3, sfx.voice('lola', 'gasp', 2, seed=20))
    for k in range(int((FOUND - TIPTOE) / 0.45)):
        m.put(TIPTOE + 0.45 * k, sfx.marimba(196.0 if k % 2 else 246.9, 0.3, 0.05))
    m.put(FOUND, sfx.tada(0.16))
    m.put(FOUND + 0.2, sfx.voice('chispa', 'laugh', 4, seed=21))
    m.put(FOUND + 0.5, sfx.voice('wini', 'laugh', 4, seed=22))
    sfx.music_calm(m, FOUND + 1.0, 50.0, gain=0.45, seed=333)
    for k, t in enumerate(FIREFLY_T):
        m.put(t, sfx.bell(659.25 * 2 ** ([0, 2, 4, 5, 7][k] / 12), 0.7, 0.08))
        m.put(t + 0.05, sfx.sparkle(0.05))
    m.put(45.0, sfx.sparkle(0.08))
    m.put(50.0, sfx.tada(0.14))
    sfx.music(m, 50.2, DUR, bpm=108, mood='happy', seed=334, gain=0.5, drums=True)
    m.put(50.6, sfx.voice('tito', 'laugh', 4, seed=30)); m.put(51.0, sfx.voice('chispa', 'laugh', 4, seed=31))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stch_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
