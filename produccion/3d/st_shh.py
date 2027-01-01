"""Cuento: ¡Shh! El abuelo duerme — el Abuelo Musgo duerme la siesta y Wini pide silencio: Tito llega saltando,
Dino pisando fuerte y Pío con un tambor... ¡shh! Juegan despacito hasta que Pío estornuda: ¡achís!
El abuelo se despierta... ¡y toca el tambor para jugar todos! ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¡Shh! El abuelo duerme'
HOOK = ['¡Shh!', 'No hagas ruido']
END = '¡A jugar todos!'
M = (0.4, -0.9)
WINI = (-1.6, 0.2)
SHH = [7.2, 15.3, 23.6]
QUIET = (26.2, 33.2)
SNEEZE = 33.8
WAKE = 34.6
GO = 38.6
DRUM = (3.4, 0.6)
HITS = [42.0, 42.5, 43.0, 43.5, 44.0] + [44.5 + 0.5 * k for k in range(15)]
DANCE = (44.2, 60.8)


def overlays():
    return [(0.3, 3.4, [TITLE]), (SHH[0], SHH[0] + 2.4, ['¡Shh!']), (SHH[1], SHH[1] + 2.4, ['¡Shh!']),
            (SHH[2], SHH[2] + 2.4, ['¡Shh!']), (QUIET[0] + 0.2, QUIET[0] + 2.8, ['despacito...']),
            (SNEEZE, SNEEZE + 1.8, ['¡Achís!']), (WAKE + 1.4, WAKE + 3.8, ['¡Buen día!']),
            (HITS[0], HITS[0] + 2.6, ['¡A jugar!']), (DUR - 8.0, DUR - 0.3, [END])]


def hand(a, t, ox=0.0, oy=0.75, oz=0.6):
    st = a.state(t)
    r, sc = st['rot'], st['scale']
    return (st['x'] + (math.cos(r) * ox + math.sin(r) * oz) * sc, tl.ground_h(st['x'], st['z']) + (st['hop'] + oy) * sc,
            st['z'] + (-math.sin(r) * ox + math.cos(r) * oz) * sc)


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=2, flowers=True, house=True)
    s.prop('blanket', x=M[0], z=M[1] + 0.2, scale=2.4, col=(0.95, 0.62, 0.3))
    musgo = s.actor('musgo', x=M[0], z=M[1], rot=0.25)
    wini = s.actor('wini', x=WINI[0], z=WINI[1], rot=0.5)
    tito = s.actor('tito', x=9.0, z=0.8, rot=-1.57)
    dino = s.actor('dino', x=-9.2, z=-1.2, rot=1.57)
    pio = s.actor('pio', x=9.0, z=-0.4, rot=-1.57, scale=0.95)
    act = {'musgo': musgo, 'wini': wini, 'tito': tito, 'dino': dino, 'pio': pio}
    for a, t in ((tito, 3.5), (dino, 10.8), (pio, 19.7)):
        a.base['visible'] = 0.0
        a.set(t, visible=1.0)
    dr = s.prop('drum', x=DRUM[0], z=DRUM[1], scale=1.3, col=(0.35, 0.55, 1.0))
    dr.dyn = True
    do = dr.state

    def dst(t):
        s0 = do(t)
        if t < 24.6:
            s0['x'], s0['y'], s0['z'] = hand(pio, t)
            s0['y'] -= 0.25
        elif t < 25.2:
            u = (t - 24.6) / 0.6
            hx, hy, hz = hand(pio, 24.6)
            g = tl.ground_h(*DRUM)
            s0['x'], s0['y'], s0['z'] = hx + (DRUM[0] - hx) * u, hy - 0.25 + (g - hy + 0.25) * u, hz + (DRUM[1] - hz) * u
        q = 0.0
        for th in HITS:
            if th <= t < th + 0.45:
                q = max(q, math.exp(-(t - th) * 8) * math.cos((t - th) * 40))
        s0['p1'] = q
        return s0
    dr.state = dst

    musgo.sleep(0.0, WAKE)
    musgo.express(0.0, WAKE, happy=0.6, mouth=0.2)
    wini.express(0.2, DUR, happy=1.0, mouth=0.5)
    wini.look(0.5, 4.0, x=0.6, y=-0.4)

    def shh(a, t, both=False):
        a.express(t, t + 1.8, mouth=-0.4, happy=-0.4)
        a.to(t - 0.2, t + 0.1, armR=150)
        if both:
            a.to(t - 0.2, t + 0.1, armL=150)
        a.to(t + 1.6, t + 1.9, armR=-40, armL=-40)
        a.hop(t, height=0.12, dur=0.25)

    # 4-11: Tito comes hopping loudly
    tito.express(3.8, DUR, happy=1.0, mouth=0.8)
    tito.walk(3.6, 7.0, 2.4, 0.7)
    for k in range(6):
        tito.hop(4.0 + 0.5 * k, height=0.6, dur=0.45)
    tito.face(7.05, -0.6)
    wini.face(6.6, 1.2, dur=0.4)
    wini.look(6.8, 9.4, x=0.0, y=0.0)
    shh(wini, SHH[0])
    tito.look(SHH[0], 9.0, x=-0.6, y=0.1)
    tito.express(SHH[0] + 0.2, SHH[0] + 1.8, mouth=-0.2, happy=0.2)
    tito.walk(9.0, 11.6, 1.8, -2.2, speed=3.0)
    tito.add(lambda t: {'sy': -0.12} if 9.0 < t < 11.6 else {})
    tito.face(11.7, -0.3)
    # 12-19: Dino stomps in
    dino.express(11.8, DUR, happy=1.0, mouth=0.7)
    dino.walk(10.9, 15.0, -2.6, -1.0)
    for k in range(6):
        dino.hop(12.0 + 0.5 * k, height=0.2, dur=0.4)
    dino.face(15.05, 0.6)
    wini.face(14.8, -1.2, dur=0.4)
    shh(wini, SHH[1], both=True)
    shh(tito, SHH[1] + 0.15)
    dino.look(SHH[1], 17.0, x=0.6, y=-0.2)
    dino.walk(17.0, 19.6, -2.9, 0.7, speed=3.0)
    dino.add(lambda t: {'sy': -0.12} if 17.0 < t < 19.6 else {})
    dino.face(19.7, 0.6)
    # 20-26: Pío brings a drum
    pio.express(19.8, DUR, happy=1.0, mouth=0.7)
    pio.to(19.8, 20.1, armL=70, armR=70)
    pio.walk(20.0, 23.0, 2.9, 0.0)
    pio.face(23.05, -0.6)
    pio.to(23.0, 23.4, armL=160, armR=160)
    wini.face(23.0, 1.0, dur=0.4)
    shh(wini, SHH[2], both=True)
    shh(tito, SHH[2] + 0.1)
    shh(dino, SHH[2] + 0.2)
    pio.express(SHH[2] + 0.2, SHH[2] + 1.8, mouth=-0.2, happy=0.2)
    pio.face(24.1, 1.2, dur=0.4)
    pio.to(24.2, 24.6, armL=70, armR=70)
    pio.to(25.2, 25.5, armL=-50, armR=-50)
    pio.walk(25.5, 26.6, 2.6, -0.8)
    pio.face(26.7, -0.4)
    # 26-33: playing very quietly
    for k, w in enumerate(('wini', 'tito', 'dino', 'pio')):
        a = act[w]
        a.face(QUIET[0] - 0.4, 0.0 if w != 'wini' else 0.4, dur=0.4)
        a.dance(QUIET[0], QUIET[1], bpm=70, style=0)
        a.express(QUIET[0], QUIET[1], mouth=-0.2, blink=0.3)
    # 33.8: achís!
    pio.express(SNEEZE - 0.6, SNEEZE, mouth=0.9, blink=0.8)
    pio.hop(SNEEZE, height=0.35, dur=0.3)
    pio.add(lambda t: {'tilt': -0.25 * math.exp(-(t - SNEEZE) * 4)} if SNEEZE < t < SNEEZE + 1.5 else {})
    for w in ('wini', 'tito', 'dino'):
        act[w].look(SNEEZE + 0.2, GO, x=0.6 if act[w].state(SNEEZE)['x'] < M[0] else -0.6, y=-0.3)
        act[w].express(SNEEZE + 0.2, WAKE + 1.2, mouth=1.0)
    pio.look(SNEEZE + 0.6, GO, x=-0.6, y=-0.3)
    # 34.6: the abuelo wakes up
    musgo.express(WAKE, DUR, happy=1.0, mouth=0.6)
    musgo.express(WAKE + 0.4, WAKE + 1.4, mouth=1.0)
    musgo.to(WAKE + 1.3, WAKE + 1.8, armL=150, armR=150)
    musgo.to(WAKE + 2.8, WAKE + 3.2, armL=-40, armR=-40)
    musgo.talk(WAKE + 1.6, WAKE + 3.2)
    musgo.walk(GO, 41.6, 1.1, 0.6, speed=4.0)
    musgo.face(41.65, 1.57, dur=0.3)
    for th in HITS[:5]:
        musgo.add(lambda t, th=th: {'tilt': 0.12 * math.sin(math.pi * (t - th + 0.2) / 0.4)} if th - 0.2 < t < th + 0.2 else {})
    for w, a in act.items():
        if w != 'musgo':
            a.look(GO, HITS[0], x=0.4, y=-0.1)
            a.jump_joy(HITS[0] + 0.2)
            a.dance(DANCE[0] + 0.6, DANCE[1], bpm=120, style=len(w) % 3)
    musgo.dance(52.0, DANCE[1], bpm=120, style=1)
    V.confetti(s, HITS[0] + 0.4, 0.4, 0.0, n=18, seed=13)
    V.hearts(s, 54.0, 0.0, 0.0, n=5, seed=14, y=2.8, dur=3.0)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov):
            sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
        c(0.0, (0.2, 2.2, 9.0), (0.0, 1.0, -0.4), 70)
        c(4.2, (1.6, 1.6, 6.4), (2.0, 1.0, 0.2), 70)
        c(7.0, (0.4, 1.5, 3.6), (-1.4, 1.4, 0.2), 66)
        c(12.2, (-2.2, 1.7, 6.6), (-3.2, 1.3, -0.8), 70)
        c(15.2, (-0.4, 1.8, 6.6), (-0.8, 1.2, 0.0), 72)
        c(20.2, (2.4, 1.4, 5.6), (2.8, 1.0, 0.0), 70)
        c(23.4, (0.6, 1.9, 7.6), (0.6, 1.1, -0.2), 72)
        c(SNEEZE - 0.4, (2.6, 1.2, 4.4), (2.7, 0.9, -0.6), 66)
        c(WAKE, (1.6, 1.1, 2.2), (0.4, 0.95, -0.9), 60)
        c(GO, (0.6, 1.9, 7.6), (0.6, 1.0, -0.2), 72)
        c(41.8, (2.0, 1.4, 5.0), (2.4, 0.8, 0.5), 68)
        c(DANCE[0] + 0.4, (0.2, 2.2, 9.0), (0.0, 1.1, -0.2), 72)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.2, 1.9, 7.4), (0.0, 1.0, -0.4), 50), None),
        (4.2, 'cut', ((1.4, 1.6, 6.4), (1.6, 1.0, 0.0), 50), None),
        (7.0, 'cut', ((0.4, 1.5, 3.0), (-1.4, 1.4, 0.2), 50), None),
        (8.8, 'cut', ((0.2, 1.9, 7.4), (0.0, 1.0, -0.2), 50), None),
        (12.2, 'cut', ((-1.4, 1.7, 5.8), (-2.2, 1.3, -0.6), 50), None),
        (15.2, 'cut', ((0.2, 1.9, 7.4), (0.0, 1.0, -0.2), 50), None),
        (20.2, 'cut', ((2.0, 1.4, 5.0), (2.8, 0.9, 0.0), 50), None),
        (23.4, 'cut', ((0.2, 1.9, 7.4), (0.2, 1.0, -0.2), 50), None),
        (SNEEZE - 0.4, 'cut', ((2.4, 1.2, 3.8), (2.7, 0.9, -0.7), 50), None),
        (WAKE, 'cut', ((2.0, 1.2, 2.8), (0.4, 0.95, -0.9), 38), None),
        (GO, 'cut', ((0.4, 1.9, 7.2), (0.6, 1.0, -0.2), 50), None),
        (41.8, 'cut', ((1.8, 1.4, 4.6), (2.4, 0.8, 0.5), 50), None),
        (DANCE[0] + 0.4, 'cut', ((0.2, 1.9, 7.6), (0.2, 1.1, -0.2), 50), None),
        (DANCE[0] + 0.5, 'move', ((0.2, 1.8, 6.6), (0.2, 1.1, -0.2), 50), None, DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 33.0, gain=0.32, seed=471)
    for k in range(6):
        m.put(4.0 + 0.5 * k, sfx.boing(0.08))
        m.put(12.0 + 0.5 * k + 0.4, sfx.kick(0.22))
    for t in SHH:
        m.put(t, sfx.shaker(0.06))
    m.put(SHH[0] + 0.3, sfx.voice('tito', 'gasp', 1, amp=0.08, seed=1))
    m.put(SHH[1] + 0.3, sfx.voice('dino', 'gasp', 1, amp=0.08, seed=2))
    m.put(23.2, sfx.kick(0.06))
    for k in range(5):
        m.put(9.0 + 0.5 * k, sfx.step(0.02))
        m.put(17.0 + 0.5 * k, sfx.step(0.02))
    m.put(SNEEZE, sfx.sneeze(0.25))
    m.put(WAKE + 0.4, sfx.voice('musgo', 'sad', 2, amp=0.1, seed=3))
    m.put(WAKE + 1.6, sfx.voice('musgo', 'happy', 3, amp=0.14, seed=4))
    for th in HITS:
        m.put(th, sfx.kick(0.35))
    sfx.music(m, HITS[0] + 0.2, DUR, bpm=120, mood='happy', seed=472, gain=0.5, drums=True)
    m.put(HITS[0] + 0.3, sfx.tada(0.12))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stsh_{asp}_{t:05.1f}.png', s.W // 3, s.H // 3)
