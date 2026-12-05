# Episode prompt template

This is the shape of every prompt I (the content planner) give you. You paste the filled-in block into a fresh Claude Code session. All permanent rules live in CHANNEL_BIBLE.md, so this stays short and nothing drifts between episodes.

---

```text
Read <path-to-shortsforge>\channel\CHANNEL_BIBLE.md first and follow it exactly. Then build this episode. Start with Phase 0 and Phase 1, and STOP after Phase 1.

EPISODE: short-XX-<slug>
TITLE CONCEPT: <5 ... >
LENGTH: 44-48 s
VOICE: Narrator - Nicole
MUSIC MOOD: <e.g. slow dark orchestral pulse, deep-sea drone, tense primal drums>, around <BPM range> after fitting
LOOK (all 11 images): <shared palette + lighting, e.g. "cold teal-black water, single hard top light, bioluminescent accents">
IMAGE FOLDER: %USERPROFILE%\Downloads\short-XX\

SCRIPT (one Voicebox call per beat; delivery note in brackets is for you, not for the TTS):
HOOK  (hushed, urgent): "<line>"
#5    (<delivery>): "<line>"
#4    (<delivery>): "<line>"
#3    (<delivery>): "<line>"
#2    (<delivery>): "<line>"
#1a   (<delivery>, 650 ms pause before): "<line>"
#1b   (<delivery>, ends mid-sentence into the loop): "<line ending in ...the loop word>"
Sound tags allowed: <max 2, e.g. [gasp] before "the hairy frog" only>
Pronunciation (TTS text only): <word = respelling>
LOOP: "...<last words>" -> "<first words of hook>"

SCENES (time | image | living VFX | foley | HUD badge):
HOOK 0:00-0:03 | flashes of scene_0A, 0B, 0C | punch-zoom flashes + vignette | <sfx> | title slam "<TEXT>"
#5   ... | scene_01 | <camera + element VFX> | <foley> | [ 5 ] <NAME> | <STAT>
     ... | scene_02 | ...
#4   ... | transition: <type> | scene_03 ... | scene_04 ...
#3   ...
#2   ...
#1   ... | 0.35 s RGB glitch + black flash | scene_09, 10, 11 ...

RED-ALERT CAPTION WORDS: <WORD>, <WORD>, ...

NANO BANANA SUBJECTS (you write the full prompts with the bible's formula):
Image 1: <subject + action>
...
Image 11: <subject + action>

PACKAGING:
Title: <= 50 chars
Description (first 125 chars):
Hashtags:
Pinned comment:
Thumbnail idea:
```
