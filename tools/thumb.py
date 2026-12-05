"""YouTube thumbnail / Shorts cover maker.

  python thumb.py --bg frame.jpg --text "THEY *VANISHED*" --out thumb.png
  python thumb.py --video short.mp4 --at 4.2 --text "DON'T *LOOK*" --size 1080x1920 --out cover.png

--bg / --video+--at   background image, or a frame grabbed from a video
--subject cutout.png  optional transparent PNG (person/object) placed on the right, with glow
--text                2-4 words; wrap a word in *stars* to colour it with --accent
--pos                 left | right | top | bottom  (where the text block goes)
Also writes <out>_preview.png: the thumbnail at real feed sizes on light and dark
backgrounds, so you can judge it the way viewers actually see it.
"""
import argparse, subprocess, tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

FONTS = [r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"]


def grab(video, t):
    out = Path(tempfile.gettempdir()) / "thumb_frame.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1", str(out)],
                   check=True)
    return out


def cover(img, W, H):
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    l, t = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((l, t, l + W, t + H))


def vignette(img, strength):
    W, H = img.size
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((-W * .25, -H * .25, W * 1.25, H * 1.25), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(min(W, H) * .18))
    dark = ImageEnhance.Brightness(img).enhance(1 - strength)
    return Image.composite(img, dark, m)


def fit_lines(words, font_path, box_w, box_h):
    """Largest font size where the words, split into at most 3 lines, fit the box."""
    for size in range(int(box_h), 20, -4):
        f = ImageFont.truetype(font_path, size)
        lines, cur = [], []
        for w in words:
            trial = " ".join(x.strip("*") for x in cur + [w])
            if cur and f.getlength(trial) > box_w:
                lines.append(cur); cur = [w]
            else:
                cur.append(w)
        lines.append(cur)
        lh = size * 1.02
        if len(lines) <= 3 and lh * len(lines) <= box_h and \
           all(f.getlength(" ".join(x.strip("*") for x in ln)) <= box_w for ln in lines):
            return f, lines, lh
    return ImageFont.truetype(font_path, 24), [words], 26


def draw_text(img, text, pos, accent, color):
    W, H = img.size
    vertical = H > W
    box_w = W * (.88 if vertical or pos in ("top", "bottom") else .56)
    box_h = H * (.30 if vertical else .62 if pos in ("left", "right") else .40)
    font_path = next(p for p in FONTS if Path(p).exists())
    f, lines, lh = fit_lines(text.split(), font_path, box_w, box_h)
    stroke = max(4, f.size // 12)
    block_h = lh * len(lines)
    x0 = W * .05 if pos != "right" else W * .95 - box_w
    if pos in ("top", "bottom") or vertical:
        x0 = (W - box_w) / 2
    y0 = {"top": H * .06, "bottom": H * .94 - block_h}.get(pos, (H - block_h) / 2)
    if vertical and pos not in ("top", "bottom"):
        y0 = H * .14  # Shorts: keep clear of the bottom UI
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd, d = ImageDraw.Draw(shadow), ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        y = y0 + i * lh
        lw = f.getlength(" ".join(w.strip("*") for w in ln))
        x = x0 + (box_w - lw) / 2 if (vertical or pos in ("top", "bottom")) else x0
        for w in ln:
            word = w.strip("*")
            fill = accent if w.startswith("*") else color
            sd.text((x + stroke, y + stroke * 1.5), word, font=f, fill=(0, 0, 0, 200))
            d.text((x, y), word, font=f, fill=fill, stroke_width=stroke, stroke_fill="black")
            x += f.getlength(word + " ")
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(stroke)), (0, 0))
    # redraw on top of the blurred shadow
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        y = y0 + i * lh
        lw = f.getlength(" ".join(w.strip("*") for w in ln))
        x = x0 + (box_w - lw) / 2 if (vertical or pos in ("top", "bottom")) else x0
        for w in ln:
            word = w.strip("*")
            d.text((x, y), word, font=f, fill=accent if w.startswith("*") else color,
                   stroke_width=stroke, stroke_fill="black")
            x += f.getlength(word + " ")


def add_subject(img, path, pos):
    W, H = img.size
    sub = Image.open(path).convert("RGBA")
    s = (H * .95) / sub.height
    sub = sub.resize((round(sub.width * s), round(sub.height * s)), Image.LANCZOS)
    x = W - sub.width - int(W * .02) if pos != "right" else int(W * .02)
    y = H - sub.height
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    a = sub.split()[3].point(lambda v: 255 if v > 10 else 0)
    glow.paste(Image.new("RGBA", sub.size, (255, 255, 255, 180)), (x, y), a)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(sub, (x, y))


def preview(thumb, out):
    t = thumb.convert("RGB")
    vertical = t.height > t.width
    sizes = [(108, 192), (180, 320)] if vertical else [(168, 94), (246, 138), (360, 202)]
    pad = 24
    cw = sum(w for w, _ in sizes) + pad * (len(sizes) + 1)
    ch = max(h for _, h in sizes) + pad * 2
    sheet = Image.new("RGB", (cw, ch * 2))
    for row, bg in enumerate(("#ffffff", "#0f0f0f")):
        ImageDraw.Draw(sheet).rectangle((0, row * ch, cw, (row + 1) * ch), fill=bg)
        x = pad
        for w, h in sizes:
            sheet.paste(t.resize((w, h), Image.LANCZOS), (x, row * ch + pad)); x += w + pad
    sheet.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bg"); ap.add_argument("--video"); ap.add_argument("--at", type=float, default=0)
    ap.add_argument("--subject"); ap.add_argument("--text", required=True)
    ap.add_argument("--pos", default="left", choices=["left", "right", "top", "bottom"])
    ap.add_argument("--accent", default="#FFD400"); ap.add_argument("--color", default="#FFFFFF")
    ap.add_argument("--size", default="1280x720"); ap.add_argument("--darken", type=float, default=.45)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    W, H = map(int, a.size.lower().split("x"))
    src = a.bg or (grab(a.video, a.at) if a.video else None)
    if not src:
        ap.error("give --bg or --video")
    img = cover(Image.open(src).convert("RGB"), W, H)
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.25)).enhance(1.15)
    img = vignette(img, a.darken).convert("RGBA")
    if a.subject:
        add_subject(img, a.subject, a.pos)
    draw_text(img, a.text.upper(), a.pos, a.accent, a.color)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, quality=95)
    pv = out.with_name(out.stem + "_preview.png"); preview(img, pv)
    kb = out.stat().st_size // 1024
    print(f"thumbnail: {out} ({W}x{H}, {kb} KB{' - over 2 MB YouTube limit!' if kb > 2048 else ''})")
    print(f"preview:   {pv}")


if __name__ == "__main__":
    main()
