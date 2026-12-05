"""Sound design + final mix for Shorts.

Commands
  master-vo IN OUT            Mastering chain for a raw voiceover (48 kHz, -16 LUFS).
  mix --cues cues.json        Voice + ducked music + timed SFX -> -14 LUFS / -1 dBTP master,
                              optionally muxed into the video.
  sfx-list                    Show the SFX library with each file's hit point.

cues.json
{
  "voice": "work/vo_final.wav",          # mastered voiceover (required)
  "video": "out/draft.mp4",               # optional: sets duration, gets the mix muxed in
  "music": "C:/Users/.../BitChord/x.m4a", # optional
  "music_start": 12.4,                    # seconds INTO the track that play at video 0:00
                                          # (negative = music enters later in the video)
  "music_gap_db": 4,                      # music sits this far under the voice between lines
  "beatmap": "auto",                      # "auto" = ~/video-studio/assets/music/beatmaps/<track>.beats.json
  "cues": [
    {"t": 0.0,  "sfx": "impact-bass-1"},              # hook hit
    {"t": 3.2,  "sfx": "whoosh", "snap": true},       # cut; snapped to the nearest beat
    {"t": 9.0,  "sfx": "riser", "anchor": "end"},     # riser that FINISHES at 9.0
    {"t": 9.0,  "sfx": "impact-bass-2", "gain_db": -3}
  ]
}
"t" is when the SFX's hit lands (anchor "peak", default), its start ("start") or its end ("end").
"gain_db" is relative to the voice's level (defaults per SFX type below).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

import numpy as np

HOME = Path.home()
SFX_DIR = HOME / "video-studio/assets/sfx"
BEATMAPS = HOME / "video-studio/assets/music/beatmaps"
SR = 48000
DEFAULT_GAIN = {"whoosh": -8, "riser": -10, "impact": -4, "glitch": -9, "pop": -10, "click": -12,
                "key": -12, "typing": -14, "sparkle": -12, "chime": -12, "ping": -12, "error": -10,
                "notification": -12}
DEFAULT_ANCHOR = {"riser": "end"}
VO_CHAIN = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,"
            "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse,"
            "highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=2,deesser=i=0.4,"
            "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        sys.exit(f"ffmpeg failed:\n{p.stderr[-3000:]}")
    return p.stderr


def decode(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return float(out.strip())


def active_rms_db(y):
    """RMS (dBFS) of the parts that are not near-silent."""
    if not len(y):
        return -90.0
    frames = y[: len(y) // 480 * 480].reshape(-1, 480)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-12)
    act = rms[rms > 10 ** (-45 / 20)]
    return float(20 * np.log10(np.sqrt((act ** 2).mean()))) if len(act) else -90.0


def anchor_time(y, mode):
    if mode == "start":
        return 0.0
    if mode == "end":
        nz = np.nonzero(np.abs(y) > 10 ** (-45 / 20))[0]
        return (nz[-1] if len(nz) else len(y)) / SR
    win = int(0.01 * SR)
    env = np.convolve(np.abs(y), np.ones(win) / win, mode="same")
    return float(np.argmax(env)) / SR


def loudnorm_filter(graph_cmd, target_i, tp=-1.0, lra=11):
    """Two-pass loudnorm. graph_cmd builds an ffmpeg cmd given the final filter suffix."""
    probe = run(graph_cmd(f"loudnorm=I={target_i}:TP={tp}:LRA={lra}:print_format=json", None))
    m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", probe)[-1])
    return (f"loudnorm=I={target_i}:TP={tp}:LRA={lra}:measured_I={m['input_i']}:"
            f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
            f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")


def measure(path):
    err = run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
               "loudnorm=print_format=json", "-f", "null", "-"])
    m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", err)[-1])
    return float(m["input_i"]), float(m["input_tp"])


# ---------------------------------------------------------------- master-vo
def master_vo(src, dst):
    def cmd(norm, out):
        return ["ffmpeg", "-hide_banner", "-y", "-i", str(src), "-af",
                f"{VO_CHAIN},{norm},aresample={SR}", "-ar", str(SR),
                *(["-c:a", "pcm_s16le", str(out)] if out else ["-f", "null", "-"])]
    run(cmd(loudnorm_filter(cmd, -16, tp=-1.5), dst))
    i, tp = measure(dst)
    print(f"voice master: {dst}  ({i:.1f} LUFS, {tp:.1f} dBTP, {duration(dst):.2f}s)")


# ---------------------------------------------------------------- mix
def resolve_sfx(name):
    p = Path(name)
    if p.suffix and p.exists():
        return p
    for ext in (".mp3", ".wav", ".ogg"):
        if (SFX_DIR / f"{name}{ext}").exists():
            return SFX_DIR / f"{name}{ext}"
    sys.exit(f"SFX not found: {name} (see: sfxmix.py sfx-list)")


def sfx_kind(name):
    stem = Path(name).stem.lower()
    return next((k for k in DEFAULT_GAIN if stem.startswith(k)), "impact")


def mix(cfg_path, out, stems):
    cfg = json.loads(Path(cfg_path).read_text(encoding="utf-8"))
    base = Path(cfg_path).parent
    P = lambda s: (base / s) if s and not Path(s).is_absolute() else (Path(s) if s else None)
    voice, video, music = P(cfg["voice"]), P(cfg.get("video")), P(cfg.get("music"))
    D = duration(video) if video else duration(voice) + 0.6
    vo_db = active_rms_db(decode(voice))

    inputs, chains, labels = ["-i", str(voice)], [], []
    chains.append(f"[0:a]aresample={SR},aformat=channel_layouts=stereo,apad=whole_dur={D},"
                  f"atrim=0:{D},asplit=2[vo][vosc]")
    labels.append("[vo]")

    beats = None
    if music:
        ms = float(cfg.get("music_start", 0))
        bm = cfg.get("beatmap", "auto")
        bm_path = BEATMAPS / f"{music.stem}.beats.json" if bm == "auto" else P(bm)
        if bm_path and bm_path.exists():
            beats = np.array(json.loads(bm_path.read_text(encoding="utf-8"))["beats_s"]) - ms
        seg = decode(music)[int(max(ms, 0) * SR): int((max(ms, 0) + D) * SR)]
        m_gain = (vo_db - float(cfg.get("music_gap_db", 4))) - active_rms_db(seg)
        trim = f"atrim=start={ms}," if ms > 0 else ""
        delay = f"adelay={int(-ms * 1000)}:all=1," if ms < 0 else ""
        inputs += ["-i", str(music)]
        chains.append(
            f"[1:a]{trim}asetpts=PTS-STARTPTS,aresample={SR},aformat=channel_layouts=stereo,"
            f"{delay}volume={m_gain:.2f}dB,apad=whole_dur={D},atrim=0:{D},"
            f"afade=t=in:d=0.4,afade=t=out:st={max(D - 1.5, 0):.3f}:d=1.5[mraw]")
        # ~8 dB extra dip while the voice is talking (music ends ~12 dB under it); recovers in pauses
        chains.append("[mraw][vosc]sidechaincompress=threshold=0.035:ratio=4:attack=15:"
                      "release=350:knee=4[mus]")
        labels.append("[mus]")
    else:
        chains.append("[vosc]anullsink")

    sfx_labels, report = [], []
    for k, c in enumerate(cfg.get("cues", [])):
        f = resolve_sfx(c["sfx"])
        kind = sfx_kind(f.name)
        y = decode(f)
        t = float(c["t"])
        if c.get("snap") and beats is not None and len(beats):
            nb = beats[np.argmin(np.abs(beats - t))]
            if abs(nb - t) <= 0.15:
                t = float(nb)
        a = c.get("anchor", DEFAULT_ANCHOR.get(kind, "peak"))
        start = t - (float(a) if isinstance(a, (int, float)) else anchor_time(y, a))
        gain = (vo_db + float(c.get("gain_db", DEFAULT_GAIN[kind]))) - active_rms_db(y)
        idx = len(inputs) // 2
        inputs += ["-i", str(f)]
        pre = f"atrim=start={-start:.3f},asetpts=PTS-STARTPTS," if start < 0 else ""
        dly = f"adelay={int(round(start * 1000))}:all=1," if start > 0 else ""
        chains.append(f"[{idx}:a]{pre}aresample={SR},aformat=channel_layouts=stereo,"
                      f"volume={gain:.2f}dB,{dly}apad=whole_dur={D},atrim=0:{D}[s{k}]")
        sfx_labels.append(f"[s{k}]")
        report.append(f"  {t:7.3f}s  {f.stem:<18} anchor={a} gain={gain:+.1f}dB")
    if sfx_labels:
        chains.append(f"{''.join(sfx_labels)}amix=inputs={len(sfx_labels)}:normalize=0[sfx]"
                      if len(sfx_labels) > 1 else f"{sfx_labels[0]}anull[sfx]")
        labels.append("[sfx]")

    graph = ";".join(chains)
    mixpart = f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0"

    def cmd(norm, outp):
        return ["ffmpeg", "-hide_banner", "-y", *inputs, "-filter_complex",
                f"{graph};{mixpart},{norm},aresample={SR}[out]", "-map", "[out]",
                *(["-c:a", "pcm_s16le", str(outp)] if outp else ["-f", "null", "-"])]

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.with_suffix(".wav")
    run(cmd(loudnorm_filter(cmd, -14, tp=-1.0), wav))
    i, tp = measure(wav)
    print(f"mix: {wav}  ({i:.1f} LUFS, {tp:.1f} dBTP, {D:.2f}s)")
    print("\n".join(report))

    if stems:  # each layer on its own, same gains, for checking or editing elsewhere
        for lab in labels:
            name = lab.strip("[]")
            sp = out.with_name(f"{out.stem}_stem_{name}.wav")
            sinks = "".join(f";{o}anullsink" for o in labels if o != lab)
            run(["ffmpeg", "-hide_banner", "-y", *inputs, "-filter_complex",
                 f"{graph};{lab}anull[o]{sinks}", "-map", "[o]",
                 "-c:a", "pcm_s16le", str(sp)])
            print(f"stem: {sp}")

    if video:
        mp4 = out.with_suffix(".mp4")
        run(["ffmpeg", "-hide_banner", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v:0",
             "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
             "-movflags", "+faststart", str(mp4)])
        print(f"video: {mp4}")


def sfx_list():
    for f in sorted(SFX_DIR.glob("*.mp3")):
        y = decode(f)
        kind = sfx_kind(f.name)
        print(f"{f.stem:<18} {len(y)/SR:5.2f}s  peak@{anchor_time(y, 'peak'):.2f}s  "
              f"default anchor={DEFAULT_ANCHOR.get(kind, 'peak')} gain={DEFAULT_GAIN[kind]}dB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("master-vo"); m.add_argument("src"); m.add_argument("dst")
    x = sub.add_parser("mix"); x.add_argument("--cues", required=True)
    x.add_argument("--out", default="out/final_mix.wav"); x.add_argument("--stems", action="store_true")
    sub.add_parser("sfx-list")
    a = ap.parse_args()
    if a.cmd == "master-vo":
        master_vo(a.src, a.dst)
    elif a.cmd == "mix":
        mix(a.cues, a.out, a.stems)
    else:
        sfx_list()


if __name__ == "__main__":
    main()
