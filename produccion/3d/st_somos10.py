"""Cuento: ¡Somos 10! — los amigos del valle llegan de a uno y los contamos del 1 al 10: Wini, Dino, Nubi,
Avellana, Lola, Pío, Tito, Pipa, el Abuelo Musgo y Chispa. Al final, ¡foto y baile de los 10! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¡Somos 10!'
HOOK = ['¿Cuántos', 'amigos hay?']
END = '¡Somos amigos!'
ORDER = ['wini', 'dino', 'nubi', 'avellana', 'lola', 'pio', 'tito', 'pipa', 'musgo', 'chispa']
NAMES = ['Wini', 'Dino', 'Nubi', 'Avellana', 'Lola', 'Pío', 'Tito', 'Pipa', 'Abuelo Musgo', 'Chispa']
SPOT = {'avellana': (-3.4, -1.2), 'wini': (-1.4, -1.2), 'dino': (0.4, -1.3), 'nubi': (2.2, -1.2), 'lola': (3.9, -1.2),
        'musgo': (-2.6, 0.8), 'pio': (-0.6, 0.9), 'pipa': (1.2, 0.8), 'tito': (3.0, 0.8), 'chispa': (1.3, -0.2)}
BACK = {'avellana', 'wini', 'dino', 'nubi', 'lola'}
T0, STEP = 4.0, 4.2
ARR = [T0 + STEP * k for k in range(10)]
ALL = 46.0
DANCE = (49.0, 60.5)


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(ARR):
        out.append((t + 1.9, t + 4.0, [str(k + 1), NAMES[k]]))
    out += [(ALL + 0.2, ALL + 2.8, ['¡Somos 10!']), (DUR - 8.0, DUR - 0.3, [END])]
    return out


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True, house=True)
    act = {}
    for k, w in enumerate(ORDER):
        x, z = SPOT[w]
        if w == 'chispa':
            a = s.actor(w, x=x, z=z, fly=6.0)
        elif w in BACK:
            a = s.actor(w, x=x, z=z - 3.6, rot=0.0, scale=0.95 if w in ('lola', 'avellana') else 1.0)
        else:
            a = s.actor(w, x=-6.6 if x < 0 else 6.6, z=2.1, rot=1.57 if x < 0 else -1.57,
                        scale=0.95 if w == 'pio' else 1.0)
        a.base['visible'] = 0.0
        a.set(ARR[k] - 0.05, visible=1.0)
        act[w] = a
    for k, w in enumerate(ORDER):
        a, t = act[w], ARR[k]
        x, z = SPOT[w]
        a.express(t, DUR, happy=1.0, mouth=0.6)
        if w == 'chispa':
            a.to(t, t + 1.8, fly=2.3)
            a.to(t + 1.8, t + 2.6, fly=1.9)
            a.to(t + 2.6, t + 3.4, fly=2.2)
        elif w in BACK:
            a.walk(t, t + 1.8, x, z)
            a.face(t + 1.85, 0.0, dur=0.3)
        else:
            a.walk(t, t + 1.5, x, 2.1, speed=9.0 if w != 'musgo' else 5.0)
            a.walk(t + 1.5, t + 1.9, x, z)
            a.face(t + 1.95, 0.0, dur=0.3)
        # signature move on its number
        m = t + 2.0
        if w in ('wini', 'lola', 'tito', 'pio'):
            a.jump_joy(m)
        elif w == 'dino':
            a.to(m - 0.2, m, armL=140, armR=140)
            a.hop(m, height=0.25, dur=0.45)
            a.hop(m + 0.8, height=0.25, dur=0.45)
            a.to(m + 1.6, m + 1.9, armL=-50, armR=-50)
        elif w == 'nubi':
            a.spin(m, 1.0, 1)
        elif w == 'chispa':
            a.to(m, m + 0.8, ex2=1.0)
            a.spin(m, 1.0, 1)
        else:
            a.wave(m, m + 1.6)
        a.talk(m + 0.1, m + 1.0)
        # the ones already there look at the newcomer
        for j in range(k):
            b = act[ORDER[j]]
            bx = SPOT[ORDER[j]][0]
            b.look(t + 0.2, t + 3.8, x=0.5 if x > bx else -0.5, y=0.1 if w != 'chispa' else 0.7)
    for k, w in enumerate(ORDER):
        a = act[w]
        a.look(ALL - 0.2, DUR, x=0.0, y=0.2)
        a.hop(ALL + 0.2 + 0.05 * k, height=0.4, dur=0.4)
        if w != 'chispa':
            a.to(ALL + 0.1, ALL + 0.4, armL=130, armR=130)
            a.to(ALL + 2.4, ALL + 2.7, armL=-40, armR=-40)
            a.dance(DANCE[0], DANCE[1], bpm=118, style=k % 3)
    V.confetti(s, ALL + 0.3, 0.3, -0.2, n=20, seed=11)
    V.confetti(s, DANCE[0] + 4.0, 0.3, -0.2, n=18, seed=12)

    def mid(w, k, asp):
        x, z = SPOT[w]
        if w == 'chispa':
            return ((x * 0.8, 2.6, z + 5.2), (x, 3.2, z), 52)
        if w in BACK:
            return ((x * 0.8, 1.6, z + 4.6), (x, 1.3, z), 50)
        return ((x * 0.8, 1.3, z + 4.2), (x, 0.9, z), 50)
    WIDE = ((0.2, 2.3, 9.4), (0.2, 1.2, -0.3), 50)
    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.2, 2.4, 9.0), (0.2, 1.3, -0.3), 72)
        for k, w in enumerate(ORDER):
            p, g, f = mid(w, k, aspect)
            c(ARR[k], (p[0], p[1] + 0.2, p[2] + 1.2), g, 70)
        c(ALL - 0.4, (0.2, 3.4, 11.0), (0.2, 1.1, -0.3), 74)
        V.cams(s, aspect, sh)
        return s
    cams = [(0.0, 'cut', WIDE, None)]
    for k, w in enumerate(ORDER):
        cams.append((ARR[k], 'cut', mid(w, k, aspect), None))
    cams += [(ALL - 0.4, 'cut', ((0.2, 3.2, 8.8), (0.2, 1.0, -0.3), 50), None),
             (ALL - 0.3, 'move', ((0.2, 2.9, 7.8), (0.2, 1.0, -0.3), 50), None, DUR)]
    V.cams(s, aspect, cams)
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, ALL - 1.0, gain=0.42, seed=451)
    for k, (w, t) in enumerate(zip(ORDER, ARR)):
        if w not in ('chispa', 'nubi'):
            for j in range(5):
                m.put(t + 0.3 * j, sfx.step(0.04))
        note = ['C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C6', 'D6', 'E6'][k]
        m.put(t + 1.9, sfx.bell(sfx.hz(note), 1.0, 0.1))
        m.put(t + 2.1, sfx.voice(w, 'happy', 2, seed=20 + k))
    m.put(ALL, sfx.tada(0.14))
    sfx.music(m, ALL + 0.5, DUR, bpm=118, mood='happy', seed=452, gain=0.5, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'st10_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
