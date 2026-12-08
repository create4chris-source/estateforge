"""Relighting: turns one daytime photo into sunset or night."""
import math, subprocess

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

SR = 48000

# ------------------------------------------------------------ small tools
smooth = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
ease = lambda u: .5 - .5 * math.cos(math.pi * min(max(u, 0), 1))
out_ = lambda u: 1 - (1 - min(max(u, 0), 1)) ** 3
def run(*a, **k): return subprocess.run([str(x) for x in a], check=True, **k)
def load_audio(p, sr=SR): return np.frombuffer(run("ffmpeg", "-v", "error", "-i", p, "-ac", 1, "-ar", sr, "-f", "f32le", "-", capture_output=True).stdout, np.float32).copy()
def up(a, h, w):
    z = nd.zoom(a, (h / a.shape[0], w / a.shape[1]) + (1,) * (a.ndim - 2), order=3 if a.ndim == 2 else 1)
    return np.pad(z, ((0, max(0, h - z.shape[0])), (0, max(0, w - z.shape[1]))) + ((0, 0),) * (a.ndim - 2), mode="edge")[:h, :w]


# ------------------------------------------------------------ relighting (once per photo)
def sky_mask(img, thr, keep=None):
    """Where a pale daytime sky is, including the pieces between wires, cranes and branches."""
    lo = img.min(2)
    if keep:                                                              # outlines that are never sky, for white houses under a white sky
        k = Image.new("L", lo.shape[::-1]); [ImageDraw.Draw(k).polygon(p, fill=255) for p in keep]; k = np.asarray(k) > 0; lo = np.where(k, 0, lo)
    lab, n = nd.label(lo > thr[0]); ids = np.arange(1, n + 1); top = np.unique(lab[:40])
    if not n: return np.zeros(lo.shape + (1,), np.float32)
    size, lum, sd = nd.sum_labels(lo > 0, lab, ids), nd.mean(lo, lab, ids), nd.standard_deviation(lo, lab, ids); low = np.array([o[0].stop for o in nd.find_objects(lab)])
    ok = np.r_[False, (size > 60) & (lum > thr[0] + 22) & (sd < 16) & (low < .53 * len(lo))]; ok[top[top > 0]] = True
    return nd.gaussian_filter(np.where(nd.binary_dilation(ok[lab], iterations=2), smooth(lo, *thr), 0).astype(np.float32), 1)[..., None]

def relight(img, sky, g, horizon):
    h, w = img.shape[:2]; x = img / 255; ground = x ** g["gamma"] * g["gain"] * np.array(g["tint"], np.float32)
    if sky is not None and "sky" in g:
        a, b = (rgb(c) / 255 for c in g["sky"]); grad = a + (b - a) * np.clip(np.linspace(0, 1, h, dtype=np.float32)[:, None, None] / horizon, 0, 1) ** 1.3
        ground = ground * (1 - sky) + grad * (.55 + .45 * x.mean(2, keepdims=True)) * sky
    x = ground; l = x.mean(2, keepdims=True); x = x * (1 - g["contrast"]) + g["contrast"] * smooth(x, 0, 1)
    x = x + (1 - smooth(l, 0, .5)) * np.array(g.get("shadow", (0, 0, 0))) + smooth(l, .45, 1) * np.array(g.get("high", (0, 0, 0)))
    s = nd.gaussian_filter(np.clip(x[::8, ::8] - .55, 0, 1), (9, 9, 0)); x = x + np.stack([up(s[..., i], h, w) for i in range(3)], 2) * g["bloom"] * np.array([1, .8, .55])
    return (np.clip(x, 0, 1) * 255).astype(np.float32)

def light_up(img, raw, windows, lamps, mirror=None, dim=None):
    """Switch a house on at night. windows = (x0, y0, x1, y1). lamps = (x, y, reach, strength): they light the real wall around them.
    mirror = row where water or wet ground starts, so the lights reflect in it. dim = (row, gain) darkens pale ground or water."""
    h, w = img.shape[:2]; x = raw / 255; lum = x.mean(2, keepdims=True); warm = np.array([1, .62, .27], np.float32); E = np.zeros_like(img); v, u = np.mgrid[:h, :w].astype(np.float32)
    if dim: img = img * (1 - (1 - dim[1]) * smooth(v, dim[0] - 40, dim[0] + 160))[..., None]
    for x0, y0, x1, y1 in windows:
        s = (slice(y0, y1), slice(x0, x1)); e = np.clip(np.minimum(np.minimum(u[s] - x0, x1 - 1 - u[s]), np.minimum(v[s] - y0, y1 - 1 - v[s])) / 4, 0, 1)[..., None]; E[s] += e * warm * (70 + 190 * lum[s]) * (.75 + .25 * (v[s] - y0)[..., None] / (y1 - y0))
    g = np.zeros((h, w), np.float32)
    for a, b, r, k in lamps: s = (slice(max(int(b - 3 * r), 0), int(b + 3 * r)), slice(max(int(a - 3 * r), 0), int(a + 3 * r))); d = ((u[s] - a) ** 2 + (v[s] - b) ** 2) / r ** 2; g[s] += k * np.exp(-d) + .9 * k * np.exp(-d * (r / 11) ** 2)
    E += x * g[..., None] * warm * 215
    s = nd.gaussian_filter(E[::8, ::8], (6, 6, 0)); E += np.stack([up(s[..., i], h, w) for i in range(3)], 2) * .35
    if mirror:
        n = min(h - mirror, mirror); R = nd.gaussian_filter(E[mirror - n:mirror][::-1][::4, ::4], (9, 1.2, 0)); R = np.stack([up(R[..., i], n, w) for i in range(3)], 2); E[mirror:mirror + n] += R * .55 * np.linspace(1, .3, n)[:, None, None]
    return np.clip(img + E, 0, 255).astype(np.float32)

def light_window(img, src, box, at, scale, glow):
    """Copy a lit window from one photo onto the same window in another, with light spilling out."""
    x0, y0, x1, y1 = box; p = Image.fromarray(src[y0:y1, x0:x1].astype(np.uint8)); p = np.asarray(p.resize((round((x1 - x0) * scale), round((y1 - y0) * scale)), Image.LANCZOS), np.float32)
    ph, pw = p.shape[:2]; X, Y = round(at[0] - pw / 2), round(at[1] - ph / 2); e = np.minimum.outer(np.minimum(np.arange(ph), np.arange(ph)[::-1]), np.minimum(np.arange(pw), np.arange(pw)[::-1]))
    a = np.clip(e / 5, 0, 1)[..., None]; img[Y:Y + ph, X:X + pw] = img[Y:Y + ph, X:X + pw] * (1 - a) + p * 1.08 * a
    v, u = np.ogrid[:img.shape[0], :img.shape[1]]; d = ((u - at[0]) ** 2 + (v - at[1]) ** 2) / (230 * scale) ** 2
    return np.clip(img + (np.exp(-d) * 62 * glow)[..., None] * np.array([1, .58, .2], np.float32), 0, 255).astype(np.float32)
