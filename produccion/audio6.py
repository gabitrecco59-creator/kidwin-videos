"""Pista del episodio 6 (sin narración): colores con notas do-mi-sol."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
import anim6 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(21)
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
    s = (np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * 4 * freq * t) * np.exp(-14 * t)
         + 0.2 * np.sin(2 * np.pi * 10 * freq * t) * np.exp(-30 * t))
    return s * env


def rustle(dur=0.35):
    n = int(SR * dur)
    s = rng.standard_normal(n)
    s = np.convolve(s, np.ones(8) / 8, mode="same") - np.convolve(s, np.ones(40) / 40, mode="same")
    return s * np.sin(np.pi * np.arange(n) / n) ** 2 * 3


NOTES = ["C5", "E5", "G5"]
# soft bed (sparser so the colour notes stand out)
beat = 60 / 84
bed = ["C4", "G4", "E4", "G4", "A3", "E4", "C4", "E4", "F3", "C4", "A3", "C4", "G3", "D4", "B3", "D4"]
t, i = 1.0, 0
while t < A.NIGHT0:
    quiet = 25.2 <= t <= 28.6
    add(t, piano(note_freq(bed[i % 16]), 1.4), 0.03 if quiet else 0.05)
    t += beat
    i += 1
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.30)
for tb in (2.0, 2.2, 13.0, 31.5):
    add(tb, chirp_bird(), 0.04)
x = 3.05
while x < 5.0:
    add(x, boing(240, 180, 0.16), 0.05)
    x += 0.42
for L in A.LEAVES:
    add(L["f0"], rustle(0.4), 0.05)
    add(L["f1"], mallet(note_freq("C7"), 0.3, 0, 10), 0.05)  # catch
    for (a, b, bi, wrong) in L["toss"]:
        add(a, glide(500, 800, 0.25), 0.04)  # whoosh
        if wrong:
            add(b, glide(220, 150, 0.35), 0.18)  # "bonk"
            add(b + 0.05, marimba(note_freq("C#4"), 0.6), 0.10)
        else:
            add(b, marimba(note_freq(NOTES[bi])), 0.34)
# thinking twinkle, then correct sparkle
for kk, nm in enumerate(["E6", "G6", "B6"]):
    add(20.6 + kk * 0.18, mallet(note_freq(nm), 0.8, 0.1, 5), 0.07)
for kk, nm in enumerate(["C6", "E6", "G6"]):
    add(22.7 + kk * 0.08, mallet(note_freq(nm), 0.8, 0.1, 5), 0.08)
# quiz
q = A.QUIZ
add(q["f0"], rustle(0.4), 0.05)
add(q["hover"], mallet(note_freq("G6"), 1.5, 0.05, 2), 0.08)
for kk, tq in enumerate((25.6, 26.3, 27.0)):
    add(tq, marimba(note_freq(NOTES[kk]), 1.0), 0.12)
add(q["drop"][1], marimba(note_freq("G5")), 0.34)
for kk, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(q["drop"][1] + 0.05 + kk * 0.08, mallet(note_freq(nm), 0.9, 0.1, 5), 0.09)
add(29.7, boing(300, 420, 0.2), 0.08)
# swirl: arpeggio + chord + wind
for kk, nm in enumerate(["C5", "E5", "G5", "C6", "E6", "G6"]):
    add(A.SWIRL[0] + kk * 0.22, marimba(note_freq(nm), 1.2), 0.14)
for nm in NOTES:
    add(A.SWIRL[1] - 0.2, marimba(note_freq(nm), 2.0), 0.15)
wn = rng.standard_normal(N)
k = np.exp(-np.arange(300) / 60.0); k /= k.sum()
wind = np.convolve(wn, k, mode="same")
env = np.clip((tt - A.SWIRL[0]) / 0.8, 0, 1) * np.clip((A.SWIRL[1] - tt) / 0.8, 0, 1)
out += wind * 0.12 * env + wind * 0.015
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = A.NIGHT0 + 0.3
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.09)
    t += 0.6
add(36.8, glide(520, 260, 1.1), 0.07)
add(39.6, glide(1400, 700, 0.8), 0.035)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(41.6 + kk * 0.55, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.20)
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio6.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
