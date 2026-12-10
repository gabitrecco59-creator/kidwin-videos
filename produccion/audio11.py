"""Pista del episodio 11 (sin narración): bellotas 1-5, panza que suena, compartir."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
import anim11 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(61)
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


def crunch(dur=0.12):
    n = int(SR * dur)
    s = rng.standard_normal(n)
    s = s - np.convolve(s, np.ones(10) / 10, mode="same")
    return s * np.exp(-np.arange(n) / (n / 4))


for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.26)
beat = 60 / 88
bed = ["C5", "E5", "G5", "E5", "D5", "F5", "A5", "F5", "E5", "G5", "C6", "G5", "D5", "G5", "B5", "G5"]
t, i = 1.5, 0
while t < A.NIGHT0 - 0.5:
    quiet = A.THINK[0] <= t <= A.THINK[1]
    add(t, mallet(note_freq(bed[i % 16]), 0.9, 0.12, 4), 0.025 if quiet else 0.05)
    if i % 8 == 0:
        add(t, piano(note_freq(["C3", "F2", "A2", "G2"][(i // 8) % 4]), 3.0), 0.05)
    t += beat / 2
    i += 1
for tb in (2.0, 2.2, 16.5, 33.0):
    add(tb, chirp_bird(), 0.04)
notes = ["C5", "D5", "E5", "F5", "G5"]
for i, ft in enumerate(A.FALL_T):
    add(ft, glide(900, 500, 0.4), 0.03)
    add(ft + 1.2, mallet(note_freq("C4"), 0.2, 0.6, 25), 0.10)  # thud
    for k in range(4):
        add(ft + 0.4 + k * 0.2, boing(380, 460, 0.08), 0.03)  # squirrel scampering
    add(ft + 2.0, marimba(note_freq(notes[i])), 0.30)
# hug + happy
for kk, nm in enumerate(["C6", "E6", "G6"]):
    add(15.0 + kk * 0.1, mallet(note_freq(nm), 0.9, 0.1, 5), 0.07)
# Wini & Pipa arrive, tummy rumble
x = A.ARRIVE - 2.0
while x < A.ARRIVE:
    add(x, boing(240, 180, 0.16), 0.05)
    x += 0.42
rum = rng.standard_normal(int(SR * 1.4))
rum = np.convolve(rum, np.ones(400) / 400, mode="same") * np.sin(np.pi * np.arange(len(rum)) / len(rum)) * 14
add(A.ARRIVE + 0.9, rum * (1 + 0.5 * np.sin(np.arange(len(rum)) / SR * 30)), 0.08)
# thinking (tick-tock) then idea
for k in range(6):
    add(A.THINK[0] + 0.2 + k * 0.5, mallet(note_freq("A5" if k % 2 else "E5"), 0.25, 0.2, 14), 0.05)
add(A.THINK[1], mallet(note_freq("E6"), 1.4, 0.4, 2.5), 0.10)
# giving
for gt, who in A.GIVE:
    add(gt - 0.1, glide(500, 900, 0.4), 0.05)
    for kk, nm in enumerate(["G5", "C6", "E6"]):
        add(gt + 0.4 + kk * 0.08, mallet(note_freq(nm), 0.9, 0.1, 5), 0.08)
# munching together
for k in range(16):
    add(A.MUNCH[0] + k * 0.2 + rng.uniform(0, 0.04), crunch(), 0.10)
for kk, nm in enumerate(["C5", "E5", "G5", "C6"]):
    add(A.MUNCH[1] + kk * 0.15, marimba(note_freq(nm), 1.6), 0.12)
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = A.NIGHT0 + 0.3
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.09)
    t += 0.6
add(A.NIGHT0 + 1.0, glide(520, 260, 1.1), 0.07)
add(A.NIGHT0 + 3.0, glide(1400, 700, 0.8), 0.03)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(41.2 + kk * 0.5, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.14)
k = np.exp(-np.arange(400) / 80.0); k /= k.sum()
out += np.convolve(rng.standard_normal(N), k, mode="same") * 0.02
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio11.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
