"""Cuento: ¡Shh! El Abuelo duerme — el Abuelo Musgo duerme la siesta; Wini y Dino caminan en puntas de pie,
Pío pía fuerte y Dino estornuda... Al final todos se duermen y el Abuelo se despierta. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¡Shh! El Abuelo duerme'
HOOK = ['¡Shh!', '¡No lo despiertes!']
END = '¡Dulces sueños!'
MX, MZ = -0.2, 0.7          # Abuelo Musgo
WX, WZ = 1.5, 0.2            # Wini (final)
DX, DZ = 2.7, 0.0            # Dino (final)
PX, PZ = -1.9, 0.3           # Pío (final)
FLX, FLZ = 3.35, 0.55        # the ticklish flower
PIO_T = 19.0                 # Pío arrives chirping
SNZ = 32.6                   # Dino's sneeze
NAP = 40.0                   # friends fall asleep
WAKE = 48.0                  # Abuelo wakes up
SLEEP_WIN = [(3.0, 21.6), (23.6, SNZ), (36.0, WAKE)]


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


def snore_times():
    ts = []
    for (a, b) in SLEEP_WIN:
        t = a + 1.0
        while t + 1.8 < b:
            ts.append(t)
            t += 2.6
    return ts


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True)
    s.prop('tree', x=-1.6, z=-2.6, p1=1)
    s.prop('flower', x=FLX, z=FLZ, col=(1.0, 0.55, 0.75), scale=2.2)
    for k in range(7):                       # afternoon light, slowly to sunset
        u = (k + 1) / 7.0
        s.envs.append((NAP - 2.0 + k * 1.0, lerp_env(tl.ENVS['day'], tl.ENVS['sunset'], u * 0.85)))
    musgo = s.actor('musgo', x=MX, z=MZ, rot=0.15, scale=1.0)
    wini = s.actor('wini', x=4.8, z=0.5, rot=-1.2)
    dino = s.actor('dino', x=5.8, z=0.2, rot=-1.2)
    pio = s.actor('pio', x=-5.0, z=0.5, rot=1.2)
    for a in (wini, dino):
        a.base['visible'] = 0.0
        a.set(5.2, visible=1.0)
    pio.base['visible'] = 0.0
    pio.set(PIO_T - 0.3, visible=1.0)

    # 0-3: the Abuelo yawns and falls asleep
    musgo.express(0.4, 2.6, mouth=1.0, blink=0.5)
    musgo.add(lambda t: {'sy': 0.08 * math.sin((t - 0.4) * 2.6)} if 0.4 < t < 2.6 else {})
    for (a, b) in SLEEP_WIN:
        musgo.sleep(a, b)
    # snoring notes
    for k, ts in enumerate(snore_times()):
        n = s.prop('note', x=MX + 0.3, z=MZ + 0.2, y=0.9, scale=0.55, col=(0.55, 0.7, 1.0))
        n.base['visible'] = 0.0
        n.set(ts, visible=1.0)
        n.set(ts + 1.8, visible=0.0)
        n.add(lambda t, ts=ts, k=k: {'y': 0.7 * max(0.0, t - ts), 'x': 0.25 * math.sin((t - ts) * 2.5 + k), 'rot': 0.3 * math.sin(t * 2)})

    # 5-10: Wini and Dino come in laughing
    wini.walk(5.2, 9.4, WX + 1.0, WZ + 0.1)
    dino.walk(5.4, 9.8, DX + 1.2, DZ)
    for a in (wini, dino):
        a.express(5.2, 9.6, happy=1.0)
        a.talk(5.6, 8.6, amt=0.8)
    dino.hop(7.0, height=0.35); dino.hop(8.0, height=0.35)
    # 9.6: Wini sees the Abuelo sleeping -> "shh!"
    wini.face(9.6, V.face(WX + 1.0, WZ + 0.1, MX, MZ, 0.6))
    wini.express(9.8, 11.2, mouth=1.0)
    wini.face(11.2, V.face(WX + 1.0, WZ + 0.1, DX + 1.2, DZ, 0.6))
    wini.to(11.3, 11.6, armR=100)
    wini.express(11.3, 13.0, mouth=0.25, blink=0.3)
    wini.to(12.8, 13.1, armR=-33)
    dino.express(11.4, 12.6, mouth=0.8)
    dino.add(lambda t: {'blink': 1.0} if 12.4 < t < 12.6 else {})

    # 13-19: tiptoe next to him
    wini.walk(13.2, 17.4, WX, WZ, speed=4.0)
    dino.walk(13.5, 17.8, DX, DZ, speed=4.0)
    for a in (wini, dino):
        a.add(lambda t: {'sy': 0.06 * abs(math.sin(t * 5)), 'tilt': 0.05 * math.sin(t * 5)} if 13.2 < t < 17.8 else {})
        a.express(13.2, 18.0, mouth=0.15, happy=0.3)
        a.look(13.2, 17.8, x=-0.5)
    wini.face(17.6, V.face(WX, WZ, MX, MZ, 0.5))
    dino.face(18.0, V.face(DX, DZ, MX, MZ, 0.5))

    # 19-24: Pío arrives chirping LOUD; the Abuelo opens an eye
    pio.hops(PIO_T - 0.2, [(-4.0, 0.5), (-3.0, 0.4), (PX, PZ)], gap=0.75, height=0.6)
    pio.express(PIO_T - 0.2, 21.6, happy=1.0)
    pio.talk(PIO_T, 21.5, rate=9.0, amt=1.0)
    pio.wave(PIO_T + 0.6, 21.4, 'R')
    for a in (wini, dino):
        a.look(PIO_T, 21.4, x=-0.9)
        a.express(PIO_T + 0.4, 21.6, mouth=1.0)
    musgo.express(21.6, 23.6, blink=-0.6)
    musgo.look(21.6, 23.6, x=-0.6)
    for a in (wini, dino, pio):
        a.express(21.6, 23.4, sad=0.7, mouth=0.4)
        a.shake(21.7, 22.2, amt=0.06)
    pio.to(21.8, 22.1, armL=120, armR=120)
    pio.to(23.6, 23.9, armL=-60, armR=-60)
    wini.to(21.9, 22.2, armR=100)
    wini.to(23.6, 23.9, armR=-33)
    for a in (wini, dino, pio):
        a.express(24.0, 26.0, happy=0.7, mouth=0.2)
    pio.face(24.5, V.face(PX, PZ, MX, MZ, 0.5))

    # 26-32: Dino sniffs the flower... aah... aah...
    dino.face(26.0, V.face(DX, DZ, FLX, FLZ, 0.9))
    dino.walk(26.2, 27.0, DX + 0.25, DZ + 0.15, face=False)
    dino.add(lambda t: {'tilt': 0.22 * tl.win(t, 27.2, 29.2, 0.4)} if 27.0 < t < 29.4 else {})
    dino.express(27.4, 29.0, happy=1.0, blink=0.5)
    dino.express(29.4, SNZ, mouth=0.9, blink=0.4)
    dino.add(lambda t: {'tilt': -0.25 * min(1.0, (t - 29.6) / 2.6), 'sy': 0.08 * math.sin((t - 29.6) * 3)} if 29.6 < t < SNZ else {})
    for a in (wini, pio):
        a.look(29.6, SNZ, x=0.8)
        a.express(29.8, SNZ, mouth=0.7, sad=0.4)
    # ACHOO!
    dino.add(lambda t: {'tilt': 0.35 * math.exp(-(t - SNZ) * 5)} if SNZ <= t < SNZ + 1.2 else {})
    dino.hop(SNZ, height=0.4, dur=0.35)
    dino.express(SNZ, SNZ + 0.6, mouth=1.0, blink=1.0)
    V.confetti(s, SNZ + 0.05, DX + 0.6, DZ + 0.4, y=1.2, n=10, seed=11, dur=1.8)
    musgo.hop(SNZ + 0.1, height=0.35, dur=0.4)
    musgo.express(SNZ + 0.1, 35.4, blink=-1.0, mouth=0.8)
    musgo.look(SNZ + 0.6, 34.2, x=0.7)
    musgo.look(34.2, 35.4, x=-0.5)
    for a in (wini, pio):
        a.express(SNZ + 0.1, 35.6, mouth=1.0)
        a.hop(SNZ + 0.15, height=0.3, dur=0.35)
    dino.express(SNZ + 0.7, 35.6, sad=0.8, mouth=0.3)
    musgo.express(35.4, 36.4, mouth=1.0)        # big yawn... back to sleep
    for a in (wini, dino, pio):
        a.express(36.4, 38.6, happy=1.0, mouth=0.5)
        a.add(lambda t: {'sy': 0.05 * math.sin(t * 14)} if 36.6 < t < 38.4 else {})   # giggles

    # 38-48: they sit, yawn and fall asleep too
    for k, a in enumerate((pio, wini, dino)):
        y0 = 38.6 + k * 0.8
        a.express(y0, y0 + 1.4, mouth=1.0, blink=0.6)
        a.face(y0, 0.15 * (1 - k))
        a.sleep(y0 + 1.6, DUR)
        a.add(lambda t, y0=y0: {'sy': -0.1 * min(1.0, max(0.0, t - y0 - 1.6))} if t > y0 + 1.6 else {})
    dino.walk(38.8, 39.8, DX, DZ, face=False)

    # 48-62: the Abuelo wakes up, sees everyone asleep and smiles: shh!
    musgo.express(WAKE, WAKE + 1.4, mouth=1.0)
    musgo.add(lambda t: {'sy': 0.1 * math.sin((t - WAKE) * 2.2)} if WAKE < t < WAKE + 1.4 else {})
    musgo.look(WAKE + 1.5, 51.0, x=0.8)
    musgo.look(51.0, 52.4, x=-0.8)
    musgo.express(WAKE + 1.5, DUR, happy=1.0, mouth=0.4)
    musgo.face(52.6, 0.0, dur=0.8)
    musgo.add(lambda t: {'tilt': 0.08 * math.sin((t - 53) * 1.6)} if t > 53.0 else {})
    V.hearts(s, 54.0, (MX + DX) * 0.5, 0.4, n=5, y=1.4, dur=4.0)

    V.cams(s, aspect, [
        (0.0, 'cut', ((MX + 0.4, 1.0, MZ + 3.4), (MX, 0.55, MZ), 46), ((MX + 0.3, 1.0, MZ + 4.2), (MX, 0.7, MZ), 58)),
        (4.9, 'cut', ((0.9, 2.0, 7.4), (0.9, 0.8, 0.2), 46), ((1.0, 2.1, 9.0), (1.0, 1.0, 0.2), 64)),
        (PIO_T - 0.6, 'cut', ((0.0, 2.0, 7.4), (0.0, 0.8, 0.2), 48), ((-0.6, 2.1, 9.0), (-0.6, 1.0, 0.2), 64)),
        (26.0, 'cut', ((1.5, 1.6, 6.0), (1.5, 1.05, 0.3), 50), ((1.8, 1.6, 6.6), (1.8, 0.9, 0.3), 64)),
        (SNZ + 0.9, 'cut', ((0.6, 2.0, 7.2), (0.6, 0.8, 0.2), 48), ((0.6, 2.1, 8.8), (0.6, 1.0, 0.2), 64)),
        (WAKE - 0.4, 'cut', ((MX + 0.4, 1.1, MZ + 3.6), (MX + 0.2, 0.6, MZ), 46), ((MX + 0.3, 1.1, MZ + 4.4), (MX, 0.8, MZ), 58)),
        (53.2, 'move', ((0.5, 2.0, 7.0), (0.5, 0.8, 0.2), 48), ((0.5, 2.1, 8.6), (0.5, 1.0, 0.2), 64), DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 5.0, gain=0.7, seed=171)
    m.put(0.5, sfx.sweep(380, 170, 1.8, 0.07, decay=0.6))          # yawn
    for ts in snore_times():
        m.put(ts, sfx.sweep(130, 95, 1.0, 0.06, decay=1.5))
    sfx.music(m, 5.0, 9.8, bpm=118, mood='happy', seed=172, gain=0.55, drums=True)
    m.put(5.8, sfx.voice('wini', 'laugh', 4, seed=1)); m.put(6.4, sfx.voice('dino', 'laugh', 4, seed=2))
    m.put(7.0, sfx.boing(0.12)); m.put(8.0, sfx.boing(0.12))
    m.put(9.9, sfx.voice('wini', 'gasp', 1, seed=3))
    m.put(11.4, sfx.whoosh(0.7, 0.07))                                # shh
    sfx.music(m, 13.0, PIO_T, bpm=92, mood='mystery', seed=173, gain=0.35, drums=False)
    t = 13.3
    while t < 17.8:
        m.put(t, sfx.step(0.06)); t += 0.5
    for k, tp in enumerate((PIO_T + 0.1, PIO_T + 0.9, PIO_T + 1.7)):
        m.put(tp, sfx.voice('pio', 'happy', 4, amp=0.26, seed=10 + k))
    m.put(21.6, sfx.pluck_bass(55, 0.8, 0.28))
    m.put(22.0, sfx.whoosh(0.7, 0.08))
    m.put(22.6, sfx.voice('pio', 'sad', 1, amp=0.1, seed=13))
    m.put(24.0, sfx.sweep(520, 260, 0.7, 0.05, decay=2))              # phew
    sfx.music(m, 24.2, SNZ, bpm=92, mood='mystery', seed=174, gain=0.3, drums=False)
    m.put(27.4, sfx.sparkle(0.06))
    m.put(29.8, sfx.voice('dino', 'wow', 1, amp=0.14, seed=14))
    m.put(31.0, sfx.voice('dino', 'wow', 1, amp=0.17, seed=15))
    m.put(SNZ, sfx.sneeze(0.42))
    m.put(SNZ + 0.15, sfx.boing(0.22))
    m.put(SNZ + 0.3, sfx.voice('pio', 'gasp', 1, seed=16)); m.put(SNZ + 0.4, sfx.voice('wini', 'gasp', 1, seed=17))
    m.put(SNZ + 0.5, sfx.drumroll(1.6, 0.06))
    m.put(35.4, sfx.sweep(360, 160, 1.2, 0.06, decay=0.8))           # yawn, back to sleep
    for k, kind in enumerate(('wini', 'dino', 'pio')):
        m.put(36.7 + k * 0.4, sfx.voice(kind, 'laugh', 3, amp=0.07, seed=20 + k))
    sfx.music_calm(m, 38.4, DUR, gain=0.95, seed=175)
    for k in range(3):
        m.put(38.7 + k * 0.8, sfx.sweep(420 - k * 30, 200, 1.3, 0.05, decay=0.8))
    m.put(WAKE + 0.1, sfx.sweep(300, 520, 1.2, 0.05, decay=0.8))
    m.put(WAKE + 1.6, sfx.voice('musgo', 'happy', 2, amp=0.12, seed=30))
    m.put(54.0, sfx.sparkle(0.08))
    m.put(55.2, sfx.whoosh(0.8, 0.06))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stsi_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
