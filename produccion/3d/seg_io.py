"""Intro (~16 s) and outro (~14 s) of the daily long video. Rendered once and reused every day."""
import math
import sys
import tl
import sfx
import valley as V

CAST = [('wini', 0.0, 1.1), ('pio', -1.9, 0.9), ('lola', 1.9, 0.9), ('dino', -3.8, 0.5), ('tito', 3.8, 0.6),
        ('avellana', -2.9, -1.3), ('nubi', -0.95, -1.8), ('musgo', 1.0, -1.5), ('pipa', 2.9, -1.3), ('chispa', 0.0, -0.6)]
INTRO_DUR = 16.0
OUTRO_DUR = 14.0


def _cast(s):
    acts = []
    for k, (kind, x, z) in enumerate(CAST):
        fly = {'nubi': 1.5, 'chispa': 2.5}.get(kind, 0.0)
        a = s.actor(kind, x=x, z=z, fly=fly, rot=-x * 0.07)
        acts.append(a)
    return acts


def build_intro(aspect='h'):
    s = V.scene('day', aspect)
    V.meadow(s, variant=0, flowers=True)
    acts = _cast(s)
    for k, a in enumerate(acts):
        tp = 1.0 + k * 0.45 if k else 0.4
        a.base['visible'] = 0.0
        a.set(tp, visible=1.0)
        a.base['scale'] = 0.05
        a.to(tp, tp + 0.35, 'back', scale=1.0 if a.kind != 'chispa' else 1.0)
        a.express(tp, tp + 1.2, happy=1.0, mouth=0.8)
    wini = acts[0]
    for k, a in enumerate(acts):
        a.wave(7.0 + 0.05 * k, 10.0, 'L' if k % 2 == 0 else 'R')
        a.express(7.0, 10.5, happy=0.9, mouth=0.6)
    for k, a in enumerate(acts):
        a.jump_joy(11.0 + 0.07 * k, height=0.8)
    V.confetti(s, 11.2, 0.0, -0.2, y=3.4, n=22, seed=21)
    for a in acts:
        a.dance(12.4, INTRO_DUR, bpm=124, style=0)
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 3.0, 8.6), (0.0, 1.5, -0.3), 42), ((0.0, 4.0, 12.5), (0.0, 1.7, -0.3), 58)),
    ])
    return s


def build_outro(aspect='h'):
    s = V.scene('sunset', aspect)
    V.meadow(s, variant=0, flowers=True)
    acts = _cast(s)
    for k, a in enumerate(acts):
        a.wave(0.8 + 0.06 * k, 8.5, 'L' if k % 2 == 0 else 'R')
        a.express(0.0, OUTRO_DUR, happy=0.9, mouth=0.5)
    for k, a in enumerate(acts):
        a.jump_joy(9.0 + 0.07 * k, height=0.7)
    V.hearts(s, 9.4, 0.0, 0.0, n=8, y=2.6, dur=4.0)
    acts[0].wave(10.5, OUTRO_DUR, 'L')
    V.cams(s, aspect, [
        (0.0, 'cut', ((0.0, 3.0, 8.6), (0.0, 1.5, -0.3), 42), ((0.0, 4.0, 12.5), (0.0, 1.7, -0.3), 58)),
    ])
    return s


def intro_overlays():
    return [(4.6, INTRO_DUR - 0.4, ['El Valle de Wini']), (6.2, INTRO_DUR - 0.4, None)]


def audio_intro(path):
    m = sfx.Mix(INTRO_DUR)
    for k in range(len(CAST)):
        tp = 1.0 + k * 0.45 if k else 0.4
        m.put(tp, sfx.pop(0.3))
        m.put(tp + 0.05, sfx.voice(CAST[k][0], 'happy', 2, seed=k))
    sfx.music(m, 4.4, INTRO_DUR, bpm=124, mood='happy', seed=51, gain=0.8, drums=True)
    m.put(4.6, sfx.tada(0.16))
    m.put(11.0, sfx.sparkle(0.14)); m.put(11.2, sfx.pop(0.3))
    m.save(path)


def audio_outro(path):
    m = sfx.Mix(OUTRO_DUR)
    sfx.music_calm(m, 0.0, OUTRO_DUR, gain=1.1, seed=53)
    for k in range(5):
        m.put(1.0 + 0.4 * k, sfx.voice(CAST[k][0], 'happy', 2, seed=60 + k))
    m.put(9.0, sfx.sparkle(0.12))
    m.save(path)


if __name__ == '__main__':
    asp = sys.argv[2] if len(sys.argv) > 2 else 'h'
    which = sys.argv[3]
    s = build_intro(asp) if which == 'intro' else build_outro(asp)
    for t in [float(x) for x in sys.argv[4:]]:
        tl.still(s, t, f'sti_{which}_{t:05.1f}.png', s.W // 2, s.H // 2)
