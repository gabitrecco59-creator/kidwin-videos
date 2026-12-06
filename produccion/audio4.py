"""Pista del episodio 4 (sin narración): el arroyo, las piedras que suenan y Chispa."""
import numpy as np
from scipy.io import wavfile
from audio import note_freq, mallet, piano, boing, glide, chirp_bird, SR
from anim4 import WP, CHISPA_HITS, DUR, NIGHT0

N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(9)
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


STONE_NOTES = ["C5", "D5", "E5", "F5", "G5"]
# stream: bubbling filtered noise + random blips
noise = rng.standard_normal(N)
k = np.exp(-np.arange(30) / 6.0); k /= k.sum()
water = np.convolve(noise, k, mode="same")
water = water - np.convolve(water, np.ones(200) / 200, mode="same")
out += water * 0.06
for _ in range(120):
    tb = rng.uniform(1, DUR - 2)
    f0 = rng.uniform(500, 1100)
    add(tb, glide(f0, f0 * 1.6, 0.06), 0.02)
# intro music (kalimba) before the stones take over
for kk, nm in enumerate(["C5", "E5", "G5", "E5", "D5", "G5", "C6", "G5"]):
    add(1.2 + kk * 0.6, mallet(note_freq(nm), 1.0, 0.12, 3.5), 0.06)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(0.5 + kk * 0.28, mallet(note_freq(nm), 1.4, 0.3, 3), 0.28)
# walking in
x = 0.3
while x < 6.5:
    add(x, boing(240, 180, 0.16), 0.05)
    x += 0.45
for tb in (2.0, 2.2, 5.5, 12.0, 19.0, 19.2):
    add(tb, chirp_bird(), 0.04)
# Wini's hops: small spring sound at take-off, the stone note at landing
for tl, xx, yy, si, d in WP:
    if si is not None:
        add(tl - d, boing(300, 360, 0.12), 0.04)
        add(tl, marimba(note_freq(STONE_NOTES[si])), 0.32)
        add(tl + 0.02, glide(700, 300, 0.12), 0.03)  # splash-ish
# surprise chime at the first note
add(9.25, mallet(note_freq("E6"), 1.4, 0.4, 2.5), 0.10)
# celebration at the far stone
for kk, nm in enumerate(["C6", "E6", "G6", "C7"]):
    add(16.5 + kk * 0.12, mallet(note_freq(nm), 0.9, 0.1, 5), 0.08)
# Chispa arrives (bells) and proposes C-E-G an octave higher
for kk, nm in enumerate(["G6", "A6", "C7"]):
    add(24.6 + kk * 0.25, mallet(note_freq(nm), 0.8, 0.0, 6), 0.05)
for tl, si in CHISPA_HITS:
    add(tl, mallet(note_freq(STONE_NOTES[si].replace("5", "6")), 1.4, 0.05, 3), 0.22)
# success after Wini repeats it
for kk, nm in enumerate(["C6", "E6", "G6", "C7", "E7"]):
    add(33.8 + kk * 0.09, mallet(note_freq(nm), 0.9, 0.1, 5), 0.09)
add(33.9, boing(300, 420, 0.2), 0.08)
# quiet listening: crickets from dusk
cr_env = np.clip((tt - 34.5) / 2, 0, 1) * np.clip((DUR - 1.5 - tt) / 2, 0, 1)
carrier = np.sin(2 * np.pi * 4400 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0.6) * (np.sin(2 * np.pi * 0.9 * tt) > 0)
out += carrier * 0.012 * cr_env
# lullaby
lull = ["E5", "D5", "C5", "D5", "E5", "E5", "D5", "C5", "G4", "C5"]
t = NIGHT0 + 0.5
for nm in lull:
    add(t, piano(note_freq(nm), 2.2), 0.09)
    t += 0.62
add(39.9, glide(520, 260, 1.1), 0.07)
add(41.7, glide(1400, 700, 0.8), 0.035)
for kk, nm in enumerate(["G5", "E5", "A5", "G5"]):
    add(42.4 + kk * 0.55, mallet(note_freq(nm), 2.0, 0.2, 2.2), 0.20)
out *= np.minimum(1, tt / 0.5) * np.clip((DUR - 0.2 - tt) / 1.6, 0, 1)
out = out / np.max(np.abs(out)) * 0.85
wavfile.write("audio4.wav", SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print("ok")
