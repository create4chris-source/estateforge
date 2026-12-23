"""Transitions. Each one belongs to a story idea: a door opens, a gate swings, a street is built, a price burns.
Every function takes A and B (float frames), their depth maps, p (0..1), t and the palette, and returns the frame."""
import math

import numpy as np
import skia

from . import H, W
from .ink import Ink, out3, rgb, smooth, spring
from .lens import MIST, smear, zoomblur

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
hexa = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def ss(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def _noise(scale):
    from PIL import Image
    m = Image.fromarray(MIST).resize((W * 2 // scale, H * 2 // scale), Image.BICUBIC).crop((0, 0, W // scale, H // scale)).resize((W, H), Image.BICUBIC); a = np.asarray(m, np.float32); return (a - a.min()) / np.ptp(a)
NOISE, FINE = _noise(3), _noise(1)
u8 = lambda f: np.dstack([np.clip(f, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)]).copy(order="C")
def image(f): return skia.Image.fromarray(u8(f), colorType=skia.kRGBA_8888_ColorType)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear)


def _leaf(k, im, x0, x1, hinge, ang, shade):
    """Draw columns x0..x1 of an image as a panel turning about the vertical line x = hinge."""
    f, c, n = 2300., math.cos(math.radians(ang)), math.sin(math.radians(ang)); T = lambda x, y: np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
    M = T(W / 2, H / 2) @ np.array([[c, 0, hinge - W / 2], [0, 1, 0], [n / f, 0, 1.]]) @ T(-hinge, -H / 2); M = skia.Matrix.MakeAll(*map(float, M.ravel()))                # turn, then perspective about the frame centre
    k.c.save(); k.c.concat(M); k.c.clipRect(skia.Rect.MakeLTRB(x0, 0, x1, H), True); k.c.drawImage(im, 0, 0, SAMP); k.rect(x0, 0, x1, H, "#000000", shade); k.c.restore()

def door(A, B, ZA, ZB, p, t, P):
    """The whole frame is a door. It swings open and the next home is behind it."""
    e = smooth(p) ** 1.15; g = B * (.45 + .55 * e); q = u8(g); k = Ink(q); w = W * (1 - math.cos(math.radians(100 * e))) if e < .9 else W
    k.rect(0, 0, W * .30 * (1 - e) + 4, H, "#000000", .5 * (1 - e), blur=60); _leaf(k, image(A), 0, W, 0, -104 * e, .55 * e); x = max(W * math.cos(math.radians(min(104 * e, 90))), 0); 0 < e < .86 and k.rect(x - 4, 0, x + 12, H, P["accent"], .75 * (1 - e), blur=5); return q[..., :3].astype(np.float32)

def gate(A, B, ZA, ZB, p, t, P):
    """Two leaves swing away from the middle."""
    e = smooth(p); q = u8(B * (.5 + .5 * e)); k = Ink(q); im = image(A); _leaf(k, im, 0, W / 2, 0, -100 * e, .5 * e); _leaf(k, im, W / 2, W, W, 100 * e, .5 * e); return q[..., :3].astype(np.float32)

def shut(A, B, ZA, ZB, p, t, P):
    """The two leaves swing closed over the shot, and what is painted on them is the next one."""
    e = 1 - p ** 1.7 * (2.7 - 1.7 * p); q = u8(A * (.35 + .65 * e)); k = Ink(q); im = image(B); _leaf(k, im, 0, W / 2, 0, -100 * e, .5 * e); _leaf(k, im, W / 2, W, W, 100 * e, .5 * e); return q[..., :3].astype(np.float32)

def weave(A, B, ZA, ZB, p, t, P):
    """Strips of the next shot thread in from top and bottom like cloth on a loom."""
    n = 9; q = u8(A); k = Ink(q); im = image(B); w = W / n
    for i in range(n):
        e = out3((p * 1.55 - i * .06)); d = -1 if i % 2 else 1; y = d * H * (1 - e)
        if e <= 0: continue
        k.c.save(); k.c.clipRect(skia.Rect.MakeLTRB(i * w, 0, (i + 1) * w + 1, H)); k.c.drawImage(im, 0, y, SAMP); edge = H + y if d < 0 else y; e < 1 and k.rect(i * w, edge - 16, (i + 1) * w, edge + 16, P["accent"] if i % 2 else P["accent2"]); k.rect(i * w - 9, 0, i * w + 9, H, "#000000", .4 * (1 - e), blur=8); k.c.restore()
    return q[..., :3].astype(np.float32)

def flaps(A, B, ZA, ZB, p, t, P):
    """The frame turns over in slats, like the departure board."""
    n = 12; q = u8(B * 0 + 8); k = Ink(q); ia, ib = image(A), image(B); h = H / n
    for i in range(n):
        u = min(max(p * 1.7 - i * .06, 0), 1); u = smooth(u); s = math.cos(u * math.pi); im = ia if s > 0 else ib; mid = (i + .5) * h; k.c.save(); k.c.translate(0, mid); k.c.scale(1, max(abs(s), .01)); k.c.translate(0, -mid); k.c.clipRect(skia.Rect.MakeLTRB(0, i * h, W, (i + 1) * h + 1)); k.c.drawImage(im, 0, 0, SAMP); k.rect(0, i * h, W, (i + 1) * h, "#000000", .55 * (1 - abs(s))); k.c.restore()
    return q[..., :3].astype(np.float32)

def tear(A, B, ZA, ZB, p, t, P):
    """The shot is torn off like a receipt."""
    q = u8(B); k = Ink(q); im = image(A); e = smooth(p) ** 1.6; r = np.random.default_rng(3); X = np.linspace(-40, W + 40, 34); Y = H * .46 + np.cumsum(r.normal(0, 13, 34)) + np.where(np.arange(34) % 2, 13, -13)
    for s in (-1, 1):
        edge = [(float(a), float(b)) for a, b in zip(X, Y)]; path = skia.Path(); path.moveTo(*edge[0]); [path.lineTo(*v) for v in edge[1:]]; far = -60 if s < 0 else H + 60; path.lineTo(W + 40, far); path.lineTo(-40, far); path.close()
        with k.at(W / 2, H / 2 + s * H * .72 * e, 1, rot=s * 7 * e): k.c.translate(-W / 2, -H / 2); k.c.drawPath(path, k.paint("#000000", .5, blur=26)); k.c.save(); k.c.translate(0, -s * 12); k.c.drawPath(path, k.paint("#F6F3EA")); k.c.restore(); k.c.save(); k.c.clipPath(path, True); k.c.drawImage(im, 0, 0, SAMP); k.c.restore()
    return q[..., :3].astype(np.float32)

def rise(A, B, ZA, ZB, p, t, P):
    """Locked pair. The new thing grows out of the ground, near to far, in dust."""
    order = (1 - ZB) * .55 + NOISE * .45; m = ss(p * 1.5 - order, 0, .16); lift = ((1 - m) * 46).astype(np.int32); Y = np.minimum(yy.astype(np.int32) + lift, H - 1); up = B[Y, xx.astype(np.int32)]; f = A + (up - A) * m[..., None]; d = np.clip(4 * m * (1 - m), 0, 1) * (.35 + .65 * FINE); dust = np.array([206, 180, 146], np.float32); return f + (dust - f) * (d * .62)[..., None]

def burn(A, B, ZA, ZB, p, t, P):
    """The good years burn away from the edges in."""
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * .47) / H) ** 2); o = (.75 - r) * .75 + NOISE * .5 + FINE * .10; d = o - (p * 1.45 - .12); m = ss(-d, -.004, .012)[..., None]; char = 1 - ss(-d, -.13, 0)[..., None] * .92; f = A * char * (1 - m) + B * m; e = np.exp(-(d / .012) ** 2)[..., None]; g = np.exp(-(np.maximum(d, 0) / .045) ** 2)[..., None] * (1 - m); return f + e * np.array([255, 176, 70], np.float32) + g * np.array([150, 44, 10], np.float32)

def scan(A, B, ZA, ZB, p, t, P):
    """A line of light travels from the back of the shot to the front and leaves the next one behind it."""
    z = p * 1.25 - .10; d = ZA + NOISE * .03 - z; m = ss(-d, 0, .03)[..., None]; f = A + (B - A) * m; return f + (np.exp(-(d / .013) ** 2) * .95 + np.exp(-np.abs(d) / .07) * .22)[..., None] * hexa(P["accent"])

def push(A, B, ZA, ZB, p, t, P):
    e = float(ss(np.float32(p), .34, .66)); out = np.empty_like(A); zoomblur(np.ascontiguousarray(A * (1 - e) + B * e, np.float32), out, .16 * math.sin(math.pi * p) ** 1.5, 22, W / 2, H * .47); return out

def whip(A, B, ZA, ZB, p, t, P):
    e = smooth(p) ** 1.0; dx = int(W * e); f = np.empty_like(A); f[:, :W - dx] = A[:, dx:]; f[:, W - dx:] = B[:, :dx]; out = np.empty_like(A); smear(f, out, 420 * math.sin(math.pi * p) ** 1.3, 26); return out

def light(A, B, ZA, ZB, p, t, P):
    """Sunlight sweeps over and the next shot is there when it clears."""
    o = xx / W * .7 + yy / H * .3; m = ss(p * 1.8 - .4 - o + NOISE * .15, -.24, .24)[..., None]; return A * (1 - m) + B * m + (4 * m * (1 - m)) ** 1.6 * np.array([190, 128, 62], np.float32) * math.sin(math.pi * p) ** .5

def shade(A, B, ZA, ZB, p, t, P):
    """A shadow passes. For quiet, uneasy lines."""
    m = ss(p * 1.9 - .45 - xx / W + NOISE * .2, -.32, .32)[..., None]; return (A * (1 - m) + B * m) * (1 - .88 * (4 * m * (1 - m)) ** 1.2)

def power(A, B, ZA, ZB, p, t, P):
    """Locked pair. The electricity comes on (or fails) with two flickers."""
    s = [0, 0, 1, 0, 0, 1, 1, .3, 1, 1, 1, 1][min(int(p * 12), 11)]; e = float(ss(np.float32(p), .5, .95)); m = max(s * .92, e); return A + (B - A) * m


CUTS = {f.__name__: f for f in (door, gate, shut, weave, flaps, tear, rise, burn, scan, push, whip, light, shade, power)}
# seconds each one takes, and the sounds under it: (offset, sound, dB under the voice)
SPEC = dict(door=(.80, [(-.10, "door", 6), (.10, "whoosh-soft", 16)]), gate=(1.5, [(0, "gate", 8)]), shut=(1.0, [(0, "gate", 9), (.86, "boom", 9)]), weave=(.62, [(-.05, "whoosh-medium-1s", 12), (.15, "paper-shuffle", 18)]), flaps=(.66, [(i * .05, "flap", 11) for i in range(11)]), tear=(.60, [(-.03, "paper-rip", 7)]), rise=(1.5, [(0, "rumble", 7), (.1, "riser-short-2s", 18)]), burn=(1.2, [(0, "fire", 7), (0, "reverse-cymbal-2s", 20)]), scan=(.95, [(0, "sweep-long", 13)]), push=(.46, [(-.08, "whoosh-short", 9)]), whip=(.40, [(-.08, "whoosh-short", 8)]), light=(.90, [(0, "whoosh-soft", 14)]), shade=(.85, [(0, "air", 12)]), power=(.60, [(.10, "switch-1", 7), (.28, "switch-1", 9), (.42, "hum", 14)]))
LOCKED = {"rise", "power"}                              # these need two images from exactly the same camera position
