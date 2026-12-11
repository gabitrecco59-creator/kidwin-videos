"""Pista del episodio 12 (sin narración): lluvia, charcos do-re-mi-fa-sol, sol."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
import anim12 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(71)
tt = np.arange(N) / SR


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def marimba(freq, dur=1.6):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-3.2 * t) * np.minimum(1, t / 0.003)
    return (np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * 4 * freq * t) * np.exp(-14 * t)) * env


def splash(dur=0.35, big=False):
    n = int(SR * (0.8 if big else dur))
    s = rng.standard_normal(n)
    s = s - np.convolve(s, np.ones(6) / 6, mode="same")
    return s * np.exp(-np.arange(n) / (n / 5))


for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.26)
# rain bed (soft) following the rain amount
noise = rng.standard_normal(N)
k = np.exp(-np.arange(20) / 4.0); k /= k.sum()
r = np.convolve(noise, k, mode="same")
r = r - np.convolve(r, np.ones(80) / 80, mode="same")
amt = np.array([A.rain_amt(x) for x in np.linspace(0, DUR, 400)])
env = np.interp(tt, np.linspace(0, DUR, 400), amt)
out += r * 0.05 * env
for _ in range(90):
    tb = rng.uniform(1, A.CLEAR[1])
    if A.rain_amt(tb) > 0.3:
        f0 = rng.uniform(1200, 2400)
        add(tb, mallet(f0, 0.08, 0, 40), 0.015)
# bouncy bed
beat = 60 / 92
bed = ["C5", "E5", "G5", "E5", "F5", "A5", "G5", "E5"]
t, i = 3.0, 0
while t < A.NIGHT0 - 1:
    quiet = A.QUIZ[0] <= t <= A.QUIZ[1]
    add(t, mallet(note_freq(bed[i % 8]), 0.7, 0.15, 5), 0.02 if quiet else 0.04)
    t += beat / 2
    i += 1
x = 0.3
while x < 6.5:
    add(x, boing(240, 180, 0.16), 0.04)
    x += 0.45
NOTES = ["C5", "D5", "E5", "F5", "G5"]
for tl, xx, pi, d in A.WP:
    if pi is None:
        continue
    big = tl == A.BIG
    add(tl - d, boing(300, 380, 0.14), 0.05)
    add(tl, splash(big=big), 0.22 if big else 0.12)
    add(tl + 0.01, marimba(note_freq(NOTES[pi])), 0.30)
    if big:
        for kk, nm in enumerate(["C6", "E6", "G6", "C7"]):
            add(tl + 0.1 + kk * 0.1, mallet(note_freq(nm), 0.9, 0.1, 5), 0.08)
for i in range(5):
    add(A.QUIZ[0] + i * 0.7 + 0.05, marimba(note_freq(NOTES[i]), 1.0), 0.14)
# sun comes out, shake-off, rainbow
add(A.CLEAR[0] + 0.6, noise[: int(SR * 1.2)] * np.exp(-np.arange(int(SR * 1.2)) / 8000), 0.04)
for kk, nm in enumerate(["C5", "E5", "G5", "C6", "E6", "G6"]):
    add(A.CLEAR[0] + 1.2 + kk * 0.25, mallet(note_freq(nm), 1.4, 0.1, 3), 0.09)
for tb in (A.CLEAR[1], A.CLEAR[1] + 0.2, A.CLEAR[1] + 1.5):
    add(tb, chirp_bird(), 0.05)
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = A.NIGHT0 + 0.3
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.09)
    t += 0.6
add(A.NIGHT0 + 1.0, glide(520, 260, 1.1), 0.07)
add(A.NIGHT0 + 3.0, glide(1400, 700, 0.8), 0.03)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(41.2 + kk * 0.5, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.14)
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio12.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
