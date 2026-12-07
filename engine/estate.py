"""EstateForge engine: turns a folder of realistic images into a luxury documentary Short.

  python engine/estate.py <episode-folder> voice      make the voice lines in Voicebox
  python engine/estate.py <episode-folder> prep       join and master the voice, find the word times
  python engine/estate.py <episode-folder> stills     two frames per shot in work/stills.jpg
  python engine/estate.py <episode-folder> build      render out/<SLUG>.mp4

The episode folder holds episode.py and images/ (01.jpg, 02.jpg ...). See examples/ep01-she-said-no/episode.py.
Anchors are words from DISPLAY: "she says", "no#2" (2nd time), "house+0.2" (offset), "@3.5" (seconds).
"""
import difflib, importlib.util, json, math, os, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

import numpy as np, soundfile as sf
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from looks import LOOKS, STYLES

W, H, FPS, SR = 1080, 1920, 30, 48000
SFX = Path(os.environ.get("ESTATE_SFX", Path.home() / "video-studio/assets/sfx"))
VOICEBOX = "http://127.0.0.1:17493"
BODONI = next((p for p in map(Path, ("C:/Windows/Fonts/BOD_B.TTF", "/Library/Fonts/Bodoni 72.ttc")) if p.exists()), HERE / "fonts/InstrumentSerif-Regular.ttf")
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R2 = ((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .60)) ** 2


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

@njit(parallel=True, fastmath=True, cache=True)
def film(img, s, cx, cy, out):
    """Bilinear camera: scale s, centred on (cx, cy) of the photo."""
    h, w = out.shape[0], out.shape[1]; ih, iw = img.shape[0], img.shape[1]
    for y in prange(h):
        v = min(max(cy + (y + .5 - h / 2) / s - .5, 0.), ih - 1.001); y0 = int(v); fy = v - y0
        for x in range(w):
            u = min(max(cx + (x + .5 - w / 2) / s - .5, 0.), iw - 1.001); x0 = int(u); fx = u - x0
            for c in range(3):
                a = img[y0, x0, c] + (img[y0, x0 + 1, c] - img[y0, x0, c]) * fx; b = img[y0 + 1, x0, c] + (img[y0 + 1, x0 + 1, c] - img[y0 + 1, x0, c]) * fx
                out[y, x, c] = a + (b - a) * fy


# ------------------------------------------------------------ relighting (once per photo)
def sky_mask(img, thr):
    """Where a pale daytime sky is, including the pieces between wires, cranes and branches."""
    lo = img.min(2); lab, n = nd.label(lo > thr[0]); ids = np.arange(1, n + 1); top = np.unique(lab[:40])
    if not n: return np.zeros(lo.shape + (1,), np.float32)
    size, lum, sd = nd.sum_labels(lo > 0, lab, ids), nd.mean(lo, lab, ids), nd.standard_deviation(lo, lab, ids); low = np.array([o[0].stop for o in nd.find_objects(lab)])
    ok = np.r_[False, (size > 60) & (lum > thr[0] + 22) & (sd < 16) & (low < .49 * len(lo))]; ok[top[top > 0]] = True
    return nd.gaussian_filter(np.where(nd.binary_dilation(ok[lab], iterations=2), smooth(lo, *thr), 0).astype(np.float32), 1)[..., None]

def relight(img, sky, g, horizon):
    h, w = img.shape[:2]; x = img / 255; ground = x ** g["gamma"] * g["gain"] * np.array(g["tint"], np.float32)
    if sky is not None and "sky" in g:
        a, b = (rgb(c) / 255 for c in g["sky"]); grad = a + (b - a) * np.clip(np.linspace(0, 1, h, dtype=np.float32)[:, None, None] / horizon, 0, 1) ** 1.3
        clouds = up(nd.gaussian_filter(np.random.default_rng(3).standard_normal((44, 25)), (1.2, 3.5)), h, w)[..., None]
        ground = ground * (1 - sky) + grad * (1 + clouds * .55) * (.55 + .45 * x.mean(2, keepdims=True)) * sky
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

def type_behind(img, hide, s, size, at, col, wall, halo):
    """Set monumental type into the photo, behind the house. wall = how much of the wall shows through."""
    h, w = img.shape[:2]; m = Image.new("L", (w, h)); ImageDraw.Draw(m).text(at, s, font=ImageFont.truetype(str(BODONI), size), fill=255, anchor="ms")
    a = np.asarray(m, np.float32)[..., None] / 255 * (1 - hide); l = img.mean(2, keepdims=True); c = rgb(col) * (1 - wall + wall * np.clip(l / max(l.mean(), 1), .35, 1.5))
    glow = up(nd.gaussian_filter(a[::6, ::6, 0], 8), h, w)[..., None]
    return np.clip(img * (1 - a) + c * a + glow * (1 - a) * (1 - hide) * rgb(col) * halo, 0, 255).astype(np.float32)

def plates(ep, root):
    """Build every plate: photo + look + optional lit window + optional type behind the subject + depth."""
    raw, sky, sub, P = {}, {}, {}, {}
    for n, im in ep.IMAGES.items():
        f = next((root / "images").glob(f"{n:02d}.*")); img = np.asarray(Image.open(f).convert("RGB"), np.float32); raw[n] = img; h, w = img.shape[:2]
        if h <= w or w < 1080: sys.exit(f"{f.name} must be portrait and at least 1080 px wide (it is {w}x{h})")
        if im.get("sky"): sky[n] = sky_mask(img, im["sky"])
        if im.get("subject"):
            m = Image.new("L", (w, h)); d = ImageDraw.Draw(m); d.polygon(im["subject"], fill=255)
            if "ground" in im: d.rectangle((0, im["ground"], w, h), fill=255)
            sub[n] = nd.gaussian_filter(np.asarray(m, np.float32) / 255, 1.3)[..., None]
    for name, p in ep.PLATES.items():
        n = p["image"]; im = ep.IMAGES[n]; L = LOOKS[p["look"]]; img = relight(raw[n], sky.get(n), L[im["kind"]], im.get("horizon", .46)); h, w = img.shape[:2]
        if p.get("lit") and "window" in im: q = im["window"]; img = light_window(img, raw[q["from"]], q["box"], q["at"], q.get("scale", 1), L["window_glow"])
        if "type" in p: s, size, at = p["type"]; img = type_behind(img, 1 - sky[n] if p.get("behind") == "sky" else sub[n], s, size, at, L["type"], p.get("wall", 0), L["halo"])
        P[name] = dict(img=np.ascontiguousarray(img), look=p["look"])
        if n in sub:                                                      # background plate with the house filled in, for real depth
            m = sub[n][..., 0] > .02; i = nd.distance_transform_edt(nd.binary_dilation(m, iterations=4), return_distances=False, return_indices=True); bg = img[i[0], i[1]]
            k = nd.gaussian_filter(m.astype(np.float32), 3)[..., None]; x, y = zip(*im["subject"])
            P[name].update(bg=np.ascontiguousarray(bg * (1 - k) + nd.gaussian_filter(bg, (4, 4, 0)) * k, np.float32), mask=np.repeat(sub[n], 3, 2).astype(np.float32), pivot=(np.mean(x), np.mean(y)))
    return P


# ------------------------------------------------------------ filming
def drift(t): return 7 * math.sin(1.32 * t) + 3 * math.sin(3.33 * t + 1.3), 6 * math.sin(1.07 * t + .7) + 3 * math.sin(2.95 * t)
def shoot(P, s, t, f):
    p = P[s["plate"]]; ih, iw = p["img"].shape[:2]; u = (out_ if s.get("curve") == "out" else ease)((t - s["t0"]) / (s["t1"] - s["t0"])); z0, z1 = s["z"]; z = z0 ** (1 - u) * z1 ** u
    k = u if z0 == z1 else (1 / z - 1 / z0) / (1 / z1 - 1 / z0); c1 = s.get("c1", s["c0"]); cx, cy = (s["c0"][i] + (c1[i] - s["c0"][i]) * k for i in (0, 1))
    dx, dy = drift(t); sc = max(W / iw, H / ih) * z; hw, hh = W / 2 / sc, H / 2 / sc; x = min(max(cx * iw - dx * .6 / sc, hw), iw - hw); y = min(max(cy * ih - dy * .6 / sc, hh), ih - hh)
    film(p["img"], sc, x, y, f); d = s.get("depth", 0)
    if d and "bg" in p:
        q = 1 + d * (1 - u); px, py = p["pivot"]; g, m = np.empty_like(f), np.empty_like(f)
        film(p["bg"], sc / q, min(max(px + (x - px) * q, hw * q), iw - hw * q), min(max(py + (y - py) * q, hh * q), ih - hh * q), g); film(p["mask"], sc, x, y, m); f *= m; f += g * (1 - m)
    b = s.get("focus", 0) * max(0, 1 - (t - s["t0"]) / .32)
    if b > .3: f[:] = up(nd.uniform_filter(f[::4, ::4], (int(b) | 1, int(b) | 1, 1)), H, W)
    return LOOKS[p["look"]]["vignette"]

def frame(ep, T, P, t, f, g):
    i = max(k for k, s in enumerate(ep.SHOTS) if t >= s["t0"] - 1e-6); s = ep.SHOTS[i]; v = shoot(P, s, t, f); m = s.get("mix", 0)
    if i and m and t < s["t0"] + m: a = ease((t - s["t0"]) / m); v0 = shoot(P, ep.SHOTS[i - 1], t, g); f *= a; f += g * (1 - a); v = v0 + (v - v0) * a
    for at in getattr(ep, "LEAKS", []):                                    # a warm light leak crosses the lens
        d = t - T.at(at); a = math.exp(-(d / .26) ** 2)
        if a > .02: f += (np.exp(-((xx - W * (.6 + d) - yy * .18) / 330) ** 2) * a)[..., None] * np.array([190, 105, 38], np.float32)
    f *= np.clip(1 - v * R2, .18, 1)[..., None]; return np.clip(f, 0, 255).astype(np.uint8).tobytes()


# ------------------------------------------------------------ words, captions
class Words:
    def __init__(self, root): self.w = json.loads((root / "words.json").read_text("utf-8")); self.tok = [x["w"].lower().strip(".,:;!?") for x in self.w]
    def at(self, a):
        if a.startswith("@"): return float(a[1:])
        m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)$", a); off = 0.
        if m: a, off = m[1], float(m[2])
        a, _, n = a.partition("#"); q = a.lower().split(); hit = [i for i in range(len(self.tok)) if self.tok[i:i + len(q)] == q]
        if len(hit) < int(n or 1): sys.exit(f"anchor not found in DISPLAY: {a!r}")
        return self.w[hit[int(n or 1) - 1]]["start"] + off

def plan(ep, T):
    total = T.w[-1]["end"] + ep.TAIL; st = [0.] + [T.at(s["at"]) - .06 for s in ep.SHOTS[1:]]
    for i, s in enumerate(ep.SHOTS): s["t0"], s["t1"] = st[i], st[i + 1] if i + 1 < len(st) else total
    return total

def stamp(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def captions(ep, T, P, root, total):
    look = lambda t: LOOKS[P[max((s for s in ep.SHOTS if t >= s["t0"] - .07), key=lambda s: s["t0"])["plate"]]["look"]]["caption"]; G, cur = [], []
    for w in T.w:
        C = look(w["start"])
        if cur and (len(cur) >= C["words"] or cur[-1]["w"][-1] in ".,?!" or look(cur[0]["start"]) is not C): G.append(cur); cur = []
        cur.append(w)
    G.append(cur); ev = []
    for i, g in enumerate(G):
        C = look(g[0]["start"]); stop = min(G[i + 1][0]["start"] if i + 1 < len(G) else total, g[-1]["end"] + .4); tx = [x["w"].strip(".,") for x in g]; tx = [x.upper() for x in tx] if C["upper"] else tx
        for j, w in enumerate(g):
            line = " ".join(f"{{\\c{C['on']}}}{x}{{\\c{C['col']}}}" if k == j else x if k < j or not C["build"] else f"{{\\alpha&HFF&}}{x}{{\\alpha&H00&}}" for k, x in enumerate(tx))
            ev.append(f"Dialogue: 5,{stamp(w['start'])},{stamp(g[j + 1]['start'] if j + 1 < len(g) else stop)},{C['style']},,0,0,0,,{{\\pos(540,1375)\\c{C['col']}}}{line}")
    for x in ep.TEXT: ev.append(f"Dialogue: 6,{stamp(T.at(x['at']))},{stamp(min(T.at(x['to']), total))},{x['style']},,0,0,0,,{{\\pos(540,{x['y']})\\fad({0 if x['at'] == '@0' else 260},160)}}{x['text']}")
    (root / "captions.ass").write_text("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, Spacing, BorderStyle, Outline, Shadow, Alignment\n"
        + "\n".join("Style: " + s for s in STYLES.split("\n")) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n", encoding="utf-8-sig")


# ------------------------------------------------------------ sound (synthesised here, so it needs no licence)
rng = np.random.default_rng(11)
def put(b, t, x, g): i = int(max(t, 0) * SR); x = x[:max(len(b) - i, 0)]; b[i:i + len(x)] += x * g
def band(n, lo, hi): X = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR); x = np.fft.irfft(X * (q > lo) * (q < hi) / np.maximum(q, 60) ** .5, n); return x / np.abs(x).max()
def swell(n, hz, lo): t = np.arange(n) / SR; return lo + (1 - lo) * (.5 + .5 * np.sin(2 * np.pi * hz * t + rng.uniform(0, 6)) * np.sin(2 * np.pi * hz * .37 * t))
def clank(f): t = np.arange(SR // 2) / SR; x = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) / (k + 1) for k, (r, d) in enumerate([(1, 14), (2.76, 20), (5.4, 30), (8.9, 45)])); x[:400] += rng.standard_normal(400) * np.linspace(.8, 0, 400); return x / np.abs(x).max()
def ambience(kind, d):
    n = int(d * SR)
    if kind == "street":
        x = band(n, 150, 7000) * .5 * swell(n, .3, .7) + band(n, 40, 220) * .5; q = np.arange(int(.16 * SR)) / SR
        for a in np.arange(.5, d, 1.3): f = rng.uniform(2900, 3900); c = np.sin(2 * np.pi * (f * q + 2600 * q * q)) * np.hanning(len(q)); put(x, a + rng.uniform(0, .5), c, .1)
    elif kind == "room": x = band(n, 60, 500) * .35; q = np.arange(int(.03 * SR)) / SR; [put(x, a, np.sin(2 * np.pi * 2300 * q) * np.exp(-q * 260), .28) for a in np.arange(.2, d, .5)]
    elif kind == "site": x = band(n, 35, 260) * .8 * swell(n, 5, .75) + band(n, 400, 5000) * .18; [put(x, a + rng.uniform(0, .05), clank(rng.choice([610, 640, 1180])), .42) for a in np.arange(.12, d, .42)]
    elif kind == "water": x = band(n, 300, 4500) * .5 * swell(n, .8, .45) + band(n, 80, 400) * .3
    else: x = band(n, 90, 900) * .7 * swell(n, .35, .35) + band(n, 30, 110) * .4
    r = min(int(.12 * SR), n // 3); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r); return x

def piano(m, low=False):
    f, t = 440 * 2 ** ((m - 69) / 12), np.arange(4 * SR) / SR
    if low: return np.sin(2 * np.pi * f * t) * np.minimum(t / .25, 1) * np.exp(-t * .5)
    return sum(g * np.sin(2 * np.pi * f * n * math.sqrt(1 + 4e-4 * n * n) * t) * np.exp(-t * k) for n, g, k in [(1, 1, 1.5), (2, .42, 2.4), (3, .16, 3.4), (4, .07, 5), (5, .03, 7)]) * np.minimum(t / .006, 1)
def score(ep, T, P, total):
    """One chord per entry in BEATS, taken from the look on screen, with a quiet melody note between chords."""
    n = int((total + 3) * SR); x = np.zeros(n); B = [T.at(b) for b in ep.BEATS] + [total]
    for i, t in enumerate(B[:-1]):
        L = LOOKS[P[max((s for s in ep.SHOTS if t >= s["t0"] - .07), key=lambda s: s["t0"])["plate"]]["look"]]; c = L["chords"][i % 4]; put(x, t, piano(c[0], True), .75)
        for k, m in enumerate(c[1:]): put(x, t + k * L["spread"], piano(m), .5)
        if B[i + 1] - t > 1.6: put(x, t + (B[i + 1] - t) * .6, piano(c[3]), .35)
    r = nd.gaussian_filter1d(rng.standard_normal(int(2.4 * SR)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6), 5); m = n + len(r); wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(r, m), m)[:n]
    x = (x / np.abs(x).max() + .55 * wet / np.abs(wet).max())[:int(total * SR)]; k = int(.35 * SR); x[-k:] *= np.linspace(1, 0, k); return x / np.abs(x).max()

def mix(ep, T, P, root, total):
    n = int(total * SR); vo = load_audio(root / "audio/vo_final.wav")[:n]; x = np.zeros(n); x[:len(vo)] = vo
    if getattr(ep, "MUSIC_FILE", None):
        if not getattr(ep, "MUSIC_LICENCE", None): sys.exit("MUSIC_FILE needs MUSIC_LICENCE: where the commercial licence comes from")
        m = load_audio(root / ep.MUSIC_FILE)[:n]; m = np.pad(m, (0, n - len(m))) / np.abs(m).max()
    else: m = score(ep, T, P, total)[:n]; m = np.pad(m, (0, n - len(m)))
    x += m * ep.MUSIC * (1 - .5 * np.clip(nd.gaussian_filter1d(np.abs(x), 5200) / .03, 0, 1))
    for s in ep.SHOTS:
        if s.get("sound"): put(x, s["t0"] - .05, ambience(s["sound"], s["t1"] - s["t0"] + .15), s.get("vol", .15))
    for name, a, v in getattr(ep, "HITS", []): put(x, T.at(a), load_audio(SFX / f"{name}.mp3"), v)
    sf.write(root / "audio/mix.wav", np.stack([x, x], 1) * .6, SR, subtype="FLOAT")


# ------------------------------------------------------------ voice
def call(path, body=None):
    with urllib.request.urlopen(urllib.request.Request(VOICEBOX + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"}), timeout=900) as r: return r.read()
def voice(ep, root):
    try: prof = {p["name"].lower(): p["id"] for p in json.loads(call("/profiles"))}
    except OSError: sys.exit("Voicebox is not running. Open the Voicebox app and run this again.")
    if ep.VOICE.lower() not in prof: sys.exit(f"No Voicebox profile called {ep.VOICE!r}. Found: {', '.join(prof)}")
    (root / "audio").mkdir(exist_ok=True)
    for i, text in enumerate(ep.LINES, 1):
        g = json.loads(call("/generate", dict(profile_id=prof[ep.VOICE.lower()], text=text, language="en", engine="chatterbox_turbo", seed=getattr(ep, "SEEDS", {}).get(i, 7)))); gid = g.get("id") or g["generation_id"]
        while True:
            last = [json.loads(l[5:]) for l in call(f"/generate/{gid}/status").decode().splitlines() if l.startswith("data:")][-1].get("status", "").lower()
            if last in ("failed", "error", "cancelled"): sys.exit(f"voice line {i} failed")
            if last not in ("generating", "pending", "queued", "processing", "loading", "loading_model"): break
            time.sleep(1)
        (root / f"audio/line_{i:02d}.wav").write_bytes(call(f"/audio/{gid}")); print("voice line", i, "done", flush=True)

def prep(ep, root):
    parts = []
    for i in range(1, len(ep.LINES) + 1):
        x = load_audio(root / f"audio/line_{i:02d}.wav"); on = np.flatnonzero(np.abs(x) > .004); x = x[max(on[0] - 480, 0):on[-1] + 2400]
        if i > 1: parts.append(np.zeros(int(ep.GAPS.get(i, .4) * SR), np.float32))
        parts.append(x)
    sf.write(root / "audio/vo_raw.wav", np.concatenate(parts), SR); run(sys.executable, HERE.parent / "tools/sfxmix.py", "master-vo", root / "audio/vo_raw.wav", root / "audio/vo_final.wav")
    from faster_whisper import WhisperModel
    norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower()); spoken = {norm(k): v.split() for k, v in getattr(ep, "SPOKEN", {}).items()}; disp = ep.DISPLAY.split(); want = [(norm(p), i) for i, d in enumerate(disp) for p in spoken.get(norm(d), [d])]; got = []
    for s in WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(load_audio(root / "audio/vo_final.wav", 16000), word_timestamps=True, language="en")[0]:
        for w in s.words:
            q = spoken.get(norm(w.word), [w.word]); d = (w.end - w.start) / len(q); got += [(norm(p), w.start + k * d, w.start + (k + 1) * d) for k, p in enumerate(q)]
    t = [None] * len(want)
    for a, b, n in difflib.SequenceMatcher(a=[w[0] for w in want], b=[g[0] for g in got], autojunk=False).get_matching_blocks():
        for k in range(n): t[a + k] = got[b + k][1:]
    known = [i for i, v in enumerate(t) if v]
    if len(known) < .8 * len(t): sys.exit("The voice does not match DISPLAY: " + " ".join(g[0] for g in got))
    S = np.interp(range(len(t)), known, [t[i][0] for i in known]); N = np.interp(range(len(t)), known, [t[i][1] for i in known]); ix = [[k for k, w in enumerate(want) if w[1] == i] for i in range(len(disp))]
    (root / "words.json").write_text(json.dumps([dict(w=d, start=round(float(S[k[0]]), 3), end=round(float(N[k[-1]]), 3)) for d, k in zip(disp, ix)], indent=1), "utf-8"); print(f"matched {len(known)} of {len(t)} spoken words")


def main(folder, mode):
    root = Path(folder).resolve(); sp = importlib.util.spec_from_file_location("episode", root / "episode.py"); ep = importlib.util.module_from_spec(sp); sp.loader.exec_module(ep)
    if not getattr(ep, "SOURCES", None): sys.exit("episode.py lists no SOURCES. Add one for every claim in the script.")
    if mode in ("voice", "prep"): return dict(voice=voice, prep=prep)[mode](ep, root)
    T = Words(root); total = plan(ep, T); N = int(total * FPS); P = plates(ep, root); captions(ep, T, P, root, total); f, g = np.empty((H, W, 3), np.float32), np.empty((H, W, 3), np.float32)
    [(root / d).mkdir(exist_ok=True) for d in ("work", "out")]; shutil.copytree(HERE / "fonts", root / "work/fonts", dirs_exist_ok=True)
    raw = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]; sub = "subtitles=captions.ass:fontsdir=work/fonts"
    if mode == "stills":
        ts = [s["t0"] + (s["t1"] - s["t0"]) * k for s in ep.SHOTS for k in (.3, .88)]
        for i, t in enumerate(ts): run(*raw, "-vf", f"setpts=PTS+{t}/TB,{sub},scale=432:-1", "-frames:v", 1, f"work/s{i:02d}.png", input=frame(ep, T, P, t, f, g), cwd=root)
        run("ffmpeg", "-y", "-v", "error", "-i", "work/s%02d.png", "-vf", f"tile={(len(ts) + 1) // 2}x2", "-frames:v", 1, "-q:v", 3, "work/stills.jpg", cwd=root); [p.unlink() for p in (root / "work").glob("s[0-9][0-9].png")]; return
    mix(ep, T, P, root, total)
    p = subprocess.Popen(raw + ["-i", "audio/mix.wav", "-vf", "noise=alls=4:allf=t," + sub, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p",
                                "-c:a", "aac", "-b:a", "192k", "-t", f"{N / FPS:.4f}", "-movflags", "+faststart", f"out/{ep.SLUG}.mp4"], stdin=subprocess.PIPE, cwd=root)
    for k in range(N): p.stdin.write(frame(ep, T, P, k / FPS, f, g))
    p.stdin.close(); sys.exit("encode failed") if p.wait() else print("rendered", f"out/{ep.SLUG}.mp4", f"{N / FPS:.2f}s")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("voice", "prep", "stills", "build"): sys.exit(__doc__)
    main(*sys.argv[1:])
