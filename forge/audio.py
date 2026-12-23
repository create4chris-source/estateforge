"""Everything you hear besides the voice. The score is written fresh for every episode from its seed, so no two episodes share
a track and there is no music licence to worry about. A licensed file can replace it (music.file + music.licence)."""
import json, math, random, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage as nd
from scipy.signal import butter, fftconvolve, sosfilt

from .voice import SR, load

SFX = Path(__file__).resolve().parent / "sfx"
db = lambda x: 10 ** (x / 20)
rms = lambda x: float(np.sqrt(np.mean(x ** 2) + 1e-12))
tt = lambda s: np.arange(int(s * SR)) / SR
def filt(x, kind, f, n=2): return sosfilt(butter(n, f, kind, fs=SR, output="sos"), x)
def soft(x, s):
    """Gaussian-like smoothing that stays fast at long lengths."""
    for _ in range(3): x = nd.uniform_filter1d(x, int(s * 2) | 1)
    return x
def peak(x): return x / max(np.abs(x).max(), 1e-9)


class Synth:
    def __init__(self, seed): self.r = np.random.default_rng(seed)
    def noise(self, s): return self.r.standard_normal(int(s * SR))
    def band(self, s, lo, hi): return peak(filt(self.noise(s), "bandpass", (lo, hi)))
    def door(self): t = tt(1.0); c = filt(self.noise(1.0) * np.exp(-t * 60), "bandpass", (300, 2600)); f = 170 + 60 * np.sin(2 * np.pi * 1.3 * t) + 25 * np.sin(2 * np.pi * 7 * t); q = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * filt(self.noise(1.0), "lowpass", 30) * 3 * np.sin(np.pi * np.clip((t - .08) / .8, 0, 1)); return peak(peak(c) + .22 * peak(q))
    def gate(self): t = tt(1.7); f = 82 + 20 * np.sin(2 * np.pi * .7 * t) + 6 * np.sin(2 * np.pi * 3.3 * t); x = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 19 * t)) * np.sin(np.pi * t / 1.7) ** 1.4 * .4; k = sum(np.sin(2 * np.pi * h * t) * np.exp(-t * d) for h, d in ((210, 12), (577, 18), (1130, 28))); return peak(x + .6 * k + .25 * self.band(1.7, 60, 700) * np.sin(np.pi * t / 1.7))
    def flap(self): t = tt(.05); return peak(filt(self.noise(.05), "bandpass", (900, 5200)) * np.exp(-t * 120) + .5 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 90))
    def print(self): t = tt(.24); return peak(filt(self.noise(.24), "bandpass", (1200, 6500)) * (np.sin(2 * np.pi * 62 * t) > 0) * np.minimum(1, (.24 - t) / .03))
    def rumble(self): t = tt(1.7); return peak(self.band(1.7, 28, 160) * np.sin(np.pi * t / 1.7) ** .8 + .35 * self.band(1.7, 200, 1500) * np.sin(np.pi * t / 1.7) ** 2)
    def fire(self): t = tt(1.5); c = np.zeros(len(t)); [c.__setitem__(slice(i, i + 200), self.r.normal(0, 1, 200) * np.linspace(1, 0, 200)) for i in self.r.integers(0, len(t) - 300, 70)]; return peak((peak(self.band(1.5, 60, 900)) * .7 + .5 * filt(c, "highpass", 900)) * np.sin(np.pi * t / 1.5) ** .7)
    def fall(self): t = tt(.42); return peak(np.sin(2 * np.pi * np.cumsum(760 * np.exp(-t * 5) + 70) / SR) * np.minimum(t / .02, 1) * (1 - t / .42) ** .5)
    def boom(self): t = tt(1.0); return peak(np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 26)) / SR) * np.exp(-t * 5.5) + .25 * self.band(1.0, 80, 900) * np.exp(-t * 26))
    def car(self): t = tt(1.7); return peak(self.band(1.7, 70, 1500) * np.exp(-((t - .8) / .34) ** 2))
    def air(self): t = tt(1.2); return peak(self.band(1.2, 250, 3000) * np.sin(np.pi * t / 1.2) ** 2)
    def hum(self): t = tt(.7); return peak(sum(np.sin(2 * np.pi * 50 * k * t) / k for k in (1, 2, 3, 5)) * np.sin(np.pi * t / .7))
    # ---- room tones
    def bed(self, kind, s):
        n = self.noise; t = tt(s); lfo = lambda h, d: 1 - d + d * (.5 + .5 * np.sin(2 * np.pi * h * t + self.r.uniform(0, 6))); x = filt(n(s), "bandpass", dict(site=(60, 900), city=(80, 1400), wind=(90, 700), village=(300, 5000), street=(120, 2600))[kind]) * lfo(.21, .5); x = peak(x) * .5
        def bits(rate, make, g):
            for a in np.arange(self.r.uniform(.1, 1), s - .5, rate): y = make(); i = int((a + self.r.uniform(0, rate * .6)) * SR); y = y[:max(len(x) - i, 0)]; x[i:i + len(y)] += y * g * self.r.uniform(.5, 1)
        chirp = lambda: (lambda q, f: np.sin(2 * np.pi * (f * q + 2600 * q * q)) * np.hanning(len(q)))(tt(.13), self.r.uniform(2500, 4200)); knock = lambda: (lambda q: filt(self.noise(.12), "bandpass", (500, 2400)) * np.exp(-q * 45))(tt(.12)); horn = lambda: (lambda q: (np.sin(2 * np.pi * 415 * q) + np.sin(2 * np.pi * 520 * q)) * np.hanning(len(q)) * .5)(tt(.28)); cricket = lambda: (lambda q: np.sin(2 * np.pi * 4300 * q) * (np.sin(2 * np.pi * 28 * q) > 0) * np.hanning(len(q)))(tt(.5))
        dict(site=lambda: bits(.8, knock, .35), city=lambda: bits(2.6, horn, .10), wind=lambda: None, village=lambda: (bits(.9, chirp, .16), bits(1.1, cricket, .07)), street=lambda: (bits(2.2, horn, .16), bits(1.4, chirp, .08)))[kind](); return x


SCALES = dict(minor=(0, 2, 3, 5, 7, 8, 10), major=(0, 2, 4, 5, 7, 9, 11), phrygian=(0, 1, 3, 5, 7, 8, 10), dorian=(0, 2, 3, 5, 7, 9, 10), penta=(0, 2, 4, 7, 9))
PROG = dict(minor=[(0, 5, 2, 6), (0, 3, 5, 4), (0, 6, 5, 4)], major=[(0, 4, 5, 3), (0, 3, 4, 4), (5, 3, 0, 4)], phrygian=[(0, 1, 0, 6), (0, 0, 1, 1)], dorian=[(0, 3, 0, 6), (0, 6, 3, 3)], penta=[(0, 3, 1, 4), (0, 2, 3, 1)])

def tone(kind, f, s):
    t = tt(s); a = np.minimum(t / .004, 1); H_ = lambda P: sum(g * np.sin(2 * np.pi * f * n * t) * np.exp(-t * d) for n, g, d in P) * a
    if kind == "pluck": return H_([(1, 1, 6), (2, .5, 8), (3, .34, 11), (4, .18, 14), (5, .1, 18)])
    if kind == "marimba": return H_([(1, 1, 9), (3.93, .32, 22), (9.2, .10, 40)])
    if kind == "piano": return H_([(1, 1, 1.7), (2.001, .45, 2.6), (3.004, .2, 3.6), (4.01, .1, 5), (5.02, .05, 7)])
    if kind == "kalimba": return H_([(1, 1, 5), (2, .12, 7), (5.4, .20, 20), (6.3, .08, 26)])
    if kind == "keys": return np.tanh(1.4 * H_([(1, 1, 2.4), (2, .22, 4), (14, .05, 22)]))
    if kind == "sub": return np.tanh(1.6 * np.sin(2 * np.pi * f * t)) * np.minimum(t / .01, 1) * np.minimum((s - t) / .05, 1).clip(0) * np.exp(-t * 1.6)
    return sum(np.sin(2 * np.pi * f * d * t + p) for d, p in ((1, 0), (1.004, 1), (.5, 2), (1.5, .6))) * np.sin(np.pi * t / s) ** .7 * .4        # drone

def score(cfg, seed, total, hits, lift):
    """hits = times the music should mark (beat starts). lift = when the reveal comes and the arrangement opens up."""
    r = random.Random(seed); y = Synth(seed); bpm = r.uniform(*cfg["bpm"]); q = 60 / bpm; root = r.choice([45, 46, 47, 48, 50, 43]); S = SCALES[cfg["scale"]]; P = r.choice(PROG[cfg["scale"]]); n = int((total + 3) * SR); L, D, B = np.zeros(n), np.zeros(n), np.zeros(n); hz = lambda d, o=0: 440 * 2 ** ((root + S[d % len(S)] + 12 * (d // len(S)) + 12 * o - 69) / 12); motif = [r.choice([0, 2, 4, 1, 3, 5, None]) for _ in range(8)]; motif[0] = 0
    def put(b, t, x, g):
        i = int(t * SR); x = x[:max(n - i, 0)]; b[i:i + len(x)] += x * g
    kick = lambda: y.boom()[:int(.3 * SR)] * np.linspace(1, 0, int(.3 * SR)); snap = lambda: filt(y.noise(.14), "bandpass", (1100, 6000)) * np.exp(-tt(.14) * 34); hat = lambda: filt(y.noise(.05), "highpass", 7000) * np.exp(-tt(.05) * 90); log = lambda: np.sin(2 * np.pi * np.cumsum(62 + 80 * np.exp(-tt(.4) * 14)) / SR) * np.exp(-tt(.4) * 6); steps = int((total + 2) / (q / 2))
    for i in range(steps):
        t = i * q / 2 + (.018 if i % 2 else 0); bar, s = divmod(i, 8); d = P[bar % len(P)]; open_ = t >= lift; early = t < 2 * q
        if t >= total + .5: break
        if cfg["lead"] == "piano":
            if s in (0, 3, 6) or (open_ and s % 2 == 0): put(L, t, tone("piano", hz(d + (0, 2, 4, 6)[s // 2], 1), 2.6), .5)
        elif motif[s] is not None and (not early or s % 2 == 0): put(L, t, tone(cfg["lead"], hz(d + motif[(s + bar // 2) % 8 if motif[(s + bar // 2) % 8] is not None else 0] if motif[(s + bar // 2) % 8] is not None else d, 1 + (open_ and s % 4 == 2)), .9), .42 + .10 * (s == 0))
        b = cfg["bass"]
        if b == "pulse" and s % 2 == 0: put(B, t, tone("sub", hz(d, -1), q * .8), .5)
        if b == "walk" and s in (0, 3, 4, 7): put(B, t, tone("sub", hz(d + (4 if s in (4, 7) else 0), -1), q * .7), .5)
        if b == "log" and s in (0, 3, 5, 6): put(B, t, log(), .55); s in (0, 5) and put(B, t, tone("sub", hz(d, -1), q * .5), .28)
        if b == "drone" and s == 0: put(B, t, tone("drone", hz(d, 0), q * 4.4), .5)
        k = cfg["drums"]
        if k == "heart" and s in (0, 1, 4, 5): put(D, t - (.12 if s % 2 else 0), kick(), .62 if s % 2 == 0 else .34)
        if k == "march": s in (0, 4) and put(D, t, kick(), .55); s in (2, 6) and put(D, t, snap(), .24); open_ and put(D, t, hat(), .12)
        if k == "light": s in (0, 5) and put(D, t, kick(), .42); s in (2, 6) and put(D, t, snap(), .16); put(D, t, hat(), .08)
        if k == "afro": s in (0, 3, 6) and put(D, t, kick(), .46); s in (2, 5, 7) and put(D, t, snap(), .17); put(D, t, hat(), .07 + .07 * (s % 3 == 1)); open_ and put(D, t + q / 4, hat(), .07)
        if k == "shaker": s in (0, 5) and put(D, t, kick(), .40); s == 4 and put(D, t, snap(), .20); put(D, t, hat(), .10); put(D, t + q / 4, hat(), .06)
    ir = y.noise(1.8) * np.exp(-tt(1.8) * 3.6); wet = fftconvolve(L, filt(ir, "bandpass", (250, 5000)))[:n]; L = peak(L) + .28 * peak(wet); m = int(round(total * SR)); mono = (peak(B) * .55 + peak(D) * .55); d = int(.011 * SR); return np.stack([(L + mono)[:m], (np.concatenate([np.zeros(d), L[:-d]]) * .9 + mono)[:m]], 1)


def mix(film, out):
    ep, T, root = film.ep, film.T, film.root; total = film.total; n = int(round(total * SR)); y = Synth(T["seed"] + 100); vo = load(root / "voice/vo.wav")[:n]; vo = np.pad(vo, (0, n - len(vo))); act = np.abs(vo) > .02; V = rms(vo[act]); vo = vo * (db(-17) / V); V = db(-17); env = np.clip(soft(np.abs(vo), 3600) / (V * .5), 0, 1)
    mu = ep.get("music", {}); reveal = next((film.span(b["id"])[0] for b in ep["beats"] if b.get("reveal")), total * .6)
    if mu.get("file"):
        if not mu.get("licence"): sys.exit("music.file needs music.licence: where the commercial licence comes from")
        x = load(root / mu["file"])[:n]; M = np.stack([np.pad(x, (0, n - len(x)))] * 2, 1)
    else: M = score(T["score"], T["seed"] * 31 + 7, total, [], reveal)
    M = M / rms(M) * V * db(mu.get("db", -13)); M = M * (1 - .55 * env)[:, None]; quiet = [film.time(b["id"], b["hush"]) for b in ep["beats"] if "hush" in b]
    for h in quiet: a, b = int(max(h - .10, 0) * SR), int((h + .55) * SR); w = np.ones(n); w[a:b] = .06; M *= soft(w, 1400)[:, None]         # music drops out just before the reveal
    k = int(.32 * SR); g = min(max(V * db(-8) / max(rms(M[-k:]), 1e-6), 1), 4); w = np.ones(n); w[-k:] = np.linspace(1, g, k); M *= w[:, None]      # the music carries the last moment over the seam, so the loop has no hole
    F = np.zeros((n, 2)); cache = {}
    def place(t, name, g, pan=0.):
        if name not in cache: f = SFX / f"{name}.wav"; x = load(f) if f.exists() else getattr(y, name)(); k = int(.02 * SR); loud = max(rms(x[i:i + k * 5]) for i in range(0, max(len(x) - k * 5, 1), k * 2)); cache[name] = x / max(loud, 1e-6)
        x = cache[name]; i = int(max(t, 0) * SR); x = x[:max(n - i, 0)]; e = float(env[min(i, n - 1)]); a = V * db(-g) * (1 - .30 * e); F[i:i + len(x), 0] += x * a * (1 - max(pan, 0)); F[i:i + len(x), 1] += x * a * (1 + min(pan, 0))
    for i, (t, name, g) in enumerate(film.sfx + [(film.time(b["id"], q["at"]), q["name"], q.get("db", 10)) for b in ep["beats"] for q in b.get("sfx", [])]):
        if t < total - .05: place(t, name, g, .25 * math.sin(i * 2.4))
    bed = y.bed(ep.get("bed", T["bed"]), total + .1)[:n]; bed = bed / rms(bed) * V * db(-27); x = np.stack([vo, vo], 1) + M + F + np.stack([bed, np.roll(bed, 700)], 1); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; pk = np.abs(x).max(); x = np.tanh(x / max(pk, 1) * 1.05) * .9; sf.write(out, x, SR, subtype="FLOAT"); return dict(voice_over_music=round(20 * math.log10(V / rms(M[act])), 1), events=len(film.sfx))
