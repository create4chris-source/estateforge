"""One episode as a film: reads episode.json, places every shot, graphic, word and sound in time, and draws any frame."""
import json, math, re, sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

from . import FPS, H, W
from . import cuts, gfx, lens
from .ink import CAPS, FONTS, Ink, one, smooth, spring
from .photo import SH, SW, Photo
from .templates import build

# move: zoom from/to, sideways, up and forward travel. Travel is what makes near things pass far things.
MOVES = dict(
    push=dict(z=(1.05, 1.17), dz=(.0, .26)), pull=dict(z=(1.22, 1.05), dz=(.24, .0)), drift=dict(z=(1.06, 1.14), tx=(-46, 46)),
    orbit_l=dict(z=(1.08, 1.17), tx=(-86, 86), dz=(.0, .10)), orbit_r=dict(z=(1.08, 1.17), tx=(86, -86), dz=(.0, .10)),
    crane_up=dict(z=(1.10, 1.14), ty=(84, -64)), crane_down=dict(z=(1.14, 1.08), ty=(-70, 78)),
    dolly=dict(z=(1.26, 1.05), dz=(-.10, .42)), dive_in=dict(z=(1.06, 1.42), dz=(.0, .55), curve="in"), dive=dict(z=(1.05, 2.1), dz=(.0, .6), curve="in"), hold=dict(z=(1.05, 1.11), dz=(0, .08)))


def solid(text, path, size, mat):
    """One 3D letter per sprite: lit face, bevelled edge, extruded side, soft shadow."""
    F = ImageFont.truetype(str(path), size); total = F.getlength(text); pad, dep = int(size * .16), max(6, int(size * .06)); out = []
    for i, ch in enumerate(text):
        if ch == " ": continue
        x0 = F.getlength(text[:i + 1]) - F.getlength(ch); w = int(F.getlength(ch)) + 2 * pad; h = int(size * 1.25) + 2 * pad; m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((pad, pad + size), ch, font=F, fill=255, anchor="ls"); m = np.asarray(m, np.float32) / 255; side = np.zeros_like(m)
        for k in range(dep, 0, -1): side = np.maximum(side, nd.shift(m, (k, k * .5), order=0))
        a, b, c = (np.array(q, np.float32) for q in mat["face"]); g = np.clip((np.arange(h) - pad - size * .2) / (size * .85), 0, 1)[:, None, None]; f = np.where(g < .5, a + (b - a) * g * 2, b + (c - b) * (g * 2 - 1)) * np.ones((h, w, 1), np.float32); s = nd.gaussian_filter(m, size / 260); e = (s - nd.shift(s, (size / 110, size / 150), order=1))[..., None]; f = np.clip(f + e * mat["bevel"], 0, 255); sh = nd.gaussian_filter(np.maximum(m, side), size * .035) * mat["shadow"]; al = np.maximum(np.maximum(m, side), sh); C = np.where((side > .5)[..., None], np.array(mat["side"], np.float32), 0.) * (1 - m[..., None]) + f * m[..., None]; out.append((np.dstack([C, al]).astype(np.float32).copy(order="C"), x0 + F.getlength(ch) / 2 - total / 2, h / 2 - pad - size))
    return out


class Film:
    def __init__(self, root, plan=False):
        self.root = Path(root).resolve(); self.ep = ep = json.loads((self.root / "episode.json").read_text("utf-8")); self.T = T = build(ep["template"], ep.get("look", "day"), ep.get("seed", ep.get("number", 0))); self.P = T["P"]
        p = self.root / "words.json"; self.words = json.loads(p.read_text("utf-8")) if p.exists() else self.guess(); self.total = round((self.words[-1]["end"] + ep.get("tail", .20)) * FPS) / FPS; self.keys = {}
        for b in ep["beats"]:
            for w in b.get("key", []): self.keys[id(self.find(b["id"], w))] = 1
        for w in self.words: w["key"] = id(w) in self.keys
        self.shots, self.gfx, self.solids, self.kicks, self.sfx = [], [], [], [], []; last = None; k = c = 0
        for b in ep["beats"]:
            for s in b.get("shots", []):
                s = dict(s, t0=self.time(b["id"], s.get("at", 0)), beat=b["id"], img=str(s.get("img", last))); last = s["img"]
                if "move" not in s: s["move"] = T["moves"][k % len(T["moves"])]; k += 1
                self.shots.append(s)
            for q in b.get("show", []):
                q = dict(q, t0=self.time(b["id"], q.get("at", 0)), beat=b["id"]); q["t1"] = self.time(b["id"], q["to"]) if "to" in q else self.span(b["id"])[1]
                if isinstance(q.get("every"), list): q["every"] = [max(self.time(b["id"], e) - q["t0"], 0) for e in q["every"]]
                (self.solids if q["do"] == "solid" else self.gfx).append(q)
        self.shots.sort(key=lambda s: s["t0"]); self.shots[0]["t0"] = 0.; self.links = []
        for i, s in enumerate(self.shots): s["n"] = i; s["t1"] = self.shots[i + 1]["t0"] if i + 1 < len(self.shots) else self.total; s["a"], s["b"] = s["t0"], s["t1"]
        for s0, s in zip(self.shots, self.shots[1:]):
            kind = s.get("cut")
            if s["t1"] - s["t0"] < .45 and (self.root / "words.json").exists(): sys.exit(f"shot {s['n'] + 1} ({s['beat']}) lasts only {s['t1'] - s['t0']:.2f} s; move its anchor")
            if not kind and s0["img"] != s["img"]: kind = T["cuts"][c % len(T["cuts"])]; c += 1
            if not kind or kind == "jump": continue                       # same photo, new framing: a clean punch-in
            d = min(s.get("len", cuts.SPEC[kind][0]), 1.5 * (s0["t1"] - s0["t0"]), 1.5 * (s["t1"] - s["t0"])); a = max(s["t0"] - d * (.35 if kind not in cuts.LOCKED | {"gate", "shut"} else .15), s0["t0"] + .1); b = min(a + d, s["t1"] - .05); s0["b"], s["a"] = max(s0["b"], b), a; self.links.append((a, b, kind, s0, s)); self.sfx += [(a + o, n, g) for o, n, g in cuts.SPEC[kind][1]]
        if ep.get("loop", True) and self.shots[0]["img"] == self.shots[-1]["img"] and len(self.shots) > 1: self.ring = .30     # last frames settle on frame 0
        else: self.ring = 0.
        for q in self.gfx: self.sfx += [(q["t0"] + o, n, g) for o, n, g in gfx.cues(q["do"], q)]
        for q in self.gfx:
            if q["do"] == "stamp": self.kicks.append((q["t0"] + .13, 1.))
            if q["do"] == "big": self.kicks.append((q["t0"] + .05, .5))
            if q["do"] == "valueline": self.kicks += [(q["t0"] + e, .6 + .4 * (i == len(q.get("every", [])) - 2)) for i, e in enumerate(q.get("every", [])[1:])]
            if q["do"] == "count": self.kicks.append((q["t0"] + q.get("secs", .9), .35))
        for q in self.solids: q["spr"] = None if plan else solid(q["text"], FONTS / f"{T['P']['head']}.ttf", 420, T["metal"]); hit = q["t0"] + dict(slam=.20, drop=.30, rise=.4)[q.get("enter", T["enter"])]; q["t0"] > .05 and (self.kicks.append((hit, .8)), self.sfx.append((hit - .02, "boom", 7)))
        for s in self.shots:
            fx = s.get("fx", {}); "sweep" in fx and self.sfx.append((self.time(s["beat"], fx["sweep"]) - .2, "car", 11)); "scan" in fx and self.sfx.append((self.time(s["beat"], fx["scan"]), "sweep-long", 14))
        self.photos = {}; im = ep["images"]
        if plan: self.groups(); return                                      # timing only, no pictures needed
        for n in dict.fromkeys(s["img"] for s in self.shots):
            p = next((self.root / "images").glob(f"{n}.*"), None) or next((self.root / "images").glob(f"0{n}.*"), None)
            if not p: sys.exit(f"missing image: images/{n}.jpg (or .png, .webp)")
            self.photos[n] = Photo(p, T["grade"], im.get(n, {}))
        self.f, self.g = np.empty((H, W, 3), np.float32), np.empty((H, W, 3), np.float32); self.Z, self.Zb = np.empty((H, W), np.float32), np.empty((H, W), np.float32); self.out = np.empty((H, W, 4), np.uint8); self.groups()

    # ---- time
    def guess(self):
        """Word times before there is a voice, so a plan can be drawn and checked."""
        t, W_ = 0., []
        for i, b in enumerate(self.ep["beats"]):
            t += b.get("gap", .16) if i else 0
            for w in b["say"].split(): d = .13 + .036 * len(re.sub(r"\W", "", w)) + (.25 if re.search(r"\d", w) else 0); W_.append(dict(beat=b["id"], w=w, start=t, end=t + d)); t += d + (.18 if w[-1] in ".?!" else .08 if w[-1] in ",;:" else 0)
        return W_
    def span(self, bid):
        q = [w for w in self.words if w["beat"] == bid]; i = [b["id"] for b in self.ep["beats"]].index(bid); nxt = [w for w in self.words if i + 1 < len(self.ep["beats"]) and w["beat"] == self.ep["beats"][i + 1]["id"]]; return q[0]["start"], nxt[0]["start"] if nxt else self.total
    def find(self, bid, phrase):
        phrase, _, n = phrase.partition("#"); k = lambda s: re.sub(r"[^a-z0-9$₦£€²%.]", "", s.lower()).strip("."); q = [w for w in self.words if w["beat"] == bid]; p = [k(x) for x in phrase.split()]; hit = [q[i] for i in range(len(q) - len(p) + 1) if [k(w["w"]) for w in q[i:i + len(p)]] == p]
        if len(hit) < int(n or 1): sys.exit(f"beat {bid!r}: {phrase!r} is not in its line")
        return hit[int(n or 1) - 1]
    def time(self, bid, at):
        """A number = seconds after the beat starts. "word", "word#2", "word+0.2" = when that word is spoken. "end-0.3" = before the beat ends."""
        a, b = self.span(bid); a = 0. if bid == self.ep["beats"][0]["id"] else a
        if isinstance(at, (int, float)): return a + at
        m = re.match(r"^(.*?)([+-]\d*\.?\d+)?$", at); off = float(m[2] or 0); return (b if m[1] == "end" else a if m[1] == "start" else self.find(bid, m[1])["start"]) + off

    # ---- captions
    def groups(self):
        fn, n, up = CAPS[self.T["caps"]]; G, cur = [], []; n = self.ep.get("caption_words", n)
        for i, w in enumerate(self.words):
            s = w["w"].strip(",;:\"“”()").rstrip("."); w["show"] = s.upper() if up else s
            if cur and (len(cur) >= n or cur[-1]["beat"] != w["beat"] or cur[-1]["w"][-1] in ".,?!;:…" or sum(len(x["show"]) for x in cur) + len(s) > (13 if self.T["caps"] == "poster" else 19)): G.append(cur); cur = []
            cur.append(w)
        G.append(cur); self.capfn = fn; self.G = [(g, min(G[i + 1][0]["start"] - .05 if i + 1 < len(G) else self.total + 1, g[-1]["end"] + .55)) for i, g in enumerate(G)]

    # ---- camera
    def cam(self, s, t):
        m = {**MOVES[s["move"]], **{k: s[k] for k in ("z", "tx", "ty", "dz", "curve") if k in s}}; u = one((t - s["a"]) / max(s["b"] - s["a"], .01)); c = m.get("curve", "ease"); e = u * u * (.35 + .65 * u) if c == "in" else .72 * u + .28 * smooth(u); v = lambda k: (lambda q: q[0] + (q[1] - q[0]) * e)(m.get(k, (0, 0))); z0, z1 = m["z"]; z = z0 * (z1 / z0) ** e; amp = s.get("depth", 1.)
        kick = kx = ky = 0.
        for a, q in self.kicks:
            d = t - a
            if 0 <= d < .6: h = q * math.exp(-d * 9); kick += .030 * h; kx += 15 * h * math.sin(d * 78); ky += 19 * h * math.cos(d * 66)
        for w in self.words:                                                # key words nudge the camera forward
            d = t - w["start"]
            if w["key"] and 0 <= d < .7: kick += .016 * smooth(d / .07) * math.exp(-d * 5)
        z *= 1 + kick; hx, hy = 4.5 * math.sin(1.32 * t) + 2 * math.sin(3.33 * t + 1.3), 4 * math.sin(1.07 * t + .7) + 1.8 * math.sin(2.95 * t); sc = W / SW * z; fx0, fy0 = s.get("focus", (.5, .5)); fx1, fy1 = s.get("focus_to", (fx0, fy0)); mx, my = abs(v("tx")) * amp * .6 + 6, abs(v("ty")) * amp * .6 + 6; hw, hh = W / 2 / sc, H / 2 / sc; cl = lambda x, lo, hi: (lo + hi) / 2 if lo > hi else min(max(x, lo), hi)
        cx, cy = cl((fx0 + (fx1 - fx0) * e) * SW + (hx + kx) / sc, hw + min(mx, SW / 2 - hw), SW - hw - min(mx, SW / 2 - hw)), cl((fy0 + (fy1 - fy0) * e) * SH + (hy + ky) / sc, hh + min(my, SH / 2 - hh), SH - hh - min(my, SH / 2 - hh)); return sc, cx, cy, v("tx") * amp, v("ty") * amp, v("dz") * amp, s.get("pivot", .35)
    def shot(self, t): return next((s for s in reversed(self.shots) if t >= s["t0"] - 1e-6), self.shots[0])
    def project(self, s, t, p, D=None):
        """Where a photo point (0..1, 0..1) is on screen now."""
        sc, cx, cy, tx, ty, dz, d0 = self.cam(s, t); d = self.photos[s["img"]].d; x, y = p[0] * SW, p[1] * SH; D = float(d[min(max(int(y), 0), SH - 1), min(max(int(x), 0), SW - 1)]) if D is None else D; k = D - d0; q = 1 - dz * k; return ((x - tx * k - cx * dz * k) / q - cx) * sc + W / 2, ((y - ty * k - cy * dz * k) / q - cy) * sc + H / 2
    def point(self, t, p): return self.project(self.shot(t), t, p)

    # ---- one shot at time t
    def photo(self, s, t, f, Z):
        T, ph = self.T, self.photos[s["img"]]; sc, cx, cy, tx, ty, dz, d0 = self.cam(s, t); fx = {**({} if s.get("bare") else T["fx"]), **s.get("fx", {})}; lens.view(ph.img, ph.d, sc, cx, cy, tx, ty, dz, d0, fx.get("wind", 2.6), t, f, Z)
        for q in self.solids:
            if q["t0"] <= t < q["t1"] + .3 and s["img"] == str(q.get("img", s["img"])): self.solid(q, s, t, f, Z, sc)
        at = lambda v: self.time(s["beat"], v); g = lambda k, d=0.: fx.get(k, d); beam = fx.get("torch"); lx = ly = 0.; lr = 1.
        if beam:                                                            # torch = path of points the beam visits, spread over the shot
            path = beam["path"]; u = one((t - s["t0"]) / max(s["t1"] - s["t0"], .1)) * (len(path) - 1); i = min(int(u), len(path) - 2) if len(path) > 1 else 0; e = smooth(u - i); a, b = path[i], path[min(i + 1, len(path) - 1)]; lx, ly = (a[0] + (b[0] - a[0]) * e) * W + 14 * math.sin(t * 2.7), (a[1] + (b[1] - a[1]) * e) * H + 16 * math.sin(t * 2.1 + 1); lr = beam.get("r", 330)
        sw = sx = 0.; sc_ = -1.; iso = iz = 0.
        if "sweep" in fx: a = (t - at(fx["sweep"])) / 1.1; sw = 1.5 * math.sin(math.pi * one(a)); sx = -300 + 1900 * a
        if "scan" in fx: a = (t - at(fx["scan"])) / fx.get("scan_secs", 1.3); sc_ = 1.08 - 1.16 * a if 0 < a < 1 else -1.
        if "isolate" in fx: iz = fx.get("isolate_depth", .3); iso = smooth((t - at(fx["isolate"])) / .35) * .92
        gain = 1.
        if "flicker" in fx: gain = 1 - .55 * (math.sin(t * 47) * math.sin(t * 31 + 2) > .35) * one(1 - abs(t - at(fx["flicker"]) - .35) / .4)
        ac = [int(self.P["accent"][i:i + 2], 16) * 1. for i in (1, 3, 5)]; lens.develop(f, Z, lens.MIST, t, g("fog"), g("fog_near", .55), *map(float, T["fog"]), g("torch_gain", 1.) if beam else 0., lx, ly, float(lr), g("dark", .035), sc_, *ac, iso, iz, sw, sx, gain)
        if g("leak"): f += (np.exp(-((cuts.xx - W * 1.02 + 60 * math.sin(t * .5)) / 330) ** 2) * (58 + 22 * math.sin(t * 1.3)) * g("leak"))[..., None] * np.array([1, .52, .18], np.float32)
        if g("dust"): lens.motes(f, lens.DUST, t, g("dust"), *T["dust"], 1.)
        if g("embers"): lens.motes(f, lens.DUST, t * 2.2, g("embers"), 1., .45, .12, 1.6)
        if g("ash"): lens.motes(f, lens.DUST, t * 1.4, g("ash"), .62, .60, .58, -1.1)
        if g("rain"): lens.rain(f, lens.DROPS, t, g("rain"))
    def stand(self, s, q):
        """No z given: deep enough to sit in the scene, near enough that at most a tenth of any strip of the letters is covered."""
        d = self.photos[s["img"]].d; k = q.get("size", 330) * SW / W; n = sum(a.shape[1] for a, _, _ in q["spr"]) / 420 * k * .38; x, y = q["on"][0] * SW, q["on"][1] * SH; bands = [d[int(max(y + k * g, 0)):int(max(y + k * (g + .3), 1)), int(max(x - n, 0)):int(min(x + n, SW))] for g in (-.75, -.45, -.15, .15)]      # each band on its own: a ceiling or roof only ever cuts one edge
        q["z"] = max(float(np.percentile(b, 90)) for b in bands if b.size) + .02; return q["z"]
    def solid(self, q, s, t, f, Z, sc):
        """3D type standing in the scene at depth `z`: what is nearer covers it, and it moves with the camera."""
        z = q["z"] if "z" in q else self.stand(s, q); x, y = self.project(s, t, q["on"], z); k = sc * q.get("size", 330) / 420; en = q.get("enter", self.T["enter"]); a0 = t - q["t0"] if q["t0"] > .05 else t + 1.2; off = one((t - q["t1"] + .05) / .25); n = len(q["spr"]); fh, fw = f.shape[:2]
        half = max(abs(dx) + spr.shape[1] * .36 for spr, dx, _ in q["spr"]); k = min(k, fw * .465 / half); half *= k; y = max(y, fh * .075 + k * 420 * .40); x = min(max(x, half + fw * .03), fw * .97 - half) if half < fw * .47 else fw / 2      # a camera push never carries the title off the screen
        gl = -300 + ((t - q["t0"]) % 2.8) * 1300
        for i, (spr, dx, dy) in enumerate(q["spr"]):
            a = a0 - i * .05
            if a <= 0: continue
            b = spring(a, 2.7, .45); zz, oy, al, sh = 1., 0., one(a / .07), 1.
            if en == "slam": u = one(a / .2); zz = 1 + 1.3 * (1 - u) ** 2 + .05 * (b - 1); sh = 1 + .8 * math.exp(-max(a - .2, 0) * 6) * (u >= 1)
            elif en == "drop": oy = -900 * (1 - b)
            else: oy = (1 - (1 - (1 - one(a / .8)) ** 4)) * q.get("size", 330) * 1.1 * sc
            lens.paste3d(f, Z, spr, x + dx * k * zz, y + dy * k * zz + oy + 4 * math.sin(t * 1.2 + i * .7) - 700 * off ** 2, k * zz, z, al * (1 - off), sh, gl)

    # ---- the finished frame
    def scene(self, t):
        link = next((x for x in self.links if x[0] <= t < x[1]), None)
        if not link: self.photo(self.shot(t), t, self.f, self.Z); return self.f
        a, b, kind, s0, s1 = link; p = (t - a) / (b - a); self.photo(s0, t, self.f, self.Z); self.photo(s1, t, self.g, self.Zb); return np.ascontiguousarray(cuts.CUTS[kind](self.f, self.g, self.Z, self.Zb, p, t, self.P), np.float32)
    def frame(self, t, text=True):
        f = self.scene(t); r = t - (self.total - self.ring)
        if self.ring and r > 0:                                             # the seam: the end melts into frame 0, so the loop has no edge
            f = f.copy(); e = smooth((r + 1 / FPS) / self.ring); self.photo(self.shots[0], 0., self.g, self.Zb); f = np.ascontiguousarray(f + (self.g - f) * e, np.float32)
        y = next((q["cap_y"] for q in self.gfx if "cap_y" in q and q["t0"] <= t < q["t1"]), self.T["cap_y"])
        near = min([max(g[0]["start"] - .08 - t, t - stop + .12, 0.) for g, stop in self.G] or [9.]); on = smooth(one(1 - near / .22))
        if text and on > 0: a = max(int(y) - 380, 0); r = np.arange(a, min(int(y) + 320, H)); f = f if f.flags.writeable else f.copy(); x = (np.arange(W) - W / 2) / 430.; lum = float(f[a + 100:a + len(r) - 60:8, 200:W - 200:8, :3].mean()) / (1. if f.max() <= 4 else 255.); f[a:a + len(r)] *= (1 - on * (.08 + .24 * one((lum - .15) / .35)) * np.exp(-((r - y + 40) / 150.) ** 2)[:, None] * np.exp(-x ** 4)[None])[:, :, None].astype(np.float32)     # a soft shade behind the captions, darker on pale pictures
        lens.finish(f, self.out, self.T["vignette"], 1., 1., 1., int(t * FPS), self.T["grain"])
        if text:
            k = Ink(self.out)
            for q in self.gfx:
                if q["t0"] <= t < q["t1"]: a = t - q["t0"]; gfx.DEVICES[q["do"]](k, a if q["t0"] > .05 else a + q.get("lead", .5), q["t1"] - t, q, self.P, self, t)
            for g, stop in self.G:
                if g[0]["start"] - .08 <= t < stop: lead = max(.40 - t, 0) * (g is self.G[0][0]); self.capfn(k, g, t + lead, stop + lead, self.P, y)
            k.surf.flushAndSubmit()
        return self.out
