---
name: music-tempo-fit
description: Find a song or instrumental on this laptop and automatically slow it down or speed it up so it fits a video - match the video's cut pace (cuts land on beats), its length, a target BPM, or a "slowed", "ultra slowed + reverb", "sped up" or "nightcore" style. Use this EVERY time a song, beat or background music goes into a video, even when the user only says "use this song" or "add music" and never mentions speed - fitting the tempo is the default step, not an optional one. Also use it when the user says "slow it down", "ultra slowed", "slowed + reverb", "speed it up", "make the music fit the video", "match the pace", "change the BPM", or "use that song from my laptop". Use it before shorts-sound-design (which mixes the result) and alongside beat-sync-edit.
---

# Music tempo fit

One script does the work: `scripts/tempofit.py` (in this skill's folder). Run it with
`%LOCALAPPDATA%\Programs\Python\Python312\python.exe` (the bare `python` may hit the Store alias).
It needs ffmpeg with `rubberband` (installed), librosa, numpy, scipy, soundfile (installed).

```powershell
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
$tf = "$HOME\.claude\skills\music-tempo-fit\scripts\tempofit.py"
```

## Default: fit automatically, don't ask

The user wants every song they pick for a video re-timed to that video without having to request it.
So whenever music goes into a video, run steps 1-3 with `fit <song> --video <v>` (pace fit) on your own,
without asking whether to slow it down or speed it up. Only use a preset, BPM or speed when the user names one.
If the pace fit lands within 0.97-1.03x, the song already fits: keep it as is and say so in one line.
Then report what changed (step 4).

## Workflow

1. **Find the song.** The user usually names it loosely ("that Nightcrawler beat").
   `& $py $tf find nightcrawler` searches Music, Downloads, OneDrive Desktop, Documents, Videos and
   `~/video-studio/assets` and ranks by words matched. If several match, pick the obvious one or ask.
   Add `--dirs <folder>` if the user says where it is.

2. **Analyze (when a video is involved).**
   `& $py $tf analyze <song> --video <video>` prints the song's BPM and length, the video's cut count and
   median shot length, and a suggested speed. It reuses `~/video-studio/assets/music/beatmaps/<song>.beats.json`
   when it exists, so the BitChord tracks are instant.

3. **Fit.** Pick the target that matches what the user said:

   | User says | Command |
   |---|---|
   | "fit it to the video" / "match the pace" | `fit <song> --video <v>` (cuts land every 1/2/4/8 beats, trimmed to the video length) |
   | "make it exactly as long as the video" | `fit <song> --video <v> --match duration` (stretches the section to fill it) |
   | "slow it down" / "slowed + reverb" | `fit <song> --preset slowed` (0.85x, light reverb) |
   | "super slowed" | `--preset super` (0.78x, medium reverb) |
   | "ultra slowed" | `--preset ultra` (0.70x, heavy reverb) |
   | "a little slower, same song feel" | `--preset slight` (0.92x, pitch kept) |
   | "sped up" / "nightcore" | `--preset spedup` (1.20x) / `--preset nightcore` (1.30x) |
   | "make it 90 BPM" | `--bpm 90` |
   | exact factor | `--speed 0.8` |

   Combine a preset with `--video` to trim/loop it to the video's length. Use `--start/--end` (seconds in
   the original song) to use the best section, e.g. start on a drop from the analyze output.
   `--mux out.mp4` also writes the video with the music under it (music at `--music-db`, default -14 dB,
   under any existing voice track; music alone if the video is silent).

4. **Report and hand off.** Tell the user the speed, BPM before -> after, mode, reverb, length, and where the
   file is. For a full Short, pass the WAV and its `.beats.json` to `shorts-sound-design` for ducking under the
   voiceover and the -14 LUFS master; do not master twice.

## Choosing the style (this is what makes it sound right)

- **vinyl mode** (`--mode vinyl`, default for presets and for big changes): pitch drops when slowed and rises when
  sped up, like a turntable. This *is* the "slowed" / "nightcore" sound people expect; it's also the most
  natural-sounding at extreme ratios because nothing is time-stretched.
- **tempo mode** (`--mode tempo`): rubberband keeps the pitch, so the song still sounds like itself, just slower or
  faster. Best for small nudges (0.9-1.1x), for vocals that must stay in key, and for automatic pace fitting.
  `--semitones -2` adds a pitch drop on top if they want darker but not slower.
- When the mode is not given, the script uses tempo mode within +/-10 % and vinyl beyond.
- **Reverb** (`--reverb light|medium|heavy|cathedral`): a convolution reverb with a darkened tail. It's what sells
  "slowed + reverb"; skip it for sped-up/nightcore and for beds under a voiceover where it muddies the voice.
- Many tracks in `~/Music/BitChord` are already slowed. Slowing them again by 0.85x lands near ultra territory;
  say so and suggest `slight` or tempo mode if the user only wants to fit pace.
- Detected BPM above ~125 on slowed/phonk tracks is often double-time. The pace fit still works because it tries
  1, 2, 4, 8 and 16 beats per shot, but mention the felt tempo when reporting BPM.

## Outputs

- `~/video-studio/exports/audio/<song>__<tag>.wav` (48 kHz, 24-bit stereo; override with `--out`), with a 1.5 s
  fade-out at the end (`--fade-out`). If the slowed track is shorter than the target, it loops
  (`--no-loop` to stop that).
- `<same name>.beats.json`: the beat map rescaled to the new tempo (beats, downbeats, hits, drops, 30/60 fps
  downbeat frames) in the same format as `beatmap.py`, so `sfxmix.py`, Remotion and HyperFrames cut lists line up
  with the new speed without re-analysing.
- When the user wants to listen first, write to a named folder in `%USERPROFILE%\Downloads\` and open
  it in File Explorer.

## Limits worth telling the user

- Speeds outside 0.5-2.0x print a warning; tempo mode gets smeary there, so prefer vinyl.
- `--video` pace needs at least 3 detected cuts. One-shot or talking-head videos fall back to the original speed
  trimmed to length; lower `--scene` (e.g. 0.2) if cuts are soft crossfades.
- Commercial songs can still get Content ID claims after slowing; that is a known risk, not a workaround.
