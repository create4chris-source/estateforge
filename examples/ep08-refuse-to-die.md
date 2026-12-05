# Episode 8: 5 Animals That Refuse to Die

## Copy-paste prompt for Claude Code

```text
You are directing and building a production-grade 9:16 YouTube Short (1080x1920, 30fps, target 44-48 seconds) for my dark countdown-facts channel. Episode: short-08-refuse-to-die.

FIRST: read <path-to-shortsforge>\channel\CHANNEL_BIBLE.md and follow it exactly. Everything below is specific to this episode and wins over the bible where they differ.

### STRICT PRODUCTION RULES (DO NOT VIOLATE)
1. NO PROGRESS BAR: no progress bar, timeline line or bar of any kind at the top or bottom.
2. VOICE LOCK: Voicebox profile "Narrator - Nicole", engine chatterbox_turbo, via the Voicebox MCP (or REST at http://127.0.0.1:17493). Run voicebox_health first; if it is down, tell me to open Voicebox and STOP. Never use Kokoro or any other TTS.
3. EVERY SCENE ALIVE: no frame stays still for more than 2 seconds. Every image gets camera motion PLUS an element VFX that continues what the picture shows (gills sway, ice spreads, snow falls, Earth turns, ice cracks) PLUS a matching foley sound synced to the visible action.
4. MUSIC FROM MY LAPTOP: use the music-tempo-fit skill to scan Music, Downloads and ~/video-studio/assets/music, pick the best dark, mysterious, cinematic instrumental (eerie wonder, not horror), and fit its tempo to this edit (~70-85 BPM feel, slowed/reverb welcome). Report the track before building.
5. TWO-PHASE WORKFLOW: Phase 1 = plan and STOP. Phase 2 = build only after I say "images ready".

---

## PHASE 1 (EXECUTE NOW, THEN STOP)
1. Preflight: voicebox_health, ffmpeg/ffprobe check. Do not create the project yet.
2. Fact-check table for the 5 facts below: number used, one reputable source, confidence (Solid / Commonly cited / Disputed). If anything is weaker than I claim, propose a safer line.
3. Music pick: file name, full path, original BPM, the tempo change you will apply, the section you will use, why it fits.
4. Write 11 ultra-detailed, copy-paste-ready Nano Banana prompts, numbered Image 1 to Image 11, each in its own code block, using the bible's formula. Shared look for all 11: deep teal-black shadows, cold blue light for ice and water, soft bioluminescent pink/cyan accents, one hard light source per image, thin haze, photoreal macro nature-documentary grade (BBC Planet Earth style). Every prompt: 9:16 vertical, subject in the middle third, dark empty space top and bottom for text, no text, no watermark, no people, no gore.
5. End with: "Generate the 11 images, save them as 01 to 11 in %USERPROFILE%\Downloads\short-08\, then tell me 'images ready'."

## PHASE 2 (ONLY AFTER I SAY "images ready")

### 1. PROJECT AND IMAGES
- Copy ~/video-studio/templates/hyperframes-starter to ~/video-studio/projects/short-08-refuse-to-die/ with robocopy /E (no npm install). Subfolders: assets/images, assets/audio, assets/sfx, out.
- Copy my images to assets/images/scene_01 .. scene_11. Check each is portrait and at least 1080 px wide; flag any with text, watermarks, extra limbs or artifacts before building.

### 2. EMOTIONAL VOICEOVER (Narrator - Nicole), ONE VOICEBOX CALL PER BEAT
Delivery notes in brackets are for you, not for the TTS. Emotion comes from the writing and per-beat generation. Only ONE sound tag in the whole Short: the [gasp] in #1a. If Nicole reads "gasp" aloud, remove it and regenerate that beat.
Pronunciation (TTS text only, never in captions): axolotl = "AK-suh-lot-ul", tardigrade = "TAR-dih-grayd".

- HOOK (hushed, intrigued, close to the mic):
  "These five animals simply refuse to die."
- #5 (curious, a little amazed):
  "Number five: the axolotl. Cut off its leg, and it grows a brand new one... it can even rebuild parts of its heart and brain."
- #4 (eerie, slow):
  "Number four: the African lungfish. When its lake dries up, it seals itself inside the mud... and waits for years without a single drop of water."
- #3 (cold, almost whispered on "stops"):
  "Number three: the wood frog. Every winter, it freezes solid. Its heart stops beating... then in spring, it thaws out and hops away."
- #2 (deep awe):
  "Number two: the Greenland shark. Some of them swimming right now could be four hundred years old... older than the United States."
- #1a (650 ms silence before; drop in pitch, disbelief):
  "And number one... [gasp] the tardigrade. Scientists sent it into space, with no suit and no air."
- #1b (slow build to a chilling finish; cut hard on the last word):
  "It survived... and one sample frozen for thirty years woke up and came back to life, proving"

LOOP: "...came back to life, proving" -> "These five animals simply refuse to die."
Joins: 300 ms between sentences, 450 ms before each new number, 650 ms before #1a. Keep breaths. Master the voice stem per the bible (-16 LUFS).

### 3. THREE-LAYER AUDIO MIX
- Layer 1, voice: Nicole, mastered, always on top.
- Layer 2, scene foley (-13 to -18 dB under voice, frame-synced to the visual action): listed per scene below. Search my laptop and ~/video-studio/assets/sfx first; synthesize with ffmpeg only what is missing and list what you synthesized.
- Layer 3, music: the approved laptop track, tempo-fitted, ducked 10-14 dB under the voice, swelling in the gaps before each number. Music hit/drop lands on the #1 reveal. Final mix -14 LUFS, true peak -1.0 dBTP.
- Structural SFX from ~/video-studio/assets/sfx: impact-bass-1 at 0:00, whoosh-cinematic + pop on each badge slam (5,4,3,2), riser into #1, glitch-2 + impact-bass-2 on the #1 reveal, sparkle on "came back to life".

### 4. SCENE BLUEPRINT: LIVING VFX + MATCHED FOLEY
Sync every cut to Nicole's word-level timestamps.

- HOOK (0:00-0:03):
  - 3 rapid 1.0s punch-zoom flashes: scene_06 (frozen frog) -> scene_08 (ancient shark eye) -> scene_10 (tardigrade in space), dark vignette, white flash on each cut.
  - Title slam in the upper safe zone: 5 ANIMALS THAT WON'T DIE
  - Foley: ice crack -> deep underwater groan -> space static, stacked on the sub-bass boom.

- #5 AXOLOTL (~7s). HUD badge: [ 5 ] AXOLOTL | REGROWS LIMBS
  - Image 1 / scene_01 (~3.5s): pale pink axolotl hovering above a dark lake bed, feathery gills spread wide and glowing softly, cold light from above.
    - Living VFX: feathery gills sway in a slow loop (mesh/displacement), drifting particles, caustic light ripples, slow push-in.
    - Foley: soft underwater room tone + small bubble release.
  - Image 2 / scene_02 (~3.5s): macro of the axolotl's front leg regrowing, the new limb formed from glowing cyan cells, dark background.
    - Living VFX: a glowing regeneration wave sweeps from shoulder to toes (masked gradient), cells shimmer, small punch-zoom on "brand new one".
    - Foley: soft rising magical shimmer + gentle organic squelch.

- #4 AFRICAN LUNGFISH (~7.5s). Transition: dust wipe. HUD: [ 4 ] LUNGFISH | YEARS WITHOUT WATER
  - Image 3 / scene_03 (~3.5s): wide shot of a cracked, dried African lakebed under a harsh orange sun, heat haze, one faint fish-shaped mound in the mud.
    - Living VFX: heat-shimmer displacement, dust blowing across the frame, cracks slowly spreading in the mud, slow push-in to the mound.
    - Foley: dry hot wind + crackling earth.
  - Image 4 / scene_04 (~4s): underground cross-section of dry mud showing the lungfish curled inside a glossy mucus cocoon, a thin breathing tube to the surface.
    - Living VFX: the cocoon slowly pulses like breathing, tiny dirt grains falling, warm-to-cold light shift.
    - Foley: muffled slow breathing + very slow heartbeat, earth settling.

- #3 WOOD FROG (~7.5s). Transition: frost flash. HUD: [ 3 ] WOOD FROG | FROZEN SOLID
  - Image 5 / scene_05 (~3.5s): small brown wood frog on a frozen forest floor at night, frost on dead leaves, snow falling, blue moonlight.
    - Living VFX: snowfall particles, frost creeping over the frog from the edges, breath of cold mist, slow push-in.
    - Foley: snowy night wind + crunching frost.
  - Image 6 / scene_06 (~4s): macro of the same frog frozen solid inside clear ice, ice crystals over its skin, a faint red glow where the heart is.
    - Living VFX: ice crystals grow across the frame; the heart glow pulses with the heartbeat, slows, then stops on "stops beating"; on "thaws out" the ice melts with drips and the frame warms.
    - Foley: heartbeat that slows and stops (synced to the glow), then ice crack + drips.

- #2 GREENLAND SHARK (~7.5s). Transition: slow-down zoom-through into dark water. HUD: [ 2 ] GREENLAND SHARK | ~400 YEARS (counter ticks 0 -> 400)
  - Image 7 / scene_07 (~3.5s): huge grey Greenland shark gliding slowly through dark Arctic water under sea ice, scarred skin, marine snow.
    - Living VFX: very slow drift with the shark (parallax), marine snow falling, light beams through cracks in the ice.
    - Foley: deep underwater drone + distant ice groan.
  - Image 8 / scene_08 (~4s): extreme close-up of the shark's ancient pale eye with a small parasite attached, deeply wrinkled skin.
    - Living VFX: slow push-in on the eye, a light glint moving across it, subtle pupil shimmer.
    - Foley: low ancient rumble + slow heartbeat.

- #1 TARDIGRADE (FINAL REVEAL, ~14s). 0.35s RGB glitch + black flash + crimson HUD: [ 1 ] TARDIGRADE | SURVIVED SPACE (changes to 30 YEARS FROZEN on "thirty years")
  - Image 9 / scene_09 (~4s): microscopic macro of a chubby translucent tardigrade climbing a green moss leaf, droplets of water, soft rim light.
    - Living VFX: rack-focus pull (blur to sharp), tiny legs twitch (warp), droplets shimmer.
    - Foley: microscopic wet ambience + tiny clicks.
  - Image 10 / scene_10 (~5s): the tardigrade floating in black space with Earth glowing below and a thin sunrise line on the horizon.
    - Living VFX: slow drift and rotation, stars twinkle, Earth turns slightly, lens flare on "no air".
    - Foley: near silence + low space hum + soft radio static.
  - Image 11 / scene_11 (~5s): the tardigrade inside a cracked block of ice, ice melting, the creature starting to move.
    - Living VFX: cracks spread across the ice, melt drips, cold light turns warm, legs start moving on "woke up", a soft glow pulse on "back to life".
    - Foley: ice cracking + drips + one heartbeat that starts again, sparkle, then a hard cut on "proving" into the loop.

### 5. CAPTIONS AND FINAL QA
- shorts-kinetic-captions, word timestamps from the final voice file (faster-whisper).
- Center at Y=1340, 2-3 words per beat, bold uppercase, white with dark stroke. Active word 100% -> 118% in 90 ms, #FFE600.
- Red-alert words (#FF2A2A, 128%, -3 deg tilt, 1-frame shake): DIE, HEART, BRAIN, YEARS, FREEZES, STOPS, FOUR HUNDRED, SPACE, THIRTY YEARS, LIFE.
- Captions show real words only: never [gasp] or phonetic respellings.
- Draft render with h264_qsv, run motionmaxxing, then final: libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart.
- Output: ~/video-studio/exports/short_08_refuse_to_die.mp4. Thumbnail with youtube-thumbnail.
- QA table before reporting done: 1080x1920, 30fps, 44-48s, -14 LUFS / -1 dBTP, frames checked at 0:01, 0:06, 0:13, 0:20, 0:27, 0:36, 0:45 (no clipped text, nothing in unsafe zones, no still frames), loop test passes.

START PHASE 1 NOW AND STOP AFTER THE FACT TABLE, THE CHOSEN MUSIC TRACK AND THE 11 NANO BANANA PROMPTS.
```
