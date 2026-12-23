"""Moving graphics that carry information. Every device takes (k, a, left, q, P, film, t):
k = Ink, a = seconds since it appeared, left = seconds until it leaves, q = its settings, P = the template's colours.
Each also has a CUES entry: the sounds it makes, as (seconds after it appears, sound, level)."""
import math, random
from functools import lru_cache
from pathlib import Path

import numpy as np
import skia

from . import H, W
from .ink import face, fit, font, one, out3, out5, rgb, smooth, spring, width

gone = lambda left, d=.22: one(1 - left / d) if left < d else 0.
lerp = lambda a, b, u: a + (b - a) * u


def when(q, i, first, step):
    """When row i arrives. every = seconds between rows, or a list with one spoken word per row."""
    e = q.get("every", step); return (e[i] if i < len(e) else e[-1] + .5 * (i - len(e) + 1)) if isinstance(e, list) else first + i * e


def money(v, q):
    d = q.get("decimals", 0); s = f"{v:,.{d}f}"; return f"{q.get('prefix', '')}{s}{q.get('suffix', '')}"


# ---- shared by every template
def place(k, a, left, q, P, film, t):
    """Where and when. Sits top left, wipes open from a thin bar."""
    o = gone(left); x, y = 70, q.get("y", 300); e = out5(a / .45); s = q["text"]; f = P["label"]; z = fit(s, f, 50, 760); w = width(s, f, z); sub = q.get("sub")
    k.rect(x, y - 46, x + 9, y + (64 if sub else 20), P["accent"], (1 - o) * one(a / .1)); k.c.save(); k.c.clipRect(skia.Rect.MakeLTRB(x + 22, y - 90, x + 22 + (max(w, width(sub or "", f, 34)) + 60) * e * (1 - o), y + 100)); k.text(s, x + 32 - 50 * (1 - e), y + (-4 if sub else 6), f, z, P["paper"], 1, "l", shadow=.8)
    if sub: k.text(sub, x + 32 - 90 * (1 - e), y + 46, f, 34, P["accent2"], 1, "l", shadow=.8)
    k.c.restore()

def source(k, a, left, q, P, film, t):
    """Names the source on screen. Viewers and reviewers can both see the claim was checked."""
    s = "Source: " + q["text"]; k.text(s, W / 2, q.get("y", 1508), "naija_text", fit(s, "naija_text", 30, 760), P["paper"], .82 * one(a / .3) * (1 - gone(left)), shadow=.9)

def note(k, a, left, q, P, film, t):
    k.text(q["text"].upper(), W / 2, q.get("y", 1508), "naija_text", 25, P["paper"], .80 * (1 - gone(left)) * one(a / .2), track=5, shadow=.9)

def tag(k, a, left, q, P, film, t):
    """A line grows out of a detail in the photo and a label pops on its end. It follows the camera."""
    x, y = film.point(t, q["point"]); dx, dy = q.get("move", (150, -190)); o = gone(left); e = out3(a / .22) * (1 - o); b = spring(a - .14, 3, .42) * (1 - o); r = 13 + 26 * ((a * 1.1) % 1)
    ex = min(max(x + dx, 190), W - 230); ey = min(max(y + dy, 260), 1180); k.dot(x, y, r, P["accent"], (1 - (a * 1.1) % 1) * (1 - o), 4); k.dot(x, y, 10 * min(e * 1.4, 1), P["accent"], 1 - o); k.line(x, y, lerp(x, ex, e), lerp(y, ey, e), P["accent"], 5, 1 - o); f = P["label"]; w = width(q["text"], f, 48)
    if b > .02:
        with k.at(ex, ey, b): k.rect(-w / 2 - 26, -44, w / 2 + 26, 32, "#000000", .35, 14, blur=12); k.rect(-w / 2 - 26, -48, w / 2 + 26, 28, P["paper"], 1, 14); k.text(q["text"], 0, 8, f, 48, P["dark"], shadow=0)

def count(k, a, left, q, P, film, t):
    """Rolling digits, each on its own wheel. The last digits settle last."""
    D = q.get("secs", .9); v0, v1 = q.get("from", 0), q["value"]; y = q.get("y", 560); f = P["head"]; s = money(v1, q); z = fit(s, f, q.get("size", 210), 900); o = gone(left); w = width(s, f, z); x = W / 2 - w / 2; n = len(s); b = spring(a, 2.6, .5); land = one((a - D) / .001) * math.exp(-max(a - D, 0) * 7); col = P["accent"] if q.get("hot", 1) else P["paper"]; up = v1 >= v0
    with k.at(W / 2, y, (.8 + .2 * b) * (1 + .09 * land), rot=-2.2 * land):
        k.c.translate(-W / 2, 0)
        if q.get("panel"): hw = max(w / 2, 300) + 56; k.rect(W / 2 - hw, -z * .92 - 20, W / 2 + hw, z * .42 + (62 if q.get("label") else 0), P["dark"], .86 * one(a / .15) * (1 - o), 30)      # for busy pictures
        for i, ch in enumerate(s):
            cw = width(ch, f, z); Dk = D * (.62 + .38 * (i + 1) / n); u = 1 - (1 - one(a / Dk)) ** 3
            if ch.isdigit() and u < 1:
                r = (1 - u) * (9 + 3 * i); d = int(ch); p = d - r if up else d + r; fr = p - math.floor(p); k.c.save(); k.c.clipRect(skia.Rect.MakeLTRB(x - 12, -z * .92, x + cw + 12, z * .2)); [k.text(str(int(math.floor(p) + j) % 10), x + cw / 2, (fr - j) * -z * 1.02 * (-1 if up else -1), f, z, col, (1 - o) * .92, shadow=.5) for j in (0, 1)]; k.c.restore()
            else: k.text(ch, x + cw / 2, 0, f, z, col, (1 - o), shadow=.75)
            x += cw
        if q.get("label"): u = one((a - .15) / .2) * (1 - o); zl = fit(q["label"], P["label"], 50, 780); wl = width(q["label"], P["label"], zl) / 2 + 30; yl = z * .42 + 26; k.rect(W / 2 - wl, yl - zl * .98, W / 2 + wl, yl + zl * .42, P["dark"], .84 * u, zl * .7); k.text(q["label"], W / 2, yl, P["label"], zl, P["paper"], u, shadow=0)

def big(k, a, left, q, P, film, t):
    """One phrase fills the frame. Letters slam in one after another."""
    y = q.get("y", 640); o = gone(left, .16); f = P["head"]
    for r, s in enumerate(q["text"].split("|")):
        z = fit(s, f, q.get("size", 330), 930); x = W / 2 - width(s, f, z) / 2; hot = r == q.get("hot", 99)
        for i, ch in enumerate(s):
            cw = width(ch, f, z); b = a - r * .16 - i * .035
            if b > 0 and ch != " ":
                u = spring(b, 3.2, .42); sy = u + .25 * math.exp(-b * 14)
                with k.at(x + cw / 2, y - 90 * (1 - u) - 260 * o * (1 if i % 2 else -1), 1, max(sy, .05), (8 if i % 2 else -8) * (1 - u)): k.text(ch, 0, 0, f, z, P["accent"] if hot else P["paper"], one(b / .05) * (1 - o), shadow=.75, sdy=9, sblur=14)
            x += cw
        y += z * .94


# ---- The Holdout
@lru_cache(8)
def grit(w, h, seed=3):
    r = np.random.default_rng(seed); from scipy import ndimage as nd; n = nd.gaussian_filter(r.random((h, w)), 1.6); n = (n - n.min()) / np.ptp(n); m = nd.gaussian_filter(r.random((h, w)), 22); m = (m - m.min()) / np.ptp(m); a = np.clip((n - .60 + .22 * m) * 9, 0, 1) * 235; z = np.zeros((h, w, 4), np.uint8); z[..., 3] = a.astype(np.uint8); return skia.Image.fromarray(z.copy(), colorType=skia.kRGBA_8888_ColorType)

def stamp(k, a, left, q, P, film, t):
    """Rubber stamp on a paper label. It lands hard on its word, with worn ink."""
    s = q["text"]; o = gone(left); u = one(a / .13); z = 1 + 2.1 * (1 - u) ** 2 + .05 * math.exp(-max(a - .13, 0) * 18) * math.sin(a * 60); size = fit(s, "slab", q.get("size", 230), 780); w = width(s, "slab", size); col = q.get("color", P.get("stamp", P["accent"]))
    with k.at(q.get("x", W / 2), q.get("y", 700), z, rot=q.get("rot", -8)):
        B = skia.Rect.MakeLTRB(-w / 2 - 70, -size * .8, w / 2 + 70, size * .8); al = one(a / .07) * (1 - o); k.rect(-w / 2 - 60, -size * .60 + 10, w / 2 + 60, size * .56 + 14, "#000000", .4 * al, 10, blur=16); k.rect(-w / 2 - 60, -size * .60, w / 2 + 60, size * .56, "#F6F0E2", .97 * al, 10); k.c.saveLayer(B, None); k.rect(-w / 2 - 44, -size * .56, w / 2 + 44, size * .52, col, al, 16, stroke=17); k.rect(-w / 2 - 24, -size * .56 + 20, w / 2 + 24, size * .52 - 20, col, al, 8, stroke=4); k.text(s, 0, size * .345, "slab", size, col, al, shadow=0)
        g = grit(int(w + 140), int(size * 1.6)); p = skia.Paint(BlendMode=skia.BlendMode.kDstOut); k.c.drawImage(g, B.left(), B.top(), skia.SamplingOptions(), p); k.c.restore()

def plot(k, a, left, q, P, film, t):
    """The surveyor's line: pegs drop on the corners, tape runs between them, and the area pops up."""
    C = [film.point(t, p) for p in q["points"]]; n = len(C); o = gone(left); T = q.get("secs", 1.0); u = smooth(a / T) * n
    if a > T * .8: k.poly(C, P["accent"], .20 * one((a - T * .8) / .3) * (1 - o))
    for i in range(n):
        e = one(u - i)
        if e > 0: p, r = C[i], C[(i + 1) % n]; x, y = lerp(p[0], r[0], e), lerp(p[1], r[1], e); k.line(*p, x, y, "#000000", 13, .35 * (1 - o)); k.line(*p, x, y, P["accent"], 7, 1 - o)
        b = spring(a - i * T / n, 3.6, .4)
        if b > 0: x, y = C[i]; y -= 70 * (1 - min(b, 1)); k.line(x, y - 40, x, y, P["paper"], 7, 1 - o); k.dot(x, y - 40, 11, P["accent"], 1 - o)
    if q.get("text"):
        b = spring(a - T * .85, 2.8, .4) * (1 - o); x, y = np.mean(C, 0) + np.array(q.get("nudge", (0, 0)))
        if b > .02:
            f = P["head"]; z = fit(q["text"], f, q.get("size", 120), 700); w = width(q["text"], f, z)
            with k.at(x, y, b, rot=-3): k.rect(-w / 2 - 26, -z * .86, w / 2 + 26, z * .20, P["accent"], 1, 8); k.text(q["text"], 0, 0, f, z, P["dark"], shadow=0)

def paper(k, a, left, q, P, film, t):
    """A document slides in; lines type themselves; one can be struck out and one circled."""
    o = gone(left, .28); e = spring(a, 1.9, .62); w, rows = 800, q["rows"]; h = 190 + 118 * len(rows); y = q.get("y", 640); rot = q.get("rot", -2.5) + 5 * (1 - e)
    with k.at(W / 2, y + 1300 * (1 - e) - 1500 * o ** 2, rot=rot):
        k.rect(-w / 2 + 10, -h / 2 + 22, w / 2 + 10, h / 2 + 22, "#000000", .45, 6, blur=22); k.rect(-w / 2, -h / 2, w / 2, h / 2, "#EFE8D8", 1, 5); k.rect(-w / 2, -h / 2, w / 2, -h / 2 + 14, P["accent"]); k.text(q["title"], -w / 2 + 48, -h / 2 + 88, "type", fit(q["title"], "type", 46, w - 96), "#3A332A", 1, "l", shadow=0); k.line(-w / 2 + 48, -h / 2 + 112, w / 2 - 48, -h / 2 + 112, "#3A332A", 3, .5)
        for i, r in enumerate(rows):
            b = a - when(q, i, .35, .5); yy = -h / 2 + 196 + 118 * i; lab, val = r[0], r[1]; nl = int(max(b, 0) * 34)
            if b <= 0: continue
            k.text(lab[:nl], -w / 2 + 48, yy, "type", fit(lab, "type", 42, 380), "#5B5144", 1, "l", shadow=0); v = val[:max(0, nl - 4)]; z = fit(val, "type", 68, 360); wv = width(val, "type", z); x0 = w / 2 - 48 - wv; k.text(v, x0, yy + 6, "type", z, "#1C1712", 1, "l", shadow=0); m = r[2] if len(r) > 2 else None; c = b - .55
            if m == "strike" and c > 0: k.line(x0 - 14, yy - 12, lerp(x0 - 14, x0 + wv + 14, out3(c / .2)), yy - 22, "#C8321E", 11, .92)
            if m == "circle" and c > 0: p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x0 - 34, yy - 68, x0 + wv + 34, yy + 34), -120, 359 * out3(c / .35)); k.c.drawPath(p, k.paint("#C8321E", .92, 9, cap=True))


# ---- The Doorway
CH = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$.,"
def board(k, a, left, q, P, film, t):
    """A split-flap departure board. Letters rattle round until they land on the city."""
    rows = [r.upper() for r in q["rows"]]; n = max(map(len, rows)); cw = min(96, 900 / n); ch = cw * 1.42; y0 = q.get("y", 300); o = gone(left); x0 = W / 2 - n * cw / 2; e = out5(a / .3); dy = -500 * (1 - e) - 600 * o ** 2
    k.rect(x0 - 24, y0 - 24 + dy + 12, x0 + n * cw + 24, y0 + len(rows) * (ch + 10) + 24 + dy, "#000000", .5, 22, blur=20); k.rect(x0 - 24, y0 - 24 + dy, x0 + n * cw + 24, y0 + len(rows) * (ch + 10) + 14 + dy, "#0B0D10", .96, 20)
    for j, r in enumerate(rows):
        for i in range(n):
            c = r.center(n)[i] if q.get("center", 1) else r.ljust(n)[i]; stop = .16 + i * .045 + j * .14; x, y = x0 + i * cw + 3, y0 + j * (ch + 10) + dy; idx = CH.find(c) if c in CH else 0; steps = 7 + (i * 5 + j * 3) % 5; u = one((a - .02) / stop); pos = u * steps; m = int(pos); fr = pos - m if u < 1 else 0; cur = CH[(idx - steps + m) % len(CH)] if u < 1 else c; nxt = CH[(idx - steps + m + 1) % len(CH)] if m + 1 < steps else c; col = P["accent"] if j == q.get("hot", 0) else P["paper"]
            cell = skia.Rect.MakeLTRB(x, y, x + cw - 6, y + ch); mid = y + ch / 2; z = ch * .86
            def half(s, top, sy=1., shade=0.):
                k.c.save(); k.c.translate(0, mid); k.c.scale(1, max(sy, .01)); k.c.translate(0, -mid); k.c.clipRect(skia.Rect.MakeLTRB(x, y if top else mid, x + cw - 6, mid if top else y + ch)); k.c.drawRoundRect(cell, 9, 9, k.paint("#23272D" if top else "#1C1F24")); k.text(s, x + (cw - 6) / 2, y + ch * .81, "board", z, col, shadow=0); shade and k.rect(x, y, x + cw, y + ch, "#000000", shade); k.c.restore()
            if fr: half(nxt, 1); half(cur, 0); (half(cur, 1, math.cos(fr * math.pi), .5 * fr) if fr < .5 else half(nxt, 0, -math.cos(fr * math.pi), .5 * (1 - fr)))
            else: half(cur, 1); half(cur, 0)
            k.line(x, mid, x + cw - 6, mid, "#000000", 3)

@lru_cache(1)
def world():
    z = np.load(Path(__file__).resolve().parent / "world.npz"); e = np.cumsum(z["n"])[:-1]; return list(zip(z["ids"], np.split(np.radians(z["pts"]), e)))

def globe(k, a, left, q, P, film, t):
    """The Earth turns from one city to the next. origin, city = [lat, lon]. zoom > 1 comes closer at the end."""
    o = gone(left, .25); e = spring(a, 2.2, .6); T = q.get("secs", 1.1); u = smooth(a / T); A, B = np.radians(q.get("origin", q["city"])), np.radians(q["city"]); dl = (B[1] - A[1] + math.pi) % (2 * math.pi) - math.pi; la, lo = lerp(A[0], B[0], u) * .9, A[1] + dl * u; R = q.get("r", 330) * (lerp(1, q.get("zoom", 1), smooth((a - T * .5) / T)) + .12 * math.sin(math.pi * u)); cx, cy = W / 2, q.get("y", 640); hot = str(q.get("country", ""))
    with k.at(cx, cy, max(e * (1 - o), .001)):
        clip = q.get("r", 330) * 1.13; k.dot(0, 24, clip * .98, "#000000", .35); k.c.save(); cp = skia.Path(); cp.addCircle(0, 0, min(R, clip)); k.c.clipPath(cp, True); g = skia.GradientShader.MakeRadial((-R * .35, -R * .4), R * 1.5, [rgb(P["sea"][0]), rgb(P["sea"][1])]); k.c.drawCircle(0, 0, R, skia.Paint(AntiAlias=True, Shader=g)); sl, cl = math.sin(la), math.cos(la)
        pj = lambda p: (lambda la_, d: (R * np.cos(la_) * np.sin(d), -R * (cl * np.sin(la_) - sl * np.cos(la_) * np.cos(d)), sl * np.sin(la_) + cl * np.cos(la_) * np.cos(d)))(p[..., 1], p[..., 0] - lo)
        for m in range(-180, 180, 30): self_ = np.radians(np.stack([np.full(37, m), np.linspace(-90, 90, 37)], 1)); X, Y, Zz = pj(self_); [k.line(X[i], Y[i], X[i + 1], Y[i + 1], "#FFFFFF", 1.5, .13) for i in range(36) if Zz[i] > 0 and Zz[i + 1] > 0]
        for id_, r in world():
            if id_ == "566hd" and hot != "566": continue
            X, Y, Zz = pj(r)
            if Zz.max() < .02: continue
            q_ = np.maximum(np.hypot(X, Y), 1e-6); back = Zz < 0; X = np.where(back, X / q_ * R, X); Y = np.where(back, Y / q_ * R, Y); is_ = id_ == hot or (id_ == "566hd" and hot == "566"); k.poly(list(zip(X, Y)), P["accent"] if is_ else P["land"], 1); k.poly(list(zip(X, Y)), P["sea"][1], .55, 2)
        k.c.restore(); k.dot(0, 0, min(R, clip), "#FFFFFF", .28, 4)
        for c, on in ((A, a < T * .6), (B, a > T * .55)):
            X, Y, Zz = pj(np.array([c[1], c[0]]))
            if on and Zz > 0:
                b = spring(a - T * .55, 3, .35) if c is B else 1; r = 16 + 60 * ((a * 1.3) % 1); k.dot(X, Y, r, P["accent2"], (1 - (a * 1.3) % 1), 5); k.poly([(X, Y), (X - 24 * b, Y - 52 * b), (X + 24 * b, Y - 52 * b)], P["accent2"]); k.dot(X, Y - 62 * b, 29 * b, P["accent2"]); k.dot(X, Y - 62 * b, 11 * b, "#FFFFFF")

def bed(k, x, y, s, col, a): k.rect(x, y, x + 1.5 * s, y + 2 * s, col, a, .08 * s, 4); k.rect(x + .1 * s, y + .1 * s, x + .7 * s, y + .5 * s, col, a, .06 * s, 3); k.rect(x + .8 * s, y + .1 * s, x + 1.4 * s, y + .5 * s, col, a, .06 * s, 3); k.line(x, y + .75 * s, x + 1.5 * s, y + .75 * s, col, 3, a)
def carplan(k, x, y, s, col, a):
    k.rect(x, y, x + 1.8 * s, y + 4.5 * s, col, a, .45 * s, 4); k.rect(x + .22 * s, y + 1.2 * s, x + 1.58 * s, y + 1.9 * s, col, a, .15 * s, 3); k.rect(x + .22 * s, y + 3.3 * s, x + 1.58 * s, y + 3.8 * s, col, a, .15 * s, 3)

def area(k, a, left, q, P, film, t):
    """Floor space drawn to scale. m2 = this home; before = earlier homes, kept as outlines; things = bed or cars, same scale."""
    v, old = q["m2"], q.get("before", []); o = gone(left); mx = q.get("max", max([v] + old)); box = q.get("box", 540); y0 = q.get("y", 900); S = lambda m: box * math.sqrt(m / mx); T = q.get("secs", .8); u = spring(a, 1.7, .55); s = min(S(v) * max(u, 0), box + 8); x0 = q.get("x", W / 2) - box / 2; pm = box / math.sqrt(mx); al = 1 - o
    k.rect(x0 - 30, y0 - box - 160, x0 + box + 30, y0 + 34, P["dark"], .86 * al * one(a / .2), 26); k.rect(x0, y0 - s, x0 + s, y0, P["accent"], .30 * al, 4); k.rect(x0, y0 - s, x0 + s, y0, P["accent"], al, 4, stroke=8)
    k.c.save(); k.c.clipRect(skia.Rect.MakeLTRB(x0 + 6, y0 - s + 6, x0 + s - 6, y0 - 6)); n = int(math.sqrt(v)) + 1
    for i in range(1, n + 1): k.line(x0 + i * pm, y0 - s, x0 + i * pm, y0, P["accent"], 1.5, .35 * al); k.line(x0, y0 - i * pm, x0 + s, y0 - i * pm, P["accent"], 1.5, .35 * al)
    k.c.restore(); b = one((a - T * .6) / .3) * al
    if q.get("things") == "bed": bed(k, x0 + .25 * pm, y0 - 2.25 * pm, pm, P["paper"], b)
    if q.get("things") == "cars": [carplan(k, x0 + (.2 + i * 2.15) * pm, y0 - 4.55 * pm, pm * .97, P["paper"], b) for i in range(2)]
    for m in old:
        w = S(m); [k.line(x0 + j * 22, y0 - w, x0 + min(j * 22 + 12, w), y0 - w, P["accent2"], 5, al) for j in range(int(w / 22) + 1)]; [k.line(x0 + w, y0 - j * 22, x0 + w, y0 - min(j * 22 + 12, w), P["accent2"], 5, al) for j in range(int(w / 22) + 1)]
    f = P["head"]; val = q.get("decimals", 0); num = f"{v * min(out3(a / T), 1):,.{val}f} m²"; z = 104; k.text(num, x0, y0 - box - 44, f, z, P["paper"], al, "l", shadow=.4)
    if q.get("text"): k.text(q["text"], x0 + box, y0 - box - 50, P["label"], fit(q["text"], P["label"], 44, box - width(num, f, z) - 30), P["accent2"], one((a - .3) / .2) * al, "r", shadow=.4)


# ---- Then and Now
def valueline(k, a, left, q, P, film, t):
    """The price as a line that falls. points = [[label, value], ...]; every point lands on its own beat."""
    V = q["points"]; n = len(V); ev = q.get("every", [.0] + [.9 * (i + 1) for i in range(n - 1)]); o = gone(left); x0, x1, y0, y1 = 130, 900, q.get("y", 430), q.get("y", 430) + 560; top = max(v for _, v in V); al = (1 - o) * one(a / .25); X = lambda i: lerp(x0, x1, i / (n - 1)); Y = lambda v: lerp(y1, y0, v / top)
    k.rect(50, y0 - 170, W - 100, y1 + 110, P["dark"], .84 * al, 22); [k.line(x0 - 30, Y(top * g), x1 + 30, Y(top * g), P["paper"], 2, .14 * al) for g in (0, .25, .5, .75, 1)]; pts = [(X(0), Y(V[0][1]))]; tip = pts[0]
    for i in range(1, n):
        u = one((a - ev[i] + .30) / .30); e = u * u
        if u <= 0: break
        p, r = (X(i - 1), Y(V[i - 1][1])), (X(i), Y(V[i][1])); tip = (lerp(p[0], r[0], e), lerp(p[1], r[1], e)); pts.append(tip)
    if len(pts) > 1: k.poly(pts + [(tip[0], y1), (x0, y1)], P["accent"], .20 * al); k.poly(pts, "#000000", .5 * al, 18, False); k.poly(pts, P["accent"], al, 11, False)
    k.dot(*tip, 17, P["paper"], al); k.dot(*tip, 17 + 34 * ((a * 1.2) % 1), P["accent"], (1 - (a * 1.2) % 1) * al, 5)
    for i, (lab, v) in enumerate(V):
        b = spring(a - ev[i] if i else a - .1, 2.8, .38)
        if b <= 0: continue
        last = i == n - 1; s = money(v, q); z = 92 if last or i == 0 else 66; xx = min(max(X(i), 222), W - 270); yy = Y(v) - (74 if last else 46)
        with k.at(xx, yy, b): k.text(s, 0, 0, P["head"], z, P["accent"] if last else P["paper"], al, shadow=.8)
        k.text(lab, xx, y1 + 66, P["label"], 40, P["accent2"], al * one(b), shadow=.6)

def casefile(k, a, left, q, P, film, t):
    """Case-file slate: thin rules, small capitals, facts that arrive one by one."""
    o = gone(left); y = q.get("y", 330); al = 1 - o; k.line(90, y, lerp(90, W - 190, out5(a / .5)), y, P["accent2"], 3, al); k.text(q["title"], 90, y + 74, P["label"], 58, P["accent2"], al * one((a - .1) / .25), "l", shadow=.85)
    for i, r in enumerate(q["rows"]):
        b = one((a - when(q, i, .3, .45)) / .35); e = out3(b); z = fit(r, P["head"], 82, 830); k.text(r, 90 + 60 * (1 - e), y + 176 + i * 98, P["head"], z, P["paper"], b * al, "l", blur=8 * (1 - e), shadow=.85)


# ---- The Gate
def weeks(k, a, left, q, P, film, t):
    """52 windows, one per week. Only the lived-in weeks have a light on. every = the words the lights wait for, in the order of `on`."""
    on = set(q["on"]); o = gone(left); cols, y0 = 13, q.get("y", 350); g = 62; x0 = W / 2 - cols * g / 2 + 4; al = 1 - o; T = q.get("secs", 1.3); ev = q.get("every") or [T + .1 + .12 * j for j in range(len(q["on"]))]; hgt = 4 * 92; k.rect(x0 - 34, y0 - 40, x0 + cols * g + 26, y0 + hgt + (120 if q.get("text") else 26), P["dark"], .88 * al * one(a / .15), 22)
    k.poly([(x0 - 60, y0 - 34), (W / 2, y0 - 200), (x0 + cols * g + 52, y0 - 34)], P["accent2"], al * one(a / .2))
    for i in range(52):
        r, c = divmod(i, cols); d = i / 52 * T; b = spring(a - d, 4, .5); x, y = x0 + c * g, y0 + r * 92; lit = i + 1 in on; w, h = 46, 70
        if b <= 0: continue
        with k.at(x + w / 2, y + h / 2, b):
            hot = one((a - ev[q["on"].index(i + 1)]) / .12) if lit else 0
            if hot: k.rect(-w / 2 - 16, -h / 2 - 16, w / 2 + 16, h / 2 + 16, P["accent"], .55 * hot * (.85 + .15 * math.sin(a * 9 + i)) * al, 10, blur=18)
            k.rect(-w / 2, -h / 2, w / 2, h / 2, P["accent"] if hot > .5 else "#5C7A6C", al, 4); k.line(0, -h / 2, 0, h / 2, P["dark"], 4, al); k.line(-w / 2, -4, w / 2, -4, P["dark"], 4, al)
    if q.get("text"): k.text(q["text"], W / 2, y0 + hgt + 74, P["head"], fit(q["text"], P["head"], 84, cols * g), P["paper"], one((a - ev[0]) / .2) * al, shadow=.3)

def cloth(k, a, left, q, P, film, t):
    """A woven band, after aso-oke cloth, that pulls across the frame with one line of text on it."""
    o = gone(left, .2); y = q.get("y", 430); h = q.get("h", 170); e = out5(a / .4); xr = -40 + (W + 80) * e; xl = -40 + (W + 80) * smooth(o); C = [P["accent2"], P["accent"], P["dark"], P["green"], P["accent"]]
    with k.at(0, y, rot=-2.5):
        k.c.save(); k.c.clipRect(skia.Rect.MakeLTRB(xl, -h, xr, h)); k.rect(-60, -h / 2 + 14, W + 60, h / 2 + 14, "#000000", .4, blur=14); k.rect(-60, -h / 2, W + 60, h / 2, C[2])
        for j, yy in enumerate((-h / 2, h / 2 - 34)):
            for i in range(-1, 30): x = i * 40 + (a * 26 if j else -a * 26) % 40; k.rect(x, yy, x + 40, yy + 34, C[0]); k.poly([(x, yy + 17), (x + 20, yy + 2), (x + 40, yy + 17), (x + 20, yy + 32)], C[1]); k.rect(x + 14, yy + 11, x + 26, yy + 23, C[3])
        k.text(q["text"], W / 2, h * .16, P["head"], fit(q["text"], P["head"], h * .50, 860), P["paper"], shadow=0); k.c.restore()


# ---- The Receipt
def receipt(k, a, left, q, P, film, t):
    """A till receipt prints line by line. rows = [[item, amount], ...]; the total slams in last."""
    rows = q["rows"]; o = gone(left, .3); w = 720; lh = 82; top = q.get("y", 210); full = 210 + lh * len(rows) + (150 if q.get("total") else 40); n = len(rows); st = lambda i: when(q, i, .30, .42); vis = 162.
    for i in range(n + 1): u = out3((a - st(i) + .20) / .20); vis += (lh if i < n else (full - 162 - lh * n)) * u
    sway = .9 * math.sin(a * 2.1) * one(a - st(n)); x0 = W / 2 - w / 2
    with k.at(W / 2, top, rot=sway):
        k.c.translate(-W / 2, -1500 * o ** 2); k.c.save(); k.c.clipRect(skia.Rect.MakeLTRB(0, 4, W, 2000)); dy = 0; k.rect(x0 + 8, 0, x0 + w + 8, vis + 14, "#000000", .42, blur=20); p = skia.Path(); p.moveTo(x0, 0); p.lineTo(x0 + w, 0); p.lineTo(x0 + w, vis); m = 24
        for i in range(m): p.lineTo(x0 + w - (i + .5) * w / m, vis + 15); p.lineTo(x0 + w - (i + 1) * w / m, vis)
        p.close(); k.c.drawPath(p, k.paint("#F6F3EA")); k.c.clipPath(p, True); ink = "#1B1B1B"; k.text(q["title"], W / 2, dy + 74, "mono", fit(q["title"], "mono", 52, w - 80), ink, shadow=0); k.text(q.get("sub", ""), W / 2, dy + 118, "mono", fit(q.get("sub", " "), "mono", 28, w - 80), ink, .6, shadow=0); k.text("-" * 34, W / 2, dy + 152, "mono", 33, ink, .5, shadow=0)
        for i, r in enumerate(rows): y = dy + 218 + i * lh; hot = len(r) > 2 and r[2]; hot and k.rect(x0 + 26, y - 54, x0 + w - 26, y + 22, P["accent"], .20, 8); zv = fit(r[1], "mono", 48, 330); k.text(r[1], x0 + w - 44, y, "mono", zv, ink, 1, "r", shadow=0); k.text(r[0], x0 + 44, y, "mono", fit(r[0], "mono", 40, w - 110 - width(r[1], "mono", zv)), ink, .85, "l", shadow=0)
        if q.get("total"): y = dy + full - 48; k.text("-" * 34, W / 2, y - 74, "mono", 33, ink, .5, shadow=0); b = spring(a - st(n), 3.2, .4); k.text(q["total"][0], x0 + 44, y, "mono", 46, ink, one(b), "l", shadow=0); z = fit(q["total"][1], "mono", 78, 400); b > 0 and k.text(q["total"][1], x0 + w - 44, y + 6, "mono", z * (1 + .5 * (1 - min(b, 1)) + .3 * (b - 1) * (b > 1)), P["accent2"], one(b * 2), "r", shadow=0)
        k.c.restore(); k.rect(x0 - 34, -22, x0 + w + 34, 14, "#15181A", 1, 14); k.rect(x0 - 14, -4, x0 + w + 14, 4, "#000000", 1, 4)

def bars(k, a, left, q, P, film, t):
    """Price per square metre as towers that shoot up. items = [[name, value, label], ...]"""
    I = q["items"]; n = len(I); mx = max(v for _, v, _ in I); y1 = q.get("y", 1130); hh = q.get("h", 560); bw = 780 / n; o = gone(left); al = 1 - o; k.rect(70, y1 - hh - 150, W - 110, y1 + 96, P["dark"], .88 * al * one(a / .2), 26)
    for i, (nm, v, lab) in enumerate(I):
        b = spring(a - when(q, i, .1, .35), 1.9, .5); x = 100 + i * bw + 14; hgt = hh * v / mx * max(b, 0); w = bw - 28
        if b <= 0: continue
        c = P["accent2"] if i == q.get("hot", 0) else P["accent"]; k.rect(x, y1 - hgt, x + w, y1, c, al, 8); [k.rect(x + 14 + (w - 28) / 4 * c_ + 6, y1 - r_ * 44 - 40, x + 14 + (w - 28) / 4 * (c_ + 1) - 6, y1 - r_ * 44 - 14, "#FFFFFF", .22 * al, 2) for c_ in range(4) for r_ in range(int(hgt / 44))]; k.text(lab, x + w / 2, y1 - hgt - 20, P["head"], fit(lab, P["head"], 66, bw - 6), P["paper"], al * one(b), shadow=.6); k.text(nm, x + w / 2, y1 + 58, P["label"], fit(nm, P["label"], 42, bw - 12), P["paper"], al * one(b), shadow=.4)


DEVICES = {f.__name__: f for f in (place, source, note, tag, count, big, stamp, plot, paper, board, globe, area, valueline, casefile, weeks, cloth, receipt, bars)}
QUIET = {"source", "note"}                              # these do not count as something new on screen

def cues(kind, q):
    """[(delay, sound, dB under the voice)]"""
    if kind == "stamp": return [(.0, "whoosh-short", 20), (.10, "stamp-thud", 6)]
    if kind == "paper": return [(.0, "paper-handle-1", 12)] + [(when(q, i, .35, .5), "keyboard-typing-1s", 20) for i in range(len(q["rows"]))] + [(when(q, i, .35, .5) + .55, "pencil-write", 13) for i, r in enumerate(q["rows"]) if len(r) > 2 and r[2]]
    if kind == "plot": return [(i * q.get("secs", 1.) / len(q["points"]), "tap", 13) for i in range(len(q["points"]))] + [(q.get("secs", 1.) * .85, "pop-1", 13)]
    if kind == "board": return [(.02 + i * .055, "flap", 14) for i in range(int((.2 + .045 * max(map(len, q["rows"])) + .14 * len(q["rows"])) / .055))]
    if kind == "globe": return [(0, "whoosh-soft", 14), (q.get("secs", 1.1) * .6, "pop-2", 12)]
    if kind == "count": return [(q.get("secs", .9) * (1 - (1 - j / 16) ** .5), "tick-soft", 17) for j in range(16)] + [(q.get("secs", .9), "impact-soft-1", 11)]
    if kind == "area": return [(0, "slide-1", 14), (.45, "pop-1", 15)]
    if kind == "valueline": return [(max(e - .28, 0), "fall", 11) for e in q.get("every", [])[1:]] + [(e, "impact-soft-2", 9) for e in q.get("every", [])[1:]]
    if kind == "casefile": return [(when(q, i, .3, .45), "tick-soft", 14) for i in range(len(q["rows"]))]
    if kind == "weeks": return [(i / 13 * q.get("secs", 1.3), "tick-soft", 17) for i in range(13)] + [(e, "switch-1", 7) for e in q.get("every") or [q.get("secs", 1.3) + .1 + .12 * i for i in range(len(q["on"]))]]
    if kind == "cloth": return [(0, "whoosh-medium-1s", 15)]
    if kind == "receipt": return [(when(q, i, .30, .42) - .2, "print", 12) for i in range(len(q["rows"]) + 1)] + ([(when(q, len(q["rows"]), .30, .42), "cash-register-cha-ching", 12)] if q.get("total") else [])
    if kind == "bars": return [(when(q, i, .1, .35), "slide-2", 13) for i in range(len(q["items"]))]
    if kind == "big": return [(0, "impact-soft-1", 9)]
    if kind == "tag": return [(.12, "pop-2", 15)]
    return [(0, "whoosh-soft", 22)] if kind == "place" else []
