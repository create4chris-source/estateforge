"""tempofit - find a song on this laptop and slow it down / speed it up to fit a video.

Subcommands
  find    QUERY...                 search the laptop's music folders for a song
  analyze AUDIO [--video V]        BPM, length, and (with --video) the video's cut pace
  fit     AUDIO [target] [style]   render the re-timed track (+ scaled beat map)

Targets for `fit` (pick one; default = --video pace if --video given, else --preset)
  --video V            match the video's cut pace (cuts land on beats) and its length
  --match duration     with --video/--duration: stretch the chosen section to fill it exactly
  --duration S         target length in seconds
  --bpm B              target tempo
  --speed F            explicit factor (0.8 = 20 % slower)
  --preset NAME        slowed | ultra | super | spedup | nightcore | slight

Style
  --mode vinyl         pitch moves with speed (classic "slowed" / "nightcore" sound)  [presets]
  --mode tempo         pitch kept (rubberband) - sounds like the same song, just slower/faster
  --semitones N        extra pitch shift (tempo mode)
  --reverb none|light|medium|heavy|cathedral
  --start/--end S      section of the song to use (seconds, original timeline)
  --mux OUT.mp4        also write the video with this music under it

Output: ~/video-studio/exports/audio/<song>__<tag>.wav (48 kHz stereo) + .beats.json
"""
import argparse, json, math, os, re, subprocess, sys, tempfile, unicodedata
from pathlib import Path

HOME = Path.home()
EXPORT_DIR = HOME / "video-studio" / "exports" / "audio"
BEATMAP_DIR = HOME / "video-studio" / "assets" / "music" / "beatmaps"
AUDIO_EXTS = {".m4a", ".mp3", ".wav", ".flac", ".aac", ".ogg", ".opus", ".wma", ".webm"}
SEARCH_DIRS = [
    HOME / "Music", HOME / "Downloads", HOME / "OneDrive" / "Desktop", HOME / "Desktop",
    HOME / "OneDrive" / "Music", HOME / "Videos", HOME / "video-studio" / "assets",
    HOME / "OneDrive" / "Documents", HOME / "Documents",
]
SKIP_DIRS = {"node_modules", ".git", "AppData", "__pycache__", ".venv", "site-packages"}

PRESETS = {  # speed, mode, reverb
    "slight":    (0.92, "tempo", "none"),
    "slowed":    (0.85, "vinyl", "light"),
    "super":     (0.78, "vinyl", "medium"),
    "ultra":     (0.70, "vinyl", "heavy"),
    "spedup":    (1.20, "vinyl", "none"),
    "nightcore": (1.30, "vinyl", "none"),
}
REVERB = {  # seconds of tail, wet mix, pre-delay ms, high-cut Hz of the tail
    "none": None,
    "light": (1.6, 0.18, 20, 7000),
    "medium": (2.6, 0.28, 30, 6000),
    "heavy": (3.8, 0.38, 40, 5000),
    "cathedral": (6.0, 0.48, 60, 4200),
}
OUT_SR = 48000


# ---------------------------------------------------------------- helpers
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def probe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    try:
        return float(r.stdout.strip())
    except ValueError:
        sys.exit(f"Cannot read {path}: {r.stderr.strip()[:300]}")


def has_audio(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
             "-of", "csv=p=0", str(path)])
    return bool(r.stdout.strip())


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def slug(s):
    return re.sub(r"[^\w\-]+", "_", s).strip("_")[:80]


# ---------------------------------------------------------------- find
def cmd_find(a):
    words = norm(" ".join(a.query)).split()
    hits = []
    dirs = [Path(d) for d in a.dirs] if a.dirs else SEARCH_DIRS
    seen = set()
    for root in dirs:
        if not root.exists():
            continue
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.startswith(".")]
            for f in fn:
                p = Path(dp) / f
                if p.suffix.lower() not in AUDIO_EXTS:
                    continue
                key = str(p).lower()
                if key in seen:
                    continue
                seen.add(key)
                name = norm(p.stem)
                score = sum(1 for w in words if w in name)
                if words and score == 0:
                    continue
                hits.append((score, -len(name), p))
    hits.sort(key=lambda h: (-h[0], -h[1]))
    for score, _, p in hits[: a.limit]:
        try:
            mb = p.stat().st_size / 1e6
        except OSError:
            mb = 0
        print(f"[{score}] {p}  ({mb:.1f} MB)")
    if not hits:
        print("No match. Try fewer words, or --dirs <folder>.")


# ---------------------------------------------------------------- analysis
def load_beatmap(audio):
    """Reuse an existing beatmap.py result if there is one (it is the same analysis)."""
    jp = BEATMAP_DIR / f"{audio.stem}.beats.json"
    if jp.exists():
        d = json.loads(jp.read_text(encoding="utf-8"))
        return {"bpm": d["bpm"], "beats": d["beats_s"], "downbeats": d["downbeats_s"],
                "drops": d.get("drops_s", []), "hits": d.get("hits_s", []), "source": str(jp)}
    import numpy as np, librosa
    sr = 22050
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, dtype=np.float32)
    env = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, bf = librosa.beat.beat_track(onset_envelope=env, sr=sr)
    beats = librosa.frames_to_time(bf, sr=sr)
    phase = int(np.argmax([env[bf][p::4].mean() for p in range(4)])) if len(bf) >= 8 else 0
    return {"bpm": float(np.atleast_1d(tempo)[0]), "beats": [float(b) for b in beats],
            "downbeats": [float(b) for b in beats[phase::4]], "drops": [], "hits": [],
            "source": "librosa (fresh)"}


def video_cuts(video, thresh=0.3):
    """Scene-cut times via ffmpeg's scene score (downscaled for speed)."""
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-an", "-vf",
             f"scale=160:-2,select='gt(scene,{thresh})',showinfo", "-f", "null", "-"])
    return [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def pace_of(cuts, vdur):
    """Median shot length; None when the video is one shot or nearly so."""
    pts = [0.0] + [c for c in cuts if 0.15 < c < vdur - 0.15] + [vdur]
    gaps = sorted(b - a for a, b in zip(pts, pts[1:]) if b - a > 0.12)
    if len(gaps) < 3:
        return None
    return gaps[len(gaps) // 2]


def speed_for_pace(bpm, shot, lo, hi):
    """Choose a speed so a whole number of beats (1,2,4,8,16) fits one median shot.

    Cut every k beats  ->  new beat period = shot / k  ->  speed = (60/bpm) * k / shot.
    Prefer the k that keeps speed closest to 1 inside [lo, hi] (least audible change).
    """
    best = None
    for k in (1, 2, 4, 8, 16):
        s = (60.0 / bpm) * k / shot
        if lo <= s <= hi:
            cost = abs(math.log(s))
            if best is None or cost < best[0]:
                best = (cost, s, k)
    return (best[1], best[2]) if best else (None, None)


def cmd_analyze(a):
    audio = Path(a.audio)
    bm = load_beatmap(audio)
    dur = probe_duration(audio)
    out = {"audio": str(audio), "duration_s": round(dur, 2), "bpm": round(bm["bpm"], 1),
           "beatmap": bm["source"], "drops_s": bm["drops"][:5]}
    if bm["bpm"] > 125:
        out["note"] = f"BPM may be double-time; felt tempo could be ~{bm['bpm']/2:.0f}"
    if a.video:
        vdur = probe_duration(a.video)
        cuts = video_cuts(a.video, a.scene)
        shot = pace_of(cuts, vdur)
        out.update({"video_s": round(vdur, 2), "cuts": len(cuts),
                    "median_shot_s": round(shot, 2) if shot else None})
        if shot:
            s, k = speed_for_pace(bm["bpm"], shot, a.min_speed, a.max_speed)
            out["suggested_speed"] = round(s, 3) if s else None
            out["cut_every_beats"] = k
            out["new_bpm"] = round(bm["bpm"] * s, 1) if s else None
    print(json.dumps(out, indent=2))


# ---------------------------------------------------------------- render
def make_ir(tail, sr, predelay_ms, highcut, seed=7):
    import numpy as np
    from scipy.signal import butter, sosfilt
    n = int(tail * sr)
    rng = np.random.default_rng(seed)
    t = np.arange(n) / sr
    decay = np.exp(-6.9 * t / tail)                       # -60 dB at `tail`
    ir = np.stack([rng.standard_normal(n), rng.standard_normal(n)]) * decay
    sos = butter(2, highcut, "low", fs=sr, output="sos")  # darker tail = smoother "slowed" feel
    ir = sosfilt(sos, ir, axis=1)
    pre = np.zeros((2, int(predelay_ms / 1000 * sr)))
    ir = np.concatenate([pre, ir], axis=1)
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


def apply_reverb(wav_in, wav_out, preset):
    import numpy as np, soundfile as sf
    from scipy.signal import fftconvolve
    tail, wet, pre, hc = REVERB[preset]
    x, sr = sf.read(str(wav_in), dtype="float32", always_2d=True)
    x = x.T
    ir = make_ir(tail, sr, pre, hc)
    w = np.stack([fftconvolve(x[c], ir[c])[: x.shape[1]] for c in range(2)])
    w *= np.sqrt((x ** 2).mean() / max((w ** 2).mean(), 1e-12))  # match loudness before mixing
    y = (1 - wet) * x + wet * w
    peak = np.abs(y).max()
    if peak > 0.97:
        y *= 0.97 / peak
    sf.write(str(wav_out), y.T, sr, subtype="PCM_24")


def build_filter(speed, mode, semis):
    if mode == "vinyl":
        # resample trick: pitch and tempo move together, like a turntable at a different speed
        return f"asetrate={OUT_SR}*{speed:.6f},aresample={OUT_SR}"
    pitch = 2 ** (semis / 12.0)
    # rubberband = high-quality time-stretch; `smooth` transients suit music beds
    return f"rubberband=tempo={speed:.6f}:pitch={pitch:.6f}:transients=smooth:pitchq=quality"


def cmd_fit(a):
    audio = Path(a.audio)
    if not audio.exists():
        sys.exit(f"Not found: {audio}")
    src_dur = probe_duration(audio)
    bm = load_beatmap(audio)
    bpm = bm["bpm"]
    start = a.start or 0.0
    end = min(a.end or src_dur, src_dur)
    vdur = probe_duration(a.video) if a.video else None
    target_len = a.duration or vdur

    mode, reverb, speed, why, k = a.mode, a.reverb, None, "", None
    if a.preset:
        ps, pm, pr = PRESETS[a.preset]
        speed, why = ps, f"preset {a.preset}"
        mode = mode or pm
        reverb = reverb or pr
    if a.speed:
        speed, why = a.speed, "explicit speed"
    elif a.bpm:
        speed, why = a.bpm / bpm, f"target {a.bpm} BPM"
    elif a.match == "duration" and target_len:
        speed, why = (end - start) / target_len, f"stretch {end-start:.1f}s section to {target_len:.1f}s"
    elif a.video and not a.preset:
        cuts = video_cuts(a.video, a.scene)
        shot = pace_of(cuts, vdur)
        if shot:
            s, k = speed_for_pace(bpm, shot, a.min_speed, a.max_speed)
            if s:
                speed, why = s, f"video pace: median shot {shot:.2f}s = {k} beats"
        if speed is None:
            speed, why = 1.0, "no clear cut pace in video - kept original speed, trimmed to length"
    if speed is None:
        speed, why = 1.0, "no target given"

    mode = mode or ("vinyl" if speed < 0.9 or speed > 1.1 else "tempo")
    reverb = reverb or "none"
    if not (0.5 <= speed <= 2.0):
        print(f"WARNING: speed {speed:.2f} is extreme; expect artefacts.", file=sys.stderr)

    out_len = (end - start) / speed
    loop = bool(target_len and a.loop and out_len < target_len - 0.5)
    final_len = target_len if target_len and (loop or out_len > target_len) else out_len

    tag = a.tag or f"{a.preset or mode}_{speed:.2f}x" + (f"_{reverb}rev" if reverb != "none" else "")
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = Path(a.out) if a.out else EXPORT_DIR / f"{slug(audio.stem)}__{slug(tag)}.wav"

    with tempfile.TemporaryDirectory() as td:
        stage = Path(td) / "stage.wav"
        af = build_filter(speed, mode, a.semitones)
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start}", "-to", f"{end}", "-i", str(audio),
               "-af", f"aresample={OUT_SR},{af}", "-ac", "2", "-ar", str(OUT_SR), "-c:a", "pcm_s24le", str(stage)]
        r = run(cmd)
        if r.returncode:
            sys.exit(r.stderr)
        if reverb != "none":
            rev = Path(td) / "rev.wav"
            apply_reverb(stage, rev, reverb)
            stage = rev
        fo = min(a.fade_out, final_len / 4)
        post = [f"afade=t=in:d={a.fade_in}", f"afade=t=out:st={max(final_len - fo, 0):.3f}:d={fo:.3f}"]
        inp = ["-stream_loop", "-1"] if loop else []
        cmd = ["ffmpeg", "-y", "-v", "error", *inp, "-i", str(stage), "-t", f"{final_len:.3f}",
               "-af", ",".join(post), "-ar", str(OUT_SR), "-c:a", "pcm_s24le", str(out)]
        r = run(cmd)
        if r.returncode:
            sys.exit(r.stderr)

    # Scaled beat map so sfxmix / cut lists still line up with the new tempo.
    def scale(ts):
        return [round((t - start) / speed, 3) for t in ts if start <= t <= end and (t - start) / speed <= final_len]
    downs = scale(bm["downbeats"])
    beats_out = {
        "track": out.stem, "file": str(out), "source_audio": str(audio), "duration_s": round(final_len, 3),
        "bpm": round(bpm * speed, 2), "original_bpm": round(bpm, 2), "speed": round(speed, 4),
        "mode": mode, "reverb": reverb, "section_s": [start, end], "looped": loop, "reason": why,
        "cut_every_beats": k, "beats_s": scale(bm["beats"]), "downbeats_s": downs,
        "hits_s": scale(bm["hits"]), "drops_s": scale(bm["drops"]),
        "downbeat_frames_30fps": [round(t * 30) for t in downs],
        "downbeat_frames_60fps": [round(t * 60) for t in downs],
    }
    bj = out.with_suffix(".beats.json")
    bj.write_text(json.dumps(beats_out, indent=1), encoding="utf-8")

    if a.mux:
        if not a.video:
            sys.exit("--mux needs --video")
        if has_audio(a.video):
            # keep the video's own sound on top, music under it
            fc = (f"[1:a]volume={a.music_db}dB[m];[0:a][m]amix=inputs=2:duration=first:"
                  f"dropout_transition=0:normalize=0[a]")
            maps = ["-filter_complex", fc, "-map", "0:v", "-map", "[a]"]
        else:
            maps = ["-map", "0:v", "-map", "1:a"]
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(a.video), "-i", str(out), *maps,
               "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", a.mux]
        r = run(cmd)
        if r.returncode:
            sys.exit(r.stderr)

    print(json.dumps({"output": str(out), "beatmap": str(bj), "speed": round(speed, 3), "mode": mode,
                      "reverb": reverb, "bpm": f"{bpm:.1f} -> {bpm*speed:.1f}", "length_s": round(final_len, 2),
                      "looped": loop, "why": why, "mux": a.mux}, indent=2))


# ---------------------------------------------------------------- cli
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("find")
    f.add_argument("query", nargs="*")
    f.add_argument("--dirs", nargs="*")
    f.add_argument("--limit", type=int, default=15)

    for name in ("analyze", "fit"):
        s = sub.add_parser(name)
        s.add_argument("audio")
        s.add_argument("--video")
        s.add_argument("--scene", type=float, default=0.3, help="cut-detection threshold (lower = more cuts)")
        s.add_argument("--min-speed", type=float, default=0.6)
        s.add_argument("--max-speed", type=float, default=1.35)
        if name == "fit":
            s.add_argument("--preset", choices=PRESETS)
            s.add_argument("--speed", type=float)
            s.add_argument("--bpm", type=float)
            s.add_argument("--duration", type=float)
            s.add_argument("--match", choices=["pace", "duration"], default="pace")
            s.add_argument("--mode", choices=["vinyl", "tempo"])
            s.add_argument("--semitones", type=float, default=0.0)
            s.add_argument("--reverb", choices=REVERB)
            s.add_argument("--start", type=float)
            s.add_argument("--end", type=float)
            s.add_argument("--no-loop", dest="loop", action="store_false")
            s.add_argument("--fade-in", type=float, default=0.05)
            s.add_argument("--fade-out", type=float, default=1.5)
            s.add_argument("--tag")
            s.add_argument("--out")
            s.add_argument("--mux")
            s.add_argument("--music-db", type=float, default=-14.0)
    a = p.parse_args()
    {"find": cmd_find, "analyze": cmd_analyze, "fit": cmd_fit}[a.cmd](a)


if __name__ == "__main__":
    main()
