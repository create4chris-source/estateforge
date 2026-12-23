"""Checks the finished video: format, loudness, frozen picture, pace, loop seam, captions against the voice."""
import json, re, subprocess, sys

import numpy as np

from .voice import SR, load

SAFE = (180, 380, 120)                                  # px at the top, bottom and right that the apps cover
run = lambda c: subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace")
db = lambda x: float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)) if len(x) else -180.


def analyse(path):
    R = []; add = lambda ok, n, m, soft=False: R.append(("PASS" if ok else "WARN" if soft else "FAIL", n, m)); info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]).stdout); v = next(s for s in info["streams"] if s["codec_type"] == "video"); a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None); n, d = map(int, v["avg_frame_rate"].split("/")); D = float(v["duration"])
    add((v["width"], v["height"], v["codec_name"], v["pix_fmt"]) == (1080, 1920, "h264", "yuv420p"), "format", f"{v['width']}x{v['height']} {v['codec_name']} {v['pix_fmt']}"); add(abs(n / d - 30) < .05, "fps", f"{n / d:.2f}"); add(20 <= D <= 45, "length", f"{D:.2f} s"); mb = int(info["format"]["size"]) / 1e6; add(mb < 100, "file size", f"{mb:.0f} MB")
    log = run(["ffmpeg", "-hide_banner", "-i", str(path), "-an", "-vf", "scale=270:-2,freezedetect=n=0.0005:d=0.7,blackdetect=d=0.03:pix_th=0.06", "-f", "null", "-"]).stderr; fz = re.findall(r"freeze_start: ([\d.]+)", log); add(not fz, "frozen picture", "never still for 0.7 s" if not fz else "still from " + ", ".join(fz)); bk = re.findall(r"black_start:([\d.]+)", log); add(not bk, "black frames", "none" if not bk else "at " + ", ".join(bk))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", "scale=90:160", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout; g = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.float32); m = np.abs(np.diff(g, axis=0)).mean((1, 2)); seam = float(np.abs(g[-1] - g[0]).mean()); add(seam < max(2.5 * np.median(m), 6), "loop seam", f"last to first frame changes by {seam:.1f} (a normal frame step is {np.median(m):.1f})", True); sec = [m[i:i + 30].mean() for i in range(0, len(m) - 15, 30)]; add(min(sec) > .35, "always moving", f"quietest second moves {min(sec):.2f}, at {int(np.argmin(sec))} s", True)
    if not a: add(False, "audio", "none"); return R, D
    e = run(["ffmpeg", "-hide_banner", "-i", str(path), "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr; q = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", e)[-1]); I, tp = float(q["input_i"]), float(q["input_tp"]); add(-15 <= I <= -13, "loudness", f"{I:.1f} LUFS (target -14)"); add(tp <= -.9, "true peak", f"{tp:.1f} dBTP (limit -1)")
    y = load(path); add(abs(len(y) / SR - D) < .09, "sound length", f"{len(y) / SR:.2f} s against {D:.2f} s"); k, body = int(.25 * SR), db(y); add(db(y[:k]) > body - 15, "sound at 0:00", f"{db(y[:k]) - body:+.1f} dB against the average"); add(db(y[-k:]) > body - 18, "sound at the end", f"{db(y[-k:]) - body:+.1f} dB against the average"); return R, D


def main(root, args=()):
    ep = json.loads((root / "episode.json").read_text("utf-8")); path = root / f"out/{ep['slug']}.mp4"
    if not path.exists(): sys.exit("nothing to check yet: run build first")
    R, D = analyse(path); W = json.loads((root / "words.json").read_text("utf-8")); vo = load(root / "voice/vo.wav"); quiet = [w["w"] for w in W if db(vo[int(w["start"] * SR):int(w["end"] * SR)]) < db(vo) - 22]; R.append(("PASS" if len(quiet) <= 1 else "WARN", "captions on the voice", f"{len(W) - len(quiet)} of {len(W)} words have sound under them" + (f"; check {', '.join(quiet)}" if quiet else ""))); ok = all(a["end"] <= b["start"] + .02 for a, b in zip(W, W[1:])); R.append(("PASS" if ok else "WARN", "word order", "no overlaps" if ok else "some words overlap"))
    for r in R: print(f"{r[0]}  {r[1]:<23}{r[2]}")
    t, b, r = SAFE; box = f"drawbox=x=0:y=0:w=iw:h=ih*{t}/1920:color=red@0.3:t=fill,drawbox=x=0:y=ih-ih*{b}/1920:w=iw:h=ih*{b}/1920:color=red@0.3:t=fill,drawbox=x=iw-iw*{r}/1080:y=0:w=iw*{r}/1080:h=ih:color=red@0.3:t=fill"; (root / "work").mkdir(exist_ok=True); run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vf", f"fps={24 / D:.5f},scale=240:-2,{box},tile=8x3:padding=4", "-frames:v", "1", str(root / "work/qa.jpg")]); print("work/qa.jpg: 24 frames, red = covered by the app's buttons"); any(r[0] == "FAIL" for r in R) and sys.exit(1)
