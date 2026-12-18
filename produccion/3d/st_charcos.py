"""Cuento: ¡A saltar en los charcos! — empieza a llover; Lola y Pío se esconden bajo un hongo gigante,
pero a Tito le encanta la lluvia y salta en los charcos (1, 2, 3). Los amigos se animan, para de llover
y sale el arcoíris. ~62 s."""
import math
import random
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = '¡A saltar en los charcos!'
HOOK = ['¿Te gusta', 'la lluvia?']
END = '¡Hola, arcoíris!'
NUMS = ['uno', 'dos', 'tres']
PUD = [(-2.2, 0.7), (-0.6, 1.0), (0.9, 0.9)]
MUX, MUZ = 3.7, -0.9                       # giant mushroom (shelter)
TX, TZ = -3.5, 0.5                         # Tito start
RAIN0, RAIN1 = 4.0, 36.0
JUMP = [11.0, 15.0, 19.0]                  # Tito's three puddle jumps (landing = +0.6)
FRIENDS_OUT = 27.6
SUN0 = 36.0
BOW = 39.4
TOGETHER = [44.0, 46.0, 48.0]


def overlays():
    out = [(0.3, 3.4, [TITLE])]
    for k, t in enumerate(JUMP):
        out.append((t + 0.6, t + 2.4, [str(k + 1), NUMS[k]]))
    out.append((DUR - 8.0, DUR - 0.3, [END]))
    return out


def rain_area(s, t0, t1, n=40, seed=3, x0=-4.6, x1=4.6, z0=-2.0, z1=2.4, top=4.2):
    rnd = random.Random(seed)
    for k in range(n):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        ph = rnd.random()
        d = s.prop('drop', x=x, z=z, scale=0.9, col=(0.55, 0.72, 1.0))
        d.base['visible'] = 0.0
        d.set(t0 + ph * 0.8, visible=1.0)
        d.set(t1 + ph * 0.6, visible=0.0)
        orig = d.state

        def st(t, x=x, z=z, ph=ph, orig=orig):
            s0 = orig(t)
            g = tl.ground_h(x, z)
            u = (t * 1.25 + ph) % 1.0
            s0['x'], s0['z'], s0['y'] = x, z, g + top * (1.0 - u)
            return s0
        d.state = st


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
    s = V.scene('cloudy', aspect)
    V.meadow(s, variant=2, flowers=True)
    for k in range(5):
        u = (k + 1) / 5.0
        s.envs.append((SUN0 + k * 0.8, lerp_env(tl.ENVS['cloudy'], tl.ENVS['day'], u)))
    for (x, z) in PUD:
        s.prop('puddle', x=x, z=z, scale=0.75)
    s.prop('mushroom', x=MUX, z=MUZ, scale=4.8, col=(0.95, 0.35, 0.35))
    tito = s.actor('tito', x=TX, z=TZ, rot=0.4)
    lola = s.actor('lola', x=0.6, z=0.3, rot=-0.2, scale=0.95)
    pio = s.actor('pio', x=1.5, z=1.2, rot=-0.4)
    rain_area(s, RAIN0, RAIN1)

    # 0-4: playing on a grey day; the first drop falls on Pío
    lola.hops(0.4, [(0.9, 0.4), (0.6, 0.6), (0.8, 0.3)], gap=0.8, height=0.4)
    tito.hop(1.0, height=0.5); tito.hop(2.0, height=0.5)
    for a in (tito, lola, pio):
        a.express(0.2, 3.0, happy=1.0)
    first = s.prop('drop', x=1.5, z=1.2, y=3.5, scale=1.0, col=(0.55, 0.72, 1.0))
    first.base['visible'] = 0.0
    first.set(2.2, visible=1.0); first.set(3.0, visible=0.0)
    first.to(2.2, 3.0, y=1.0)
    pio.look(2.4, 4.4, y=0.8)
    pio.express(3.0, 4.2, mouth=1.0, blink=0.6)
    pio.shake(3.0, 3.4, amt=0.08)

    # 4-10: rain! Lola and Pío run under the mushroom; Tito is delighted
    for a in (lola, pio):
        a.express(4.2, 9.0, sad=0.8, mouth=0.4)
    lola.walk(4.6, 6.4, MUX - 0.8, MUZ + 0.35)
    pio.walk(4.8, 6.8, MUX + 0.75, MUZ + 0.45)
    lola.face(6.5, V.face(MUX - 0.8, MUZ + 0.35, TX, TZ, 0.4))
    pio.face(6.9, V.face(MUX + 0.75, MUZ + 0.45, TX, TZ, 0.4))
    lola.to(6.6, 6.9, armL=120, armR=120)
    lola.to(9.2, 9.5, armL=-40, armR=-40)
    tito.look(4.4, 6.0, y=0.9)
    tito.express(4.4, 5.6, mouth=1.0)
    tito.express(6.0, 10.2, happy=1.0, mouth=0.7)
    tito.jump_joy(7.0)
    tito.jump_joy(8.4)

    # 10-21: Tito jumps into the puddles: 1, 2, 3
    for k, t in enumerate(JUMP):
        px, pz = PUD[k]
        prev = (TX, TZ) if k == 0 else PUD[k - 1]
        tito.face(t - 0.9, V.face(prev[0], prev[1], px, pz, 0.6), dur=0.2)
        tito.hop(t - 0.6, x=(prev[0] + px) * 0.5, z=(prev[1] + pz) * 0.5, height=0.35, dur=0.4)
        tito.hop(t, x=px, z=pz, height=1.0, dur=0.6)
        V.splash(s, t + 0.6, px, pz, n=12, seed=10 + k)
        tito.add(lambda tt, t=t: {'sy': -0.25 * math.exp(-(tt - t - 0.6) * 7)} if t + 0.6 <= tt < t + 1.4 else {})
        tito.face(t + 1.0, 0.0, dur=0.3)
        tito.express(t + 0.6, t + 3.0, happy=1.0, mouth=1.0)
    for a in (lola, pio):
        a.look(10.0, 21.0, x=-0.8)
        a.express(12.0, 16.0, mouth=0.6)
        a.express(16.0, FRIENDS_OUT, happy=0.6, mouth=0.3)

    # 21-28: Tito calls them: "¡vengan!"; they look at each other and come out
    tito.face(21.5, V.face(PUD[2][0], PUD[2][1], MUX, MUZ, 0.5))
    tito.wave(21.8, 24.6, 'R')
    tito.talk(21.8, 24.2, amt=0.8)
    lola.look(24.4, 25.6, x=0.7)
    pio.look(24.4, 25.6, x=-0.7)
    lola.express(25.6, FRIENDS_OUT + 8, happy=1.0, mouth=0.6)
    pio.express(25.8, FRIENDS_OUT + 8, happy=1.0, mouth=0.6)
    tito.walk(25.0, 26.6, PUD[0][0] + 0.2, PUD[0][1] + 0.5)
    tito.face(26.7, V.face(PUD[0][0], PUD[0][1], PUD[1][0], PUD[1][1], 0.4))
    lola.walk(FRIENDS_OUT, FRIENDS_OUT + 1.6, PUD[2][0] + 0.7, PUD[2][1] - 0.2)
    pio.walk(FRIENDS_OUT + 0.3, FRIENDS_OUT + 2.4, PUD[1][0] + 0.7, PUD[1][1] - 0.1)
    # 29-34: everybody splashes
    lola.hop(29.4, x=PUD[2][0], z=PUD[2][1], height=0.9, dur=0.6)
    V.splash(s, 30.0, PUD[2][0], PUD[2][1], n=10, seed=21)
    tito.hop(30.2, x=PUD[0][0], z=PUD[0][1], height=0.9, dur=0.6)
    V.splash(s, 30.8, PUD[0][0], PUD[0][1], n=10, seed=22)
    pio.hop(31.0, x=PUD[1][0], z=PUD[1][1], height=0.8, dur=0.6)
    V.splash(s, 31.6, PUD[1][0], PUD[1][1], n=8, seed=23, scale=0.8)
    for a, f in ((lola, 0.0), (tito, 0.3), (pio, -0.3)):
        a.face(31.8, f)
        a.express(30.0, 36.0, happy=1.0, mouth=0.9)
        a.add(lambda t: {'sy': 0.05 * math.sin(t * 13)} if 32.0 < t < 35.0 else {})

    # 36-44: rain stops, sun comes out, rainbow!
    bow = s.prop('rainbow', x=0.0, z=-6.0, y=0.0, scale=0.9, p1=0.0)
    bow.base['visible'] = 0.0
    bow.set(BOW, visible=1.0)
    bow.to(BOW + 0.1, BOW + 2.2, p1=1.0)
    for a in (lola, tito, pio):
        a.look(BOW - 0.4, 43.6, y=0.7)
        a.express(BOW + 0.4, 43.6, mouth=1.0, happy=0.5)
    tito.jump_joy(BOW + 2.4)

    # 44-50: jump all together: one, two, three!
    for t in TOGETHER:
        for k, a in enumerate((tito, pio, lola)):
            a.hop(t, height=0.8, dur=0.55)
            V.splash(s, t + 0.55, PUD[k][0], PUD[k][1], n=6, seed=int(t * 10) + k, scale=0.7)
    for a in (lola, tito, pio):
        a.express(44.0, DUR, happy=1.0, mouth=0.8)
    # 50-62: dance under the rainbow
    tito.dance(50.4, DUR, bpm=116, style=0)
    lola.dance(50.4, DUR, bpm=116, style=1)
    pio.dance(50.4, DUR, bpm=116, style=2)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov, move=None):
            if move is None:
                sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
            else:
                sh.append((t, 'move', (pos, tgt, fov), (pos, tgt, fov), move))
        c(0.0, (1.0, 1.15, 4.6), (1.0, 1.0, 0.6), 64)
        c(4.2, (3.5, 1.4, 5.4), (3.6, 1.1, -0.6), 64)
        c(6.8, (-3.3, 1.0, 4.1), (-3.4, 0.85, 0.5), 62)
        c(9.6, (-2.4, 1.1, 4.9), (-2.4, 0.8, 0.6), 62)
        c(14.0, (-1.3, 1.1, 4.8), (-1.3, 0.8, 0.8), 62)
        c(18.0, (0.3, 1.1, 4.8), (0.3, 0.8, 0.8), 62)
        c(21.6, (2.1, 1.3, 6.2), (2.2, 1.0, 0.0), 66)
        c(26.8, (-0.6, 1.5, 7.0), (-0.6, 1.0, 0.7), 70)
        RB = ((-0.6, 1.2, 7.4), (-0.6, 1.9, -2.0), 74)
        c(SUN0, *RB)
        c(TOGETHER[0] - 0.4, (-0.6, 1.4, 7.0), (-0.6, 1.0, 0.7), 70)
        c(50.2, *RB)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 2.0, 7.6), (0.0, 0.9, 0.0), 48), ((0.4, 1.4, 6.2), (0.4, 1.0, 0.4), 66)),
        (9.6, 'cut', ((-1.6, 1.5, 5.6), (-1.6, 0.6, 0.6), 50), ((-2.0, 1.2, 4.6), (-2.0, 0.9, 0.7), 62)),
        (14.0, 'cut', ((-1.6, 1.5, 5.6), (-1.6, 0.6, 0.6), 50), ((-1.0, 1.2, 4.8), (-1.0, 0.9, 0.8), 62)),
        (18.0, 'cut', ((0.6, 1.5, 5.8), (0.6, 0.6, 0.6), 50), ((0.6, 1.2, 4.8), (0.6, 0.9, 0.6), 62)),
        (21.6, 'cut', ((0.7, 2.0, 7.4), (0.7, 0.9, 0.0), 48), ((2.2, 1.3, 5.4), (2.4, 1.0, 0.0), 64)),
        (26.8, 'cut', ((0.4, 2.0, 7.4), (0.4, 0.9, 0.2), 48), ((0.2, 1.5, 7.2), (0.2, 1.0, 0.6), 70)),
        (SUN0, 'cut', ((0.0, 1.5, 7.8), (0.0, 1.5, -2.0), 52), ((0.0, 1.3, 7.6), (0.0, 1.9, -2.0), 72)),
        (TOGETHER[0] - 0.4, 'cut', ((0.0, 1.8, 6.8), (0.0, 0.8, 0.6), 50), ((0.0, 1.5, 7.0), (0.0, 1.0, 0.7), 70)),
        (50.2, 'move', ((0.0, 1.5, 7.8), (0.0, 1.5, -2.0), 52), ((0.0, 1.3, 7.6), (0.0, 1.9, -2.0), 72), DUR),
    ])
    return s


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music(m, 0.0, RAIN0, bpm=112, mood='happy', seed=191, gain=0.5, drums=False)
    m.put(0.5, sfx.voice('lola', 'laugh', 3, seed=1)); m.put(1.1, sfx.voice('tito', 'laugh', 3, seed=2))
    m.put(1.0, sfx.boing(0.08)); m.put(2.0, sfx.boing(0.08))
    m.put(3.0, sfx.pop(0.12)); m.put(3.1, sfx.voice('pio', 'gasp', 1, seed=3))
    # rain: soft noise bed with tiny drips
    rnd = random.Random(7)
    t = RAIN0
    while t < RAIN1:
        m.put(t, sfx.whoosh(1.2, 0.025))
        for _ in range(4):
            m.put(t + rnd.random() * 1.0, sfx.pop(0.025))
        t += 0.9
    m.put(4.6, sfx.voice('lola', 'gasp', 1, seed=4)); m.put(4.9, sfx.voice('pio', 'sad', 2, amp=0.12, seed=5))
    m.put(6.2, sfx.voice('tito', 'wow', 2, seed=6))
    m.put(7.0, sfx.voice('tito', 'laugh', 4, seed=7))
    sfx.music(m, 6.6, 21.6, bpm=120, mood='happy', seed=192, gain=0.45, drums=True)
    for k, tj in enumerate(JUMP):
        m.put(tj + 0.6, sfx.splash(0.3))
        m.put(tj + 0.7, sfx.marimba(523.25 * 2 ** (k * 4 / 12), 0.6, 0.18))
        m.put(tj + 0.8, sfx.voice('tito', 'laugh', 3, seed=10 + k))
    m.put(21.9, sfx.voice('tito', 'talk', 4, seed=13)); m.put(23.0, sfx.voice('tito', 'ask', 3, seed=14))
    m.put(25.7, sfx.voice('lola', 'happy', 2, seed=15)); m.put(26.0, sfx.voice('pio', 'happy', 2, seed=16))
    sfx.music(m, 27.4, RAIN1 + 0.4, bpm=124, mood='happy', seed=193, gain=0.5, drums=True)
    for tt, who, sd in ((30.0, 'lola', 21), (30.8, 'tito', 22), (31.6, 'pio', 23)):
        m.put(tt, sfx.splash(0.26)); m.put(tt + 0.15, sfx.voice(who, 'laugh', 3, seed=sd))
    m.put(BOW - 0.4, sfx.sparkle(0.1))
    m.put(BOW + 0.4, sfx.voice('tito', 'wow', 2, seed=30)); m.put(BOW + 0.7, sfx.voice('lola', 'wow', 2, seed=31))
    sfx.music_calm(m, SUN0, 43.8, gain=0.8, seed=194)
    for k, tt in enumerate(TOGETHER):
        m.put(tt + 0.55, sfx.splash(0.3))
        m.put(tt + 0.6, sfx.marimba(523.25 * 2 ** (k * 4 / 12), 0.6, 0.2))
    m.put(48.8, sfx.tada(0.15))
    sfx.music(m, 49.8, DUR, bpm=116, mood='happy', seed=195, gain=0.6, drums=True)
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stch_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
