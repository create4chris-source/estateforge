"""Drawing with Skia: fonts, springs, and the five caption styles."""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import skia

from . import H, W

FONTS = Path(__file__).resolve().parent / "fonts"
one = lambda x: min(max(x, 0.), 1.)
smooth = lambda x: (lambda u: u * u * (3 - 2 * u))(one(x))
out3 = lambda x: 1 - (1 - one(x)) ** 3
out5 = lambda x: 1 - (1 - one(x)) ** 5


def spring(t, hz=2.6, damp=.42):
    """0 to 1 with overshoot. Low damp = more bounce."""
    if t <= 0: return 0.
    w = 2 * math.pi * hz; d = w * math.sqrt(1 - damp * damp); return 1 - math.exp(-damp * w * t) * (math.cos(d * t) + damp * w / d * math.sin(d * t))


def rgb(c, a=1.):
    c = c.lstrip("#"); return skia.Color(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(255 * one(a)))


@lru_cache(None)
def face(name): return skia.Typeface.MakeFromFile(str(FONTS / f"{name}.ttf"))
@lru_cache(4096)
def font(name, size):
    f = skia.Font(face(name), size); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); return f
def width(s, name, size): return font(name, 100).measureText(s) * size / 100
def fit(s, name, size, maxw): return min(size, size * maxw / max(width(s, name, size), 1))


class Ink:
    def __init__(self, frame):
        self.surf = skia.Surface(frame, colorType=skia.kRGBA_8888_ColorType); self.c = self.surf.getCanvas()

    def paint(self, col, a=1., stroke=0, blur=0, cap=False):
        p = skia.Paint(AntiAlias=True, Color=rgb(col, a))
        if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p

    def text(self, s, x, y, name, size, col, a=1., align="c", blur=0, shadow=.55, sdy=5, sblur=9, track=0, outline=None):
        """y is the baseline. shadow = strength of the soft dark edge that keeps text readable on any photo."""
        if a <= .004 or size < 2: return
        f = font(name, round(size * 2) / 2); w = f.measureText(s) + track * max(len(s) - 1, 0); x -= dict(l=0, c=w / 2, r=w)[align]
        runs = [(s, x)]
        if track:
            runs = []; q = x
            for ch in s: runs.append((ch, q)); q += f.measureText(ch) + track
        for tx, q in runs:
            if shadow: self.c.drawString(tx, q, y + sdy, f, self.paint("#000000", a * shadow, blur=sblur)); self.c.drawString(tx, q, y + 2, f, self.paint("#000000", a * shadow * .8, blur=2.5))
            if outline: self.c.drawString(tx, q, y, f, self.paint(outline[0], a, stroke=outline[1]))
            self.c.drawString(tx, q, y, f, self.paint(col, a, blur=blur))
        return w

    def rect(self, x0, y0, x1, y1, col, a=1., r=0, stroke=0, blur=0): self.c.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r, self.paint(col, a, stroke, blur))
    def line(self, x0, y0, x1, y1, col, w=4, a=1.): self.c.drawLine(x0, y0, x1, y1, self.paint(col, a, w, cap=True))
    def dot(self, x, y, r, col, a=1., stroke=0): self.c.drawCircle(x, y, r, self.paint(col, a, stroke))
    def poly(self, P, col, a=1., stroke=0, close=True):
        p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; close and p.close(); self.c.drawPath(p, self.paint(col, a, stroke, cap=bool(stroke)))

    class _At:
        def __init__(s, c, x, y, sx, sy, rot, skew): s.c, s.v = c, (x, y, sx, sy, rot, skew)
        def __enter__(s): x, y, sx, sy, rot, k = s.v; s.c.save(); s.c.translate(x, y); s.c.rotate(rot); s.c.skew(k, 0); s.c.scale(sx, sy)
        def __exit__(s, *_): s.c.restore()
    def at(self, x, y, s=1., sy=None, rot=0., skew=0.): return Ink._At(self.c, x, y, s, s if sy is None else sy, rot, skew)


# ---- captions. Each template has its own. g = list of words (dict word, start, end, key), t = time, stop = when the group leaves
CAP_Y, CAP_W = 1392, 880

def layout(ws, name, size, gap, keyscale=1., t=None):
    """x centre and size of every word on one line, shrunk to fit. With t, the words said so far stay centred and slide over as the next one lands."""
    sz = [size * (keyscale if w["key"] else 1) for w in ws]; wd = [width(w["show"], name, s) for w, s in zip(ws, sz)]; tot = sum(wd) + gap * (len(ws) - 1); k = min(1, CAP_W / tot); x = W / 2 - tot * k / 2; out = []
    if t is not None: x += sum((q + gap) * k / 2 * (1 - out3((t - w["start"] + .06) / .16)) for w, q in zip(ws[1:], wd[1:]))
    for w, s, q in zip(ws, sz, wd): out.append((x + q * k / 2, s * k, q * k)); x += (q + gap) * k
    return out


def cap_slab(k, g, t, stop, P, y):
    """Holdout: heavy block letters that drop and bounce. Key words sit on an orange survey tape."""
    for i, (w, (x, s, q)) in enumerate(zip(g, layout(g, "slab", 116, 26, 1.12, t))):
        a = t - w["start"] + .05
        if a <= 0: continue
        b = spring(a, 3.4, .45); off = one((t - stop + .10) / .10)
        with k.at(x, y - 70 * (1 - b) + 24 * off, 1 + .16 * (1 - b)):
            if w["key"]:
                e = out5(a / .22); h = s * .40; k.c.save(); k.c.skew(-.10, 0); k.rect(-q / 2 - 20, -h - s * .37, -q / 2 - 20 + (q + 40) * e, h - s * .30, P["accent"], 1 - off); k.c.restore(); k.text(w["show"], 0, 0, "slab", s, P["dark"], one(a / .06) * (1 - off), shadow=0)
            else: k.text(w["show"], 0, 0, "slab", s, P["paper"], one(a / .06) * (1 - off), shadow=.7)


def cap_flip(k, g, t, stop, P, y):
    """Doorway: words swing up on a hinge like a sign. Key words are price tags that keep swinging a little."""
    for i, (w, (x, s, q)) in enumerate(zip(g, layout(g, "city", 100, 28, 1.10, t))):
        a = t - w["start"] + .05
        if a <= 0: continue
        off = one((t - stop + .10) / .10); b = spring(a, 2.9, .38); hinge = max(math.sin(min(b, 2) * math.pi / 2), .02) if b < 1 else 1 + (b - 1) * .5; al = one(a / .07) * (1 - off)
        if w["key"]:
            sw = 9 * math.exp(-a * 3) * math.sin(a * 11)
            with k.at(x, y - s * .92, 1, hinge, sw):
                k.rect(-q / 2 - 22, 2, q / 2 + 22, s * 1.26, "#000000", .35 * al, 18, blur=12); k.rect(-q / 2 - 22, -4, q / 2 + 22, s * 1.20, P["accent"], al, 18); k.dot(0, 12, 6, P["dark"], al * .8); k.text(w["show"], 0, s * .90, "city", s * .97, P["dark"], al, shadow=0)
        else:
            with k.at(x, y, 1, hinge): k.text(w["show"], 0, 0, "city", s, P["paper"], al, shadow=.75)


def cap_ghost(k, g, t, stop, P, y):
    """Then and Now: serif letters that surface one by one out of a blur."""
    for i, (w, (x, s, q)) in enumerate(zip(g, layout(g, "serif_i", 118, 30, 1.32, t))):
        a = t - w["start"] + .08
        if a <= 0: continue
        off = one((t - stop + .14) / .14); fn = "serif" if w["key"] else "serif_i"; tot = width(w["show"], fn, s); kx = q / max(tot, 1) if w["key"] else 1; cx = x - tot * min(kx, 1) / 2; s_ = s * min(kx, 1); n = len(w["show"])
        for j, ch in enumerate(w["show"]):
            b = one((a - j * min(.022, .16 / n)) / .26); e = out3(b); cw = width(ch, fn, s_)
            if b > 0: k.text(ch, cx, y + 30 * (1 - e) - 14 * off, fn, s_, P["accent2"] if w["key"] else P["paper"], b * (1 - off), "l", blur=9 * (1 - e) + 8 * off, shadow=.95 * e, sdy=3, sblur=16)
            cx += cw


def cap_poster(k, g, t, stop, P, y):
    """The Gate: one or two huge words that squash, stretch and land."""
    for i, (w, (x, s, q)) in enumerate(zip(g, layout(g, "poster", 158, 30, 1.1, t))):
        a = t - w["start"] + .05
        if a <= 0: continue
        off = one((t - stop + .08) / .08); b = spring(a, 3.6, .30); sy = b + .30 * math.exp(-a * 16); sx = 2 - b if b > 1 else 1 + .25 * (1 - b); col = P["accent"] if w["key"] else P["paper"]; al = one(a / .05) * (1 - off)
        with k.at(x, y, sx, max(sy, .05), -3 if w["key"] else 0): [k.text(w["show"], d, d, "poster", s, P["dark"], al, shadow=.5 if d == 9 else 0) for d in (9, 6, 3)]; k.text(w["show"], 0, 0, "poster", s, col, al, shadow=0)


def cap_ticket(k, g, t, stop, P, y):
    """The Receipt: the whole phrase is up, and a green pill jumps from word to word."""
    L = layout(g, "naija", 100, 34, 1.); a0 = t - g[0]["start"] + .06; off = one((t - stop + .10) / .10); al = one(a0 / .08) * (1 - off); cur = max([i for i, w in enumerate(g) if t >= w["start"] - .04], default=0); a = t - g[cur]["start"] + .04; b = spring(a, 3.2, .50) if cur else 1; p = max(cur - 1, 0)
    x = L[p][0] + (L[cur][0] - L[p][0]) * b; q = L[p][2] + (L[cur][2] - L[p][2]) * one(b); s = L[0][1]; hop = 16 * math.sin(math.pi * one(a / .22)) if cur else 0; keyed = g[cur]["key"]; pop = spring(a0, 3, .5)
    with k.at(W / 2, y, .86 + .14 * pop):
        k.c.translate(-W / 2, 0); k.rect(x - q / 2 - 20, -s * .88 - hop * .4, x + q / 2 + 20, s * .32 - hop * .4, "#000000", .30 * al, 22, blur=10); k.rect(x - q / 2 - 20, -s * .90 - hop * .4, x + q / 2 + 20, s * .30 - hop * .4, P["accent2"] if keyed else P["accent"], al, 22)
        for i, (w, (cx, s_, _)) in enumerate(zip(g, L)): act = i == cur; k.text(w["show"], cx, -(hop if act else 0), "naija", s_, "#FFFFFF" if i <= cur else P["paper"], al * (1 if i <= cur else .55), shadow=.25 if act else .8)


CAPS = dict(slab=(cap_slab, 3, True), flip=(cap_flip, 3, False), ghost=(cap_ghost, 3, False), poster=(cap_poster, 2, True), ticket=(cap_ticket, 3, False))
