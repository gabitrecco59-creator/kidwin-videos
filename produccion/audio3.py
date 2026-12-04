"""Pista del episodio 3: música de otoño, notas de conteo y efectos."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
from anim3 import LINES, DUR, NUM_T, PAUSE_A, PAUSE_B, PILE_T, NIGHT0

N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(5)


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def speaking(t):
    return any(a - 0.2 <= t <= b + 0.1 for a, b in LINES)


def rustle(dur=0.35):
    n = int(SR * dur)
    tt = np.arange(n) / SR
    s = rng.standard_normal(n)
    k = np.ones(8) / 8
    s = np.convolve(s, k, mode="same") - np.convolve(s, np.ones(40) / 40, mode="same")
    return s * np.sin(np.pi * tt / dur) ** 2 * 3


beat = 60 / 84
pattern = ["G4", "C5", "E5", "D5", "C5", "E5", "G5", "E5", "F5", "E5", "D5", "C5", "D5", "E5", "C5", "G4"]
bass = ["C3", "F2", "A2", "G2"]
t, i = 1.0, 0
while t < NIGHT0:
    quiet = speaking(t) or (PAUSE_A <= t <= PAUSE_B)
    g = 0.03 if quiet else 0.07
    if i % 2 == 0 or not quiet:
        add(t, mallet(note_freq(pattern[i % 16]), 1.0, 0.12, 3.5), g)
    if i % 8 == 0:
        add(t, piano(note_freq(bass[(i // 8) % 4]), 3.0), g * 1.1)
    t += beat / 2
    i += 1
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = NIGHT0 - 0.3
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.05 if speaking(t) else 0.10)
    t += beat * 0.85
for k, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + k * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.30)
for k, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(LINES[-1][1] + 0.3 + k * 0.55, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.22)
for tb in (1.3, 1.5, 4.0, 36.0, 36.2):
    add(tb, chirp_bird(), 0.05)
# leaf falls: rustle at start, soft landing tap; counting notes C D E F G
notes = ["C5", "D5", "E5", "F5", "G5"]
for k, tn in enumerate(NUM_T):
    fall = 1.5 if k != 3 else 0.9
    add(tn - fall - 0.05, rustle(0.4), 0.05)
    add(tn + 0.02, piano(note_freq(notes[k]), 1.8), 0.26)
    add(tn + 0.02, mallet(note_freq("C7"), 0.6, 0.1, 6), 0.05)
# counting cue during the pause (numbers bounce)
for k in range(5):
    add(PAUSE_A + k * 0.55 + 0.05, mallet(note_freq(notes[k].replace("5", "6")), 0.8, 0.15, 4), 0.12)
# celebration
for k, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(PAUSE_B + 0.05 + k * 0.07, mallet(note_freq(nm), 0.9, 0.1, 5), 0.12)
add(LINES[10][0] + 0.3, boing(300, 420, 0.2), 0.10)
# pile
for k in range(5):
    add(PILE_T + k * 0.12, rustle(0.3), 0.04)
add(PILE_T + 1.2, boing(300, 420, 0.2), 0.10)
for k, nm in enumerate(["G6", "C7", "E7"]):
    add(PILE_T + 1.25 + k * 0.08, mallet(note_freq(nm), 0.8, 0.1, 5), 0.08)
# yawn + star off
add(LINES[13][0] + 1.0, glide(520, 260, 1.1), 0.08)
add(LINES[13][1] + 0.3, glide(1400, 700, 0.8), 0.04)
tt = np.arange(N) / SR
k = np.exp(-np.arange(400) / 80.0); k /= k.sum()
out += np.convolve(rng.standard_normal(N), k, mode="same") * 0.025 * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9))
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.5
wavfile.write("audio3.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
