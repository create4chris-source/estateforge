# EstateForge

EstateForge turns a handful of still images into a real estate Short that moves: a 3D camera inside each photo, animated graphics that carry the facts, bouncing captions, sound, music and narration. It runs in Claude Code. You bring the topic and generate the images; Claude does the rest.

![Frames from the five templates](docs/templates.jpg)

## Five templates, one per niche

| Template | Niche | What only this one has |
|---|---|---|
| **The Holdout** | They Refused to Sell | Survey tape round the plot, typed documents with a red pen, rubber stamps, a suburb that grows out of the ground |
| **The Doorway** | Same Money, Different City | A door that swings into the next home, a split-flap city board, a turning globe, floor area drawn to scale |
| **Then and Now** | The Mansion Nobody Wants | A price line that falls, a case file, good years that burn away, torchlight |
| **The Gate** | Big Man Houses | Gates that open and shut, 52 windows for the weeks of a year, woven cloth bands, lights coming on |
| **The Receipt** | What Your Naira Gets You | A till receipt that prints the bill, price towers, land drawn to scale with cars on it |

Each has its own colours, fonts, captions, camera habits, transitions, room sound and music. Five looks (`day`, `golden`, `noir`, `harmattan`, `clean`) change the light, and the seed changes the score and the order of things, so two episodes of one template still differ.

The first two templates, **Noir** and **Golden Hour**, are still here in `engine/`.

## How it works

1. Copy `skills/estateforge` into `~/.claude/skills/`.
2. Give Claude one line, for example: `What Your Naira Gets You, 50 million naira of land in Lagos`.
3. Claude checks the facts, writes the script and gives you the prompts for Gemini (Nano Banana). Most episodes need 3 to 5 images.
4. Save the images in the folder Claude names and say "images ready".
5. Claude builds the video, checks it and sends it with the title, description and cover.

## Commands

```bash
python -m forge guard   examples/v2/receipt-50m-lagos   # check the plan against platform rules and retention craft
python -m forge prompts examples/v2/receipt-50m-lagos   # write the image prompts
python -m forge look    examples/v2/receipt-50m-lagos   # grid over the images, to read positions
python -m forge voice   examples/v2/receipt-50m-lagos   # narration and word times
python -m forge stills  examples/v2/receipt-50m-lagos   # contact sheet to check before building
python -m forge build   examples/v2/receipt-50m-lagos   # out/<slug>.mp4 and a cover
python -m forge qa      examples/v2/receipt-50m-lagos   # check the finished file
```

The five folders in `examples/v2` are complete episodes with checked facts. Their pictures are 3D stand-ins made for testing. Generate your own with the prompts before you publish.

## Install

Python 3.11 or newer and FFmpeg.

```bash
pip install -r requirements.txt
python -m pytest -q tests
```

On Linux, Skia also needs `apt-get install libegl1 libgl1`. The first run downloads the depth model (about 100 MB) and the built-in voice (about 120 MB) to `~/.estateforge`.

Voices: Kokoro is built in. [Voicebox](https://github.com/jamiepine/voicebox) works if it is running on your computer. Your own recorded voice works too, and it is the strongest sign that the video is yours.

## Monetization

`guard` checks each plan against the rules YouTube and Meta have published, and compares its script, hook, template and seed with your earlier episodes. It blocks what is known to fail. It cannot promise approval: people review the whole channel. The rules and their sources are in [`channel/ESTATE_BIBLE.md`](channel/ESTATE_BIBLE.md).

## More

[`CRITIQUE.md`](CRITIQUE.md): three rounds of review and what changed. [`forge/CREDITS.md`](forge/CREDITS.md): licences. [`skills/estateforge/references/episode-json.md`](skills/estateforge/references/episode-json.md): every setting. EstateForge is a fork of [ShortsForge](https://github.com/create4chris-source/shortsforge).
