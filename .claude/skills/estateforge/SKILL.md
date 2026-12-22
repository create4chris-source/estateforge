---
name: estateforge
description: Make a premium faceless real estate Short (YouTube Shorts, Reels, TikTok) from realistic images, in the Noir or Golden Hour template. Use when the user names a real estate niche, house, price, city or owner and wants a video, or says "EstateForge", "noir template", "golden hour template", "they refused to sell", "same money different city", "the mansion nobody wants", "big man houses" or "what your naira gets you".
---

# EstateForge

The user gives one line: a niche, a template and a topic. You do everything except generate the images.

Example: `Golden Hour, The Mansion Nobody Wants, the $500 million house`

If the current folder has `engine/estate.py`, it is the repository. Otherwise the repository is at `~/Claude-Skills-Pack/estateforge` unless the user says otherwise. Read `channel/ESTATE_BIBLE.md` there before you start. Put episodes in `~/Downloads/real estate/<slug>/`. In a cloud session, read "Phone sessions" in `CLAUDE.md` first: files there are temporary and the build needs the laptop.

## Fill the gaps yourself

- **No topic:** offer 3 checked ideas for the niche, and say which one you would make.
- **No template:** choose the one the last episode did not use, and say so.
- **No niche:** choose the niche that fits the topic.
- **No voice:** use the narrator the user chose last. If there is none, use `Narrator - Nicole`.

## Step 1: plan, then stop for the images

1. Research the story. Each main claim needs 2 sources. Cut or soften anything disputed.
2. Write a 14 to 35 second script. The hook line is the strongest fact, not an introduction. The last line runs back into the first.
3. Write 4 to 8 Gemini prompts with the niche recipe below. Save the script, facts and prompts as `PROMPTS.md` in the episode folder.
4. Give the user the prompts in the chat and the folder path. Stop until they say the images are ready.

## Step 2: build without asking again

1. Copy the images to `images/01.jpg`, `02.jpg` and so on. Look at every image. Ask for a new one only if it would spoil the video.
2. Write `episode.py`, starting from `examples/ep01-she-said-no/episode.py`. Look at each photo at full size to place `subject`, `sky`, `road`, `sway`, `sun` and `lamp`.
3. Run `voice`, `prep` and `stills <template>`. Look at the stills and fix covered type, bad masks and cropped letters.
4. Run `build <template>`. Check the frames, the loudness (-14 LUFS) and the speech.
5. Send the video with a title, a description with sources, 3 hashtags, a pinned question, and the "AI use" answer.

## The two templates are separate

One video uses one template from start to finish. Never mix them.

| | Noir | Golden Hour |
|---|---|---|
| World | Night, rain, fog, lightning, headlights, a lit window | Sunset, sunbeams, pollen, lens flare, light leaks |
| 3D type | Gold, slams in | Pearl, rises from behind the roof |
| Captions | Bold capitals that punch | Italic serif that floats up |
| Music | Heartbeat and dark piano | Warm piano and plucked strings |

## Niche recipes

Any niche works in either template.

| Niche | Images | 3D type | Signature moment |
|---|---|---|---|
| **They Refused to Sell** | House on its street; hands or a door; same view while it is being built around; same view finished | The offer, then `NO` | The locked cut: the house stays and the street changes |
| **Same Money, Different City** | One home per city, same front-door framing, with a clear sky above each | The budget, the same size in every city | The price stays still while the house behind it changes |
| **The Mansion Nobody Wants** | Mansion at its best; best room; same room dark and empty; same mansion at night | The asking price, then the sale price | The price falls |
| **Big Man Houses** | Village or estate road; the gate; the mansion; one detail inside | The reported cost, in naira | The gate opens on the mansion |
| **What Your Naira Gets You** | One home per area, same framing, real Nigerian streets | The budget, in naira | The best home comes last |

## Camera and transitions

The transition follows the mood of the line being spoken.

| `link` | When | Noir | Golden Hour |
|---|---|---|---|
| `soft` (default) | Quiet, sad or calm lines | Fog or a passing shadow | Sunlight or a lens melt |
| `fast` | The story speeds up: a big number, a shock. Once or twice in a video | One forward push | One forward push |
| `rise` | Locked pair: something is built or appears | It grows out of the ground in dust | The same, in warm dust |
| `time` | Locked pair: hours or years pass | Slow dissolve through the dark | Slow dissolve through warm light |
| `gate` | Locked pair: closed gates, then open gates | The gates swing open | The same |

- The camera always glides forward, at about 4 percent per second, with `curve="lin"`. Never alternate in and out.
- Allow one pull-back in a video, and only for the reveal (`curve="late"`).
- Two framings of the same photo join as one camera move. Make the second framing tighter than the first.
- Give each shot 1.5 to 3 seconds. Let the voice breathe: 0.45 to 0.7 seconds between lines.
- Key words lift the light. They never jolt the camera.

## Countdowns (top 3, top 5)

Start from `examples/ep03-nigeria-top-3/episode.py`.

- The rank number stands behind each house as 3D type. The price replaces it.
- Give each house three shots: outside with the number, one luxury detail, then outside with the price (`link="fast"`).
- Save the gates for number one. Ask for the open gates first, then an edit with the gates closed.
- Use `to` on a 3D type to swap it for the next one, for example `$700M` to `₦700M`.
- The ranking uses reported prices. Say "reported", and label the images "AI recreation".

## Houses at night in Noir

- `keep` = outlines that are never sky. White houses under a white sky need it.
- `lights` = `windows`, `lamps`, `mirror` (row where water or wet ground starts) and `dim` (darkens pale ground). It switches the house on.
- `lift` below 1 brightens a dark interior.

## Keep them watching

- Frame 0 shows the 3D price or word. Never open on a plain photo.
- Something happens at least every 1.5 seconds: a transition, a key word, a counter, a tag, lightning, headlights or a light sweep on the type. Use events inside the shot, not more cuts.
- Choose 3 to 5 `KEY` words: numbers and turning points only.
- Use at most one counter and two `TAGS`. More looks cheap.
- Finish on a slow `dive` towards a window or a door.

## Never

- A progress bar.
- Cartoon, illustration or drawn graphics in place of a photo.
- Invented prices, quotes or offers.
- Music, photos or footage without a commercial licence.
