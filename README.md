# EstateForge

EstateForge is a Claude Code template for faceless luxury real estate Shorts. It is a fork of [ShortsForge](https://github.com/create4chris-source/shortsforge).

Every shot is a realistic image. There is no animation and no progress bar.

## The two looks

| Look | What it is |
|---|---|
| **Golden Hour** | Sunset light, focus pulls and soft light leaks |
| **Noir** | Night, one lit window, and giant gold type standing behind the house |

The engine relights your photos, so one daytime image can become either look. The signature move starts a video in Golden Hour and turns it to Noir on one spoken word.

## The three templates

Each template uses a locked camera: two or more images from exactly the same spot, so the viewer sees only what changed.

| Template | Locked camera |
|---|---|
| **The Holdout** | The same house over the years, while the street changes around it |
| **The Doorway** | The same front-door view in every city, for the same money |
| **Then and Now** | The same room in its glory, and as it is today |

## Usage

1. Fill in the block in `channel/EPISODE_TEMPLATE.md` and paste it into a new Claude Code session.
2. Claude checks the facts, writes the script and gives you numbered image prompts. Then it stops.
3. Generate the images in Gemini, or use real photos you have the right to use. Save them in the folder that Claude names.
4. Say "images ready". Claude builds the Short from your images.

`examples/ep01-she-said-no.md` is a complete episode plan, and `examples/ep01-she-said-no/episode.py` is a shorter test episode for the engine.

## The engine

```bash
python engine/estate.py <episode-folder> voice
python engine/estate.py <episode-folder> prep
python engine/estate.py <episode-folder> stills
python engine/estate.py <episode-folder> build
```

The episode folder holds `episode.py` and an `images` folder with `01.jpg`, `02.jpg` and so on.

## Requirements

- Claude Code, Voicebox and FFmpeg
- Python 3.12 with `numpy`, `scipy`, `numba`, `Pillow`, `soundfile` and `faster-whisper`
- Sound effects as MP3 files in `~/video-studio/assets/sfx`, or in the folder set in `ESTATE_SFX`
- Bodoni MT for the giant type (it comes with Microsoft Office). Without it, the engine uses Instrument Serif.

The Instrument fonts in `engine/fonts` use the SIL Open Font License. `skills/` and `tools/` hold the music and audio helpers from ShortsForge.

## Monetization

The bible has rules for sources, licences and AI disclosure. They help you follow YouTube's rules, but they do not guarantee that YouTube will monetize a channel.
