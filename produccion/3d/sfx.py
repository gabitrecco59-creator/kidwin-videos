"""Music and sound effects for El Valle de Wini 3D (numpy synthesis, no samples)."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter, butter

SR = 48000
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def hz(n):
    """'C5', 'F#4' -> Hz"""
    name = n[:-1]
    octv = int(n[-1])
    semi = NOTE[name[0]] + (1 if '#' in name else 0) - (1 if 'b' in name[1:] else 0)
    return 440.0 * 2 ** ((semi - 9) / 12 + (octv - 4))


class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR)
        self.buf = np.zeros(self.n)

    def put(self, t, w, gain=1.0):
        i0 = int(t * SR)
        if i0 >= self.n or i0 + len(w) <= 0:
            return
        a = max(0, -i0)
        e = min(self.n, i0 + len(w))
        self.buf[i0 + a:e] += w[a:e - i0] * gain

    def save(self, path, peak=0.85):
        b = self.buf
        b = np.tanh(b * 1.1) / np.tanh(1.1)
        m = np.max(np.abs(b)) + 1e-9
        b = b / m * peak
        fade = int(0.25 * SR)
        b[-fade:] *= np.linspace(1, 0, fade)
        wavfile.write(path, SR, (np.stack([b, b], 1) * 32767).astype(np.int16))


def env_ad(n, a=0.005, d=4.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t * d)


def marimba(f, dur=0.45, amp=0.15):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 18)
         + 0.1 * np.sin(2 * np.pi * 10 * f * t) * np.exp(-t * 40))
    return w * env_ad(n, 0.002, 6.0) * amp


def bell(f, dur=1.2, amp=0.1):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 3) + 0.2 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 6)
    return w * env_ad(n, 0.002, 2.5) * amp


def pluck_bass(f, dur=0.5, amp=0.22):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    return w * env_ad(n, 0.004, 5.0) * amp


def pad(f, dur, amp=0.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = sum(np.sin(2 * np.pi * f * k * t + k) / k for k in (1, 2, 3)) + 0.5 * np.sin(2 * np.pi * f * 1.005 * t)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.5)
    return w * e * amp


def noise(n, seed=0):
    return np.random.default_rng(n * 31 + seed).standard_normal(n)


def shaker(amp=0.05):
    n = int(0.08 * SR)
    b, a = butter(2, 6000 / (SR / 2), 'high')
    return lfilter(b, a, noise(n)) * env_ad(n, 0.002, 60) * amp


def kick(amp=0.25):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.002, 14) * amp


def clap(amp=0.12):
    n = int(0.15 * SR)
    b, a = butter(2, [900 / (SR / 2), 4000 / (SR / 2)], 'band')
    return lfilter(b, a, noise(n)) * env_ad(n, 0.002, 25) * amp


# ---------------- music ----------------
SCALES = {
    'happy': (['C', 'D', 'E', 'G', 'A'], [('C', 'E', 'G'), ('F', 'A', 'C'), ('G', 'B', 'D'), ('A', 'C', 'E')]),
    'calm': (['F', 'G', 'A', 'C', 'D'], [('F', 'A', 'C'), ('D', 'F', 'A'), ('Bb', 'D', 'F'), ('C', 'E', 'G')]),
    'mystery': (['A', 'C', 'D', 'E', 'G'], [('A', 'C', 'E'), ('F', 'A', 'C'), ('D', 'F', 'A'), ('E', 'G', 'B')]),
}


def music(mix, t0, t1, bpm=118, mood='happy', seed=1, gain=1.0, drums=True, melody=True):
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    scale, chords = SCALES[mood]
    prog = [0, 1, 2, 0] if mood != 'mystery' else [0, 1, 2, 3]
    # pre-compose a 2-bar motif and reuse with variation (catchy)
    motif = [rng.integers(0, 5) for _ in range(8)]
    rhythm = [1, 0, 1, 1, 1, 0, 1, 1]
    t = t0
    bar = 0
    while t < t1:
        ch = chords[prog[bar % 4]]
        root = ch[0]
        for b in range(4):
            tb = t + b * beat
            if tb >= t1:
                break
            if drums:
                if b % 2 == 0:
                    mix.put(tb, kick(), gain * 0.9)
                else:
                    mix.put(tb, clap(), gain * 0.8)
                mix.put(tb + beat / 2, shaker(), gain)
                mix.put(tb, shaker(0.03), gain)
            mix.put(tb, pluck_bass(hz(root + '2') if root != 'Bb' else hz('A#2'), beat * 0.9), gain * (0.8 if b % 2 == 0 else 0.5))
        # chord pad
        for nn in ch:
            nm = nn if nn != 'Bb' else 'A#'
            mix.put(t, pad(hz(nm + '4'), beat * 4, 0.025), gain)
        if melody:
            for k in range(8):
                if not rhythm[k]:
                    continue
                tk = t + k * beat / 2
                if tk >= t1:
                    break
                idx = (motif[k] + (bar % 4 == 2) * 2) % 5
                octv = 5
                nm = scale[idx]
                nm = nm if nm != 'Bb' else 'A#'
                mix.put(tk, marimba(hz(nm + str(octv)), 0.4, 0.11), gain)
        t += 4 * beat
        bar += 1


def music_calm(mix, t0, t1, gain=1.0, seed=3):
    """lullaby: music box arpeggios, no drums"""
    rng = np.random.default_rng(seed)
    beat = 60.0 / 72
    scale, chords = SCALES['calm']
    t, bar = t0, 0
    while t < t1:
        ch = chords[bar % 4]
        for k in range(6):
            tk = t + k * beat * 4 / 6
            if tk >= t1:
                break
            nm = ch[k % 3]
            nm = nm if nm != 'Bb' else 'A#'
            mix.put(tk, bell(hz(nm + ('5' if k < 3 else '6')), 1.5, 0.05), gain)
        for nn in ch:
            nm = nn if nn != 'Bb' else 'A#'
            mix.put(t, pad(hz(nm + '3'), beat * 4, 0.03), gain)
        t += 4 * beat
        bar += 1


# ---------------- sfx ----------------
def sweep(f0, f1, dur, amp=0.2, shape='sin', decay=3.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) if shape == 'sin' else np.sign(np.sin(ph)) * 0.5
    return w * env_ad(n, 0.004, decay) * amp


def boing(amp=0.3):
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    f = 220 + 180 * np.exp(-t * 12) * np.cos(t * 60)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8) * amp


def pop(amp=0.35):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t * 30) + 200
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * amp


def whoosh(dur=0.35, amp=0.2):
    n = int(dur * SR)
    b, a = butter(2, [400 / (SR / 2), 3000 / (SR / 2)], 'band')
    w = lfilter(b, a, noise(n))
    t = np.arange(n) / SR
    return w * np.sin(np.pi * t / dur) ** 2 * amp


def crack(amp=0.35):
    n = int(0.18 * SR)
    b, a = butter(2, 1500 / (SR / 2), 'high')
    w = lfilter(b, a, noise(n))
    return w * env_ad(n, 0.001, 40) * amp


def rattle(dur=0.5, amp=0.25):
    m = Mix(dur + 0.1)
    for k in range(int(dur / 0.06)):
        n = int(0.04 * SR)
        b, a = butter(2, [300 / (SR / 2), 1200 / (SR / 2)], 'band')
        m.put(k * 0.06, lfilter(b, a, noise(n, k)) * env_ad(n, 0.001, 50), amp)
    return m.buf


def sparkle(amp=0.12):
    m = Mix(1.2)
    for k, nm in enumerate(['C6', 'E6', 'G6', 'C7', 'E7']):
        m.put(k * 0.07, bell(hz(nm), 0.8, amp))
    return m.buf


def tada(amp=0.12):
    m = Mix(1.6)
    for nm in ['C5', 'E5', 'G5', 'C6']:
        m.put(0, marimba(hz(nm), 1.2, amp))
        m.put(0.12, marimba(hz(nm), 1.2, amp))
    m.put(0.12, bell(hz('C7'), 1.2, amp * 0.6))
    return m.buf


def drumroll(dur=1.5, amp=0.1):
    m = Mix(dur + 0.2)
    k = 0
    t = 0
    while t < dur:
        n = int(0.05 * SR)
        b, a = butter(2, [150 / (SR / 2), 900 / (SR / 2)], 'band')
        m.put(t, lfilter(b, a, noise(n, k)) * env_ad(n, 0.001, 30), amp * (0.5 + 0.5 * t / dur))
        t += 0.045
        k += 1
    return m.buf


def sneeze(amp=0.3):
    m = Mix(1.0)
    m.put(0, sweep(500, 900, 0.35, amp * 0.4, decay=1))
    n = int(0.3 * SR)
    b, a = butter(2, [1500 / (SR / 2), 6000 / (SR / 2)], 'band')
    m.put(0.4, lfilter(b, a, noise(n)) * env_ad(n, 0.003, 9), amp)
    return m.buf


def splash(amp=0.3):
    n = int(0.5 * SR)
    b, a = butter(2, [500 / (SR / 2), 5000 / (SR / 2)], 'band')
    return lfilter(b, a, noise(n)) * env_ad(n, 0.003, 8) * amp


def step(amp=0.08):
    n = int(0.06 * SR)
    b, a = butter(2, 500 / (SR / 2), 'low')
    return lfilter(b, a, noise(n)) * env_ad(n, 0.002, 50) * amp


VOICE = {'wini': 520, 'nubi': 700, 'pipa': 820, 'avellana': 760, 'musgo': 260, 'chispa': 1100,
         'lola': 880, 'tito': 380, 'pio': 1150, 'dino': 600}


def voice(kind='wini', mood='talk', n_syl=3, amp=0.16, seed=0):
    """cute gibberish chirps. mood: talk, happy, ask (rising), wow, sad, laugh, gasp"""
    rng = np.random.default_rng(seed + n_syl * 7 + len(kind))
    f0 = VOICE[kind]
    m = Mix(n_syl * 0.2 + 0.8)
    t = 0.0
    for k in range(n_syl):
        d = rng.uniform(0.09, 0.16) if mood != 'wow' else 0.5
        if mood == 'ask':
            fa, fb = f0 * (1 + 0.1 * k), f0 * (1.25 + 0.15 * k)
        elif mood == 'happy' or mood == 'laugh':
            fa, fb = f0 * rng.uniform(1.0, 1.3), f0 * rng.uniform(1.2, 1.5)
        elif mood == 'sad':
            fa, fb = f0 * 0.95, f0 * 0.7
        elif mood == 'wow':
            fa, fb = f0 * 0.9, f0 * 1.5
        elif mood == 'gasp':
            fa, fb = f0 * 1.0, f0 * 1.6
            d = 0.18
        else:
            fa, fb = f0 * rng.uniform(0.85, 1.15), f0 * rng.uniform(0.85, 1.2)
        nn = int(d * SR)
        tt = np.arange(nn) / SR
        f = fa + (fb - fa) * tt / d
        f = f * (1 + 0.03 * np.sin(2 * np.pi * 9 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        w = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
        e = np.sin(np.pi * tt / d) ** 0.7
        m.put(t, w * e, amp)
        t += d + (0.04 if mood != 'laugh' else 0.02)
    return m.buf[:int((t + 0.1) * SR)]
