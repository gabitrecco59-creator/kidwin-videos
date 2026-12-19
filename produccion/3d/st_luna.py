"""Cuento: Wini y la luna — Wini quiere tocar la luna. Salta, Dino intenta volar, arman una torre
(Abuelo Musgo, Wini, Dino y Pío)... ¡y se caen! Chispa los lleva al charco: ahí está la luna. ~62 s."""
import math
import sys
import tl
import sfx
import valley as V

DUR = 62.0
TITLE = 'Wini y la luna'
HOOK = ['¿Podrá Wini', 'tocar la luna?']
END = '¡Buenas noches, luna!'
TX, TZ = 0.6, -0.4                        # tower base (Abuelo Musgo)
PX, PZ = -2.0, 1.4                        # pond with the moon inside
H_MUSGO, H_WINI, H_DINO = 0.95, 1.2, 1.25   # heights of each stacked friend (scale 1)
T_W, T_D, T_P = 16.4, 18.6, 20.8          # climb times
FALL = 26.2
CHISPA = 33.5
SEE = 41.0


def sway(t):
    if t < 20.8 or t > FALL:
        return 0.0
    amp = min(1.0, (t - 20.8) / 4.0)
    return amp * math.sin((t - 20.8) * 3.2)


def build(aspect='h'):
    s = V.scene('night', aspect)
    V.meadow(s, variant=0, flowers=True, house=True)
    s.prop('moon', x=2.4, z=-18.0, y=5.4, scale=3.2)
    s.prop('puddle', x=PX, z=PZ, scale=1.3)
    s.prop('moonref', x=PX + 0.1, z=PZ + 0.1, y=tl.ground_h(PX, PZ) + 0.07, scale=1.0)
    wini = s.actor('wini', x=0.2, z=0.8, rot=0.0)
    dino = s.actor('dino', x=2.2, z=0.5, rot=-0.3, scale=0.9)
    pio = s.actor('pio', x=-1.2, z=0.3, rot=0.3, scale=0.9)
    musgo = s.actor('musgo', x=4.6, z=-0.6, rot=-1.2, scale=1.0)
    chispa = s.actor('chispa', x=-4.8, z=1.0, fly=1.6)
    musgo.base['visible'] = 0.0
    musgo.set(13.6, visible=1.0)
    chispa.base['visible'] = 0.0
    chispa.set(CHISPA, visible=1.0)
    for a in (wini, dino, pio, musgo):
        a.base['y'] = 0.0

    # 0-9: Wini looks at the moon and jumps to reach it
    wini.look(0.4, 9.0, y=0.9)
    wini.express(0.4, 4.0, mouth=1.0, happy=0.5)
    wini.to(1.6, 2.0, armR=120)
    wini.to(8.4, 8.8, armR=-33)
    for k, th in enumerate((4.4, 5.8, 7.2)):
        wini.hop(th, height=1.0 + 0.2 * k, dur=0.6)
        wini.to(th, th + 0.2, armL=120)
    wini.to(8.4, 8.8, armL=55)
    wini.express(8.6, 10.0, sad=0.8, mouth=0.3)
    for a in (dino, pio):
        a.look(0.6, 9.0, y=0.6)
        a.express(1.0, 9.0, happy=0.6, mouth=0.4)
    # 9-14: Dino tries to fly
    dino.walk(9.0, 9.8, 1.6, 0.6)
    dino.express(9.2, 12.6, happy=1.0, mouth=0.8)
    dino.add(lambda t: {'ex1': (t - 10.0) * 30} if 10.0 < t < 12.8 else {})
    dino.to(10.2, 12.0, 'out', fly=1.4)
    dino.to(12.4, 12.9, 'in', fly=0.0)
    dino.add(lambda t: {'sy': -0.3 * math.exp(-(t - 12.9) * 6)} if 12.9 <= t < 13.6 else {})
    dino.express(12.9, 14.0, blink=0.6, mouth=0.5, sad=0.4)
    for a in (wini, pio):
        a.look(10.0, 12.8, y=0.5)
        a.express(13.0, 14.2, happy=1.0, mouth=0.8)
    # 13.6-21: the Abuelo arrives; they build a tower: Musgo, Wini, Dino, Pío
    musgo.walk(13.6, 16.0, TX, TZ, speed=3.0)
    musgo.face(16.1, 0.0)
    musgo.express(14.0, 26.0, happy=0.7, mouth=0.3)
    wini.walk(14.6, 15.8, TX - 0.6, TZ + 0.4)
    wini.hop(T_W, x=TX, z=TZ, height=0.6, dur=0.5)
    wini.to(T_W, T_W + 0.5, y=H_MUSGO)
    wini.face(T_W + 0.6, 0.0)
    dino.walk(15.6, 17.8, TX + 0.7, TZ + 0.4)
    dino.hop(T_D, x=TX, z=TZ, height=0.8, dur=0.6)
    dino.to(T_D, T_D + 0.6, y=(H_MUSGO + H_WINI) / 0.9)
    dino.face(T_D + 0.7, 0.0)
    pio.walk(17.0, 19.8, TX - 0.7, TZ + 0.5)
    pio.add(lambda t: {'ex1': (t - T_P) * 30} if T_P - 0.2 < t < T_P + 0.8 else {})
    pio.hop(T_P, x=TX, z=TZ, height=1.0, dur=0.7)
    pio.to(T_P, T_P + 0.7, y=(H_MUSGO + H_WINI + H_DINO * 0.9) / 0.9)
    pio.face(T_P + 0.8, 0.0)
    pio.to(T_P + 1.0, T_P + 1.4, armL=150, armR=150)
    pio.look(T_P + 1.0, FALL, y=1.0)
    pio.express(T_P + 1.0, FALL, mouth=0.8, happy=0.5)
    for a in (wini, dino):
        a.express(T_P + 1.0, FALL, sad=0.5, mouth=0.5)
    # wobble, wobble...
    for lvl, a in ((0.0, musgo), (1.0, wini), (2.0, dino), (3.0, pio)):
        a.add(lambda t, lvl=lvl: {'dx': 0.16 * lvl * sway(t), 'tilt': 0.08 * (lvl + 0.5) * sway(t)} if 20.8 < t < FALL else {})
    # 26.2: they tumble down!
    for a, dx, dz, h0 in ((pio, -1.9, 0.9, 3.4), (dino, 1.6, 0.8, 2.4), (wini, -0.6, 1.1, 1.0)):
        a.to(FALL, FALL + 0.8, 'in', y=0.0)
        a.to(FALL, FALL + 0.8, x=TX + dx, z=TZ + dz)
        a.add(lambda t, h0=h0: {'hop': h0 * 0.25 * math.sin(math.pi * (t - FALL) / 0.8), 'rotadd': 6.0 * (t - FALL)} if FALL <= t < FALL + 0.8 else {})
        a.add(lambda t: {'sy': -0.3 * math.exp(-(t - FALL - 0.8) * 6)} if FALL + 0.8 <= t < FALL + 1.6 else {})
        a.express(FALL, FALL + 1.2, mouth=1.0, blink=0.4)
        a.face(FALL + 0.9, 0.0)
        a.to(FALL, FALL + 0.3, armL=-40, armR=-40)
    musgo.express(FALL, FALL + 1.4, mouth=1.0)
    V.confetti(s, FALL + 0.85, TX, TZ + 0.8, y=1.0, n=10, seed=4, dur=1.6)
    for a in (wini, dino, pio, musgo):
        a.express(FALL + 1.4, 31.0, happy=1.0, mouth=0.8)
        a.add(lambda t: {'sy': 0.05 * math.sin(t * 13)} if FALL + 1.6 < t < 30.0 else {})
    wini.look(31.0, 33.4, y=0.9)
    wini.express(31.2, 34.0, sad=0.7, mouth=0.2)
    # 33.5-41: Chispa comes and leads them to the pond
    chispa.to(CHISPA, CHISPA + 2.0, x=TX - 1.0, z=TZ + 1.8, fly=1.6)
    chispa.express(CHISPA + 1.5, DUR, happy=1.0, mouth=0.5)
    chispa.to(36.4, 38.6, x=PX + 0.2, z=PZ + 0.1, fly=0.9)
    wini.look(CHISPA + 0.6, 36.0, x=-0.6, y=0.2)
    wini.express(34.2, 38.0, happy=0.7)
    WX, WZ = PX + 0.5, PZ - 1.6
    wini.walk(36.6, 38.8, WX, WZ)
    wini.face(38.9, V.face(WX, WZ, PX, PZ, 0.4))
    pio.walk(37.0, 39.4, PX - 0.8, PZ - 1.45)
    pio.face(39.5, V.face(PX - 0.8, PZ - 1.45, PX, PZ, 0.4))
    dino.walk(37.2, 39.8, PX + 1.9, PZ - 1.0)
    dino.face(39.9, V.face(PX + 1.9, PZ - 1.0, PX, PZ, 0.4))
    musgo.walk(37.0, 41.0, PX - 2.0, PZ - 0.7, speed=3.0)
    musgo.face(41.1, V.face(PX - 2.0, PZ - 0.7, PX, PZ, 0.4))
    # 41: the moon is in the water!
    for a in (wini, pio, dino, musgo):
        a.look(SEE, 46.0, y=-0.6)
        a.express(SEE, 44.0, mouth=1.0, happy=0.6)
    wini.to(43.6, 44.0, armR=40)
    wini.hop(43.8, height=0.2, dur=0.3)
    V.splash(s, 44.2, PX + 0.3, PZ - 0.9, n=6, seed=9, scale=0.5)
    wini.to(44.6, 45.0, armR=-33)
    V.hearts(s, 45.0, PX, PZ, n=5, seed=12, y=1.4, dur=3.0)
    for a in (wini, pio, dino, musgo):
        a.express(44.4, DUR, happy=1.0, mouth=0.7)
    # 47-62: everybody says goodnight to the moon
    wini.look(48.0, DUR, y=0.8)
    wini.face(48.0, 0.0)
    wini.wave(49.0, 55.0, 'R')
    pio.wave(49.4, 55.0, 'L')
    for a in (wini, pio, dino, musgo):
        a.add(lambda t: {'tilt': 0.08 * math.sin((t - 48.0) * 1.6)} if t > 48.0 else {})
    chispa.to(50.0, 54.0, x=PX + 0.3, z=PZ + 0.4, fly=2.4)

    if aspect == 'v':
        sh = []

        def c(t, pos, tgt, fov, move=None):
            if move is None:
                sh.append((t, 'cut', (pos, tgt, fov), (pos, tgt, fov)))
            else:
                sh.append((t, 'move', (pos, tgt, fov), (pos, tgt, fov), move))
        c(0.0, (0.6, 0.8, 5.6), (1.0, 2.4, -4.0), 66)
        c(4.0, (0.2, 1.3, 4.8), (0.2, 1.5, 0.8), 64)
        c(9.0, (1.8, 1.6, 5.8), (1.6, 1.8, 0.6), 66)
        c(13.4, (0.6, 1.4, 5.6), (0.6, 1.2, -0.2), 64)
        c(17.0, (0.6, 2.4, 7.8), (0.6, 2.3, -0.4), 66, move=21.6)
        c(21.6, (2.4, 1.2, 8.2), (1.2, 3.2, -2.0), 68, move=FALL - 0.2)
        c(FALL - 0.2, (0.6, 1.5, 6.4), (0.6, 1.2, 0.2), 68)
        c(CHISPA - 0.2, (-0.6, 1.4, 6.0), (-0.8, 1.4, 0.6), 66)
        c(SEE - 0.4, (PX, 2.2, PZ + 3.6), (PX, 0.5, PZ - 0.4), 62)
        c(46.8, (PX + 0.4, 1.0, 5.6), (PX + 1.0, 2.6, -4.0), 68, move=DUR)
        V.cams(s, aspect, sh)
        return s
    V.cams(s, aspect, [
        (0.0, 'cut', ((-0.4, 0.8, 6.8), (1.4, 2.4, -6.0), 52), ((0.4, 0.8, 7.6), (1.2, 2.8, -6.0), 68)),
        (4.0, 'cut', ((0.8, 1.8, 6.6), (0.8, 1.3, 0.0), 48), ((0.8, 1.8, 7.6), (0.8, 1.6, 0.0), 66)),
        (13.4, 'cut', ((1.2, 2.0, 8.2), (1.0, 1.6, -0.4), 50), ((1.0, 2.0, 9.0), (0.8, 2.0, -0.4), 68)),
        (T_P + 0.9, 'move', ((0.8, 1.4, 9.0), (0.8, 2.8, -2.0), 52), ((0.8, 1.4, 9.6), (0.8, 3.2, -2.0), 70), FALL - 0.2),
        (FALL - 0.2, 'cut', ((0.4, 2.0, 7.8), (0.2, 1.0, 0.0), 50), ((0.2, 2.0, 8.6), (0.2, 1.4, 0.0), 68)),
        (CHISPA - 0.2, 'cut', ((-0.4, 1.8, 7.0), (-0.8, 1.0, 0.6), 50), ((-0.6, 1.8, 7.6), (-0.8, 1.4, 0.6), 68)),
        (SEE - 0.4, 'cut', ((PX, 2.2, PZ + 3.4), (PX, 0.4, PZ - 0.3), 50), ((PX, 2.2, PZ + 3.8), (PX, 0.6, PZ - 0.3), 64)),
        (46.8, 'move', ((-0.8, 1.2, 7.2), (-0.2, 2.2, -3.0), 52), ((-0.8, 1.2, 8.0), (-0.2, 2.6, -3.0), 70), DUR),
    ])
    return s


def overlays():
    return [(0.3, 3.4, [TITLE]), (DUR - 8.0, DUR - 0.3, [END])]


def audio(path):
    m = sfx.Mix(DUR)
    sfx.music_calm(m, 0.0, 9.6, gain=0.8, seed=211)
    m.put(0.8, sfx.sparkle(0.07))
    m.put(1.2, sfx.voice('wini', 'wow', 2, seed=1))
    for k, th in enumerate((4.4, 5.8, 7.2)):
        m.put(th, sfx.boing(0.12)); m.put(th + 0.1, sfx.voice('wini', 'happy', 1, seed=2 + k))
    m.put(8.8, sfx.voice('wini', 'sad', 2, amp=0.12, seed=5))
    sfx.music(m, 9.6, 13.4, bpm=120, mood='happy', seed=212, gain=0.45, drums=True)
    m.put(9.4, sfx.voice('dino', 'happy', 3, seed=6))
    t = 10.0
    while t < 12.6:
        m.put(t, sfx.whoosh(0.18, 0.05)); t += 0.22
    m.put(12.6, sfx.sweep(800, 200, 0.4, 0.07, decay=2))
    m.put(12.9, sfx.boing(0.2))
    m.put(13.3, sfx.voice('pio', 'laugh', 3, seed=7)); m.put(13.5, sfx.voice('wini', 'laugh', 3, seed=8))
    sfx.music(m, 13.4, FALL, bpm=104, mood='mystery', seed=213, gain=0.4, drums=False)
    for k, tc in enumerate((T_W, T_D, T_P)):
        m.put(tc + 0.4, sfx.pop(0.16))
        m.put(tc + 0.45, sfx.marimba(392.0 * 2 ** (k * 4 / 12), 0.6, 0.18))
    m.put(T_P + 1.2, sfx.voice('pio', 'ask', 3, seed=9))
    m.put(22.0, sfx.drumroll(4.0, 0.05))
    m.put(FALL, sfx.sweep(900, 250, 0.7, 0.08, decay=1.5))
    for k in range(3):
        m.put(FALL + 0.8 + k * 0.08, sfx.boing(0.16))
    m.put(FALL + 1.3, sfx.voice('dino', 'laugh', 4, seed=10)); m.put(FALL + 1.5, sfx.voice('pio', 'laugh', 4, seed=11))
    m.put(FALL + 1.7, sfx.voice('wini', 'laugh', 4, seed=12))
    sfx.music_calm(m, FALL + 2.0, DUR, gain=0.9, seed=214)
    m.put(CHISPA, sfx.sparkle(0.1)); m.put(CHISPA + 1.6, sfx.voice('chispa', 'happy', 3, seed=13))
    m.put(SEE, sfx.sparkle(0.12)); m.put(SEE + 0.2, sfx.voice('wini', 'wow', 2, seed=14))
    m.put(SEE + 0.5, sfx.voice('pio', 'wow', 2, seed=15))
    m.put(44.2, sfx.splash(0.15)); m.put(44.4, sfx.voice('wini', 'laugh', 3, seed=16))
    m.put(45.0, sfx.sparkle(0.08))
    m.put(49.2, sfx.voice('wini', 'talk', 3, amp=0.12, seed=17))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    s = build(asp)
    if sys.argv[1] == 'stills':
        for t in [float(x) for x in sys.argv[3:]]:
            tl.still(s, t, f'stlu_{asp}_{t:05.1f}.png', s.W // 2, s.H // 2)
