"""Pista propia del episodio 2 (música + efectos), más baja y con 'ducking' bajo la voz."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
from anim2 import LINES, DUR

N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(11)


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def speaking(t):
    return any(a - 0.2 <= t <= b + 0.1 for a, b in LINES)


beat = 60 / 80
pattern = ["C5", "E5", "G5", "E5", "D5", "G5", "A5", "G5", "C5", "E5", "A5", "G5", "E5", "D5", "C5", "D5"]
sad = ["A4", "C5", "E5", "C5", "D5", "C5", "B4", "A4"]
bass = ["C3", "A2", "F2", "G2"]
t, i = 1.0, 0
while t < 42.0:
    sadpart = 5.5 <= t < 34.5
    seq = sad if sadpart else pattern
    g = 0.035 if speaking(t) else 0.075
    if i % 2 == 0 or not speaking(t):
        add(t, mallet(note_freq(seq[i % len(seq)]), 1.0, 0.12, 3.5), g)
    if i % 8 == 0:
        add(t, piano(note_freq("A2" if sadpart else bass[(i // 8) % 4]), 3.0), g * 1.1)
    t += beat / 2
    i += 1
# lullaby
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = 42.4
for k, nm in enumerate(lull):
    add(t, piano(note_freq(nm), 2.2), 0.05 if speaking(t) else 0.10)
    t += beat * 0.85
# jingles
for k, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + k * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.30)
for k, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(47.4 + k * 0.55, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.22)
for tb in (1.2, 1.4, 3.8, 40.8, 41.0):
    add(tb, chirp_bird(), 0.05)
# rain (soft filtered noise) while it rains
tt = np.arange(N) / SR
def ramp(a, b):
    return np.clip((tt - a) / (b - a), 0, 1)
rain_env = ramp(5.6, 7.0) * (1 - ramp(LINES[9][0], LINES[9][0] + 1.0))
noise = rng.standard_normal(N)
k = np.exp(-np.arange(60) / 12.0); k /= k.sum()
rain = np.convolve(noise, k, mode="same") * 0.05 * rain_env
out += rain
for k2 in range(40):
    tdrop = 7.0 + k2 * 0.7 + rng.uniform(0, 0.3)
    if tdrop < LINES[9][0]:
        add(tdrop, mallet(note_freq("C7"), 0.15, 0, 30), 0.03)
# footsteps
for a, b in ((LINES[5][0], LINES[5][0] + 1.4), (LINES[6][0], LINES[6][0] + 1.5), (LINES[6][0] + 2.2, LINES[6][0] + 3.9)):
    x = a + 0.05
    while x < b:
        add(x, boing(240, 180, 0.18), 0.08)
        x += 0.42
# idea chime when Wini spots the leaf
add(LINES[7][0] - 0.1, mallet(note_freq("E6"), 1.5, 0.4, 2.5), 0.14)
add(LINES[7][0] + 0.02, mallet(note_freq("B6"), 1.5, 0.4, 2.5), 0.10)
# leaf flies to Nubi
add(LINES[8][0] + 1.0, glide(700, 1100, 0.8), 0.05)
# rainbow sparkle
for k2, nm in enumerate(["C6", "E6", "G6", "C7", "E7", "G7"]):
    add(LINES[9][0] + 0.4 + k2 * 0.3, mallet(note_freq(nm), 1.0, 0.1, 4), 0.07)
# happy hop
add(LINES[9][0] + 1.0, boing(300, 420, 0.2), 0.10)
# yawn + star off
add(45.0, glide(520, 260, 1.1), 0.08)
add(47.0, glide(1400, 700, 0.8), 0.04)
# wind bed
k = np.exp(-np.arange(400) / 80.0); k /= k.sum()
wind = np.convolve(rng.standard_normal(N), k, mode="same") * 0.025 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9))
out += wind
out *= np.minimum(1, tt / 0.5) * np.clip((51.8 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.5
wavfile.write("audio2.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
