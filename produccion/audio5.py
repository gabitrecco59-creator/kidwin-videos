"""Pista del episodio 5: viento, búsqueda, respiración y cierre."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
import anim5 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(13)
tt = np.arange(N) / SR


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def speaking(t):
    return any(a - 0.2 <= t <= b + 0.1 for a, b in A.LINES)


beat = 60 / 82
pattern = ["E5", "G5", "A5", "G5", "E5", "D5", "C5", "D5", "E5", "G5", "C6", "A5", "G5", "E5", "D5", "C5"]
bass = ["C3", "A2", "F2", "G2"]
t, i = 1.0, 0
while t < A.NIGHT0:
    quiet = speaking(t) or (A.PAUSE_A <= t <= A.PAUSE_B)
    g = 0.03 if quiet else 0.07
    if A.L[4][0] <= t <= A.L[4][1]:  # running: a bit faster, playful
        g = 0.045
    if i % 2 == 0 or not quiet:
        add(t, mallet(note_freq(pattern[i % 16]), 1.0, 0.12, 3.5), g)
    if i % 8 == 0:
        add(t, piano(note_freq(bass[(i // 8) % 4]), 3.0), g * 1.1)
    t += beat / 2
    i += 1
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.30)
# wind gust at the start
wn = rng.standard_normal(N)
k = np.exp(-np.arange(300) / 60.0); k /= k.sum()
wind = np.convolve(wn, k, mode="same")
gust = np.clip((tt - 1.0) / 1.5, 0, 1) * np.clip((10.0 - tt) / 2.0, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * tt / 2.3))
out += wind * 0.10 * gust + wind * 0.02
for tb in (3.5, 3.7, 23.0, 40.5, 40.7):
    add(tb, chirp_bird(), 0.04)
# running footsteps (quick)
for (t0, v0), (t1, v1) in zip(A.WX, A.WX[1:]):
    if abs(v1 - v0) > 1:
        step = 0.22 if (t1 - t0) < 1.05 else 0.4
        x = t0 + 0.05
        while x < t1:
            add(x, boing(260, 200, 0.12), 0.06)
            x += step
# deep breath: soft rising then falling air
br0 = A.L[6][0] + 0.2
add(br0, glide(180, 260, 1.2), 0.0)
air = rng.standard_normal(int(SR * 2.4))
air = np.convolve(air, np.ones(30) / 30, mode="same") * np.sin(np.pi * np.arange(len(air)) / len(air))
add(br0, air, 0.12)
# pause: gentle "look" twinkles around the scarf
for kk in range(5):
    add(A.PAUSE_A + 0.3 + kk * 0.55, mallet(note_freq(["E6", "G6", "A6", "G6", "E6"][kk]), 0.7, 0.05, 5), 0.07)
# found it!
add(A.PAUSE_B - 0.1, mallet(note_freq("E6"), 1.5, 0.4, 2.5), 0.14)
add(A.PAUSE_B + 0.02, mallet(note_freq("B6"), 1.5, 0.4, 2.5), 0.10)
add(A.GRAB_T, glide(600, 900, 0.25), 0.05)
add(A.GIVE_T, glide(500, 1000, 0.4), 0.06)
for kk, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(A.GIVE_T + 0.2 + kk * 0.08, mallet(note_freq(nm), 0.9, 0.1, 5), 0.09)
# flowers bloom + hop
for kk, nm in enumerate(["G5", "C6", "E6", "G6"]):
    add(A.L[9][0] + 0.4 + kk * 0.25, mallet(note_freq(nm), 1.2, 0.1, 3), 0.08)
add(A.L[9][0] + 0.2, boing(300, 420, 0.2), 0.08)
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = A.NIGHT0 - 0.3
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.05 if speaking(t) else 0.10)
    t += beat * 0.85
add(A.L[10][0] + 1.1, glide(520, 260, 1.1), 0.07)
add(A.L[10][1] + 0.3, glide(1400, 700, 0.8), 0.035)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(A.L[10][1] + 0.6 + kk * 0.55, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.20)
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.5
wavfile.write("audio5.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
