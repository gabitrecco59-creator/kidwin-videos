"""Canción: ¡A bailar con Wini! — los 10 personajes bailan; cada frase de 8 tiempos tiene un paso nuevo
con instrucción en pantalla para que los chicos bailen en casa. 124 bpm, ~78 s."""
import math
import sys
import tl
import sfx
import valley as V

BPM = 124
BEAT = 60.0 / BPM
PHRASE = 8 * BEAT          # 3.87 s
INTRO = 2 * PHRASE
STEPS = [('¡Salta, salta!', 2), ('¡Brazos arriba!', 0), ('¡A girar!', 'spin'), ('¡Mueve la colita!', 1),
         ('¡Salta, salta!', 2), ('¡Brazos arriba!', 0), ('¡A girar!', 'spin'), ('¡Todos juntos!', 'all')]
N_PH = len(STEPS) * 2       # each step lasts 2 phrases
DUR = INTRO + N_PH * PHRASE + 2 * PHRASE
TITLE = '¡A bailar con Wini!'
FRONT = [('pio', -3.4, 1.3), ('lola', -1.7, 1.4), ('wini', 0.0, 1.5), ('dino', 1.7, 1.4), ('tito', 3.4, 1.3)]
BACK = [('avellana', -2.6, -1.3), ('nubi', -0.9, -1.8), ('musgo', 0.9, -1.5), ('pipa', 2.6, -1.3)]


def overlays():
    out = [(0.3, INTRO - 0.3, ['¡A bailar', 'con Wini!'])]
    for k, (txt, _) in enumerate(STEPS):
        t0 = INTRO + k * 2 * PHRASE
        out.append((t0 + 0.1, t0 + 2 * PHRASE - 0.2, [txt]))
    out.append((INTRO + N_PH * PHRASE + 0.2, DUR - 0.3, ['¡Muy bien!']))
    return out


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=2, flowers=False)
    actors = []
    for (k, x, z) in FRONT + BACK:
        a = s.actor(k, x=x, z=z, fly=1.1 if k == 'nubi' else 0.0)
        a.base['rot'] = -x * 0.06
        actors.append(a)
    ch = s.actor('chispa', x=0.0, z=-2.6, fly=2.2)
    actors.append(ch)
    # intro: everyone bounces gently to the beat, looking at camera
    for a in actors:
        a.add(lambda t: {'hop': 0.05 * abs(math.sin(t * math.pi / BEAT))} if t < INTRO else {})
        a.express(0.0, INTRO, happy=0.6, mouth=0.4)
    for k, (txt, style) in enumerate(STEPS):
        t0 = INTRO + k * 2 * PHRASE
        t1 = t0 + 2 * PHRASE
        for j, a in enumerate(actors):
            if a.kind in ('pipa', 'musgo'):
                a.add(lambda t, t0=t0, t1=t1: {'hop': 0.12 * abs(math.sin((t - t0) * math.pi / BEAT)), 'tilt': 0.1 * math.sin((t - t0) * math.pi / BEAT)} if t0 <= t < t1 else {})
                a.express(t0, t1, happy=0.8, mouth=0.5)
                continue
            if style == 'spin':
                for b in range(4):
                    a.spin(t0 + b * PHRASE / 2 + 0.05 * j, PHRASE / 2 * 0.8)
                a.express(t0, t1, happy=1.0, mouth=0.6)
                a.add(lambda t, t0=t0, t1=t1: {'hop': 0.15 * abs(math.sin((t - t0) * math.pi / BEAT)), 'armL': 70, 'armR': 70} if t0 <= t < t1 else {})
            elif style == 'all':
                a.dance(t0, t1, bpm=BPM, style=j % 3)
            else:
                a.dance(t0, t1, bpm=BPM, style=style)
    tend = INTRO + N_PH * PHRASE
    for k, a in enumerate(actors):
        a.jump_joy(tend + 0.1 + 0.06 * k, height=0.9)
        a.express(tend, DUR, happy=1.0, mouth=0.6)
    V.confetti(s, tend + 0.2, 0.0, 0.0, y=3.2, n=24, seed=11)
    wini = actors[2]
    wini.wave(tend + 1.5, DUR, 'L')
    # cameras: wide + cutaways on phrase boundaries
    W_ = ((0.0, 4.0, 9.8), (0.0, 1.3, 0.0), 42)
    Wv = ((0.0, 4.6, 12.5), (0.0, 1.5, 0.0), 58)
    shots = [(0.0, 'cut', W_, Wv)]
    close = [((0.0, 2.0, 6.0), (0.0, 1.4, 1.5), 44), ((2.0, 1.8, 5.8), (2.5, 1.1, 1.3), 44),
             ((-2.0, 1.8, 5.8), (-2.5, 1.1, 1.3), 44), ((0.0, 3.8, 4.8), (0.0, 1.8, -1.5), 46)]
    closev = [((0.0, 2.0, 6.6), (0.0, 1.4, 1.5), 54), ((2.5, 1.8, 6.0), (2.5, 1.1, 1.3), 54),
              ((-2.5, 1.8, 6.0), (-2.5, 1.1, 1.3), 54), ((0.0, 3.8, 5.2), (-0.4, 1.8, -1.5), 56)]
    for k in range(N_PH):
        t0 = INTRO + k * PHRASE
        if k % 2 == 1:
            c = k // 2 % 4
            shots.append((t0, 'cut', close[c], closev[c]))
        else:
            shots.append((t0, 'cut', W_, Wv))
    shots.append((tend, 'cut', W_, Wv))
    V.cams(s, aspect, shots)
    return s


MEL = [('E5', 1), ('G5', 1), ('A5', 1), ('G5', 1), ('E5', 1), ('D5', 1), ('C5', 2),
       ('D5', 1), ('E5', 1), ('G5', 1), ('E5', 1), ('D5', 2), ('G4', 2),
       ('E5', 1), ('G5', 1), ('A5', 1), ('C6', 1), ('A5', 1), ('G5', 1), ('E5', 2),
       ('D5', 1), ('E5', 1), ('D5', 1), ('C5', 1), ('C5', 4)]
CHORDS = ['C', 'F', 'G', 'C', 'C', 'F', 'G', 'C']


def audio(path):
    m = sfx.Mix(DUR)
    # beat
    t = 0.0
    nb = int(DUR / BEAT)
    for b in range(nb):
        tb = b * BEAT
        m.put(tb, sfx.kick(0.28) if b % 2 == 0 else sfx.clap(0.14))
        m.put(tb + BEAT / 2, sfx.shaker(0.05))
        root = CHORDS[(b // 4) % 8]
        m.put(tb, sfx.pluck_bass(sfx.hz(root + '2'), BEAT * 0.9, 0.2 if b % 2 == 0 else 0.12))
        if b % 4 == 0:
            third = {'C': 'E', 'F': 'A', 'G': 'B'}[root]
            fifth = {'C': 'G', 'F': 'C', 'G': 'D'}[root]
            for nm in (root, third, fifth):
                m.put(tb, sfx.pad(sfx.hz(nm + '4'), BEAT * 4, 0.022))
    # melody from the first full phrase, looped (catchy)
    t = INTRO
    while t < DUR - 2 * PHRASE:
        for nm, d in MEL:
            if t >= DUR - 2 * PHRASE:
                break
            m.put(t, sfx.marimba(sfx.hz(nm), d * BEAT * 0.5 + 0.25, 0.14))
            m.put(t, sfx.bell(sfx.hz(nm), 0.5, 0.025))
            t += d * BEAT * 0.5
    # counting in
    for k in range(4):
        m.put(INTRO - 4 * BEAT + k * BEAT, sfx.bell(sfx.hz('C6') if k < 3 else sfx.hz('G6'), 0.5, 0.08))
    for k in range(len(STEPS)):
        t0 = INTRO + k * 2 * PHRASE
        m.put(t0, sfx.voice('wini', 'happy', 3, seed=k))
        if STEPS[k][1] == 'spin':
            for b in range(4):
                m.put(t0 + b * PHRASE / 2, sfx.whoosh(0.5, 0.12))
    tend = INTRO + N_PH * PHRASE
    m.put(tend + 0.1, sfx.tada(0.16)); m.put(tend + 0.2, sfx.sparkle(0.14))
    for k, kind in enumerate(['pio', 'lola', 'wini', 'dino', 'tito', 'avellana', 'nubi']):
        m.put(tend + 0.15 + 0.08 * k, sfx.voice(kind, 'happy', 3, seed=30 + k))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stb_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
    print('dur', DUR)
