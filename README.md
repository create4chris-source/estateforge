# EstateForge

EstateForge is a Claude Code template for faceless luxury real estate Shorts. It is a fork of [ShortsForge](https://github.com/create4chris-source/shortsforge).

Every shot is a realistic image. There are no cartoons and no progress bar.

## The two templates

| Template | What happens on screen |
|---|---|
| **Noir** | Night, rain, rolling fog, lightning, passing headlights, a lit window, and gold 3D type that slams in behind the house and reflects in the wet road |
| **Golden Hour** | Sunset, sunbeams, drifting pollen, lens flare, light leaks, and pearl 3D type that rises from behind the roof |

The templates are separate, and one video uses one of them. Every effect is added to your own realistic images. One episode file renders in either template.

## The five niches

They Refused to Sell; Same Money, Different City; The Mansion Nobody Wants; Big Man Houses; What Your Naira Gets You. Both templates work for all five.

## The three story shapes

Each shape uses a locked camera: two or more images from exactly the same spot, so the viewer sees only what changed.

| Shape | Locked camera |
|---|---|
| **The Holdout** | The same house over the years, while the street changes around it |
| **The Doorway** | The same front-door view in every city, for the same money |
| **Then and Now** | The same room in its glory, and as it is today |

## Usage

1. Open this repository in Claude Code and the skill loads by itself. To use it in other folders too, copy `.claude/skills/estateforge` into `~/.claude/skills/`.
2. Give Claude one line: the template, the niche and the topic. For example: `Noir, They Refused to Sell, the Boston skinny house`.
3. Claude checks the facts, writes the script and gives you the image prompts.
4. Generate the images in Gemini, save them in the folder Claude names, and say "images ready".
5. Claude builds the video.

## The engine

```bash
python engine/estate.py <episode-folder> voice
python engine/estate.py <episode-folder> prep
python engine/estate.py <episode-folder> stills noir
python engine/estate.py <episode-folder> build noir
```

The episode folder holds `episode.py` and an `images` folder with `01.jpg`, `02.jpg` and so on.

## Requirements

- Claude Code, Voicebox and FFmpeg
- Python 3.12 with `numpy`, `scipy`, `numba`, `Pillow`, `soundfile`, `fonttools` and `faster-whisper`
- Sound effects as MP3 files in `~/video-studio/assets/sfx`, or in the folder set in `ESTATE_SFX`
- Bodoni MT for the giant type (it comes with Microsoft Office). Without it, the engine uses Instrument Serif.

The Instrument fonts in `engine/fonts` use the SIL Open Font License. `.claude/skills/` and `tools/` hold the music and audio helpers from ShortsForge.

## Monetization

The bible has rules for sources, licences and AI disclosure. They help you follow YouTube's rules, but they do not guarantee that YouTube will monetize a channel.
