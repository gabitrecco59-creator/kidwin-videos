"""Cuento: ¿De qué color es? — Wini y Pipa juegan a adivinar colores: aparece una manzana... ¿de qué color es?
¡roja! Después una estrella amarilla, una pelota azul, una hoja verde, una zanahoria naranja y una flor
violeta. Al final, ¡todos los colores juntos! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¿De qué color es?'
HOOK = ['¿De qué color', 'es?']
END = '¡Qué lindos colores!'
OBJ = [('apple', 2.4, (1.0, 0.2, 0.2), 'rojo'), ('star', 1.5, (1.0, 0.85, 0.15), 'amarillo'),
       ('ball', 1.4, (0.25, 0.5, 1.0), 'azul'), ('hat', 2.6, (0.3, 0.8, 0.3), 'verde'),
       ('carrot', 2.2, (1.0, 0.55, 0.1), 'naranja'), ('flower', 3.4, (0.65, 0.35, 0.95), 'violeta')]
Q = [4.5 + 8.0 * k for k in range(6)]
ALL = 52.6
CENTER = (0.0, -0.3)
HOSTS = {'wini': (2.4, -0.5, -0.8), 'pipa': (-2.4, -0.5, 0.9)}


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(Q):
        out.append((t + 0.6, t + 3.0, ['¿De qué color es?']))
        out.append((t + 3.6, t + 6.0, [OBJ[k][3]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=2, flowers=False, house=True)
    hosts = {}
    for w, (x, z, r) in HOSTS.items():
        hosts[w] = s.actor(w, x=x, z=z, rot=r)
    wini, pipa = hosts['wini'], hosts['pipa']
    for a in hosts.values():
        a.express(0.2, DUR, happy=1.0, mouth=0.6)
    gy = tl.ground_h(*CENTER)
    for k, (kind, sc, col, word) in enumerate(OBJ):
        t0 = Q[k]
        p = s.prop(kind, x=CENTER[0], z=CENTER[1], y=gy + 1.0, scale=sc, col=col)
        p.base['visible'] = 0.0
        p.set(t0, visible=1.0)
        p.dyn = True
        po = p.state
        rx = -2.5 + 1.0 * k

        def pst(t, po=po, t0=t0, sc=sc, rx=rx, k=k):
            s0 = po(t)
            if t < ALL:
                u = ease((t - t0) / 0.5)
                out = ease((t - t0 - 7.2) / 0.5)
                bob = 0.08 * math.sin((t - t0) * 2.5)
                s0['scale'] = max(0.01, sc * u * (1 - out) * (1 + 0.12 * math.exp(-max(0.0, t - t0 - 3.6) * 4) * (t > t0 + 3.6)))
                s0['y'] = gy + 1.0 + bob
                s0['rot'] = 0.6 * math.sin((t - t0) * 1.2) if t < t0 + 3.6 else (t - t0 - 3.6) * 3.0
            else:
                u = ease((t - ALL - 0.2 * k) / 0.5)
                s0['scale'] = max(0.01, sc * 0.95 * u)
                s0['x'] = rx
                s0['z'] = -1.0
                s0['y'] = tl.ground_h(rx, -1.0) + 2.3 + 0.12 * math.sin(t * 3 + k)
                s0['rot'] = 0.4 * math.sin(t * 1.5 + k)
            return s0
        p.state = pst
        V.splash(s, t0, CENTER[0], CENTER[1], kind='star', col=(1.0, 0.95, 0.6), scale=0.6, seed=20 + k)
        V.splash(s, t0 + 3.6, CENTER[0], CENTER[1], kind='star', col=col, scale=0.8, seed=30 + k)
        # hosts: look, ask, answer, cheer
        for w, a in hosts.items():
            a.look(t0, t0 + 6.4, x=-0.6 if HOSTS[w][0] > 0 else 0.6, y=0.0)
        asker = wini if k % 2 == 0 else pipa
        other = pipa if asker is wini else wini
        asker.talk(t0 + 0.6, t0 + 1.8)
        asker.to(t0 + 0.5, t0 + 0.8, armR=110)
        asker.to(t0 + 2.6, t0 + 2.9, armR=-45)
        other.express(t0 + 1.0, t0 + 3.4, mouth=0.2, blink=0.2)
        other.add(lambda t, t0=t0: {'tilt': 0.12 * math.sin(math.pi * min(1.0, (t - t0 - 1.2) / 2.0))} if t0 + 1.2 < t < t0 + 3.2 else {})
        for a in hosts.values():
            a.jump_joy(t0 + 3.7)
            a.talk(t0 + 3.7, t0 + 4.6)
    # all the colours together
    for k, (w, a) in enumerate(hosts.items()):
        a.face(ALL, 0.0, dur=0.5)
        a.walk(ALL + 0.4, ALL + 1.6, -0.8 if w == 'pipa' else 0.9, 0.6)
        a.face(ALL + 1.7, 0.0, dur=0.3)
        a.dance(ALL + 2.0, DUR - 0.8, bpm=118, style=k)
        a.look(ALL + 2.0, DUR, x=0.0, y=0.6)
    V.confetti(s, ALL + 1.4, 0.0, -0.5, n=18, seed=18)

    def close(t):
        return ((0.0, 1.3, 3.3), (0.0, 1.2, -0.3), 40)
    MED = ((0.0, 1.6, 5.4), (0.0, 1.1, -0.2), 50)
    WIDE = ((0.0, 2.0, 7.4), (0.0, 1.6, -0.5), 50)
    if aspect == 'v':
        sh = []

        def c(t, cam):
            pos, tgt, fov = cam
            sh.append((t, 'cut', (pos, tgt, min(74, fov + 18)), (pos, tgt, min(74, fov + 18))))
        c(0.0, ((0.0, 1.8, 8.6), (0.0, 1.1, -0.3), 52))
        for t in Q:
            c(t - 0.2, ((0.0, 1.35, 3.6), (0.0, 1.2, -0.3), 50))
            c(t + 3.4, ((0.0, 1.6, 6.6), (0.0, 1.1, -0.2), 52))
        c(ALL, ((0.0, 2.0, 8.4), (0.0, 1.8, -0.5), 52))
        V.cams(s, aspect, sh)
        return s
    cams = [(0.0, 'cut', MED, None)]
    for t in Q:
        cams.append((t - 0.2, 'cut', close(t), None))
        cams.append((t + 3.4, 'cut', MED, None))
    cams += [(ALL, 'cut', WIDE, None), (ALL + 0.1, 'move', ((0.0, 1.9, 6.6), (0.0, 1.6, -0.5), 50), None, DUR)]
    V.cams(s, aspect, cams)
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, ALL, gain=0.36, seed=501)
    notes = ['C5', 'D5', 'E5', 'F5', 'G5', 'A5']
    for k, t in enumerate(Q):
        m.put(t, sfx.sparkle(0.07))
        m.put(t + 0.6, sfx.voice('wini' if k % 2 == 0 else 'pipa', 'ask', 3, seed=10 + k))
        m.put(t + 3.6, sfx.bell(sfx.hz(notes[k]), 1.0, 0.1))
        m.put(t + 3.7, sfx.voice('pipa' if k % 2 == 0 else 'wini', 'happy', 2, seed=20 + k))
    m.put(ALL + 0.2, sfx.tada(0.12))
    sfx.music(m, ALL + 0.4, DUR, bpm=118, mood='happy', seed=502, gain=0.5, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stco_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
