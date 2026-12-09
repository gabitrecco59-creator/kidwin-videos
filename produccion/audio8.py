"""Pista del episodio 8 (sin narración): torre, enojo suave, respiración guiada."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
import anim8 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(41)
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


def rumble(dur=0.9):
    n = int(SR * dur)
    s = rng.standard_normal(n)
    s = np.convolve(s, np.ones(300) / 300, mode="same")
    return s * np.sin(np.pi * np.arange(n) / n) * 8


def air(dur, rising=True):
    n = int(SR * dur)
    s = rng.standard_normal(n)
    s = np.convolve(s, np.ones(25) / 25, mode="same")
    env = np.linspace(0.2, 1, n) if rising else np.linspace(1, 0.1, n)
    return s * env * np.sin(np.pi * np.arange(n) / n)


for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.28)
# happy building music
happy = ["C5", "E5", "G5", "E5", "F5", "A5", "G5", "E5"]
t, k = 3.2, 0
while t < 9.0:
    add(t, mallet(note_freq(happy[k % 8]), 0.9, 0.12, 4), 0.07)
    t += 0.36
    k += 1
for col, tin, tback in A.BLOCKS:
    pass
for i, (col, tin, tback) in enumerate(A.BLOCKS):
    add(tin + 0.6, marimba(note_freq(["C5", "E5", "G5"][i])), 0.25)
    add(tback + 0.7, marimba(note_freq(["C5", "E5", "G5"][i])), 0.28)
# wobble + fall
for k2 in range(5):
    add(8.2 + k2 * 0.16, mallet(note_freq("A3"), 0.2, 0.5, 20), 0.05)
for k2 in range(3):
    add(A.FALL[0] + 0.2 + k2 * 0.3, boing(220, 140, 0.18), 0.12)
add(A.FALL[0] + 0.1, glide(600, 250, 0.9), 0.06)
# grumpy: low minor notes + soft rumbles (not scary)
for k2, nm in enumerate(["A3", "C4", "B3", "A3"]):
    add(10.4 + k2 * 0.9, piano(note_freq(nm), 1.4), 0.09)
for tz in (11.5, 12.6, 13.6):
    add(tz, rumble(0.9), 0.06)
# idea
add(14.6, mallet(note_freq("E6"), 1.4, 0.4, 2.5), 0.10)
# breathing cycles: soft rising tones on inhale (1-2-3), falling on exhale + air
for a, b in A.CYCLES:
    half = (b - a) / 2
    for j, nm in enumerate(["C5", "E5", "G5"]):
        add(a + j * half / 3, mallet(note_freq(nm), 1.6, 0.05, 2), 0.12)
    for j, nm in enumerate(["G4", "E4", "C4"]):
        add(a + half + j * half / 3, mallet(note_freq(nm), 1.6, 0.05, 2), 0.10)
    add(a, air(half, True), 0.035)
    add(a + half, air(half, False), 0.05)
# warm pad under the calm part
for k2, nm in enumerate(["C3", "A2", "F2", "G2", "C3", "A2", "F2", "G2", "C3"]):
    add(15.5 + k2 * 2.0, piano(note_freq(nm), 3.0), 0.05)
# happy again, rainbow sparkle, hop
for k2, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(36.5 + k2 * 0.12, mallet(note_freq(nm), 0.9, 0.1, 5), 0.08)
add(36.2, boing(300, 420, 0.2), 0.08)
for tb in (2.0, 2.2, 37.5):
    add(tb, chirp_bird(), 0.04)
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = A.NIGHT0 + 0.3
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.09)
    t += 0.6
add(A.NIGHT0 + 1.2, glide(520, 260, 1.1), 0.07)
add(A.NIGHT0 + 3.0, glide(1400, 700, 0.8), 0.035)
for k2, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(43.6 + k2 * 0.5, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.16)
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio8.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
