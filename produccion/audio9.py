"""Pista del episodio 9 (sin narración): estrellas 1-5 con notas do-re-mi-fa-sol."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, SR
import anim9 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
tt = np.arange(N) / SR


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def bell(freq, dur=2.5):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-1.8 * t) * np.minimum(1, t / 0.002)
    return (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * 2.76 * freq * t) * np.exp(-4 * t)) * env


for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.26)
# night pad
for k2, nm in enumerate(["C3", "A2", "F2", "G2"] * 5):
    add(1.0 + k2 * 2.0, piano(note_freq(nm), 3.0), 0.05)
x = 2.85
while x < 5.0:
    add(x, boing(240, 180, 0.16), 0.05)
    x += 0.42
for kk, nm in enumerate(["G6", "A6", "C7", "E7"]):
    add(3.0 + kk * 0.2, mallet(note_freq(nm), 0.8, 0.0, 6), 0.05)
notes = ["C5", "D5", "E5", "F5", "G5"]
for i, lt in enumerate(A.LIGHT_T):
    add(lt, bell(note_freq(notes[i].replace("5", "6"))), 0.16)
    add(lt + 0.1, piano(note_freq(notes[i]), 1.8), 0.24)
    for j in range(3):
        add(lt + 0.05 + j * 0.07, mallet(note_freq(["C7", "E7", "G7"][j]), 0.5, 0, 8), 0.04)
# counting cue during the pause
for i in range(5):
    add(A.PAUSE[0] + i * 0.7 + 0.05, bell(note_freq(notes[i]), 1.2), 0.13)
for kk, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(A.PAUSE[1] + kk * 0.08, mallet(note_freq(nm), 0.9, 0.1, 5), 0.09)
# constellation lines: rising glissando, then W chord
add(A.LINES_T[0], glide(400, 1200, A.LINES_T[1] - A.LINES_T[0]), 0.04)
for i, nm in enumerate(["C5", "E5", "G5", "C6", "E6"]):
    add(A.LINES_T[0] + i * 0.85, bell(note_freq(nm), 1.6), 0.10)
for nm in ("C5", "E5", "G5", "C6"):
    add(A.LINES_T[1], bell(note_freq(nm), 3.0), 0.10)
add(A.LINES_T[1], boing(300, 420, 0.2), 0.07)
# lullaby (bells), slow
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "E5", "D5", "D5", "C5"]
t = A.SLEEP0 - 1.0
for nm in lull:
    add(t, bell(note_freq(nm), 2.4), 0.08)
    t += 0.7
add(A.SLEEP0, glide(520, 260, 1.1), 0.07)
add(A.SLEEP0 + 3.0, glide(1400, 700, 0.8), 0.03)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(41.0 + kk * 0.5, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.14)
cr = np.sin(2 * np.pi * 4400 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0.6) * (np.sin(2 * np.pi * 0.9 * tt) > 0)
out += cr * 0.006
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio9.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
