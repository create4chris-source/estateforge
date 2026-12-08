"""Camera, weather, light and type that live inside the photo. Every effect is a pure function of time."""
import math
from pathlib import Path

import numpy as np
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

W, H = 1080, 1920
HERE = Path(__file__).resolve().parent
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R2 = (((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .60)) ** 2)[..., None]
NOSWAY = np.zeros((0, 5), np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def film(img, s, cx, cy, out, sway, t):
    """Bilinear camera. sway = boxes (x0, y0, x1, y1, pixels) of the photo that move in the wind."""
    h, w = out.shape[0], out.shape[1]; ih, iw, nc = img.shape
    for y in prange(h):
        v0 = cy + (y + .5 - h / 2) / s - .5
        for x in range(w):
            u, v = cx + (x + .5 - w / 2) / s - .5, v0
            for b in range(sway.shape[0]):
                p = (u - sway[b, 0]) / (sway[b, 2] - sway[b, 0]); q = (v - sway[b, 1]) / (sway[b, 3] - sway[b, 1])
                if 0 < p < 1 and 0 < q < 1: u += sway[b, 4] * 4 * q * (1 - q) * min(1., 5 * min(p, 1 - p)) * (math.sin(1.5 * t + v * .009 + u * .004) + .5 * math.sin(3.7 * t + u * .021))
            u = min(max(u, 0.), iw - 1.001); v = min(max(v, 0.), ih - 1.001); x0 = int(u); fx = u - x0; y0 = int(v); fy = v - y0
            for c in range(nc):
                a = img[y0, x0, c] + (img[y0, x0 + 1, c] - img[y0, x0, c]) * fx; d = img[y0 + 1, x0, c] + (img[y0 + 1, x0 + 1, c] - img[y0 + 1, x0, c]) * fx
                out[y, x, c] = a + (d - a) * fy

@njit(parallel=True, fastmath=True, cache=True)
def sprite(f, spr, cx, cy, sx, sy, hide, a, gloss, shade):
    """Paint an RGBA sprite centred on (cx, cy). hide = 1 where something stands in front of it. gloss = x of a light sweep."""
    h, w = spr.shape[0], spr.shape[1]; H, W = f.shape[0], f.shape[1]; asy = abs(sy)
    for y in prange(max(0, int(cy - h * asy / 2)), min(H, int(cy + h * asy / 2))):
        v = (y - cy) / sy + h / 2
        if v < 0 or v >= h - 1: continue
        y0 = int(v); fy = v - y0
        for x in range(max(0, int(cx - w * sx / 2)), min(W, int(cx + w * sx / 2))):
            u = (x - cx) / sx + w / 2
            if u < 0 or u >= w - 1: continue
            x0 = int(u); fx = u - x0; k00 = (1 - fx) * (1 - fy); k01 = fx * (1 - fy); k10 = (1 - fx) * fy; k11 = fx * fy
            al = (spr[y0, x0, 3] * k00 + spr[y0, x0 + 1, 3] * k01 + spr[y0 + 1, x0, 3] * k10 + spr[y0 + 1, x0 + 1, 3] * k11) * a * (1 - hide[y, x, 0])
            if al < .003: continue
            g = 150 * math.exp(-((x + .35 * y - gloss) / 70) ** 2)
            for c in range(3):
                col = (spr[y0, x0, c] * k00 + spr[y0, x0 + 1, c] * k01 + spr[y0 + 1, x0, c] * k10 + spr[y0 + 1, x0 + 1, c] * k11) * shade + g
                f[y, x, c] += (col - f[y, x, c]) * al

@njit(fastmath=True, cache=True)
def rain(f, D, t, amt, ground):
    """Two depths of rain, plus drops that hit the ground below row `ground`."""
    H, W = f.shape[0], f.shape[1]
    for i in range(D.shape[0]):
        near = D[i, 3]; v = 2100 + 1500 * near; n = int(34 + 90 * near); y = (D[i, 1] * 2300 + v * t) % 2300 - 200; x = (D[i, 0] * 1400 - .12 * (y + 200) + 137 * math.floor((D[i, 1] * 2300 + v * t) / 2300)) % 1300 - 100
        a = amt * (16 + 34 * near)
        for j in range(n):
            q = int(y + j); p = int(x - j * .12)
            if 0 <= q < H and 0 <= p < W - 1:
                k = a * math.sin(math.pi * j / n)
                for c in range(3): f[q, p, c] += k * (.9 + .1 * c); f[q, p + 1, c] += k * near * .6
    for i in range(D.shape[0] // 3):
        s = t * 2.6 + D[i, 2] * 9; ph = s % 1; e = math.floor(s); x = (D[i, 0] * 7919 + e * 313.7) % W; y = ground + (D[i, 1] * 6007 + e * 197.3) % max(H - ground, 1); r = (3 + 13 * ph) * (.5 + (y - ground) / 700)
        for j in range(22):
            q = int(y + math.sin(j * .2856) * r * .34); p = int(x + math.cos(j * .2856) * r)
            if 0 <= q < H and 0 <= p < W:
                for c in range(3): f[q, p, c] += amt * 42 * (1 - ph)

@njit(fastmath=True, cache=True)
def motes(f, D, t, amt, r, g, b):
    """Dust and pollen drifting through the light, some close to the lens and out of focus."""
    H, W = f.shape[0], f.shape[1]; col = (r, g, b)
    for i in range(D.shape[0]):
        z = D[i, 3]; x = (D[i, 0] * 1300 + t * (14 + 60 * z) + 40 * math.sin(t * .7 + i)) % 1300 - 110; y = (D[i, 1] * 2100 - t * (10 + 34 * z) + 30 * math.sin(t * .9 + i * 2)) % 2100 - 90; R = 1.6 + 17 * z ** 5
        a = amt * (.35 + .65 * math.sin(t * 1.7 + i) ** 2) * (90 if R < 5 else 24)
        for q in range(max(0, int(y - R - 1)), min(H, int(y + R + 2))):
            for p in range(max(0, int(x - R - 1)), min(W, int(x + R + 2))):
                k = min(1., max(0., R + .5 - math.sqrt((q - y) ** 2 + (p - x) ** 2))) * a
                for c in range(3): f[q, p, c] += k * col[c]

@njit(parallel=True, fastmath=True, cache=True)
def zoomblur(src, out, k, n):
    """Blur out from the centre, for push-through transitions."""
    H, W = src.shape[0], src.shape[1]
    for y in prange(H):
        for x in range(W):
            for c in range(3):
                a = 0.
                for j in range(n): s = 1 - k * j / n; a += src[int(H / 2 + (y - H / 2) * s), int(W / 2 + (x - W / 2) * s), c]
                out[y, x, c] = a / n


DROPS = np.random.default_rng(4).random((520, 4)).astype(np.float32); DROPS[:, 3] **= 3
DUST = np.random.default_rng(9).random((150, 4)).astype(np.float32)
_n = np.random.default_rng(6).standard_normal((120, 240)); _n = sum(nd.gaussian_filter(_n, s, mode="wrap") * s for s in (3, 7, 14)); _n = (_n - _n.min()) / np.ptp(_n)
MIST = np.repeat(np.hstack([_n, _n])[..., None], 3, 2).astype(np.float32)

def mist(buf, t, speed, scale=14): film(MIST, scale, 130 + (t * speed) % 240, 60 + math.sin(t * .2) * 3, buf, NOSWAY, 0.); return buf

def rays(sky, sun):
    """Sunbeams: light from the open sky, dragged away from the sun and blocked by whatever stands in front."""
    s = sky[::8, ::8, 0]; h, w = s.shape; v, u = np.mgrid[0:h, 0:w]; a, b = sun[1] * h, sun[0] * w; acc = np.zeros_like(s)
    for k in range(48): q = 1 - k * .0175; acc += s[np.clip(a + (v - a) * q, 0, h - 1).astype(int), np.clip(b + (u - b) * q, 0, w - 1).astype(int)] * (1 - k / 60)
    acc = nd.gaussian_filter(acc / acc.max(), 1.2) * np.exp(-(((u - b) / w) ** 2 + ((v - a) / h) ** 2) * 2.2); return np.repeat(acc[..., None], 3, 2).astype(np.float32)

def letters(text, font, size, mat):
    """One 3D sprite per letter: the naira sign is an N with two bars, because few fonts have one; lit face, bevelled edge, extruded side, soft shadow. Returns [(sprite, x offset from centre)]."""
    F = ImageFont.truetype(str(font), size); naira = [c == "\u20a6" for c in text]; text = text.replace("\u20a6", "N"); total = F.getlength(text); pad, dep = int(size * .16), max(6, int(size * .05)); out = []
    for i, ch in enumerate(text):
        if ch == " ": continue
        x0 = F.getlength(text[:i + 1]) - F.getlength(ch); w = int(F.getlength(ch)) + 2 * pad; h = int(size * 1.25) + 2 * pad; m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((pad, pad + size), ch, font=F, fill=255, anchor="ls")
        if naira[i]: [ImageDraw.Draw(m).rectangle((pad * .78, pad + size * (1 - y), w - pad * .78, pad + size * (1.048 - y)), fill=255) for y in (.43, .31)]
        m = np.asarray(m, np.float32) / 255
        side = np.zeros_like(m)
        for k in range(dep, 0, -1): side = np.maximum(side, nd.shift(m, (k, k * .55), order=0))
        top, mid, low = (np.array(c, np.float32) for c in mat["face"]); g = np.clip((np.arange(h) - pad - size * .2) / (size * .85), 0, 1)[:, None, None]; face = np.where(g < .5, top + (mid - top) * g * 2, mid + (low - mid) * (g * 2 - 1)) * np.ones((h, w, 1), np.float32)
        s = nd.gaussian_filter(m, size / 260); edge = (s - nd.shift(s, (size / 110, size / 150), order=1))[..., None]; face = np.clip(face + edge * mat["bevel"], 0, 255)
        sh = nd.gaussian_filter(np.maximum(m, side), size * .035) * mat["shadow"]; a = np.maximum(np.maximum(m, side), sh); rgb = np.where((side > .5)[..., None], np.array(mat["side"], np.float32), 0.) * (1 - m[..., None]) + face * m[..., None]
        out.append((np.dstack([rgb, a]).astype(np.float32), x0 + F.getlength(ch) / 2 - total / 2, h / 2 - pad - size))
    return out
