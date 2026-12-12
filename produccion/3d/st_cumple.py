"""Cuento: ¡Sorpresa, Pío! — Pío cree que todos olvidaron su cumpleaños; sus amigos le hacen una fiesta sorpresa.
Torta con vela, regalo con una estrella adentro, baile con confeti. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¡Sorpresa, Pío!'


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=2, house=True)
    s.prop('bush', x=-1.6, z=-1.4, scale=1.6)
    s.prop('bush', x=1.7, z=-1.6, scale=1.6)
    balloons = []
    for k, (x, z, c) in enumerate([(-2.6, -1.9, (1, .4, .5)), (-2.2, -2.3, (.4, .7, 1)), (2.4, -2.1, (1, .85, .2)),
                                   (2.9, -2.4, (.6, .9, .4)), (0.0, -2.8, (.9, .5, 1))]):
        b = s.prop('balloon', x=x, z=z, scale=0.9, col=c)
        b.base['visible'] = 0.0
        b.set(2.6, visible=1.0)
        b.add(lambda t, k=k: {'p1': 0.4 * math.sin(t * 1.5 + k), 'y': -2.2 * max(0.0, 1 - (t - 2.6) / 0.8) if t > 2.6 else 0})
        balloons.append(b)
    cake = s.prop('cake', x=0.0, z=1.15, scale=1.0, p1=1.0, col=(1.0, 0.6, 0.75))
    cake.base['visible'] = 0.0
    cake.set(7.0, visible=1.0)
    cake.set(26.0, p1=0.0)       # candle blown out
    cake.set(36.0, visible=0.0)
    gift = s.prop('gift', x=1.0, z=1.2, scale=1.1, col=(0.4, 0.65, 1.0))
    gift.base['visible'] = 0.0
    gift.set(26.5, visible=1.0)
    gift.to(33.0, 33.4, 'out', p1=1.0)
    star = s.prop('star', x=1.0, z=1.2, y=0.0, scale=0.8, col=(1.0, 0.85, 0.25), p2=0.3)
    star.base['visible'] = 0.0
    star.set(33.2, visible=1.0)
    star.add(lambda t: {'y': min(2.0, max(0.0, t - 33.2) * 2.2) + 0.1 * math.sin(t * 3) + tl.ground_h(1.0, 1.2), 'p1': t * 2.5} if t > 33.2 else {})

    pio = s.actor('pio', x=-4.6, z=1.4)
    wini = s.actor('wini', x=-1.6, z=-1.6)
    lola = s.actor('lola', x=1.7, z=-1.8)
    dino = s.actor('dino', x=0.0, z=-2.2, scale=0.75)
    ave = s.actor('avellana', x=2.8, z=-0.9, scale=0.9)
    for a in (wini, lola, dino, ave):
        a.base['visible'] = 0.0
        a.set(2.45, visible=1.0)
        a.base['y'] = -1.2 if a is not ave else -1.5
        a.to(2.45, 2.75, 'back', y=0.0)

    # --- 0-2.5: Pío walks alone, sad
    pio.walk(0.0, 2.4, -0.4, 1.2, speed=7)
    pio.express(0.0, 2.4, sad=1.0, looky=-0.4)
    # --- 2.5: SURPRISE!
    for a in (wini, lola, dino, ave):
        a.express(2.5, 4.2, happy=1.0, mouth=1.0)
        a.to(2.5, 2.8, armL=110, armR=110)
        a.to(3.8, 4.2, armL=-40, armR=-40)
    wini.to(3.8, 4.2, armL=55, armR=-33)
    pio.hop(2.7, height=0.8, dur=0.45)
    pio.express(2.6, 3.8, mouth=1.0)
    pio.to(2.6, 2.9, armL=80, armR=80)
    pio.to(4.0, 4.4, armL=-60, armR=-60)
    pio.express(4.0, 7.0, happy=1.0, mouth=0.5)
    V.confetti(s, 2.6, 0.0, -1.2, y=2.6, n=20, seed=3)
    # friends come forward
    wini.walk(4.4, 5.8, -1.7, -0.1)
    lola.hops(4.4, [(1.6, -0.6), (1.6, -0.2)], gap=0.55)
    dino.walk(4.6, 6.0, -0.75, -0.75)
    ave.walk(4.6, 6.2, 0.85, -0.85)
    pio.walk(4.8, 6.6, 0.0, 0.35)
    for a in (wini, lola, dino, ave):
        a.face(6.4, V.face(a.value(6.4, 'x'), a.value(6.4, 'z'), 0.0, 1.2, 0.5))
    pio.face(6.7, 0.0)
    # --- 7-12: cake appears (pop), all gather
    cake.add(lambda t: {'scale': -0.9 * max(0.0, 1 - (t - 7.0) / 0.3)} if 7.0 < t < 7.3 else {})
    for a in (pio, wini, lola, dino, ave):
        a.look(7.2, 9.0, y=-0.4)
        a.express(7.2, 9.5, mouth=0.8)
    pio.jump_joy(8.0, height=0.5)
    # --- 12-24: happy birthday song, everyone sways
    for a in (wini, lola, dino, ave):
        a.add(lambda t, a=a: {'tilt': 0.1 * math.sin((t - 12) * math.pi * 1.1 + a.seed), 'happy': 0.8, 'mouth': 0.5 + 0.3 * abs(math.sin((t - 12) * 4))} if 12 < t < 23.5 else {})
    pio.express(12.0, 23.5, happy=1.0, mouth=0.3)
    pio.add(lambda t: {'hop': 0.06 * abs(math.sin((t - 12) * 3.4))} if 12 < t < 23.5 else {})
    # --- 24-26: Pío blows out the candle
    pio.walk(23.6, 24.4, 0.0, 0.6, face=False)
    pio.express(24.4, 25.4, mouth=0.0, blink=0.5)
    pio.add(lambda t: {'sy': 0.12 * math.sin(min(1, (t - 24.5) / 0.6) * math.pi / 2)} if 24.5 < t < 25.1 else {})
    pio.add(lambda t: {'sy': -0.2 * math.exp(-(t - 25.1) * 6), 'mouth': 0.8 * math.exp(-(t - 25.1) * 3)} if 25.1 < t < 26.5 else {})
    for k, a in enumerate((wini, lola, dino, ave)):
        a.jump_joy(26.1 + 0.15 * k, height=0.6)
    V.confetti(s, 26.1, 0.0, 0.0, y=2.4, n=16, seed=5)
    pio.walk(26.6, 27.6, -0.2, 0.3, face=False)
    # --- 27-36: the gift
    lola.walk(27.2, 28.4, 1.9, 1.0)
    lola.face(28.5, -0.8)
    lola.to(28.5, 29.0, armL=40, armR=40)
    lola.to(29.6, 30.0, armL=-55, armR=-55)
    pio.walk(29.4, 30.6, 0.2, 1.6)
    pio.face(30.7, 0.6)
    pio.look(30.8, 32.8, x=0.3, y=-0.4)
    gift.add(lambda t: {'rot': 0.12 * math.sin((t - 31) * 20) * math.exp(-(t - 31) * 2)} if 31.0 < t < 32.6 else {})
    pio.express(31.0, 32.8, mouth=0.6)
    pio.to(32.6, 33.0, armL=70, armR=70)
    pio.express(33.2, 36.0, mouth=1.0, looky=0.8)
    pio.look(33.4, 36.0, y=0.9)
    for a in (wini, lola, dino, ave):
        a.look(33.4, 36.0, y=0.9)
        a.express(33.4, 36.0, mouth=0.9)
    # --- 36-62: party dance
    for k, a in enumerate((pio, wini, lola, dino, ave)):
        a.dance(37.0, 59.5, bpm=124, style=[0, 0, 1, 2, 1][k])
    for a, (x, z) in ((wini, (-2.6, 0.2)), (lola, (2.5, 0.3)), (dino, (-1.3, -0.4)), (ave, (1.3, -0.4)), (pio, (0.0, 0.9))):
        a.walk(35.6, 36.8, x, z)
        a.face(36.9, 0.0)
    V.confetti(s, 40.0, 0.0, 0.0, y=3.0, n=18, seed=7)
    V.confetti(s, 48.0, 0.0, 0.0, y=3.0, n=18, seed=8)
    V.hearts(s, 52.0, 0.0, 0.4, n=6, y=2.4)
    pio.wave(59.6, DUR, 'L')
    wini.wave(59.8, DUR, 'L')
    for a in (pio, wini, lola, dino, ave):
        a.express(59.5, DUR, happy=1.0, mouth=0.5)

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.0, 7.0), (0.0, 1.2, -0.4), 46), ((0.0, 2.0, 7.4), (0.0, 1.3, -0.4), 56)),
        (6.6, 'cut', ((0.0, 2.4, 6.4), (0.0, 1.0, 0.0), 46), ((0.0, 2.4, 6.6), (0.0, 1.0, 0.2), 58)),
        (23.4, 'cut', ((0.0, 1.6, 4.4), (0.0, 0.9, 0.7), 44), ((0.0, 1.6, 4.6), (0.0, 1.0, 0.7), 54)),
        (26.0, 'cut', ((0.0, 2.4, 6.4), (0.0, 1.0, 0.0), 46), ((0.0, 2.4, 6.6), (0.0, 1.0, 0.2), 58)),
        (30.4, 'cut', ((0.4, 1.6, 4.6), (0.7, 1.0, 1.0), 44), ((0.6, 1.6, 4.6), (0.8, 1.1, 1.0), 54)),
        (35.4, 'cut', ((0.0, 2.5, 8.2), (0.0, 1.3, 0.0), 48), ((0.0, 2.6, 9.4), (0.0, 1.4, 0.0), 60)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    for k in range(8):
        m.put(0.1 + k * 0.3, sfx.step(0.06))
    m.put(1.2, sfx.voice('pio', 'sad', 3, seed=1))
    m.put(2.5, sfx.pop(0.4)); m.put(2.5, sfx.tada(0.16)); m.put(2.6, sfx.sparkle(0.12))
    for k, kind in enumerate(('wini', 'lola', 'dino', 'avellana')):
        m.put(2.55 + 0.08 * k, sfx.voice(kind, 'happy', 3, seed=2 + k))
    m.put(2.8, sfx.voice('pio', 'gasp', 1, seed=6))
    sfx.music(m, 3.0, 11.5, bpm=124, mood='happy', seed=7, gain=0.6, drums=True)
    m.put(7.0, sfx.pop(0.35)); m.put(7.1, sfx.sparkle(0.1))
    m.put(8.0, sfx.voice('pio', 'happy', 4, seed=8))
    # "Cumpleaños feliz" melody (public domain), marimba, 2 rounds
    tune = [('G4', .75), ('G4', .25), ('A4', 1), ('G4', 1), ('C5', 1), ('B4', 2),
            ('G4', .75), ('G4', .25), ('A4', 1), ('G4', 1), ('D5', 1), ('C5', 2),
            ('G4', .75), ('G4', .25), ('G5', 1), ('E5', 1), ('C5', 1), ('B4', 1), ('A4', 2),
            ('F5', .75), ('F5', .25), ('E5', 1), ('C5', 1), ('D5', 1), ('C5', 2)]
    beat = 0.42
    t = 12.0
    for nm, d in tune:
        m.put(t, sfx.marimba(sfx.hz(nm), d * beat + 0.3, 0.16))
        m.put(t, sfx.bell(sfx.hz(nm), 0.8, 0.03))
        t += d * beat
    tb = 12.0
    for k in range(int((t - 12.0) / (3 * beat))):
        m.put(tb + k * 3 * beat, sfx.pluck_bass(sfx.hz('C3') if k % 4 in (0, 3) else sfx.hz('G2'), 1.0, 0.18))
    m.put(24.6, sfx.voice('pio', 'talk', 1, seed=9))
    m.put(25.1, sfx.whoosh(0.5, 0.25))
    m.put(26.1, sfx.tada(0.16)); m.put(26.15, sfx.sparkle(0.12))
    for k, kind in enumerate(('wini', 'lola', 'dino', 'avellana')):
        m.put(26.1 + 0.15 * k, sfx.voice(kind, 'happy', 4, seed=10 + k))
    m.put(28.6, sfx.voice('lola', 'happy', 3, seed=14))
    m.put(31.0, sfx.rattle(1.4, 0.18))
    m.put(33.0, sfx.pop(0.4)); m.put(33.1, sfx.sparkle(0.16)); m.put(33.3, sfx.sweep(400, 1600, 1.0, 0.1, decay=1.0))
    m.put(33.4, sfx.voice('pio', 'wow', 1, seed=15))
    sfx.music(m, 36.5, DUR, bpm=124, mood='happy', seed=16, gain=0.8, drums=True)
    for t0 in (40.0, 48.0):
        m.put(t0, sfx.pop(0.25)); m.put(t0, sfx.sparkle(0.1))
    m.put(59.6, sfx.voice('pio', 'happy', 4, seed=17)); m.put(60.0, sfx.voice('wini', 'happy', 3, seed=18))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stc_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
