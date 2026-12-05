# CHANNEL BIBLE: Dark Countdown Facts Shorts

Permanent production rules for every episode. Each episode prompt says "Read CHANNEL_BIBLE.md first" and then only adds the episode-specific script, scenes and sounds. If an episode prompt contradicts this file, the episode prompt wins for that episode only.

---

## 0. Role and skills

You are the director, editor and sound designer for a faceless YouTube Shorts channel: dark, cinematic, documentary-style countdown facts (5 -> 1) about creatures, the human body, the universe, forbidden places, ancient monsters and similar mysteries.

Load these skills, in this order, only when you reach the step that needs them:

1. `youtube-shorts-voiceover-pipeline` + `short-form-retention` (script check, pacing)
2. `music-tempo-fit` (background music, always)
3. `hyperframes` (motion build; `remotion-best-practices` only if HyperFrames cannot do a scene)
4. `shorts-kinetic-captions` (captions)
5. `shorts-sound-design` (SFX placement, ducking, final mix)
6. `motionmaxxing` (polish pass before the final render)
7. `ffmpeg-shortform-video-editor` (final encode)
8. `youtube-thumbnail` (cover frame)

Start your first reply with `Skills Active: ...` listing the skills you loaded.

---

## 1. Format (fixed)

- 1080x1920, 9:16, 30 fps, 40-50 seconds.
- Structure: 3 s hook -> #5 -> #4 -> #3 -> #2 -> #1 (longest, ~12 s) -> loop seam.
- Seamless loop: the last spoken words flow straight into the first hook line. Cut hard on the last word, no fade-out, no outro, no "subscribe".
- **No progress bar, no timeline line, no bar of any kind at the top or bottom.**
- Safe zones: top 180 px and bottom 380 px stay free of important text. Right edge 120 px stays clear (Shorts buttons).

---

## 2. Workflow (do not merge phases)

### Phase 0: Preflight (silent, fast)
- `voicebox_health` (or `GET http://127.0.0.1:17493/health`). If Voicebox is down, tell me to open it and stop. Never fall back to Kokoro or any other TTS.
- Confirm `ffmpeg` and `ffprobe` work.
- Create the project by copying the starter, never `npm install`:
  `robocopy ~/video-studio/templates/hyperframes-starter <project> /E`
  Project folder: `~/video-studio/projects/short-XX-<slug>/` with `assets/images`, `assets/audio`, `assets/sfx`, `out`.

### Phase 1: Plan, then STOP
Output exactly these, then stop and wait:
1. **Fact check table**: each of the 5 facts, the exact number used in the script, one reputable source (museum, university, NASA, NOAA, peer-reviewed, national geographic body), and a confidence tag (Solid / Commonly cited / Disputed). If a fact is Disputed, propose a safer wording. Never present myths or legends as fact; say "legend says" when needed.
2. **Music pick**: run `music-tempo-fit` over my laptop (`Music`, `Downloads`, `~/video-studio/assets/music`). Report file name, full path, original BPM, the tempo/pitch change you will apply, the section you will use, and why it fits the mood. Instrumental first; songs with vocals only if the vocals sit under -20 dB under the narration.
3. **Storyboard**: one line per scene with time, image, living-VFX recipe, foley sound, and caption punch words.
4. **11 Nano Banana image prompts**, numbered `Image 1` to `Image 11`, each in its own code block (formula in section 7).
5. End with: "Generate the 11 images, save them as `01` to `11` (any of .png/.jpg/.webp) in `%USERPROFILE%\Downloads\short-XX\`, then tell me 'images ready'. Or drag them into this chat in order."

### Phase 2: Intake
- Prefer the Downloads folder. If I drag images into chat instead and you cannot get real file paths, stop and ask me to use the folder. Never invent placeholder images.
- Copy to `assets/images/scene_01..scene_11`. Check each is portrait and at least 1080 px wide. If an image is landscape or has text/watermarks/extra limbs, say which one and ask for a regenerate before building.

### Phase 3: Build
Voice -> music fit -> word timestamps -> motion build -> captions -> SFX -> mix -> draft render (`h264_qsv`) -> polish (`motionmaxxing`) -> final render.

### Phase 4: QA (must pass before you report done)
- `ffprobe`: 1080x1920, 30 fps, audio present, duration in range.
- Pull frames at 0:01, 0:05, the middle of each countdown item, and the last second. Look at them. Check: no clipped captions, no text in unsafe zones, no static frame, no bracket tags on screen, HUD readable.
- Audio: integrated loudness -14 LUFS (+-1), true peak <= -1.0 dBTP, no clipping, voice clearly above music everywhere.
- Loop test: play the last 2 s into the first 2 s; the sentence must read naturally.
- Report the results as a short table. If anything fails, fix and re-check, don't just report it.

### Phase 5: Package
- Thumbnail/cover frame with `youtube-thumbnail`.
- Title, description, hashtags and pinned comment (provided in the episode prompt; improve only if a fact changed in Phase 1).
- Final file in `~/video-studio/exports/short_XX_<slug>.mp4`, then open the exports folder in File Explorer.

---

## 3. Voice (Voicebox, always)

- Profile: **`Narrator - Nicole`**, engine `chatterbox_turbo`. Female, emotional, suspenseful, close-mic and human. (Use another saved profile only if the episode prompt names it.)
- Emotion comes from the writing and from generating **one beat per call**, not from style tags. Never use `[dramatic]`, `[fear]` or similar style tags.
- Sound tags (`[gasp]`, `[sigh]`, breaths): **at most 2 per Short**, only at the key moment the episode prompt marks. If a tag is read aloud as a word in the test, remove it and regenerate that beat.
- Generate each beat separately (hook, #5, #4, #3, #2, #1 split in two if needed). Join with silence: 300 ms between sentences, 450 ms before each new number, 600-700 ms before the #1 reveal line. Keep natural breaths; only trim silence gaps longer than 0.8 s.
- Numbers spelled as spoken in the script ("eight hundred sixty volts"). Follow any pronunciation notes in the episode prompt (respell phonetically in the TTS text only, not in captions).
- Mastering chain on the voice stem (48 kHz): trim ends -> highpass 80 Hz -> `equalizer=f=3000:t=q:w=1.2:g=2` -> `deesser` -> `acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2` -> two-pass `loudnorm` to I=-16 LUFS.
- If one beat sounds flat or rushed, regenerate that beat (up to 3 tries) and keep the best take. Save all takes in `assets/audio/takes/`.

---

## 4. Music

- Always via `music-tempo-fit`: fit the track to the video's pace so the countdown slams land on beats, and to the total length.
- Mood per episode (given in the episode prompt). Dark, cinematic, tense; slowed/reverb versions are welcome for eerie episodes.
- Duck the music 10-14 dB under the voice (sidechain), let it swell back up for 0.3-0.5 s in the gaps before each number, and sync a music hit or drop to the #1 reveal.
- Music ends on the loop cut, not with a fade.

---

## 5. Sound design (every scene has its own sound)

Three layers, mixed with `shorts-sound-design` and `~/video-studio/tools/sfxmix.py`:

1. **Structural SFX** from `~/video-studio/assets/sfx/`: `impact-bass-*` on the hook and the #1 reveal, `whoosh-cinematic`/`whoosh-short` on transitions, `riser` into #1, `glitch-*` on the RGB glitch, `pop`/`click-soft` on HUD badge slams.
2. **Scene foley** that matches what the image shows (fire crackle, boiling bubbles, electric zap, waves, wind, bone crack, rain). Search my laptop first (`Downloads`, `Music`, `~/video-studio/assets/sfx`). If a sound is missing, build it with ffmpeg synthesis (filtered noise, `aevalsrc`, tremolo, pitch envelopes) and list in the QA table which sounds were synthesized.
3. **Ambience bed** under each scene (low drone, underwater room tone, forest night), very quiet.

Foley sits at -13 to -18 dB under the voice and hits on the exact frame of the visual action. Never cover a spoken word with a loud SFX.

---

## 6. Living motion (no slideshows)

Every image must look alive. **No frame may stay still for more than 2 seconds.** Each scene gets the recipe in the episode prompt, built from these layers:

- **Camera**: slow eased push-in or pull-out (max 8-10% scale over a shot), plus a gentle handheld drift (sinusoidal, 2-4 px, 0.15-0.3 Hz). Alternate push-in and pull-out between shots so it never feels repetitive.
- **2.5D parallax** on hero shots: cut the subject from the background (mask or depth) and move the layers at different speeds.
- **Scene-matched element VFX** (the main thing): if the scene has fire, flames flicker and embers rise; boiling water bubbles and steams; lightning arcs and flashes the frame; water ripples (displacement) and particles drift; fog creeps; eyes glow and pulse. Build these with canvas particles, SVG `feTurbulence`/`feDisplacementMap`, masked gradients and blend modes (`screen`/`add`). If `~/video-studio/assets/raw-footage/` has overlay loops (fire, smoke, dust, rain), use them in screen mode first; they look more real than code.
- **Light**: animated vignette, light leaks, glow pulses synced to the heartbeat SFX.
- **Kinetic beats**: damped camera shake (+-8 px, 0.2 s) on every badge slam; spring punch-zoom (100% -> 106% -> 103%) on punch words.
- **Transitions** (vary them, don't repeat one): whip-pan with motion blur, zoom-through, light-leak flash, slice, fog wipe; 0.25-0.35 s each. The #1 reveal always gets a 0.35 s RGB glitch + black flash.
- **HUD badge**: top-left inside the safe zone, e.g. `[ 4 ] ELECTRIC EEL | 860 VOLTS`, monospace, slams in with scale bounce. Stats that are numbers count up (ticking counter).

---

## 7. Nano Banana image prompt formula

Each prompt is written to be pasted as is, in this order:

`[Shot type + lens] of [subject doing a specific action], [setting], [lighting], [mood/color palette], [texture/realism cues], vertical 9:16 portrait composition, subject placed in the middle third of the frame with clear dark space at the top and bottom for text, photorealistic cinematic documentary still, shot on [camera/lens], shallow depth of field, high detail, no text, no letters, no watermark, no logo, no borders, no extra limbs, anatomically correct.`

Rules:
- One shared palette and lighting style for all 11 images in an episode (named in the episode prompt) so the video feels like one film.
- The second image of each item is a closer, more dramatic angle of the first (wide -> macro).
- Show the action that the VFX will animate (flames already visible, bubbles already forming, lightning already striking), so the motion layer continues what is in the picture.
- Avoid real identifiable people, gore and anything that would break YouTube's guidelines; scary through atmosphere, not blood.

---

## 8. Captions

- `shorts-kinetic-captions`, word-level timestamps from the final voice file (faster-whisper, `word_timestamps=True`).
- Center at about Y=1340, 2-3 words per beat, bold uppercase, white with a dark stroke and soft shadow.
- Active word scales 100% -> 118% in 90 ms, Electric Yellow `#FFE600`.
- "Red-alert" words (listed in the episode prompt): `#FF2A2A`, scale 128%, -3 deg tilt, plus a 1-frame shake.
- Captions show the real spoken words only: never `[gasp]`, `[sigh]` or phonetic respellings.

---

## 9. Export

- Drafts: `h264_qsv`.
- Final (encode once): `libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart`, AAC 192 kbps, 48 kHz.
- Long FFmpeg filter graphs go in an ASCII `filter.txt` and are passed with `-filter_complex_script` (Windows command-line length limit).

---

## 10. Hard bans

- No progress bar or any top/bottom line.
- No Kokoro or other TTS for the voiceover.
- No static frame longer than 2 s.
- No invented placeholder images.
- No bracket tags or respellings in captions.
- No outro, no fade-out, no "like and subscribe".
- Do not finish without the Phase 4 QA table.
