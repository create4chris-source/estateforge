"""EstateForge engine: turns a folder of realistic images into a premium real estate Short.

  python engine/estate.py <episode-folder> voice              make the voice lines in Voicebox
  python engine/estate.py <episode-folder> prep               join and master the voice, find the word times
  python engine/estate.py <episode-folder> stills noir        frames from every shot, in work/noir.jpg (or golden)
  python engine/estate.py <episode-folder> build noir         render out/<SLUG>_noir.mp4 (or golden)

The episode folder holds episode.py and images/ (01.jpg, 02.jpg ...). See examples/ep01-she-said-no/episode.py.
Anchors are words from DISPLAY: "she says", "no#2" (2nd time), "house+0.2" (offset), "@3.5" (seconds).
"""
import importlib.util, math, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

import sound, trans, vfx
from light import light_up, light_window, relight, run, sky_mask, up
from templates import BODONI, TEMPLATES
from vfx import H, NOSWAY, R2, W, film, xx, yy
from voice import Words, prep, voice

FPS = 30
EASE = dict(ease=lambda u: .5 - .5 * math.cos(math.pi * u), out=lambda u: 1 - (1 - u) ** 4, snap=lambda u: 1 - 2 ** (-9 * u) * (1 - u), lin=lambda u: u, late=lambda u: (lambda v: v * v * (3 - 2 * v))(one((u - .30) / .62)), dive=lambda u: .35 * u + .65 * u ** 3)
one = lambda x: min(max(x, 0.), 1.)


class Film:
    def __init__(self, ep, root, look):
        self.ep, self.root, self.look, self.T = ep, root, look, TEMPLATES[look]; self.w = Words(root); at = self.w.at; self.total = self.w.w[-1]["end"] + ep.TAIL
        S = ep.SHOTS; st = [0.] + [at(s["at"]) for s in S[1:]]; k = 0; self.links = []
        for i, s in enumerate(S):
            s["n"], s["t0"], s["t1"] = i, st[i], st[i + 1] if i + 1 < len(S) else self.total; s["bed"] = s.get("sound") or self.T["bed"][ep.IMAGES[s["image"]]["kind"]]; s["a"], s["b"] = s["t0"], s["t1"]
            if s["t1"] - s["t0"] < .5: sys.exit(f"shot {i + 1} lasts only {s['t1'] - s['t0']:.2f} s")
        for s0, s in zip(S, S[1:]):                                       # neighbouring shots overlap, and both keep moving
            mood = s.get("link", "soft"); kind = mood if mood in ("rise", "time", "gate") else self.T[mood] if mood == "fast" else self.T["soft"][k % len(self.T["soft"])]; k += mood == "soft"
            typed = lambda n: {i for i, x in enumerate(ep.TYPE) if n in x["shots"]}
            if s0["image"] == s["image"] and mood in ("soft", "fast") and typed(s0["n"]) == typed(s["n"]): kind = "glide"; s.setdefault("len", dict(soft=1.6, fast=1.5)[mood])
            d = min(s.get("len", self.T["len"][mood]), 1.1 * (s0["t1"] - s0["t0"]), 1.1 * (s["t1"] - s["t0"])); a, b = s["t0"] - d * .45, s["t0"] + d * .55; s0["b"], s["a"] = b, a; self.links.append((a, b, kind, s0, s))
        self.keys = [at(k) for k in ep.KEY]; self.build_layers()
        self.types = [dict(x, t0=at(x["at"]), t1=at(x["to"]) if "to" in x else 1e9, spr=vfx.letters(x["text"], BODONI, 420, self.T["metal"])) for x in ep.TYPE]
        self.bolts = [at(b) for b in getattr(ep, "BOLTS", [])] if self.look == "noir" else []
        self.f, self.g, self.m, self.b = (np.empty((H, W, 3), np.float32) for _ in range(4))

    # ---- photo layers: relit photo, background plate, sky, subject, sunbeams
    def build_layers(self):
        T, raw, self.L = self.T, {}, {}
        for n in self.ep.IMAGES:
            p = next((self.root / "images").glob(f"{n:02d}.*"), None)
            if not p: sys.exit(f"missing images/{n:02d}.jpg (or .png)")
            raw[n] = np.asarray(Image.open(p).convert("RGB"), np.float32); h, w = raw[n].shape[:2]
            if h <= w or w < 1080: sys.exit(f"{p.name} must be portrait and at least 1080 px wide (it is {w}x{h})")
        for n, im in self.ep.IMAGES.items():
            h, w = raw[n].shape[:2]; sky = sky_mask(raw[n], im["sky"], im.get("keep")) if im.get("sky") else None; img = relight(255 * (raw[n] / 255) ** im.get("lift", 1), sky, T[im["kind"]], im.get("horizon", .46)); q = im.get("window")
            if q and T["lit"]: img = light_window(img, raw[q["from"]], q["box"], q["at"], q.get("scale", 1), T["window_glow"])
            if im.get("lights") and T["lit"]: img = light_up(img, raw[n], **im["lights"])
            L = self.L[n] = dict(img=np.ascontiguousarray(img, np.float32), kind=im["kind"], sway=np.array(im.get("sway", NOSWAY), np.float32).reshape(-1, 5), ground=im.get("road", .74) * h, lamp=q["at"] if q else im.get("lamp"))
            if sky is not None: L["sky"] = np.repeat(sky, 3, 2).astype(np.float32); L["sun"] = im.get("sun", (.06, .40)); L["rays"] = vfx.rays(sky, L["sun"])
            if im.get("subject"):
                m = Image.new("L", (w, h)); d = ImageDraw.Draw(m); d.polygon(im["subject"], fill=255)
                if "ground" in im: d.rectangle((0, im["ground"], w, h), fill=255)
                m = nd.gaussian_filter(np.asarray(m, np.float32) / 255, 1.3); hard = m > .02; i = nd.distance_transform_edt(nd.binary_dilation(hard, iterations=4), return_distances=False, return_indices=True); bg = img[i[0], i[1]]; k = nd.gaussian_filter(hard.astype(np.float32), 3)[..., None]
                L.update(mask=np.repeat(m[..., None], 3, 2).astype(np.float32), bg=np.ascontiguousarray(bg * (1 - k) + nd.gaussian_filter(bg, (4, 4, 0)) * k, np.float32), pivot=np.mean(im["subject"], 0))

    # ---- camera
    def cam(self, s, t):
        for a, b, kind, s0, s1 in self.links:                             # two framings of one photo: the camera travels between them
            if kind in ("glide", "gate") and a <= t <= b: e = (t - a) / (b - a); e = e * e * e * (e * (6 * e - 15) + 10); (c0, x0, y0, u), (c1, x1, y1, _) = self.move(s0, t), self.move(s1, t); c = c0 ** (1 - e) * c1 ** e; k = e if abs(c1 - c0) < 1e-3 else (1 / c - 1 / c0) / (1 / c1 - 1 / c0); return c, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, u
        return self.move(s, t)
    def move(self, s, t):
        ih, iw = self.L[s["image"]]["img"].shape[:2]; u = EASE[s.get("curve", "ease")](one((t - s["a"]) / (s["b"] - s["a"]))); z0, z1 = s["z"]; z = z0 ** (1 - u) * z1 ** u; k = u if z0 == z1 else (1 / z - 1 / z0) / (1 / z1 - 1 / z0); c1 = s.get("c1", s["c0"])
        for a, b, kind, s0, s1 in self.links:                             # a fast link is one forward move through both photos
            if kind == "push" and a <= t <= b: p = (t - a) / (b - a); z *= 1 + .42 * p ** 3 if s is s0 else 1 - .10 * (1 - p) ** 3 if s is s1 else 1
        sc = max(W / iw, H / ih) * max(z, 1.); hw, hh = W / 2 / sc, H / 2 / sc
        dx, dy = 5 * math.sin(1.32 * t) + 2 * math.sin(3.33 * t + 1.3), 4 * math.sin(1.07 * t + .7) + 2 * math.sin(2.95 * t)
        for x in self.types:
            a = t - x["t0"] - .16
            if self.look == "noir" and 0 <= a < .4 and x["t0"] > 0: q = 5 * math.exp(-a * 10); dx += q * math.sin(a * 95); dy += q * math.cos(a * 80)
        cx, cy = (s["c0"][i] + (c1[i] - s["c0"][i]) * k for i in (0, 1)); return sc, min(max(cx * iw - dx / sc, hw), iw - hw), min(max(cy * ih - dy / sc, hh), ih - hh), u
    def shot(self, t): return max((s for s in self.ep.SHOTS if t >= s["t0"] - 1e-6), key=lambda s: s["t0"], default=self.ep.SHOTS[0])

    # ---- one frame
    def photo(self, s, t):
        T, L, f, g, m = self.T, self.L[s["image"]], self.f, self.g, self.m; sc, x, y, u = self.cam(s, t); ih, iw = L["img"].shape[:2]; px = lambda p: ((p[0] - x) * sc + W / 2, (p[1] - y) * sc + H / 2); out = L["kind"] != "interior"; fx = {**T["outside" if out else "inside"], **s.get("fx", {})}
        film(L["img"], sc, x, y, f, L["sway"], t); hide = None; bolt = sum(.42 * one((t - b) / .16) * math.exp(-(t - b) * 3.2) + .16 * math.exp(-((t - b - .42) / .12) ** 2) for b in self.bolts if 0 <= t - b < 1.6)      # a slow glow, never a strobe
        if "mask" in L:
            film(L["mask"], sc, x, y, m, NOSWAY, 0.); hide = m.copy(); d = s.get("depth", .03)
            if d:                                                         # the background moves on its own, so the shot has depth
                q = 1 + d * (1 - u); px_, py_ = L["pivot"]; hw, hh = W / 2 / sc * q, H / 2 / sc * q; film(L["bg"], sc / q, min(max(px_ + (x - px_) * q, hw), iw - hw), min(max(py_ + (y - py_) * q, hh), ih - hh), g, NOSWAY, 0.); f *= m; f += g * (1 - m)
        sky = None
        if "sky" in L:
            film(L["sky"], sc, x, y, m, NOSWAY, 0.); sky = m.copy()
            if hide is None: hide = 1 - sky
            if T["clouds"]: f *= 1 + sky * (vfx.mist(g, t, 2.2, 22) - .5) * T["clouds"]      # moving clouds
            if bolt > .01: f += sky * bolt * np.array([70, 88, 130], np.float32)
        if fx.get("fog") and out:                                         # fog rolls behind the house, and a little in front
            a = vfx.mist(g, t, 5, 15) ** 2 * fx["fog"] * np.exp(-((yy - px((0, L["ground"]))[1] + 260) / 430) ** 2)[..., None]; a *= (1 - .75 * hide) if "mask" in L else (1 - .5 * hide) if hide is not None else 1; f += (np.array(T["fog_col"], np.float32) - f) * a
        for q in self.types: self.type3d(q, s, t, L, hide, px, sc)
        if bolt > .01: f *= 1 + bolt * .75
        if fx.get("headlights") is not None:                              # a car passes and its lights sweep the house
            a = (t - self.w.at(fx["headlights"])) / 1.15
            if 0 < a < 1: f *= 1 + (1.25 * math.sin(math.pi * a) * np.exp(-((xx + W * .35 - W * 1.7 * a) / 210) ** 2 - ((yy - px((0, L["ground"]))[1] + 330) / 400) ** 2))[..., None] * np.array([1, .95, .82], np.float32)
        if L["lamp"] and T["lit"]: lx, ly = px(L["lamp"]); f += (np.exp(-(((xx - lx) ** 2 + (yy - ly) ** 2) / (170 * sc) ** 2)) * (16 + 9 * math.sin(t * 2.1) + 5 * math.sin(t * 13)))[..., None] * np.array([1, .58, .2], np.float32)
        if fx.get("rays") and "rays" in L: film(L["rays"], sc * 8, x / 8, y / 8, g, NOSWAY, 0.); f += g * (vfx.mist(m, t, 7, 10) * .9 + .25) * fx["rays"] * 105 * np.array([1, .72, .38], np.float32)
        if fx.get("beam"): f += (np.exp(-((xx - yy * .55 - 60 - 60 * math.sin(t * .5)) / 190) ** 2) * (26 + 8 * math.sin(t * 1.3)))[..., None] * fx["beam"] * np.array([1, .74, .42], np.float32)
        if fx.get("rainlight"): f *= .9 + .2 * fx["rainlight"] * vfx.mist(g, t, 1, 9)[::-1]
        if fx.get("dust"): vfx.motes(f, vfx.DUST, t, fx["dust"], *T["dust_col"])
        if fx.get("rain") and out: vfx.rain(f, vfx.DROPS, t, fx["rain"], int(min(max(px((0, L["ground"]))[1], 0), H - 10)))
        if fx.get("flare") and "sun" in L:
            sx, sy = px((L["sun"][0] * iw, L["sun"][1] * ih)); a = fx["flare"] * (.8 + .2 * math.sin(t * 1.9)) * one(1.4 - abs(sx - W / 2) / W); f += (np.exp(-((yy - sy) / 7) ** 2 - ((xx - sx) / 620) ** 2) * 70 * a + np.exp(-((yy - sy) ** 2 + (xx - sx) ** 2) / 210 ** 2) * 60 * a)[..., None] * np.array([1, .70, .36], np.float32)
            for k, r in ((.55, 46), (1.25, 84), (1.6, 30)): gx, gy = sx + (W / 2 - sx) * k * 1.3, sy + (H / 2 - sy) * k; d = np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2); f += (np.clip((r - d) / 6, 0, 1) * 11 * a)[..., None] * np.array([1, .8, .45], np.float32)
        
    def type3d(self, q, s, t, L, hide, px, sc):
        """3D letters standing behind the house. They belong to the photo, so they move with the camera."""
        if t < q["t0"] or t >= q["t1"] or s["n"] not in q["shots"] or hide is None: return
        x0, y0, size = q["on"][s["image"]]; k = sc * size / 420; cx, cy = px((x0, y0)); sweep = -300 + ((t - q["t0"]) % 2.6) * 1400
        for i, (spr, dx, dy) in enumerate(q["spr"]):
            a = one((t - q["t0"] - i * .06) / (.20 if self.T["enter"] == "slam" else .75)); e = 1 - (1 - a) ** 4
            if a <= 0: continue
            if self.T["enter"] == "slam": z, oy, al, br = 1 + .7 * (1 - e), 0, one(a * 2.5), 1 + .9 * math.exp(-max(t - q["t0"] - i * .06 - .2, 0) * 6) * (a >= 1)
            else: z, oy, al, br = 1, (1 - e) * size * 1.05 * sc, 1, 1
            X, Y = cx + dx * k * z, cy + dy * k * z + oy + 5 * math.sin(t * 1.1 + i)
            vfx.sprite(self.f, spr, X, Y, k * z, k * z, hide, al, sweep, br); gy = px((0, L["ground"]))[1]          # and their reflection on the wet road
            road = np.zeros((H, W, 1), np.float32); road[:] = 1 - np.clip((yy - gy) / 60, 0, 1)[..., None]; vfx.sprite(self.f, spr, X + 4 * math.sin(t * 5), gy + (gy - Y) * .34, k * z, -k * z * .42, road, al * self.T["reflect"], -9e3, 1.)

    def frame(self, t):
        link = next((x for x in self.links if x[0] <= t < x[1]), None)
        if link and link[2] != "glide":
            a, b, kind, s0, s1 = link; self.photo(s0, t); A = self.f.copy(); self.photo(s1, t); sc, x, y, _ = self.cam(s1, t); px = lambda q: ((q[0] - x) * sc + W / 2, (q[1] - y) * sc + H / 2)
            if kind == "gate": self.f[:] = trans.gate(A, self.f, (t - a) / (b - a), self.ep.GATE, px)
            else: self.f[:] = trans.blend(kind, A, self.f, (t - a) / (b - a), t, self.T, (self.L[s1["image"]]["ground"] * .86 - y) * sc + H / 2, self.b)
        else: self.photo(self.shot(t), t)
        f = self.f; hit = sum(math.exp(-(t - k) * 4) * one((t - k) / .08) for k in self.keys if 0 <= t - k < .9); f *= 1 + .10 * hit       # key words lift the light, not the camera
        f *= np.clip(1 - self.T["vignette"] * R2, .16, 1); return np.clip(f, 0, 255).astype(np.uint8).tobytes()

    # ---- text: every word moves; key words are bigger and in metal
    def width(self, c, s, size):
        if "em" not in c: h = TTFont(str(c["font"])); c["em"] = h["head"].unitsPerEm / (h["OS/2"].usWinAscent + h["OS/2"].usWinDescent); c["pil"] = ImageFont.truetype(str(c["font"]), 200)
        return c["pil"].getlength(s) / 200 * size * c["em"]
    def captions(self):
        T, at, G, cur = self.T, self.w.at, [], []; st = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"; isk = lambda w: any(abs(w["start"] - k) < .02 for k in self.keys); ev = []
        for w in self.w.w:
            if cur and (len(cur) >= T["cap"]["words"] or cur[-1]["w"][-1] in ".,?!" or isk(w) or isk(cur[-1])): G.append(cur); cur = []
            cur.append(w)
        G.append(cur); add = lambda l, a, b, sty, tx: ev.append(f"Dialogue: {l},{st(max(a, 0))},{st(min(b, self.total))},{sty},,0,0,0,,{tx}")
        for i, g in enumerate(G):
            big = isk(g[0]); c = T["key" if big else "cap"]; stop = min(G[i + 1][0]["start"] if i + 1 < len(G) else self.total, g[-1]["end"] + .4); tx = [x["w"].strip(".,") for x in g]; tx = [x.upper() for x in tx] if T["cap"]["upper"] else tx
            size = c["size"]; ws = [self.width(c, x, size) for x in tx]; gap = size * .30; tot = sum(ws) + gap * (len(ws) - 1); k = min(1, 860 / tot); x = 540 - tot * k / 2
            for w, s, a in zip(g, tx, ws):
                X, Y = x + a * k / 2, 1370; x += (a + gap) * k; fs = size * k
                mv = f"\\pos({X:.0f},{Y})\\fscx{124 if big else 108}\\fscy{124 if big else 108}\\blur7\\t(0,200,0.5,\\fscx100\\fscy100\\blur0.5)\\fad(70,90)" if T["cap"]["move"] == "slam" else f"\\move({X:.0f},{Y + (70 if big else 38)},{X:.0f},{Y},0,{420 if big else 300})\\blur7\\t(0,300,\\blur0.5)\\fad(200,120)"
                add(5, w["start"] - .03, stop, "Key" if big else "Cap", f"{{{mv}\\fs{fs:.0f}}}{s}")
        for x in self.ep.TEXT:
            a, b = at(x["at"]), at(x["to"]); p = f"\\an5\\pos(540,{x['y']})"
            if x["kind"] == "count":                                      # money counts up, fast then slow
                n = int((b - a) * FPS)
                for j in range(n): u = 1 - (1 - one(j / (x.get("secs", .9) * FPS))) ** 4; v = x["from"] + (x["value"] - x["from"]) * u; add(7, a + j / FPS, a + (j + 1) / FPS, "Count", f"{{{p}\\fscx{100 + 10 * (1 - one(j / 5)):.0f}\\fscy{100 + 10 * (1 - one(j / 5)):.0f}}}{x['sign']}{int(round(v)):,}")
            elif x["kind"] == "place": add(6, a, b, "Place", f"{{{p}\\fsp{10 if a <= 0 else 44}\\t(0,700,\\fsp14)\\fad({0 if a <= 0 else 200},150)}}{x['text']}")
            else: add(6, a, b, "Small", f"{{{p}\\fad(0,150)}}{x['text']}")
        for x in getattr(self.ep, "TAGS", []):                            # a fine line points at a detail and follows it as the camera moves
            a, b = at(x["at"]), at(x["to"])
            for j in range(int((b - a) * FPS)):
                t = a + j / FPS; s = self.shot(t)
                if s["image"] != x["image"]: continue
                sc, cx, cy, _ = self.cam(s, t); X, Y = (x["point"][0] - cx) * sc + W / 2, (x["point"][1] - cy) * sc + H / 2; u = 1 - (1 - one(j / 9)) ** 3; v = 1 - (1 - one((j - 5) / 9)) ** 3; dx, dy = x["move"]; ex, ey = X + dx * u, Y + dy * u; side = 1 if dx > 0 else -1; fade = one((b - t) / .35)
                if not (40 < X < W - 40 and 150 < Y < 1500): continue
                add(6, t, t + 1 / FPS, "Line", f"{{\\an7\\pos(0,0)\\alpha&H{int(255 * (1 - fade)):02X}&\\p1}}m {X - 7:.0f} {Y:.0f} l {X:.0f} {Y - 7:.0f} {X + 7:.0f} {Y:.0f} {X:.0f} {Y + 7:.0f} m {X - 1.5:.0f} {Y:.0f} l {ex - 1.5:.0f} {ey:.0f} {ex + 1.5:.0f} {ey:.0f} {X + 1.5:.0f} {Y:.0f}")
                if v > 0: add(7, t, t + 1 / FPS, "Tag", f"{{\\an{4 if side > 0 else 6}\\pos({ex + side * 14 + side * 26 * (1 - v):.0f},{ey:.0f})\\alpha&H{int(255 * (1 - v * fade)):02X}&}}{x['text']}")
        c, k = T["cap"], T["key"]; dark = "&H00081018,&H48000000"
        (self.root / "captions.ass").write_text("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, Spacing, BorderStyle, Outline, Shadow, Alignment\n" + "\n".join(
            [f"Style: {n},{q['fam']},{q['size']},&H00{q['col'][2:-1]},{dark},{q['b']},{q['i']},0,1,4,4,5" for n, q in (("Cap", c), ("Key", k))] + [f"Style: Count,{k['fam']},168,&H00{k['col'][2:-1]},{dark},{k['b']},0,0,1,4,5,5", f"Style: Place,Instrument Sans,36,&H00F2FAFF,{dark},-1,0,14,1,3,2,5",
             f"Style: Small,Instrument Sans,32,&H00F2FAFF,{dark},-1,0,5,1,2.5,1,5", f"Style: Tag,Instrument Sans,54,&H00F2FAFF,{dark},-1,0,0,1,3.5,2,5", f"Style: Line,Arial,20,&H00{k['col'][2:-1]},{dark},0,0,0,1,1,1,7"]) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n", encoding="utf-8-sig")

    def cues(self):
        C = []; at = self.w.at; N = self.look == "noir"
        for a, b, kind, *_ in self.links: C += {"push": [(a - .05, "whoosh-cinematic", .07)], "rise": [(a, "thunder", .12), (a, "riser", .03)], "gate": [(a, "gate", .10), (a, "riser", .03)]}.get(kind, [(a, "air", .05)] if kind != "glide" else [(a, "whoosh", .03)])
        C += [(b, "thunder", .13) for b in self.bolts]
        for x in self.types: C.append((max(x["t0"] + (.14 if N else 0), 0), "impact-bass-2" if N else "impact-bass-1", .10 if N else .06))
        for s in self.ep.SHOTS:
            if s.get("fx", {}).get("headlights") is not None: C.append((at(s["fx"]["headlights"]) - .25, "car", .13))
        for x in self.ep.TEXT:
            if x["kind"] == "count": C += [(at(x["at"]) + .9 * (1 - (1 - k / 14) ** .5), "tick", .07) for k in range(14)]
        return C


def main(folder, mode, look=None):
    root = Path(folder).resolve(); sp = importlib.util.spec_from_file_location("episode", root / "episode.py"); ep = importlib.util.module_from_spec(sp); sp.loader.exec_module(ep)
    if not getattr(ep, "SOURCES", None): sys.exit("episode.py lists no SOURCES. Add one for every claim in the script.")
    if mode in ("voice", "prep"): return dict(voice=voice, prep=prep)[mode](ep, root)
    [(root / d).mkdir(exist_ok=True) for d in ("work", "out")]; shutil.copytree(HERE / "fonts", root / "work/fonts", dirs_exist_ok=True); F = Film(ep, root, look); F.captions(); raw = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]; sub = "subtitles=captions.ass:fontsdir=work/fonts"
    if mode == "stills":
        ts = sorted([0.] + [a + (b - a) * k for a, b, *_ in F.links for k in (-.3, .3, .5, .7)] + [F.total - .1])
        for i, t in enumerate(ts): run(*raw, "-vf", f"setpts=PTS+{t}/TB,{sub},scale=432:-1", "-frames:v", 1, f"work/s{i:02d}.png", input=F.frame(t), cwd=root)
        run("ffmpeg", "-y", "-v", "error", "-i", "work/s%02d.png", "-vf", f"tile={(len(ts) + 2) // 3}x3", "-frames:v", 1, "-q:v", 3, f"work/{look}.jpg", cwd=root); [p.unlink() for p in (root / "work").glob("s[0-9][0-9].png")]
        return print(f"{len(ep.SHOTS)} shots, {F.total:.1f} s:", " ".join(f"{s['t0']:.2f}" for s in ep.SHOTS))
    sound.mix(ep, F.T, F.cues(), [F.w.at(b) for b in ep.BEATS], root, F.total, root / f"audio/{look}.wav"); N = int(F.total * FPS)
    p = subprocess.Popen(raw + ["-i", f"audio/{look}.wav", "-vf", "noise=alls=4:allf=t," + sub, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-maxrate", "18M", "-bufsize", "36M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                                "-t", f"{N / FPS:.4f}", "-movflags", "+faststart", f"out/{ep.SLUG}_{look}.mp4"], stdin=subprocess.PIPE, cwd=root)
    for k in range(N): p.stdin.write(F.frame(k / FPS))
    p.stdin.close(); sys.exit("encode failed") if p.wait() else print("rendered", f"out/{ep.SLUG}_{look}.mp4", f"{N / FPS:.2f} s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[1] not in ("voice", "prep", "stills", "build") or (a[1] in ("stills", "build") and (len(a) < 3 or a[2] not in TEMPLATES)): sys.exit(__doc__)
    main(*a[:3])
