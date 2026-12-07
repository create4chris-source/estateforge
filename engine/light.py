"""Relighting: turns one daytime photo into sunset or night."""
import math, subprocess

import numpy as np
from PIL import Image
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
def sky_mask(img, thr):
    """Where a pale daytime sky is, including the pieces between wires, cranes and branches."""
    lo = img.min(2); lab, n = nd.label(lo > thr[0]); ids = np.arange(1, n + 1); top = np.unique(lab[:40])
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

def light_window(img, src, box, at, scale, glow):
    """Copy a lit window from one photo onto the same window in another, with light spilling out."""
    x0, y0, x1, y1 = box; p = Image.fromarray(src[y0:y1, x0:x1].astype(np.uint8)); p = np.asarray(p.resize((round((x1 - x0) * scale), round((y1 - y0) * scale)), Image.LANCZOS), np.float32)
    ph, pw = p.shape[:2]; X, Y = round(at[0] - pw / 2), round(at[1] - ph / 2); e = np.minimum.outer(np.minimum(np.arange(ph), np.arange(ph)[::-1]), np.minimum(np.arange(pw), np.arange(pw)[::-1]))
    a = np.clip(e / 5, 0, 1)[..., None]; img[Y:Y + ph, X:X + pw] = img[Y:Y + ph, X:X + pw] * (1 - a) + p * 1.08 * a
    v, u = np.ogrid[:img.shape[0], :img.shape[1]]; d = ((u - at[0]) ** 2 + (v - at[1]) ** 2) / (230 * scale) ** 2
    return np.clip(img + (np.exp(-d) * 62 * glow)[..., None] * np.array([1, .58, .2], np.float32), 0, 255).astype(np.float32)
