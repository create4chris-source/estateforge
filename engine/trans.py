"""Transitions. Both photos keep gliding while one becomes the other. p goes from 0 to 1.

soft: melt and sun (Golden Hour), fog and shade (Noir). For quiet lines.
fast: push. One forward move through both photos. Only where the story speeds up.
glide: two framings of the same photo. The camera simply travels between them (see estate.py).
rise: for a locked pair. The new surroundings grow out of the ground while the house stays.
time: for a locked pair. Time passes.
gate: for a locked pair. Closed gates swing open."""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

import vfx
from light import up
from vfx import H, W, xx, yy

ss = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
WARM, TAN = np.array([255, 170, 88], np.float32), np.array([176, 156, 130], np.float32)
ORBS = np.random.default_rng(21).random((26, 4))

def soften(f, r):
    """Lens defocus."""
    if r < 1.2: return f
    s = f[::4, ::4]; k = r / 4
    for _ in range(2): s = nd.gaussian_filter(s, (k, k, 0), truncate=2.2) if k < 1.5 else nd.uniform_filter(s, (int(k * 2) | 1, int(k * 2) | 1, 1))
    return up(s, H, W)

def orbs(f, t, a):
    """Out-of-focus lights that drift across the lens while the image is soft."""
    for x, y, r, v in ORBS:
        R = 26 + 78 * r; cx, cy = (x * 1300 + t * (24 + 46 * v)) % 1300 - 110, 160 + y * 1250 + 22 * math.sin(t + x * 9); y0, y1, x0, x1 = (int(max(0, min(q, m))) for q, m in ((cy - R - 6, H), (cy + R + 6, H), (cx - R - 6, W), (cx + R + 6, W)))
        if y1 > y0 and x1 > x0: d = np.sqrt((yy[y0:y1, x0:x1] - cy) ** 2 + (xx[y0:y1, x0:x1] - cx) ** 2); f[y0:y1, x0:x1] += (np.clip((R - d) / 5, 0, 1) * (.65 + .35 * np.clip(d / R, 0, 1)) * a * (16 + 26 * v))[..., None] * WARM / 255

def gate(A, B, p, G, px):
    """Two closed gate leaves swing open on their hinges. A = closed, B = open, same camera.
    G = dict(left=outline of the left leaf, right=outline, open=(width, height) of an open leaf compared with a closed one, eye=row that stays level)."""
    e = p * p * p * (p * (6 * p - 15) + 10); m = ss(np.float32(p), 0, .22); f = A * (1 - m) + B * m; kx, ky = (1 + (q - 1) * e for q in G["open"]); fade = 1 - ss(np.float32(p), .84, 1)
    for side in ("left", "right"):
        P = np.array([px(q) for q in G[side]], np.float32); hinge = P[0, 0]; tip = P[np.abs(P[:, 0] - hinge).argmax(), 0]; eye = px((0, G["eye"]))[1]; k = Image.new("L", (W, H)); ImageDraw.Draw(k).polygon([tuple(q) for q in P], fill=255); k = np.asarray(k, np.float32) / 255
        u = (xx - hinge) / ((tip - hinge) * kx); w = np.clip(1 + (ky - 1) * np.clip(u, 0, 1), .3, 1); u = u * ky / w if ky < 1 else u; sx = np.broadcast_to(hinge + u * (tip - hinge), (H, W)); sy = np.broadcast_to(eye + (yy - eye) / w, (H, W)); on = nd.map_coordinates(k, (sy, sx), order=1, cval=0)
        a = (on * fade)[..., None]; b = np.nonzero(on.max(1))[0]; c = np.nonzero(on.max(0))[0]
        if not len(b): continue
        s = (slice(b[0], b[-1] + 1), slice(c[0], c[-1] + 1)); leaf = np.stack([nd.map_coordinates(A[..., i], (sy[s], sx[s]), order=1, mode="nearest") for i in range(3)], 2); f[s] += (leaf * (1 - .25 * math.sin(math.pi * e)) - f[s]) * a[s]
    return f

def blend(kind, A, B, p, t, T, ground, buf):
    q = math.sin(math.pi * p); e = p * p * (3 - 2 * p)
    if kind == "melt":
        f = soften(A, 30 * math.sin(math.pi * min(p * 1.15, 1))) * (1 - e) + soften(B, 30 * math.sin(math.pi * max(p * 1.15 - .15, 0))) * e; f *= 1 + .16 * q; orbs(f, t, q); return f
    if kind == "sun":
        m = ss(p * 1.9 - .45 - (xx / W * .72 + yy / H * .28), -.30, .30)[..., None]; f = A * (1 - m) + B * m; f += (4 * m * (1 - m)) ** 1.5 * WARM * .50; orbs(f, t, q * .6); return f
    if kind == "fog":
        n = vfx.mist(buf, t, 7, 30)[..., :1]; m = ss(p * 2.1 - .55 - (n * .8 + (.2 - .2 * yy / H)[..., None]), -.42, .42); f = A * (1 - m) + B * m; a = np.clip((4 * m * (1 - m)) * .50 + .14 * q, 0, .7); f += (np.array(T["fog_col"], np.float32) - f) * a; return f
    if kind == "shade":
        m = ss(p * 1.9 - .45 - xx / W, -.34, .34)[..., None]; f = A * (1 - m) + B * m; f *= 1 - .86 * (4 * m * (1 - m)) ** 1.2; return f
    if kind == "push":
        e = ss(np.float32(p), .30, .72); vfx.zoomblur(np.ascontiguousarray(A * (1 - e) + B * e, np.float32), buf, .13 * q, 30); return buf.copy()
    if kind == "rise":
        n = vfx.mist(buf, t, 10, 7)[..., :1]; d = ((ground - yy) / max(ground + 60, 1))[..., None]; m = ss(p * 1.62 - d - .26 * n, -.02, .30) * ss(np.float32(p), 0, .3); f = A * (1 - m) + B * m; a = ss(m, 0, .5) * (1 - ss(m, .5, 1)); dust = np.array(T["fog_col"], np.float32) * .55 + TAN * .45
        low = np.exp(-((yy - ground + 120) / 260) ** 2)[..., None] * n * q * .75; f += (dust * (.6 if T["lit"] else 1.) - f) * np.clip(a * .55 * (.5 + n) + low, 0, .8); return f
    f = A * (1 - e) + B * e; f *= (1 - .30 * q) if T["lit"] else 1 + .14 * q; return f
