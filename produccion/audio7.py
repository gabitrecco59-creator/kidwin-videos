"""Pista del episodio 7 (sin narración): juego, rutina de la noche y canción de cuna."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, SR
import anim7 as A

DUR = A.DUR
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(31)
tt = np.arange(N) / SR


def add(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def musicbox(freq, dur=2.0):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-2.2 * t) * np.minimum(1, t / 0.002)
    return (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-6 * t)) * env


def noise_burst(dur, lo=8, hi=60):
    n = int(SR * dur)
    s = rng.standard_normal(n)
    s = np.convolve(s, np.ones(lo) / lo, mode="same") - np.convolve(s, np.ones(hi) / hi, mode="same")
    return s * np.sin(np.pi * np.arange(n) / n)


for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.28)
# playful, bouncy start (Wini doesn't want to sleep)
play = ["C5", "E5", "G5", "C6", "G5", "E5", "D5", "G5", "B5", "D6", "B5", "G5"]
t = 3.4
k = 0
while t < 9.0:
    add(t, mallet(note_freq(play[k % len(play)]), 0.6, 0.2, 5), 0.10)
    t += 0.25
    k += 1
x = 4.0
while x < 9.0:
    add(x, boing(260, 360, 0.15), 0.06)
    x += 0.39
# Chispa arrives
for kk, nm in enumerate(["G6", "A6", "C7", "E7"]):
    add(9.4 + kk * 0.2, mallet(note_freq(nm), 0.8, 0.0, 6), 0.06)
# calm routine theme (slower), pausing under the effects
theme = ["E5", "G5", "C6", "G5", "A5", "G5", "E5", "D5"]
t, k = 11.5, 0
while t < 33.5:
    add(t, musicbox(note_freq(theme[k % 8]), 1.6), 0.07)
    if k % 4 == 0:
        add(t, piano(note_freq(["C3", "A2", "F2", "G2"][(k // 4) % 4]), 3.0), 0.06)
    t += 0.62
    k += 1
# card chimes (each step lights up and gets its tick)
for i, (on, done) in enumerate(zip(A.CARD_ON, A.TICK_T)):
    add(on, mallet(note_freq(["C6", "D6", "E6", "G6"][i]), 1.2, 0.05, 3), 0.10)
    add(done, mallet(note_freq("C6"), 0.8, 0.1, 5), 0.10)
    add(done + 0.1, mallet(note_freq("G6"), 0.8, 0.1, 5), 0.10)
# tap water + brushing
add(12.8, noise_burst(0.8, 4, 30), 0.06)
add(16.8, noise_burst(0.6, 4, 30), 0.06)
for kk in range(28):
    add(13.3 + kk * 0.135, noise_burst(0.11, 3, 12), 0.05)
# pajama twirl
add(18.6, glide(400, 1200, 1.2), 0.05)
for kk, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(19.4 + kk * 0.08, mallet(note_freq(nm), 0.9, 0.1, 5), 0.09)
add(22.0, glide(520, 300, 0.9), 0.05)  # little yawn
# jump into bed
add(24.0, boing(250, 400, 0.3), 0.08)
add(25.2, boing(200, 150, 0.25), 0.06)
# page flips + story bubble chimes
for tf in (27.9, 29.9):
    add(tf, noise_burst(0.25, 6, 40), 0.06)
for tb, nm in ((26.0, "E6"), (28.1, "G6"), (30.1, "C7")):
    add(tb, mallet(note_freq(nm), 1.2, 0.05, 3), 0.06)
# lights off click
add(A.LIGHTS_OFF, mallet(note_freq("C4"), 0.15, 0.6, 30), 0.12)
add(34.6, glide(520, 260, 1.1), 0.07)
# lullaby (music box), slow
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "E5", "D5", "D5", "D5", "E5", "G5", "G5"]
t = 34.8
for nm in lull:
    add(t, musicbox(note_freq(nm), 2.4), 0.09)
    t += 0.7
add(38.6, glide(1400, 700, 0.8), 0.03)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(44.0 + kk * 0.55, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.16)
# crickets from outside after lights off
cr_env = np.clip((tt - A.LIGHTS_OFF) / 2, 0, 1) * np.clip((DUR - 1.5 - tt) / 2, 0, 1)
out += np.sin(2 * np.pi * 4400 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0.6) * (np.sin(2 * np.pi * 0.9 * tt) > 0) * 0.008 * cr_env
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio7.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
