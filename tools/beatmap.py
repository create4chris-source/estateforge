"""Beat maps for background music.

Usage:
  python beatmap.py <audio file or folder> [--out DIR]

Writes one <track>.beats.json per track plus beatmaps.csv (summary) in --out
(default: ~/video-studio/assets/music/beatmaps). Times are in seconds; frame
numbers are given for 30 and 60 fps so they drop straight into Remotion,
HyperFrames or FFmpeg cut lists.
"""
import argparse, csv, json, subprocess, sys
from pathlib import Path

import numpy as np
import librosa

SR = 22050
EXTS = {".m4a", ".mp3", ".wav", ".flac", ".aac", ".ogg", ".opus"}


def decode(path: Path) -> np.ndarray:
    """Decode any format to mono float32 via ffmpeg (librosa can't read m4a alone)."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
           "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def analyse(path: Path) -> dict:
    y = decode(path)
    dur = len(y) / SR
    onset_env = librosa.onset.onset_strength(y=y, sr=SR)
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=SR)
    bpm = float(np.atleast_1d(tempo)[0])
    beats = librosa.frames_to_time(beat_frames, sr=SR)

    # Downbeat guess: of the 4 possible bar phases, pick the one with the most onset energy.
    if len(beat_frames) >= 8:
        strength = onset_env[beat_frames]
        phase = int(np.argmax([strength[p::4].mean() for p in range(4)]))
    else:
        phase = 0
    downbeats = beats[phase::4]

    # "Hits": strongest onsets (top 10%, at least 0.5 s apart) - good for punch-ins/flashes.
    onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=SR, units="frames")
    hits = []
    if len(onsets):
        thr = np.percentile(onset_env[onsets], 90)
        for t in librosa.frames_to_time(onsets[onset_env[onsets] >= thr], sr=SR):
            if not hits or t - hits[-1] >= 0.5:
                hits.append(float(t))

    # Drops: biggest jumps in loudness (RMS over 1-s windows), up to 5, 8 s apart.
    rms = librosa.feature.rms(y=y, hop_length=SR // 2)[0]
    rms_t = librosa.frames_to_time(np.arange(len(rms)), sr=SR, hop_length=SR // 2)
    jump = np.diff(rms, prepend=rms[0])
    drops = []
    for i in np.argsort(jump)[::-1]:
        if jump[i] <= 0 or len(drops) == 5:
            break
        t = float(rms_t[i])
        if all(abs(t - d) >= 8 for d in drops):
            drops.append(t)
    drops.sort()

    r = lambda a: [round(float(x), 3) for x in a]
    return {
        "track": path.stem,
        "file": str(path),
        "duration_s": round(dur, 2),
        "bpm": round(bpm, 1),
        "beat_interval_s": round(60 / bpm, 3) if bpm else None,
        "first_beat_s": round(float(beats[0]), 3) if len(beats) else None,
        "beats_s": r(beats),
        "downbeats_s": r(downbeats),
        "hits_s": r(hits),
        "drops_s": r(drops),
        "downbeat_frames_30fps": [round(t * 30) for t in downbeats],
        "downbeat_frames_60fps": [round(t * 60) for t in downbeats],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", default=str(Path.home() / "video-studio/assets/music/beatmaps"))
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = [src] if src.is_file() else sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS)

    rows = []
    for f in files:
        try:
            m = analyse(f)
        except Exception as e:  # keep going on one bad file
            print(f"FAIL {f.name}: {e}", file=sys.stderr)
            continue
        (out / f"{f.stem}.beats.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
        rows.append([m["track"], m["bpm"], m["duration_s"], len(m["beats_s"]), m["first_beat_s"],
                     " ".join(str(d) for d in m["drops_s"])])
        print(f"{m['bpm']:>6} BPM  {m['duration_s']:>6}s  {f.stem}")

    with open(out / "beatmaps.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["track", "bpm", "duration_s", "beats", "first_beat_s", "drops_s"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
