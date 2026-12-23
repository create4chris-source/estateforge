"""python -m forge <command> <episode folder>

  guard    check the plan against YouTube, Meta and retention rules, before you make any images
  prompts  write PROMPTS.md: one Nano Banana prompt per image, with the locked pairs marked
  look     put a grid over every image, so points can be read off it (work/look.jpg)
  voice    make the narration and the word times
  stills   one frame from every shot, graphic and transition (work/stills.jpg)
  build    render out/<slug>.mp4 and out/<slug>_cover.jpg
  qa       check the finished video
"""
import json, subprocess, sys, time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import FPS, H, W


def look(root):
    from .photo import cover
    L = sorted(p for p in (root / "images").iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")); w, h = 432, 768; S = Image.new("RGB", (w * len(L), h + 24)); d = ImageDraw.Draw(S)
    for i, p in enumerate(L):
        S.paste(cover(Image.open(p).convert("RGB")).resize((w, h)), (i * w, 24)); d.text((i * w + 6, 6), p.name, fill="white")
        for k in range(1, 10): d.line((i * w + w * k / 10, 24, i * w + w * k / 10, h + 24), fill=(255, 255, 0) if k == 5 else (255, 255, 255)); d.line((i * w, 24 + h * k / 10, i * w + w, 24 + h * k / 10), fill=(255, 255, 0) if k == 5 else (255, 255, 255)); d.text((i * w + w * k / 10 + 2, 26), f".{k}", fill="yellow"); d.text((i * w + 2, 24 + h * k / 10), f".{k}", fill="yellow")
    (root / "work").mkdir(exist_ok=True); S.save(root / "work/look.jpg", quality=88); print("work/look.jpg:", ", ".join(p.name for p in L))

def stills(root, times=None):
    from .film import Film
    F = Film(root); (root / "work").mkdir(exist_ok=True); ts = times or sorted({0., *(round(min(s["t0"] + (s["t1"] - s["t0"]) * .75, F.total - .05), 2) for s in F.shots), *(round(a + (b - a) * .5, 2) for a, b, *_ in F.links), *(round(q["t0"] + min((q["t1"] - q["t0"]) * .7, 2.2), 2) for q in F.gfx), round(F.total - .04, 2)}); w, h = 324, 576; c = 8; S = Image.new("RGB", (c * w, (len(ts) + c - 1) // c * (h + 18))); d = ImageDraw.Draw(S)
    for i, t in enumerate(ts): x, y = i % c * w, i // c * (h + 18); S.paste(Image.fromarray(F.frame(t)[..., :3]).resize((w - 4, h)), (x, y + 18)); d.text((x + 4, y + 4), f"{t:.2f}s  {F.shot(t)['beat']}", fill="white")
    S.save(root / "work/stills.jpg", quality=88); print(f"work/stills.jpg: {len(ts)} frames, {F.total:.1f} s, {len(F.shots)} shots, {len(F.links)} transitions, {len(F.gfx) + len(F.solids)} graphics")

def build(root, crf=20):
    from . import audio
    from .film import Film
    if not (root / "words.json").exists(): sys.exit("no words.json yet: run the voice step first")
    t0 = time.time(); F = Film(root); slug = F.ep["slug"]; [(root / d).mkdir(exist_ok=True) for d in ("work", "out")]; info = audio.mix(F, root / "work/mix.wav"); r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(root / "work/mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1]); ln = f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    N = round(F.total * FPS); out = root / f"out/{slug}.mp4"; p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(root / "work/mix.wav"), "-af", ln, "-ar", "48000", "-c:v", "libx264", "-crf", str(crf), "-preset", "veryfast", "-profile:v", "high", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-t", f"{N / FPS:.4f}", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(F.frame(i / FPS).tobytes())
        if i and i % 150 == 0: print(f"  {i}/{N} frames, {(time.time() - t0) / i:.2f} s each", flush=True)
    p.stdin.close(); p.wait() and sys.exit("encoding failed"); c = F.time(*F.ep["cover"]) if F.ep.get("cover") else .4; Image.fromarray(F.frame(c)[..., :3]).save(root / f"out/{slug}_cover.jpg", quality=94); print(f"out/{out.name}: {N / FPS:.2f} s in {time.time() - t0:.0f} s; voice is {info['voice_over_music']} dB over the music, {info['events']} timed sounds")

def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("guard", "prompts", "look", "voice", "stills", "build", "qa"): sys.exit(__doc__)
    root = Path(a[1]).resolve()
    if a[0] == "look": return look(root)
    if a[0] == "stills": return stills(root, [float(x) for x in a[2:]] or None)
    if a[0] == "build": return build(root)
    if a[0] == "voice": from . import voice; return voice.make(json.loads((root / "episode.json").read_text("utf-8")), root, "--force" in a)
    if a[0] == "guard": from . import guard; return guard.main(root, a[2:])
    if a[0] == "prompts": from . import prompts; return prompts.main(root)
    if a[0] == "qa": from . import qa; return qa.main(root, a[2:])

if __name__ == "__main__": main()
