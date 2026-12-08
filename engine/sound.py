"""Ambience, effects and score. Everything except the SFX files is synthesised here, so it needs no licence."""
import math, os, sys
from pathlib import Path

import numpy as np, soundfile as sf
from scipy import ndimage as nd

from light import SR, load_audio

SFX = Path(os.environ.get("ESTATE_SFX", Path.home() / "video-studio/assets/sfx"))
rng = np.random.default_rng(11)

def put(b, t, x, g):
    i = int(max(t, 0) * SR); x = x[:max(len(b) - i, 0)]; b[i:i + len(x)] += x * g
def band(n, lo, hi):
    q = np.fft.rfftfreq(n, 1 / SR); x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * (q > lo) * (q < hi) / np.maximum(q, 60) ** .5, n); return x / np.abs(x).max()
def swell(n, hz, lo):
    t = np.arange(n) / SR; return lo + (1 - lo) * (.5 + .5 * np.sin(2 * np.pi * hz * t + rng.uniform(0, 6)) * np.sin(2 * np.pi * hz * .37 * t))
def clank(f):
    t = np.arange(SR // 2) / SR; x = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) / (k + 1) for k, (r, d) in enumerate([(1, 14), (2.76, 20), (5.4, 30), (8.9, 45)])); x[:400] += rng.standard_normal(400) * np.linspace(.8, 0, 400); return x / np.abs(x).max()
def thunder():
    n = int(3.2 * SR); t = np.arange(n) / SR; x = band(n, 25, 170) * np.exp(-t * 1.1) * swell(n, 3, .4) + band(n, 100, 2400) * np.exp(-t * 7) * .45; return x / np.abs(x).max() * np.minimum(t / .02, 1)
def car():
    n = int(1.7 * SR); t = np.arange(n) / SR; x = band(n, 70, 1500) * np.exp(-((t - .8) / .34) ** 2); return x / np.abs(x).max()
def air():
    n = int(1.3 * SR); t = np.arange(n) / SR; x = band(n, 250, 3200) * np.sin(np.pi * t / 1.3) ** 2; return x / np.abs(x).max()
def gate():
    """Heavy iron gates: a latch, a low groan, a soft stop."""
    n = int(2.3 * SR); t = np.arange(n) / SR; f = 74 + 16 * np.sin(2 * np.pi * .6 * t) + 5 * np.sin(2 * np.pi * 3.1 * t); x = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * .22 * (.6 + .4 * np.sin(2 * np.pi * 17 * t)) * np.sin(np.pi * t / 2.3) ** 1.5 + band(n, 40, 420) * .5 * np.sin(np.pi * t / 2.3); put(x, 0, clank(210), .7); put(x, 1.8, clank(120), .5); return x / np.abs(x).max()
def tick():
    t = np.arange(int(.03 * SR)) / SR; return np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 240)

def ambience(kind, d):
    n = int(d * SR)
    if kind == "street":
        x = band(n, 150, 7000) * .5 * swell(n, .3, .7) + band(n, 40, 220) * .5; q = np.arange(int(.16 * SR)) / SR
        for a in np.arange(.3, d, 1.1): c = np.sin(2 * np.pi * (rng.uniform(2900, 3900) * q + 2600 * q * q)) * np.hanning(len(q)); put(x, a + rng.uniform(0, .5), c, .12)
    elif kind in ("room", "rainroom"):
        x = band(n, 60, 500) * .35 + (band(n, 250, 2200) * .35 if kind == "rainroom" else 0)
        for a in np.arange(.2, d, .5): put(x, a, tick(), .25)
    elif kind == "site":
        x = band(n, 35, 260) * .8 * swell(n, 5, .75) + band(n, 400, 5000) * .18
        for a in np.arange(.12, d, .42): put(x, a + rng.uniform(0, .05), clank(rng.choice([610, 640, 1180])), .42)
    elif kind == "rain": x = band(n, 500, 9000) * .8 * swell(n, .4, .8) + band(n, 60, 300) * .3
    elif kind == "water": x = band(n, 300, 4500) * .5 * swell(n, .8, .45) + band(n, 80, 400) * .3
    else: x = band(n, 90, 900) * .7 * swell(n, .35, .35) + band(n, 30, 110) * .4
    r = min(int(.12 * SR), n // 3); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r); return x

def note(m, kind="piano"):
    f, t = 440 * 2 ** ((m - 69) / 12), np.arange((4 if kind != "pluck" else 1) * SR) / SR
    if kind == "low": return np.sin(2 * np.pi * f * t) * np.minimum(t / .25, 1) * np.exp(-t * .5)
    if kind == "thump": return np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 28)) / 4)) * np.exp(-t * 9) * np.minimum(t / .004, 1)
    P = [(1, 1, 1.5), (2, .42, 2.4), (3, .16, 3.4), (4, .07, 5)] if kind == "piano" else [(1, 1, 5), (2, .5, 7), (3, .25, 10)]
    return sum(g * np.sin(2 * np.pi * f * n * math.sqrt(1 + 4e-4 * n * n) * t) * np.exp(-t * k) for n, g, k in P) * np.minimum(t / .006, 1)

def score(T, beats, total):
    n = int((total + 3) * SR); x = np.zeros(n); B = beats + [total]
    for i, t in enumerate(B[:-1]):
        c = T["chords"][i % 4]; put(x, t, note(c[0], "low"), .7)
        for k, m in enumerate(c[1:]): put(x, t + k * T["spread"], note(m), .5)
        if T["pulse"] == "arp":
            for k, a in enumerate(np.arange(t + .7, B[i + 1] - .1, .21)): put(x, a, note(c[1 + (k * 3) % 4] + 12, "pluck"), .17)
    if T["pulse"] == "heart":
        for a in np.arange(0, total, .92): put(x, a, note(0, "thump"), .8); put(x, a + .23, note(0, "thump"), .45)
    r = nd.gaussian_filter1d(rng.standard_normal(int(2.4 * SR)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6), 5); m = n + len(r); wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(r, m), m)[:n]
    x = (x / np.abs(x).max() + .5 * wet / np.abs(wet).max())[:int(total * SR)]; k = int(.2 * SR); x[-k:] *= np.linspace(1, 0, k); return x / np.abs(x).max()

def mix(ep, T, cues, beats, root, total, out):
    """cues = [(time, name, gain)]. A name is an SFX file, or thunder, car, tick."""
    n = int(total * SR); vo = load_audio(root / "audio/vo_final.wav")[:n]; x = np.zeros(n); x[:len(vo)] = vo; duck = 1 - .5 * np.clip(nd.gaussian_filter1d(np.abs(x), 5200) / .03, 0, 1)
    if getattr(ep, "MUSIC_FILE", None):
        if not getattr(ep, "MUSIC_LICENCE", None): sys.exit("MUSIC_FILE needs MUSIC_LICENCE: where the commercial licence comes from")
        m = load_audio(root / ep.MUSIC_FILE)[:n]; m = np.pad(m, (0, n - len(m))) / np.abs(m).max()
    else: m = score(T, beats, total); m = np.pad(m, (0, max(0, n - len(m))))[:n]
    x += m * getattr(ep, "MUSIC", .2) * duck; fx = np.zeros(n); made = dict(thunder=thunder, car=car, air=air, tick=tick, gate=gate)
    for s in ep.SHOTS: put(fx, s["t0"] - .05, ambience(s["bed"], s["t1"] - s["t0"] + .15), s.get("vol", .13))
    for t, name, g in cues: put(fx, t, made[name]() if name in made else load_audio(SFX / f"{name}.mp3"), g)
    x += fx * (.35 + .65 * duck); sf.write(out, np.stack([x, x], 1) * .6, SR, subtype="FLOAT")
