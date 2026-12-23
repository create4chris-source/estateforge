"""Loads an image, estimates its depth once (cached), finds sky and leaves, and grades it to the look."""
import hashlib, os, sys, urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

SW, SH = 1296, 2304                                   # working size: 1.2x the frame, so the camera has room
MODEL_URL = "https://github.com/fabio-sim/Depth-Anything-ONNX/releases/download/v2.0.0/depth_anything_v2_vits.onnx"
CACHE = Path(os.environ.get("ESTATEFORGE_HOME", Path.home() / ".estateforge"))
_net = None


def fetch(url, name):
    p = CACHE / name
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True); print("downloading", name, flush=True); tmp = p.with_suffix(".part"); urllib.request.urlretrieve(url, tmp); tmp.rename(p)
    return p


def cover(im, w=SW, h=SH, focus=(.5, .5)):
    s = max(w / im.width, h / im.height); im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS); x, y = round((im.width - w) * focus[0]), round((im.height - h) * focus[1]); return im.crop((x, y, x + w, y + h))


def estimate(im):
    """Depth Anything V2 small (Apache-2.0). Returns 1 = nearest, 0 = furthest."""
    global _net
    if _net is None:
        import onnxruntime as ort
        _net = ort.InferenceSession(str(fetch(MODEL_URL, "depth_anything_v2_vits.onnx")), providers=["CPUExecutionProvider"])
    def run(x):
        a = np.asarray(x.resize((518, 518), Image.BICUBIC), np.float32) / 255; a = ((a - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]
        return np.squeeze(_net.run(None, {_net.get_inputs()[0].name: a})[0]).astype(np.float32)
    big = lambda d, h: np.asarray(Image.fromarray(d).resize((518, h), Image.BICUBIC)); N = 921; base = big(run(im), N); acc, wt = np.zeros_like(base), np.zeros((N, 1), np.float32)
    for y in (0, 201, 403):                            # three square tiles keep fine edges; each is matched to the whole-image pass
        d = run(im.crop((0, round(y / N * im.height), im.width, round((y + 518) / N * im.height)))); q = base[y:y + 518]; k = np.polyfit(d.ravel()[::7], q.ravel()[::7], 1); w = np.minimum(np.arange(518) + 1, 518 - np.arange(518))[:, None].astype(np.float32); w[:259] = w[:259] if y else 259; w[259:] = w[259:] if y < 403 else 259
        acc[y:y + 518] += (d * k[0] + k[1]) * w; wt[y:y + 518] += w
    d = acc / wt; lo, hi = np.percentile(d, (1, 99.5)); return np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)


def depth(path, im):
    key = hashlib.sha1(Path(path).read_bytes()).hexdigest()[:16]; c = Path(path).parent / ".depth"; f = c / f"{key}.npy"
    if f.exists(): d = np.load(f)
    else: d = estimate(im); c.mkdir(exist_ok=True); np.save(f, d.astype(np.float16))
    d = np.asarray(Image.fromarray(d.astype(np.float32)).resize((SW, SH), Image.BICUBIC)); d = nd.grey_dilation(d, size=(5, 5)); return np.clip(nd.gaussian_filter(d, 1.1), 0, 1).astype(np.float32)


def curve(x, contrast, lift, gamma):
    x = np.clip(x, 0, 1) ** gamma; x = x + contrast * (x - .5) * x * (1 - x) * 4 * .6; return lift + (1 - lift) * np.clip(x, 0, 1)


def grade(a, g):
    """g = dict(exposure, contrast, gamma, lift, sat, shadow, high). shadow and high tint the darks and the lights."""
    x = a / 255 * g.get("exposure", 1); l = x @ np.array([.3, .59, .11], np.float32); x = l[..., None] + (x - l[..., None]) * g.get("sat", 1); x = curve(x, g.get("contrast", .3), g.get("lift", 0), g.get("gamma", 1)); l = np.clip(l, 0, 1)[..., None]
    x = x + (1 - l) ** 2 * np.array(g.get("shadow", (0, 0, 0)), np.float32) + l ** 2 * np.array(g.get("high", (0, 0, 0)), np.float32); b = nd.gaussian_filter(np.clip(x - .72, 0, 1), (18, 18, 0)) * g.get("bloom", .5); return np.clip(x + b, 0, 1.15) * 255


class Photo:
    def __init__(self, path, g, spec=None):
        spec = spec or {}; im = Image.open(path).convert("RGB")
        if im.width > im.height * .8: print(f"warning: {Path(path).name} is {im.width}x{im.height}; a 9:16 image crops better", file=sys.stderr)
        if min(im.width, im.height * 9 / 16) < 700: sys.exit(f"{Path(path).name} is too small ({im.width}x{im.height}); use at least 768 px wide")
        im = cover(im, focus=spec.get("crop", (.5, .5))); self.d = depth(path, im); im = im.filter(ImageFilter.UnsharpMask(2.2, 60, 2)); a = np.asarray(im, np.float32); self.raw = a
        lum = a.mean(2); top = np.arange(SH)[:, None] / SH; hue = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); leaf = nd.gaussian_filter(np.clip((hue - 6) / 22, 0, 1), 3)   # green things move in the wind
        self.sky = nd.gaussian_filter(((self.d < .035) & (top < .62)).astype(np.float32), 5); self.has_sky = self.sky.mean() > .04
        if spec.get("water"):                          # rows (top, bottom) 0..1 where water ripples
            q = spec["water"]; leaf = np.maximum(leaf, ((top > q[0]) & (top < q[1])) * nd.gaussian_filter((a[..., 2] > a[..., 0] + 4).astype(np.float32), 4))
        self.img = np.dstack([grade(a, g), leaf * spec.get("wind", 1)]).astype(np.float32).copy(order="C")
