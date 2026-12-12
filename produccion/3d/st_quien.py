"""Juego: ¿Quién es? — aparece una silueta, redoble, y se revela el personaje. 10 personajes, ~66 s."""
import math
import sys
import tl
import sfx
import valley as V

SLOT = 6.5
ORDER = [('pio', 'Pío'), ('lola', 'Lola'), ('tito', 'Tito'), ('dino', 'Dino'), ('nubi', 'Nubi'),
         ('avellana', 'Avellana'), ('pipa', 'Pipa'), ('chispa', 'Chispa'), ('musgo', 'el Abuelo Musgo'), ('wini', 'Wini')]
DUR = SLOT * len(ORDER) + 1.0
TITLE = '¿Quién es?'
# camera framing per character: (cam height, target height, distance, fov)
FRAME = {'wini': (1.7, 1.3, 5.6), 'nubi': (2.0, 1.9, 5.4), 'pipa': (1.2, 0.9, 4.0), 'avellana': (1.6, 1.3, 5.2),
         'musgo': (1.3, 0.8, 5.0), 'chispa': (2.4, 2.4, 3.8), 'lola': (1.8, 1.5, 6.0), 'tito': (1.1, 0.8, 4.0),
         'pio': (1.2, 0.9, 4.2), 'dino': (1.7, 1.4, 5.6)}


def overlays():
    out = []
    for k, (kind, name) in enumerate(ORDER):
        t0 = 0.5 + k * SLOT
        out.append((t0 + 0.2, t0 + 3.0, ['¿Quién es?']))
        out.append((t0 + 3.2, t0 + 6.2, [f'¡Es {name}!']))
    return out


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True)
    shots = []
    for k, (kind, name) in enumerate(ORDER):
        t0 = 0.5 + k * SLOT
        fly = {'nubi': 1.0, 'chispa': 1.0}.get(kind, 0.0)
        a = s.actor(kind, x=0.0, z=0.0, fly=fly)
        a.base['visible'] = 0.0
        a.base['sil'] = 1.0
        a.set(t0 - 0.5 if k else 0.0, visible=1.0)
        a.set(t0 + SLOT - 0.5, visible=0.0)
        a.to(t0 + 3.0, t0 + 3.25, sil=0.0)
        a.add(lambda t, t0=t0: {'tilt': 0.05 * math.sin((t - t0) * 2.4)} if t0 - 0.5 < t < t0 + 3.0 else {})
        # reveal reaction
        r = k % 4
        if r == 0:
            a.jump_joy(t0 + 3.4)
        elif r == 1:
            a.wave(t0 + 3.4, t0 + 5.8, 'L')
            a.express(t0 + 3.3, t0 + 6.0, happy=1.0, mouth=0.6)
        elif r == 2:
            a.spin(t0 + 3.4, 0.9)
            a.express(t0 + 3.3, t0 + 6.0, happy=1.0, mouth=0.7)
        else:
            a.dance(t0 + 3.4, t0 + 6.0, bpm=130, style=0)
        if kind in ('pipa', 'musgo'):
            a.base['rot'] = 0.0
            a.express(t0 + 3.3, t0 + 6.0, happy=1.0, mouth=0.6)
            a.add(lambda t, t0=t0: {'hop': 0.12 * abs(math.sin((t - t0 - 3.3) * 6))} if t0 + 3.3 < t < t0 + 6 else {})
        ch, th, dist = FRAME[kind]
        if aspect == 'v':
            dist *= 1.5
        shots.append((t0 - 0.5 if k else 0.0, 'cut', ((0.0, ch, dist), (0.0, th, 0.0), 40), ((0.0, ch, dist), (0.0, th, 0.0), 50)))
    V.cams(s, aspect, shots)
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, DUR, bpm=116, mood='happy', seed=41, gain=0.35, drums=False)
    for k, (kind, name) in enumerate(ORDER):
        t0 = 0.5 + k * SLOT
        m.put(t0 + 0.3, sfx.voice('wini', 'ask', 3, seed=k))
        m.put(t0 + 1.4, sfx.drumroll(1.6, 0.1))
        m.put(t0 + 3.05, sfx.pop(0.35)); m.put(t0 + 3.1, sfx.tada(0.12))
        m.put(t0 + 3.3, sfx.voice(kind, 'happy', 4, seed=10 + k))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stq_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
