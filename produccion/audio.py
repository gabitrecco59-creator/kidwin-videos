"""Banda sonora sintetizada: música suave, sintonía de xilófono y efectos."""
import numpy as np
from scipy.io import wavfile

SR = 48000
DUR = 51.0
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(7)


def note_freq(name):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    n, octv = names[name[0]], int(name[-1])
    if "#" in name:
        n += 1
    midi = 12 * (octv + 1) + n
    return 440.0 * 2 ** ((midi - 69) / 12)


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def mallet(freq, dur=1.2, bright=0.25, decay=4.0):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-decay * t) * np.minimum(1, t / 0.004)
    s = np.sin(2 * np.pi * freq * t) + bright * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-12 * t)
    return s * env


def piano(freq, dur=1.6):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-2.6 * t) * np.minimum(1, t / 0.006)
    s = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-3 * t)
         + 0.12 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-5 * t))
    return s * env


def boing(f0=260, f1=170, dur=0.22):
    t = np.arange(int(SR * dur)) / SR
    f = f0 + (f1 - f0) * t / dur
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-14 * t)


def plop():
    t = np.arange(int(SR * 0.25)) / SR
    f = 500 * np.exp(-12 * t) + 120
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-18 * t)


def drip():
    t = np.arange(int(SR * 0.12)) / SR
    f = 900 + 1400 * t / 0.12
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-35 * t)


def chirp_bird():
    t = np.arange(int(SR * 0.09)) / SR
    f = 3200 + 1200 * np.sin(np.pi * t / 0.09)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.sin(np.pi * t / 0.09)


def glide(f0, f1, dur):
    t = np.arange(int(SR * dur)) / SR
    f = f0 + (f1 - f0) * t / dur
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.sin(np.pi * t / dur) ** 2


def sparkle(t0, base="C6", n=5, step=0.07, gain=0.18):
    seq = ["C6", "E6", "G6", "C7", "E7"][:n]
    for k, nm in enumerate(seq):
        add(t0 + k * step, mallet(note_freq(nm), 0.9, 0.1, 5), gain)


# ---- background music: soft mallet pentatonic pattern ----
beat = 60 / 84
pattern = ["C5", "E5", "G5", "E5", "D5", "G5", "A5", "G5",
           "C5", "E5", "A5", "G5", "E5", "D5", "C5", "D5"]
bass = ["C3", "A2", "F2", "G2"]


def music_gain(t):
    g = 1.0
    # duck around the counting and the sprout
    for c in (30.8, 34.4, 38.0, 38.8):
        if c - 0.4 <= t <= c + 1.6:
            g = min(g, 0.45)
    return g


t = 1.8
i = 0
while t < 42.5:
    if not (29.0 <= t < 40.0 and i % 2 == 1):  # sparser during counting
        add(t, mallet(note_freq(pattern[i % len(pattern)]), 1.0, 0.15, 3.5), 0.09 * music_gain(t))
    if i % 8 == 0:
        add(t, piano(note_freq(bass[(i // 8) % 4]), 3.0), 0.10 * music_gain(t))
    t += beat / 2
    i += 1

# lullaby ending (slower, piano)
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = 42.8
for k, nm in enumerate(lull):
    add(t, piano(note_freq(nm), 2.2), 0.12)
    if k % 2 == 0:
        add(t, piano(note_freq("C3" if k % 4 == 0 else "G2"), 3.0), 0.08)
    t += beat * 0.85

# ---- jingle sol-mi-la-sol ----
for k, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.8 + k * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.32)
for k, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(47.6 + k * 0.55, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.22)

# ---- birds (day) ----
for tb in (2.2, 2.4, 6.5, 11.8, 12.0, 16.0, 24.8, 25.0, 27.5, 41.0, 41.2):
    add(tb, chirp_bird(), 0.05)

# ---- footsteps ----
tt = 5.1
while tt < 9.0:
    add(tt, boing(240, 180, 0.18), 0.12)
    tt += 0.45

# seed appears + antenna idea
sparkle(9.1, gain=0.12)
add(10.0, mallet(note_freq("E6"), 1.5, 0.4, 2.5), 0.2)
add(10.12, mallet(note_freq("B6"), 1.5, 0.4, 2.5), 0.15)
# plant
add(13.9, plop(), 0.35)
# waiting blinks: tiny ticks
for tb in (15.2, 16.4):
    add(tb, mallet(note_freq("C7"), 0.3, 0, 12), 0.06)
# water
for k in range(14):
    add(18.4 + k * 0.22 + rng.uniform(0, 0.05), drip(), 0.10)
# sun shines
for k, nm in enumerate(["C5", "E5", "G5", "C6"]):
    add(23.0 + k * 0.18, mallet(note_freq(nm), 1.6, 0.1, 2.5), 0.13)
# pipa theme (slow piano)
for k, nm in enumerate(["A4", "C5", "E5", "D5", "C5"]):
    add(26.2 + k * 0.55, piano(note_freq(nm), 1.8), 0.14)
# night dips: soft low hum
for a in (29.0, 32.6, 36.2):
    add(a + 0.1, glide(330, 262, 1.2), 0.05)
# counting notes 1-2-3 (piano + sparkle)
for c, nm, cnt in ((30.8, "C5", 1), (34.4, "E5", 2), (38.0, "G5", 3)):
    for r in range(cnt):
        add(c + r * 0.25, piano(note_freq(nm), 1.8), 0.28)
    add(c, mallet(note_freq("C7"), 0.8, 0.1, 5), 0.08)
# sprout magic
sparkle(38.8, n=5, step=0.09, gain=0.16)
add(39.4, glide(500, 900, 0.5), 0.08)
# happy jumps
add(39.45, boing(300, 420, 0.2), 0.16)
add(40.35, boing(300, 420, 0.2), 0.16)
# yawn
add(45.25, glide(520, 260, 1.1), 0.12)
# star turns off
add(47.2, glide(1400, 700, 0.8), 0.05)

# soft wind bed
noise = rng.standard_normal(N)
k = np.exp(-np.arange(400) / 80.0)
k /= k.sum()
wind = np.convolve(noise, k, mode="same")
tt = np.arange(N) / SR
wind *= 0.035 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9))
out += wind

# fades
fi = np.minimum(1, tt / 0.6)
fo = np.clip((50.6 - tt) / 1.4, 0, 1)
out *= fi * fo

peak = np.max(np.abs(out))
out = out / peak * 0.7
stereo = np.stack([out, out], axis=1)
wavfile.write("audio.wav", SR, (stereo * 32767).astype(np.int16))
print("peak", peak)
