# ShortsForge

ShortsForge is a Claude Code template for a faceless YouTube Shorts channel. The channel makes dark, cinematic countdown-facts Shorts (5 to 1) about creatures, the human body, space and similar mysteries.

You fill in one short episode prompt. Claude Code then works as director, editor and sound designer. It checks the script, makes the voiceover, fits the music to the cuts, builds the motion graphics, adds captions and sound effects, and renders a 1080x1920 MP4 with a cover frame.

## How it works

The template has two parts:

1. `channel/CHANNEL_BIBLE.md` holds the permanent rules: format, safe zones, the phase-by-phase workflow, voice, music, sound design, motion, captions, export settings and hard bans. It also lists the skills that Claude loads and the order it loads them in.
2. `channel/EPISODE_TEMPLATE.md` is the prompt for one episode. It holds only the parts that change: script beats, scenes, music mood, look and caption words.

Each episode prompt tells Claude to read the bible first. The permanent rules stay in one file, so episodes do not drift apart.

The workflow runs in phases. Claude stops after the planning phase so you can generate the 11 scene images. Then it builds, mixes and exports the Short.

## Repository layout

| Path | Contents |
|---|---|
| `channel/CHANNEL_BIBLE.md` | Permanent production rules for every episode |
| `channel/EPISODE_TEMPLATE.md` | Fill-in prompt for one episode |
| `examples/` | Two filled-in episode prompts |
| `skills/music-tempo-fit/` | A Claude Code skill that finds a song on the computer and slows it down or speeds it up to fit the video |
| `tools/beatmap.py` | Makes beat maps (beat times as JSON) for music tracks |
| `tools/sfxmix.py` | Voiceover mastering, SFX placement, music ducking and the final mix |
| `tools/thumb.py` | Makes a thumbnail or Shorts cover frame from an image or a video frame |

## Requirements

- Claude Code
- Voicebox running locally, with its MCP server, for the voiceover
- FFmpeg and FFprobe on the PATH
- Python 3.12 with `numpy`, `librosa` and `Pillow`
- A HyperFrames starter project for the motion build
- These Claude Code skills, which the bible loads (only `music-tempo-fit` is in this repository): `youtube-shorts-voiceover-pipeline`, `short-form-retention`, `hyperframes`, `shorts-kinetic-captions`, `shorts-sound-design`, `motionmaxxing`, `ffmpeg-shortform-video-editor`, `youtube-thumbnail`

The files expect a working folder at `~/video-studio/` with `assets/`, `templates/`, `projects/` and `exports/` inside it. Change the paths in the bible if your folders are in a different place.

The template was built on a CPU-only Windows laptop (no dedicated GPU), so it uses Intel Quick Sync (`h264_qsv`) for draft renders.

## Usage

1. Copy `skills/music-tempo-fit/` into `~/.claude/skills/`.
2. Copy the files in `tools/` into `~/video-studio/tools/`.
3. Open `channel/EPISODE_TEMPLATE.md` and fill in the block for your episode. Replace `<path-to-shortsforge>` with the folder where you cloned this repository.
4. Paste the filled-in block into a new Claude Code session.
5. When Claude stops after Phase 1, generate the 11 scene images and save them in the image folder that the prompt names.
6. Tell Claude "images ready". It builds the Short and saves the MP4 in `~/video-studio/exports/`.

See `examples/` for two complete episode prompts.
