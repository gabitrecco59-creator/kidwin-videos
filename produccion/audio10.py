"""Pista del episodio 10 (sin narración): formas con notas y viento suave."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
import anim10 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(51)
tt = np.arange(N) / SR


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def bell(freq, dur=2.0):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-2.0 * t) * np.minimum(1, t / 0.002)
    return (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * 2.76 * freq * t) * np.exp(-4 * t)) * env


for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.26)
beat = 60 / 76
bed = ["C5", "G4", "E5", "G4", "A4", "E5", "C5", "E5", "F4", "C5", "A4", "C5", "G4", "D5", "B4", "D5"]
t, i = 1.5, 0
while t < A.NIGHT0 - 0.5:
    quiet = A.QUIZ[0] <= t <= A.QUIZ[1]
    add(t, mallet(note_freq(bed[i % 16]), 1.0, 0.1, 3.5), 0.03 if quiet else 0.055)
    if i % 8 == 0:
        add(t, piano(note_freq(["C3", "A2", "F2", "G2"][(i // 8) % 4]), 3.0), 0.05)
    t += beat / 2
    i += 1
x = 3.05
while x < 5.2:
    add(x, boing(240, 180, 0.16), 0.05)
    x += 0.42
for tb in (2.0, 2.2, 15.0, 26.0):
    add(tb, chirp_bird(), 0.04)
NOTES = ["C5", "E5", "G5", "A5"]
for i, t0 in enumerate(A.T0):
    add(t0 + 0.2, glide(300, 500, 1.6), 0.02)  # breeze bringing the cloud
    add(t0 + 2.0, glide(500, 1300, 0.5), 0.05)  # puff
    add(t0 + 2.1, bell(note_freq(NOTES[i])), 0.22)
    add(t0 + 2.6, mallet(note_freq(NOTES[i].replace("5", "6")), 0.9, 0.1, 4), 0.08)
for i in range(4):
    add(A.QUIZ[0] + i * 0.8 + 0.05, bell(note_freq(NOTES[i]), 1.2), 0.12)
add(A.STAR_T + 2.0, glide(500, 1300, 0.5), 0.05)
for kk, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(A.STAR_T + 2.1 + kk * 0.09, mallet(note_freq(nm), 0.9, 0.1, 5), 0.10)
add(A.STAR_T + 2.8, boing(300, 420, 0.2), 0.08)
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = A.NIGHT0 - 0.3
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.09)
    t += 0.55
add(A.NIGHT0 - 0.4, glide(520, 260, 1.1), 0.07)
add(A.NIGHT0 + 2.0, glide(1400, 700, 0.8), 0.03)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(41.0 + kk * 0.5, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.14)
k = np.exp(-np.arange(400) / 80.0); k /= k.sum()
out += np.convolve(rng.standard_normal(N), k, mode="same") * 0.02 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9))
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio10.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
