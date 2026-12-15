"""Cuento: El tren de los amigos — Wini es la locomotora; da vueltas por el valle y en cada parada se sube
un amigo (contamos 1 a 6). Chu-chu. Al final, todos bailan en ronda. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'El tren de los amigos'
HOOK = ['¡Chu-chu!', '¡Sube al tren!']
END = '¡Todos al tren!'
R = 2.8                      # circle radius
W0 = 0.32                    # angular speed (rad/s)
STOPS = [('pio', 6.0), ('lola', 13.5), ('tito', 21.0), ('dino', 28.5), ('avellana', 36.0)]
GAP = 0.42                   # angle between wagons


def overlays():
    out = [(0.3, 3.2, ['¡Chu-chu!'])]
    for k, (kind, t) in enumerate(STOPS):
        out.append((t + 1.6, t + 4.0, [str(k + 2), 'amigos']))
    out.append((DUR - 5.0, DUR - 0.3, [END]))
    return out


def angle_at(t):
    """train head angle: moves except during stops (2.2 s pauses)"""
    a = 0.0
    tt = 0.0
    for kind, ts in STOPS:
        if t < ts:
            return a + W0 * (t - tt)
        a += W0 * (ts - tt)
        if t < ts + 2.2:
            return a
        tt = ts + 2.2
    end = 44.0
    if t < end:
        return a + W0 * (t - tt)
    return a + W0 * (end - tt)


def pos(a):
    return R * math.sin(a), R * math.cos(a) - 0.6


def build(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=False, house=True)
    for k in range(10):
        a = k * 2 * math.pi / 10
        s.prop('flower', x=0.9 * math.sin(a), z=0.9 * math.cos(a) - 0.6, scale=1.4, col=V.FLOWER_COLS[k % 3])
    wini = s.actor('wini', scale=0.9)
    cars = [wini]
    # passengers wait at the stop spots (outside the ring), then join the train
    for k, (kind, ts) in enumerate(STOPS):
        a = s.actor(kind, x=-3.2 + 1.6 * k, z=-3.6 + 0.25 * (k % 2), scale=0.85 if kind != 'pio' else 1.0)
        a.base['rot'] = 0.0
        a.wave(ts - 2.5, ts, 'L')
        a.express(ts - 2.5, ts + 2.5, happy=1.0, mouth=0.6)
        cars.append(a)
    # position every car along the ring with an angle lag; they walk while the train moves
    def follow(actor, idx, t_join):
        orig = actor.state
        def st(t, orig=orig):
            s0 = orig(t)
            if t < t_join:
                return s0
            a_head = angle_at(t)
            a = a_head - idx * GAP
            x, z = pos(a)
            if t < t_join + 1.0:     # hop into place
                u = (t - t_join) / 1.0
                s0['x'] = s0['x'] + (x - s0['x']) * u
                s0['z'] = s0['z'] + (z - s0['z']) * u
                s0['hop'] += 0.6 * math.sin(math.pi * u)
            else:
                s0['x'], s0['z'] = x, z
            moving = abs(angle_at(t + 0.05) - angle_at(t)) > 1e-4
            s0['rot'] = a + math.pi / 2 - 0.6     # facing along the ring, cheated toward camera
            if moving:
                s0['walk'] = t * 9.0
                s0['hop'] += 0.05 * abs(math.sin(t * 9))
                s0['armL'] = 20 * math.sin(t * 4.5)
                s0['armR'] = -20 * math.sin(t * 4.5)
            if t > 44.5:
                # final round dance facing outward/camera
                s0['rot'] = 0.0
                ph = (t - 44.5) * math.pi * 2
                s0['hop'] += 0.2 * abs(math.sin(ph))
                s0['armL'] = 60 + 40 * math.sin(ph)
                s0['armR'] = 60 - 40 * math.sin(ph)
                s0['happy'] = 1.0
                s0['mouth'] = 0.6
            return s0
        actor.state = st
    follow(wini, 0, -1.0)
    for k, (kind, ts) in enumerate(STOPS):
        follow(cars[k + 1], k + 1, ts + 0.3)
    wini.express(0.0, DUR, happy=0.6, mouth=0.5)
    V.confetti(s, 44.6, 0.0, -0.6, y=3.0, n=16, seed=23)

    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 3.3, 6.6), (0.0, 0.8, -0.9), 50), ((0.0, 4.4, 9.0), (0.0, 0.9, -0.9), 66)),
        (44.0, 'cut', ((0.0, 3.0, 6.6), (0.0, 1.0, -0.6), 48), ((0.0, 4.0, 9.0), (0.0, 1.1, -0.6), 64)),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, 44.0, bpm=126, mood='happy', seed=141, gain=0.45, drums=True)
    # chu-chu: whistle at start and at each stop
    def whistle(t):
        m.put(t, sfx.sweep(900, 1100, 0.5, 0.12, decay=1.2))
        m.put(t + 0.45, sfx.sweep(900, 1100, 0.7, 0.12, decay=1.0))
    whistle(0.3)
    t = 0.0
    while t < 44.0:
        moving = abs(angle_at(t + 0.05) - angle_at(t)) > 1e-4
        if moving:
            m.put(t, sfx.whoosh(0.25, 0.08))
        t += 0.476
    for k, (kind, ts) in enumerate(STOPS):
        whistle(ts - 0.6)
        m.put(ts - 2.0, sfx.voice(kind, 'happy', 3, seed=k))
        m.put(ts + 0.3, sfx.boing(0.15))
        m.put(ts + 1.4, sfx.bell(sfx.hz(['D5', 'E5', 'F5', 'G5', 'A5'][k]), 1.0, 0.12))
    m.put(44.4, sfx.tada(0.16)); m.put(44.6, sfx.sparkle(0.14))
    sfx.music(m, 44.4, DUR, bpm=120, mood='happy', seed=142, gain=0.8, drums=True)
    for k, kind in enumerate(['wini'] + [k for k, _ in STOPS]):
        m.put(44.8 + 0.12 * k, sfx.voice(kind, 'happy', 3, seed=20 + k))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'sttr_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
