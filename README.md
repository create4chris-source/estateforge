# EstateForge

EstateForge is a Claude Code template for faceless real estate Shorts with a raw documentary look. It is a fork of [ShortsForge](https://github.com/create4chris-source/shortsforge).

Every shot is a realistic image. There is no animation and no progress bar.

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

`examples/ep01-she-said-no.md` is a complete episode plan.

## Requirements

Claude Code, Voicebox, FFmpeg and Python 3.12. The `skills/` and `tools/` folders hold the music and audio helpers from ShortsForge.

## Monetization

The bible has rules for sources, licences and AI disclosure. They help you follow YouTube's rules, but they do not guarantee that YouTube will monetize a channel.
