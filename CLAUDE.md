# EstateForge

A template for faceless luxury real estate Shorts. The `estateforge` skill has the workflow and `channel/ESTATE_BIBLE.md` the permanent rules. Read both before working on an episode.

## Phone sessions

The owner often works from a phone. Those sessions run in the cloud, without the laptop: no Voicebox, no sound effects folder, no Bodoni MT, and files disappear when the session ends.

| Works from a phone | Needs the laptop |
|---|---|
| Story research, facts, script, image prompts | `voice` (Voicebox) and `prep`, which uses its audio |
| Writing `episode.py` | `build`, which needs the voice and the sound effects |
| Changes to the engine code | Final check with the real fonts and sound |

- In a cloud session, do the skill's Step 1, then stop. Save the episode in `episodes/<slug>/` on a branch and push it, so the laptop can pick it up.
- Put each image prompt in its own code block, so it is easy to copy on a phone.
- Keep replies short. Never ask the owner to run a terminal command from the phone.

## Commands

`python engine/estate.py <episode-folder> voice`, then `prep`, `stills <noir|golden>` and `build <noir|golden>`

## Rules

- Realistic images only. No drawings and no progress bar.
- One template per video. Never mix Noir and Golden Hour.
- Never invent a price, quote or offer. Say "reported" when that is what the source supports.
- There are no automated tests. After changing the engine, say what you ran and what you could not check.
