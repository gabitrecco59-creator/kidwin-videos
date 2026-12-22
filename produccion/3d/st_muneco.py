"""Cuento: El muñeco de nieve de Dino — Dino, Wini y Lola hacen un muñeco de nieve (1, 2, 3); sale el sol
y el muñeco se derrite. Dino se pone triste... Nubi tapa el sol, hace nevar, y lo vuelven a armar. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El muñeco de nieve de Dino'
HOOK = ['¡Un muñeco', 'de nieve!']
END = '¡Hola, muñeco de nieve!'
NUMS = ['uno', 'dos', 'tres']
MX, MZ = 0.3, -0.4                         # snowman
B1 = [(5.0, 0.5), (8.4, 0.9), (11.8, 1.3)]  # first build: (time, scale)
SUN0, SUN1 = 20.0, 31.0                    # the sun melts it
NUBI0 = 32.0
SNOW0, SNOW1 = 35.0, 44.0
B2 = [(39.0, 0.6), (42.0, 1.1), (45.0, 1.6)]
HOME = {'dino': (1.9, 0.6), 'wini': (-1.4, 0.7), 'lola': (-2.4, 0.0)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, (t, _) in enumerate(B1):
        out.append((t + 0.1, t + 1.9, [str(k + 1), NUMS[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def lerp_env(a, b, u):
    out = {}
    for k in a:
        if isinstance(a[k], tuple):
            out[k] = tuple(x + (y - x) * u for x, y in zip(a[k], b[k]))
        elif isinstance(a[k], (int, float)) and k != 'ground':
            out[k] = a[k] + (b[k] - a[k]) * u
        else:
            out[k] = a[k]
    return out


def build(aspect='h'):
    s = V.scene('snow', aspect)
    V.meadow(s, variant=0, flowers=False, house=True)
    sunny = lerp_env(tl.ENVS['snow'], tl.ENVS['day'], 0.85)
    sunny['ground'] = tl.ENVS['snow']['ground']
    for k in range(5):
        u = (k + 1) / 5.0
        s.envs.append((SUN0 + k * 0.6, lerp_env(tl.ENVS['snow'], sunny, u)))
    for k in range(5):
        u = (k + 1) / 5.0
        s.envs.append((NUBI0 + 1.5 + k * 0.5, lerp_env(sunny, tl.ENVS['snow'], u)))
    act = {kind: s.actor(kind, x=x, z=z, rot=0.0, scale=0.9 if kind == 'dino' else (0.95 if kind == 'lola' else 1.0))
           for kind, (x, z) in HOME.items()}
    dino, wini, lola = act['dino'], act['wini'], act['lola']
    nubi = s.actor('nubi', x=-6.5, z=-1.0, fly=2.6)
    nubi.base['visible'] = 0.0
    nubi.set(NUBI0, visible=1.0)

    man = s.prop('snowman', x=MX, z=MZ, scale=0.02)
    man.base['visible'] = 0.0
    man.set(B1[0][0], visible=1.0)
    for t, sc in B1:
        man.to(t, t + 0.35, 'out', scale=sc)
    man.to(SUN0 + 2.0, SUN1, scale=0.3)
    man.add(lambda t: {'rot': 0.25 * math.sin((t - SUN0) * 1.3) * min(1.0, (t - SUN0 - 2) / 4)} if SUN0 + 2 < t < SUN1 + 1 else {})
    for t, sc in B2:
        man.to(t, t + 0.35, 'out', scale=sc)
    # melting drops
    for k in range(10):
        d = s.prop('drop', x=MX, z=MZ + 0.3, y=0.5, scale=0.9, col=(0.6, 0.8, 1.0))
        d.dyn = True
        dorig = d.state

        def dst(t, k=k, dorig=dorig):
            s0 = dorig(t)
            on = SUN0 + 3 < t < SUN1
            s0['visible'] = 1.0 if on else 0.0
            u = (t * 0.9 + k * 0.137) % 1.0
            sc = 1.3 - 1.0 * max(0.0, min(1.0, (t - SUN0 - 2) / (SUN1 - SUN0 - 2)))
            ang = k * 2.4
            s0['x'] = MX + math.cos(ang) * 0.45 * sc
            s0['z'] = MZ + 0.2 + math.sin(ang) * 0.3 * sc
            s0['y'] = (1.2 * sc) * (1 - u)
            return s0
        d.state = dst

    # 0-4: snow! Dino is so happy
    for kind, a in act.items():
        a.express(0.2, 4.4, happy=1.0, mouth=0.7)
    dino.jump_joy(1.0)
    dino.add(lambda t: {'ex1': (t - 1.0) * 30} if 1.0 < t < 2.2 else {})
    # 4-14: three pats -> 1, 2, 3
    pos = {'dino': (MX + 1.05, MZ + 0.15), 'wini': (MX - 1.05, MZ + 0.15), 'lola': (MX + 0.1, MZ - 0.95)}
    for kind, a in act.items():
        a.walk(3.6, 4.6, pos[kind][0], pos[kind][1])
        a.face(4.65, V.face(pos[kind][0], pos[kind][1], MX, MZ, 0.5))
    for t, sc in B1:
        for kind, a in act.items():
            a.hop(t - 0.7, height=0.3, dur=0.35)
            a.shake(t - 0.35, t, amt=0.12)
        V.splash(s, t, MX, MZ + 0.4, n=6, col=(1, 1, 1), seed=int(t * 10), scale=0.6, kind='flake')
        for kind, a in act.items():
            a.express(t, t + 1.6, happy=1.0, mouth=0.9)
    # 14-20: they hug the snowman and dance
    for kind, a in act.items():
        a.walk(13.8, 14.8, HOME[kind][0], HOME[kind][1])
        a.face(14.9, 0.0)
        a.dance(15.2, SUN0 - 0.2, bpm=112, style=list(act).index(kind) % 3)
        a.express(14.8, SUN0, happy=1.0, mouth=0.8)
    V.hearts(s, 15.0, MX, MZ, n=4, seed=2, y=1.8, dur=2.6)
    # 20-31: the sun comes out... the snowman melts
    for kind, a in act.items():
        a.look(SUN0, SUN0 + 2.0, y=0.8)
        a.express(SUN0 + 2.0, SUN1 + 1.0, sad=0.8, mouth=0.5)
        a.look(SUN0 + 2.2, SUN1, x=0.0, y=0.0)
    dino.walk(SUN0 + 3.0, SUN0 + 4.2, MX + 0.95, MZ + 0.3)
    dino.face(SUN0 + 4.3, -0.5)
    dino.to(SUN0 + 4.4, SUN0 + 4.8, armL=130, armR=130)          # makes shade with his wings
    dino.add(lambda t: {'ex1': (t - SUN0 - 4.4) * 12} if SUN0 + 4.4 < t < SUN1 else {})
    dino.to(SUN1 - 0.6, SUN1, armL=-30, armR=-30)
    dino.express(SUN1, NUBI0 + 2.0, sad=1.0, mouth=0.3)
    dino.add(lambda t: {'sy': -0.1 * min(1.0, (t - SUN1) * 2)} if SUN1 < t < NUBI0 + 2.4 else {})
    # 32-44: Nubi covers the sun and makes it snow
    nubi.to(NUBI0, NUBI0 + 2.6, x=MX - 0.2, z=MZ - 0.4, fly=2.9)
    nubi.express(NUBI0, DUR, happy=1.0, mouth=0.6)
    nubi.to(NUBI0 + 2.6, NUBI0 + 3.4, fly=3.1)
    V.rain(s, nubi, SNOW0, SNOW1, n=18, seed=3, spread=1.4, top=0.9, kind='flake', col=(1, 1, 1))
    for kind, a in act.items():
        a.look(NUBI0 + 0.4, SNOW0 + 1.0, x=-0.4, y=0.7)
        a.express(NUBI0 + 2.4, DUR, happy=1.0, mouth=0.7)
    dino.jump_joy(SNOW0 + 0.6)
    for kind, a in act.items():
        a.walk(37.4, 38.2, pos[kind][0], pos[kind][1])
        a.face(38.25, V.face(pos[kind][0], pos[kind][1], MX, MZ, 0.5))
    for t, sc in B2:
        for kind, a in act.items():
            a.hop(t - 0.7, height=0.3, dur=0.35)
            a.shake(t - 0.35, t, amt=0.12)
        V.splash(s, t, MX, MZ + 0.5, n=6, col=(1, 1, 1), seed=int(t * 10), scale=0.6, kind='flake')
    # 46-62: hug and dance with the big snowman
    for kind, a in act.items():
        a.walk(46.0, 47.0, HOME[kind][0] + (0.4 if kind == 'dino' else -0.3), HOME[kind][1])
        a.face(47.1, 0.0)
        a.dance(48.0, DUR, bpm=116, style=list(act).index(kind) % 3)
    V.hearts(s, 46.6, MX, MZ, n=6, seed=5, y=2.4, dur=3.0)
    V.confetti(s, 47.0, MX, MZ + 0.6, y=3.0, n=14, seed=6)
    nubi.add(lambda t: {'tilt': 0.1 * math.sin((t - 48) * 3)} if t > 48 else {})

    if aspect == 'v':
        sh = []

        def c(t, pos_, tgt, fov):
            sh.append((t, 'cut', (pos_, tgt, fov), (pos_, tgt, fov)))
        c(0.0, (1.9, 0.9, 4.8), (1.9, 0.9, 0.6), 62)
        c(4.2, (MX, 1.0, MZ + 6.0), (MX, 1.0, MZ), 64)
        c(14.6, (0.0, 1.4, 7.4), (0.0, 1.1, 0.0), 72)
        c(SUN0 - 0.2, (MX + 0.6, 0.9, MZ + 5.2), (MX + 0.5, 0.9, MZ), 64)
        c(NUBI0 - 0.2, (0.0, 1.4, 7.6), (0.0, 2.0, -0.6), 72)
        c(SNOW0 + 3.8, (MX, 1.1, MZ + 6.4), (MX, 1.2, MZ), 66)
        c(46.0, (0.0, 1.5, 8.0), (0.0, 1.5, -0.2), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.6, 1.5, 6.0), (0.4, 1.0, 0.2), 50), None),
        (4.2, 'cut', ((MX, 1.5, MZ + 5.4), (MX, 0.9, MZ), 50), None),
        (14.6, 'cut', ((0.0, 1.9, 7.6), (0.0, 1.0, -0.2), 50), None),
        (SUN0 - 0.2, 'cut', ((0.2, 1.6, 7.0), (0.2, 1.6, -1.0), 52), None),
        (SUN0 + 4.0, 'cut', ((MX + 1.5, 1.3, MZ + 4.2), (MX + 0.5, 0.8, MZ), 50), None),
        (NUBI0 - 0.2, 'cut', ((0.0, 1.6, 8.0), (0.0, 2.0, -0.6), 52), None),
        (SNOW0 + 3.8, 'cut', ((MX, 1.5, MZ + 5.6), (MX, 1.0, MZ), 50), None),
        (46.0, 'cut', ((0.0, 2.0, 8.2), (0.0, 1.4, -0.2), 52), None),
        (46.1, 'move', ((0.0, 1.8, 7.0), (0.0, 1.4, -0.2), 52), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, SUN0, bpm=112, mood='happy', seed=261, gain=0.5, drums=True)
    m.put(1.0, sfx.voice('dino', 'laugh', 4, seed=1))
    notes = [523.25, 659.25, 783.99]
    for k, (t, _) in enumerate(B1):
        m.put(t - 0.35, sfx.step(0.08)); m.put(t, sfx.pop(0.18))
        m.put(t + 0.05, sfx.marimba(notes[k], 0.6, 0.2))
    m.put(12.4, sfx.tada(0.14)); m.put(15.0, sfx.sparkle(0.08))
    sfx.music_calm(m, SUN0, NUBI0, gain=0.7, seed=262)
    m.put(SUN0 + 0.4, sfx.sweep(400, 900, 1.0, 0.05, decay=1.0))
    m.put(SUN0 + 2.2, sfx.voice('dino', 'gasp', 1, seed=2))
    t = SUN0 + 3.0
    while t < SUN1:
        m.put(t, sfx.pop(0.03)); t += 0.6
    m.put(SUN1, sfx.voice('dino', 'sad', 3, amp=0.14, seed=3))
    sfx.music(m, NUBI0, DUR, bpm=116, mood='happy', seed=263, gain=0.55, drums=True)
    m.put(NUBI0 + 0.4, sfx.voice('nubi', 'happy', 3, seed=4))
    m.put(SNOW0, sfx.sparkle(0.12)); m.put(SNOW0 + 0.6, sfx.voice('dino', 'laugh', 4, seed=5))
    for k, (t, _) in enumerate(B2):
        m.put(t, sfx.pop(0.18)); m.put(t + 0.05, sfx.marimba(notes[k], 0.6, 0.2))
    m.put(46.6, sfx.tada(0.16)); m.put(46.8, sfx.voice('wini', 'laugh', 4, seed=6)); m.put(47.0, sfx.voice('lola', 'laugh', 4, seed=7))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stmu_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
