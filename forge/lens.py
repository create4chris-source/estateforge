"""The camera. A depth map turns one still image into a scene the camera can move through.

view()    ray-marches the photo's depth, so near things slide past far things and cover them properly
develop() fog, torchlight, scan line, background fade and sweep, all placed by depth
"""
import math

import numpy as np
from numba import njit, prange
from scipy import ndimage as nd


@njit(parallel=True, fastmath=True, cache=True)
def view(img, dep, sc, cx, cy, tx, ty, dz, d0, sway, t, out, Z):
    """img, dep = photo and depth (1 near, 0 far). sc, cx, cy = zoom and centre in photo pixels.
    tx, ty = sideways camera travel in photo pixels; dz = forward travel; d0 = depth that stays put.
    sway = pixels of wind for whatever is marked in the 4th image channel (leaves, water)."""
    ih, iw = dep.shape; H, W = Z.shape
    for y in prange(H):
        by = cy + (y + .5 - H / 2) / sc
        for x in range(W):
            bx = cx + (x + .5 - W / 2) / sc
            vx = tx - (bx - cx) * dz; vy = ty - (by - cy) * dz; L = math.sqrt(vx * vx + vy * vy)
            if L < .4:
                qx, qy = bx, by; D = dep[min(max(int(qy), 0), ih - 1), min(max(int(qx), 0), iw - 1)]
            else:
                n = int(min(max(L / 2.2, 5), 26)); pd = 1.; pe = -1.; D = 0.
                for k in range(n + 1):
                    d = 1 - k / n; qx = bx + vx * (d - d0); qy = by + vy * (d - d0)
                    e = dep[min(max(int(qy), 0), ih - 1), min(max(int(qx), 0), iw - 1)] - d
                    if e >= 0:
                        if k > 0: d = d + (pd - d) * (e / max(e - pe, 1e-6))
                        D = d; break
                    pd, pe = d, e
                qx = bx + vx * (D - d0); qy = by + vy * (D - d0)
            if sway > 0:
                m = img[min(max(int(qy), 0), ih - 1), min(max(int(qx), 0), iw - 1), 3]
                if m > .01:
                    qx += sway * m * (math.sin(1.7 * t + qy * .011 + qx * .006) + .5 * math.sin(4.1 * t + qx * .03))
                    qy += sway * m * .35 * math.sin(2.3 * t + qx * .017)
            u = min(max(qx - .5, 0.), iw - 1.001); v = min(max(qy - .5, 0.), ih - 1.001); x0 = int(u); y0 = int(v); fx = u - x0; fy = v - y0
            Z[y, x] = D
            for c in range(3):
                a = img[y0, x0, c] + (img[y0, x0 + 1, c] - img[y0, x0, c]) * fx; b = img[y0 + 1, x0, c] + (img[y0 + 1, x0 + 1, c] - img[y0 + 1, x0, c]) * fx
                out[y, x, c] = a + (b - a) * fy


@njit(parallel=True, fastmath=True, cache=True)
def develop(f, Z, mist, t, fog, fog_near, fr, fg, fb, torch, lx, ly, lr, dark, scan, sr, sg, sb, iso, iz, sweep, sx, gain):
    """One pass for everything that needs depth. Any strength set to 0 is off.
    fog      far haze that rolls; fog_near = how close it comes (0..1)
    torch    a beam at (lx, ly), radius lr, in a room darkened by `dark`; near things catch more light
    scan     a bright line at depth `scan` sweeping through the scene (-1 = off)
    iso      fade everything further than depth iz to dark grey, so the subject stands out
    sweep    headlights or sunlight passing at x = sx"""
    H, W = Z.shape; mh, mw = mist.shape
    for y in prange(H):
        for x in range(W):
            z = Z[y, x]; r, g, b = f[y, x, 0], f[y, x, 1], f[y, x, 2]
            if iso > 0:
                q = min(max((iz - z) / .10, 0.), 1.) * iso; l = (.30 * r + .59 * g + .11 * b) * .42; r += (l - r) * q; g += (l - g) * q; b += (l * 1.08 - b) * q
            if sweep > 0:
                k = 1 + sweep * math.exp(-((x + .3 * y - sx) / 190.) ** 2) * (.25 + z); r *= k; g *= k * .985; b *= k * .94
            if torch > 0:
                dx = (x - lx) / lr; dy = (y - ly) / (lr * 1.08); q = dx * dx + dy * dy; k = math.exp(-q * 1.1) * (.55 + .75 * z) + .20 * math.exp(-q * .28); k = dark + (1 - dark) * k * 1.55 * torch; r *= k * 1.03; g *= k; b *= k * .92
            if fog > 0:
                u = (x * .11 + t * 9.) % mw; v = (y * .11 + 40 * z) % mh; u0 = int(u); v0 = int(v); u1 = (u0 + 1) % mw; v1 = (v0 + 1) % mh; a = u - u0; c = v - v0
                n = (mist[v0, u0] * (1 - a) + mist[v0, u1] * a) * (1 - c) + (mist[v1, u0] * (1 - a) + mist[v1, u1] * a) * c
                q = min(max((fog_near - z) / max(fog_near, .05), 0.), 1.); q = min(fog * q * (.35 + 1.3 * n), .94); r += (fr - r) * q; g += (fg - g) * q; b += (fb - b) * q
            if scan >= 0:
                q = z - scan; k = math.exp(-(q / .010) ** 2) * 1.0 + (math.exp(q / -.10) * .22 if q > 0 else 0.); r += sr * k; g += sg * k; b += sb * k
            f[y, x, 0] = r * gain; f[y, x, 1] = g * gain; f[y, x, 2] = b * gain


@njit(parallel=True, fastmath=True, cache=True)
def finish(f, out, vig, tr, tg, tb, seed, grain):
    """Vignette, tint and film grain, to 8-bit RGBA."""
    H, W = f.shape[0], f.shape[1]
    for y in prange(H):
        s = np.uint32(seed * 7919 + y * 104729 + 1)
        for x in range(W):
            q = ((x - W / 2) / (W * .66)) ** 2 + ((y - H / 2) / (H * .62)) ** 2; k = max(1 - vig * q, .15)
            s ^= np.uint32(s << np.uint32(13)); s ^= np.uint32(s >> np.uint32(17)); s ^= np.uint32(s << np.uint32(5)); n = (float(s & np.uint32(255)) / 255. - .5) * grain
            out[y, x, 0] = int(min(max(f[y, x, 0] * k * tr + n, 0.), 255.)); out[y, x, 1] = int(min(max(f[y, x, 1] * k * tg + n, 0.), 255.)); out[y, x, 2] = int(min(max(f[y, x, 2] * k * tb + n, 0.), 255.)); out[y, x, 3] = 255


@njit(parallel=True, fastmath=True, cache=True)
def zoomblur(src, out, k, n, cx, cy):
    H, W = src.shape[0], src.shape[1]
    for y in prange(H):
        for x in range(W):
            a = b = c = 0.
            for j in range(n):
                s = 1 - k * j / n; v = min(max(int(cy + (y - cy) * s), 0), H - 1); u = min(max(int(cx + (x - cx) * s), 0), W - 1); a += src[v, u, 0]; b += src[v, u, 1]; c += src[v, u, 2]
            out[y, x, 0] = a / n; out[y, x, 1] = b / n; out[y, x, 2] = c / n


@njit(parallel=True, fastmath=True, cache=True)
def smear(src, out, dx, n):
    """Sideways motion blur for whip moves."""
    H, W = src.shape[0], src.shape[1]
    for y in prange(H):
        for x in range(W):
            a = b = c = 0.
            for j in range(n):
                u = min(max(int(x + dx * (j / n - .5)), 0), W - 1); a += src[y, u, 0]; b += src[y, u, 1]; c += src[y, u, 2]
            out[y, x, 0] = a / n; out[y, x, 1] = b / n; out[y, x, 2] = c / n


@njit(parallel=True, fastmath=True, cache=True)
def paste3d(f, Z, spr, cx, cy, s, z, a, shade, gloss):
    """An RGBA sprite standing inside the photo at depth z: whatever is nearer than z covers it."""
    h, w = spr.shape[0], spr.shape[1]; H, W = Z.shape
    for y in prange(max(0, int(cy - h * s / 2)), min(H, int(cy + h * s / 2))):
        v = (y - cy) / s + h / 2
        if v < 0 or v >= h - 1: continue
        y0 = int(v); fy = v - y0
        for x in range(max(0, int(cx - w * s / 2)), min(W, int(cx + w * s / 2))):
            u = (x - cx) / s + w / 2
            if u < 0 or u >= w - 1: continue
            x0 = int(u); fx = u - x0; k0 = (1 - fx) * (1 - fy); k1 = fx * (1 - fy); k2 = (1 - fx) * fy; k3 = fx * fy
            al = (spr[y0, x0, 3] * k0 + spr[y0, x0 + 1, 3] * k1 + spr[y0 + 1, x0, 3] * k2 + spr[y0 + 1, x0 + 1, 3] * k3) * a * min(max((z - Z[y, x]) / .025 + .5, 0.), 1.)
            if al < .004: continue
            g = 120 * math.exp(-((x + .35 * y - gloss) / 60) ** 2)
            for c in range(3):
                q = (spr[y0, x0, c] * k0 + spr[y0, x0 + 1, c] * k1 + spr[y0 + 1, x0, c] * k2 + spr[y0 + 1, x0 + 1, c] * k3) * shade + g; f[y, x, c] += (q - f[y, x, c]) * al


@njit(fastmath=True, cache=True)
def motes(f, D, t, amt, r, g, b, rise):
    """Dust, pollen, embers. rise > 0 floats up, < 0 falls (snow, ash)."""
    H, W = f.shape[0], f.shape[1]
    for i in range(D.shape[0]):
        z = D[i, 3]; x = (D[i, 0] * 1300 + t * (14 + 60 * z) + 40 * math.sin(t * .7 + i)) % 1300 - 110; y = (D[i, 1] * 2100 - rise * t * (30 + 90 * z) + 30 * math.sin(t * .9 + i * 2)) % 2100 - 90; R = 1.5 + 15 * z ** 5
        a = amt * (.35 + .65 * math.sin(t * 1.7 + i) ** 2) * (95 if R < 5 else 24)
        for q in range(max(0, int(y - R - 1)), min(H, int(y + R + 2))):
            for p in range(max(0, int(x - R - 1)), min(W, int(x + R + 2))):
                k = min(1., max(0., R + .5 - math.sqrt((q - y) ** 2 + (p - x) ** 2))) * a; f[q, p, 0] += k * r; f[q, p, 1] += k * g; f[q, p, 2] += k * b


@njit(fastmath=True, cache=True)
def rain(f, D, t, amt):
    H, W = f.shape[0], f.shape[1]
    for i in range(D.shape[0]):
        near = D[i, 3]; v = 2300 + 1500 * near; n = int(34 + 90 * near); s = D[i, 1] * 2300 + v * t; y = s % 2300 - 200; x = (D[i, 0] * 1400 - .12 * (y + 200) + 137 * math.floor(s / 2300)) % 1300 - 100
        for j in range(n):
            q = int(y + j); p = int(x - j * .12)
            if 0 <= q < H and 0 <= p < W - 1:
                k = amt * (18 + 36 * near) * math.sin(math.pi * j / n); f[q, p, 0] += k * .9; f[q, p, 1] += k; f[q, p, 2] += k * 1.1


_r = np.random.default_rng(6); _n = _r.standard_normal((160, 260)); _n = sum(nd.gaussian_filter(_n, s, mode="wrap") * s for s in (3, 7, 15)); MIST = ((_n - _n.min()) / np.ptp(_n)).astype(np.float32)
DUST = np.random.default_rng(9).random((170, 4)).astype(np.float32)
DROPS = np.random.default_rng(4).random((480, 4)).astype(np.float32); DROPS[:, 3] **= 3
