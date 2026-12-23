---
name: estateforge
description: Make a faceless real estate Short or Reel (YouTube Shorts, Facebook Reels, TikTok) from AI images or photos, with a moving 3D camera, animated graphics, bouncing captions, sound and narration. Five templates, one per niche, plus the classic Noir and Golden Hour looks. Use when the user names a real estate niche, house, price, city or owner and wants a video, or says "EstateForge", "they refused to sell", "same money different city", "the mansion nobody wants", "big man houses", "what your naira gets you", "noir template" or "golden hour template".
---

# EstateForge

The user gives one line: a niche and a topic. You do everything except generate the images.

Example: `What Your Naira Gets You, 50 million naira of land in Lagos`

The repository is at `~/Claude-Skills-Pack/estateforge`. In a cloud session, clone it from GitHub. Run every command from the repository folder. Read `channel/ESTATE_BIBLE.md` before the first episode of a session, and `references/episode-json.md` (next to this file) before you write a plan.

## Pick the template by niche

| Niche | `template` | What only this template has |
|---|---|---|
| They Refused to Sell | `holdout` | Survey tape round the plot, typed documents with a red pen, rubber stamps, a suburb that grows out of the ground |
| Same Money, Different City | `doorway` | A door that swings into the next home, split-flap city board, a turning globe, floor area drawn to scale |
| The Mansion Nobody Wants | `thennow` | A price line that falls, a case file, good years that burn away, torchlight in dark rooms |
| Big Man Houses | `gate` | Gates that open and shut, 52 windows for the weeks of a year, woven cloth bands, lights coming on |
| What Your Naira Gets You | `receipt` | A till receipt that prints the bill, price towers, land drawn to scale with cars parked on it |

`look` changes the light and weather: `day`, `golden`, `noir`, `harmattan`, `clean`. If the user asks for the old Noir or Golden Hour template by name, use `references/classic.md`.

If there is no topic, offer 3 checked ideas and say which one you would make. If there is no niche, choose the one that fits.

## Step 1: plan, then stop for the images

1. Research. Every main claim needs 2 different sites. When sources disagree, that disagreement is often the best angle.
2. Find what is new. Search for existing videos on the story. Write `angle`: one sentence on what this video adds. If you cannot, change the topic.
3. Write 60 to 100 spoken words: a hook of 12 words or fewer, an open question, a second question near the middle, the answer after the halfway point, your own view, and a last line that runs back into the hook. Clean the script with the user's humanizer skill if there is one.
4. Write `examples/v2/<slug>/episode.json` (or any episode folder). Copy the closest demo in `examples/v2/` and change everything: beats, shots, cuts, graphics, `seed`, `look`.
5. `python -m forge guard <folder>`. Fix every BLOCK and FIX, or tell the user why one stays.
6. `python -m forge prompts <folder>`. Give the user the prompts in the chat, in order, with the edits marked. Say where to save the images. **Stop here.**

## Step 2: build without asking again

1. Look at every image at full size. Ask for a new one only if walls bend, writing appears, or a locked pair moved.
2. `python -m forge look <folder>` puts a grid over the images. Read `focus`, `on`, `points` and torch paths off it.
3. `python -m forge voice <folder>`, then `python -m forge stills <folder>`. Open `work/stills.jpg` and look at every frame: covered faces of buildings, type hidden behind things, two graphics on top of each other, captions over graphics, dull stretches. Fix and repeat.
4. Run `guard` again. With the voice made, it also finds stretches where nothing new happens for more than 3.2 seconds.
5. `python -m forge build <folder>`, then `python -m forge qa <folder>`. Open `work/qa.jpg`.
6. Send the video, the cover, a title of 50 characters or fewer, a description with the sources, 3 hashtags, one honest question to pin, and the AI label answer. Say that you cannot hear the voice, and name the words the user should listen for.
7. When the user has published it, run `python -m forge guard <folder> --record`. The next episode is compared with it.

## What keeps people watching

- Frame 0 already shows a 3D price or word and a moving picture. It is also what people see in the feed.
- Something new lands at least every 3 seconds, and it lands on the word being spoken. Use anchors (`"at": "Dubai"`), not guessed seconds.
- Mix the scale: wide, then a detail, then a graphic. Two shots of one photo should differ by at least 25% in zoom.
- Graphics carry a fact. If a graphic only decorates, remove it.
- One hush just before the answer (`"reveal": true, "hush": "start"`).
- 3 or 4 key words a beat at most: numbers and turning points.

## Never

- A progress bar.
- The same script with the names changed. Both platforms refuse this, and `guard` compares each script with the earlier ones.
- Invented prices, quotes, offers or owners' feelings. Write "reported" when it is only reported.
- A real address or a private person as the target. Show the story, and label the pictures as illustrations.
- Engagement bait ("comment yes"), investment promises, or a goodbye at the end.
- A promise that a video will be monetized. Reviewers at YouTube and Meta decide, and they look at the whole channel.
