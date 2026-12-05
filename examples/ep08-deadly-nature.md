# Episode 8: 5 Places Where Nature Is Trying to Kill You

## Copy-paste prompt for Claude Code

```text
You are directing and building a production-grade 9:16 YouTube Short (1080x1920, 30fps, target 44-48 seconds) for my dark countdown-facts channel. Episode: short-08-deadly-nature.

FIRST: read <path-to-shortsforge>\channel\CHANNEL_BIBLE.md and follow it exactly. Everything below is specific to this episode and wins over the bible where they differ.

### STRICT PRODUCTION RULES (DO NOT VIOLATE)
1. NO PROGRESS BAR: no progress bar, timeline line or bar of any kind at the top or bottom.
2. VOICE LOCK: Voicebox profile "Narrator - Nicole", engine chatterbox_turbo, via the Voicebox MCP (or REST at http://127.0.0.1:17493). Run voicebox_health first; if it is down, tell me to open Voicebox and STOP. Never use Kokoro or any other TTS.
3. EVERY SCENE ALIVE: no frame stays still for more than 2 seconds. Every image gets camera motion PLUS an element VFX that continues what the picture shows (ice spreads, lightning flashes, flames roar, water boils, gas creeps) PLUS a matching foley sound synced to the visible action.
4. MUSIC FROM MY LAPTOP: use the music-tempo-fit skill to scan Music, Downloads and ~/video-studio/assets/music, pick the best dark, tense, cinematic instrumental, and fit its tempo to this edit (~70-85 BPM feel, slowed/reverb welcome). Report the track before building.
5. TWO-PHASE WORKFLOW: Phase 1 = plan and STOP. Phase 2 = build only after I say "images ready".

---

## PHASE 1 (EXECUTE NOW, THEN STOP)
1. Preflight: voicebox_health, ffmpeg/ffprobe check. Do not create the project yet.
2. Fact-check table for the 5 facts below: number used, one reputable source, confidence (Solid / Commonly cited / Disputed). If anything is weaker than I claim, propose a safer line.
3. Music pick: file name, full path, original BPM, the tempo change you will apply, the section you will use, why it fits.
4. Write 11 ultra-detailed, copy-paste-ready Nano Banana prompts, numbered Image 1 to Image 11, each in its own code block, using the bible's formula. Shared look for all 11: near-black shadows, cold teal-blue for ice and water, hot amber-orange for fire and lightning, one hard light source per image, thin atmospheric haze, photoreal nature-documentary grade. Every prompt: 9:16 vertical, subject in the middle third, dark empty space top and bottom for text, no text, no watermark, no people's faces, no gore.
5. End with: "Generate the 11 images, save them as 01 to 11 in %USERPROFILE%\Downloads\short-08\, then tell me 'images ready'."

## PHASE 2 (ONLY AFTER I SAY "images ready")

### 1. PROJECT AND IMAGES
- Copy ~/video-studio/templates/hyperframes-starter to ~/video-studio/projects/short-08-deadly-nature/ with robocopy /E (no npm install). Subfolders: assets/images, assets/audio, assets/sfx, out.
- Copy my images to assets/images/scene_01 .. scene_11. Check each is portrait and at least 1080 px wide; flag any with text, watermarks or artifacts before building.

### 2. EMOTIONAL VOICEOVER (Narrator - Nicole), ONE VOICEBOX CALL PER BEAT
Delivery notes in brackets are for you, not for the TTS. Emotion comes from the writing and per-beat generation. Only ONE sound tag in the whole Short: the [gasp] in #1a. If Nicole reads "gasp" aloud, remove it and regenerate that beat.
Pronunciation (TTS text only, never in captions): brinicle = "BRIN-ih-kul", Maracaibo = "mah-rah-KYE-boh", Nyos = "NEE-ohss".

- HOOK (hushed, urgent, close to the mic):
  "Nature built five places that are trying to kill you."
- #5 (cold, curious, slow):
  "Number five: the brinicle. Under Antarctic ice, a finger of freezing brine crawls down to the seabed... and freezes every starfish it touches."
- #4 (rising energy, awe):
  "Number four: Lake Maracaibo, Venezuela. Lightning strikes here up to two hundred sixty nights a year... sometimes twenty-eight flashes a minute."
- #3 (low, ominous):
  "Number three: the Door to Hell. A gas crater in Turkmenistan that has been burning for more than fifty years."
- #2 (tense warning, sharper):
  "Number two: Peru's Boiling River. The water gets so hot... that animals who fall in are cooked alive."
- #1a (650 ms silence before; drop in pitch, dread):
  "And number one... [gasp] Lake Nyos, Cameroon. One night in 1986, it released a silent cloud of carbon dioxide."
- #1b (slow, almost a whisper, chilling; cut hard on the last word):
  "The gas rolled down into the villages... and by morning, more than seventeen hundred people were gone, proving"

LOOP: "...were gone, proving" -> "Nature built five places that are trying to kill you."
Joins: 300 ms between sentences, 450 ms before each new number, 650 ms before #1a. Keep breaths. Master the voice stem per the bible (-16 LUFS).

### 3. THREE-LAYER AUDIO MIX
- Layer 1, voice: Nicole, mastered, always on top.
- Layer 2, scene foley (-13 to -18 dB under voice, frame-synced to the visual action): listed per scene below. Search my laptop and ~/video-studio/assets/sfx first; synthesize with ffmpeg only what is missing and list what you synthesized.
- Layer 3, music: the approved laptop track, tempo-fitted, ducked 10-14 dB under the voice, swelling in the gaps before each number. Music hit/drop lands on the #1 reveal. Final mix -14 LUFS, true peak -1.0 dBTP.
- Structural SFX from ~/video-studio/assets/sfx: impact-bass-1 at 0:00, whoosh-cinematic + pop on each badge slam (5,4,3,2), riser into #1, glitch-2 + impact-bass-2 on the #1 reveal.

### 4. SCENE BLUEPRINT: LIVING VFX + MATCHED FOLEY
Sync every cut to Nicole's word-level timestamps.

- HOOK (0:00-0:03):
  - 3 rapid 1.0s punch-zoom flashes: scene_04 (lightning) -> scene_06 (fire) -> scene_10 (creeping gas), dark vignette, white flash on each cut.
  - Title slam in the upper safe zone: 5 PLACES THAT KILL
  - Foley: thunder crack -> fire roar -> low gas hiss, stacked on the sub-bass boom.

- #5 BRINICLE (~7s). HUD badge: [ 5 ] BRINICLE | ANTARCTICA
  - Image 1 / scene_01 (~3.5s): wide underwater shot beneath thick Antarctic sea ice, a glowing white hollow icicle of brine reaching down toward a dark seabed, faint blue light filtering through the ice above.
    - Living VFX: slow tilt-down following the brinicle, the icicle visibly grows downward (masked extend), drifting ice particles, caustic light ripples from the ice ceiling.
    - Foley: deep underwater room tone + slow ice creak.
  - Image 2 / scene_02 (~3.5s): macro of the seabed as a web of white ice spreads over orange starfish and spiky sea urchins, frost crystals forming.
    - Living VFX: frost spreading across the frame from the top edge (noise-mask reveal), crystals sparkle, starfish slowly whitening, gentle drift.
    - Foley: crisp crystalline freezing crackle synced to the frost edge + muffled ice tick.

- #4 CATATUMBO LIGHTNING (~7s). Transition: white lightning flash. HUD: [ 4 ] CATATUMBO | 260 NIGHTS/YEAR (number ticks up)
  - Image 3 / scene_03 (~3.5s): wide night shot of Lake Maracaibo with wooden stilt houses on the water, the sky packed with purple-white lightning, reflections on black water.
    - Living VFX: random full-frame lightning flashes (brightness pops), bolt overlays flickering in the clouds, rain streaks, rippling reflections.
    - Foley: rolling distant thunder + steady rain on water.
  - Image 4 / scene_04 (~3.5s): close dramatic view of several lightning bolts striking the lake at once, water lit up violet.
    - Living VFX: 3 strikes synced to "twenty-eight flashes a minute", each with a camera shake and a white flash, electric glow on the water.
    - Foley: sharp close thunder cracks + electric sizzle, one per strike.

- #3 DOOR TO HELL (~7s). Transition: zoom-through into the fire. HUD: [ 3 ] DOOR TO HELL | 50+ YEARS BURNING
  - Image 5 / scene_05 (~3.5s): night aerial of the Darvaza gas crater, a huge glowing orange pit in the black Karakum desert, smoke drifting.
    - Living VFX: slow drone orbit (1-2 degree rotation + push-in), glow pulses like breathing, smoke drifting across.
    - Foley: deep fire roar + desert wind.
  - Image 6 / scene_06 (~3.5s): close low angle at the crater rim, hundreds of flames roaring from the rock walls, glowing embers.
    - Living VFX: heat-haze displacement over the whole frame, flame flicker overlay, embers rising toward the camera, warm light flicker.
    - Foley: close crackling roar + gas hiss.

- #2 BOILING RIVER (~7s). Transition: steam wipe. HUD: [ 2 ] BOILING RIVER | UP TO 93°C (ticks up)
  - Image 7 / scene_07 (~3.5s): wide dawn shot of a steaming turquoise river cutting through dense Amazon jungle, thick white steam rising off the water.
    - Living VFX: steam clouds rising and rolling, water flow displacement, light rays through the steam, slow push-in.
    - Foley: rushing river + soft steam hiss + faint jungle birds.
  - Image 8 / scene_08 (~3.5s): macro of the river surface at a full rolling boil over dark stones, bubbles bursting, steam jets.
    - Living VFX: animated boiling bubbles popping across the surface, sudden steam bursts synced to "cooked alive", heat shimmer, punch-zoom on "cooked".
    - Foley: loud rolling boil + bubble pops + sizzle.

- #1 LAKE NYOS (FINAL REVEAL, ~15s). 0.35s RGB glitch + black flash + crimson HUD: [ 1 ] LAKE NYOS | 1986 (then a counter ticking to 1,746 on "seventeen hundred")
  - Image 9 / scene_09 (~4.5s): calm crater lake at twilight surrounded by green hills, perfectly still water, eerie silence, faint mist.
    - Living VFX: very slow push-in, barely moving water shimmer, mist breathing; everything almost too still (the contrast is the scare).
    - Foley: near silence, faint insects that suddenly cut out on "silent cloud", then a low heartbeat.
  - Image 10 / scene_10 (~5s): night view down a valley as a pale, low, ground-hugging mist flows toward a small village of houses with warm lit windows.
    - Living VFX: the low gas layer animates and flows toward the village, windows flicker off one by one, slow ominous push-in.
    - Foley: low wind whoosh + soft gas hiss + heartbeat slowing.
  - Image 11 / scene_11 (~5s): the same village at cold grey dawn, empty, doors open, abandoned buckets on the path, the lake in the distance tinted rust-red.
    - Living VFX: slow pull-out, cold light leak, drifting dust motes, the red lake tint slowly deepens. Hold no longer than 2s without motion.
    - Foley: thin wind + one deep bass hit under "gone", then a hard cut on "proving" into the loop.

### 5. CAPTIONS AND FINAL QA
- shorts-kinetic-captions, word timestamps from the final voice file (faster-whisper).
- Center at Y=1340, 2-3 words per beat, bold uppercase, white with dark stroke. Active word 100% -> 118% in 90 ms, #FFE600.
- Red-alert words (#FF2A2A, 128%, -3 deg tilt, 1-frame shake): KILL, FREEZES, LIGHTNING, TWENTY-EIGHT, HELL, BURNING, COOKED, SILENT, 1986, SEVENTEEN HUNDRED.
- Captions show real words only: never [gasp] or phonetic respellings.
- Draft render with h264_qsv, run motionmaxxing, then final: libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart.
- Output: ~/video-studio/exports/short_08_deadly_nature.mp4. Thumbnail with youtube-thumbnail.
- QA table before reporting done: 1080x1920, 30fps, 44-48s, -14 LUFS / -1 dBTP, frames checked at 0:01, 0:06, 0:13, 0:20, 0:27, 0:36, 0:45 (no clipped text, nothing in unsafe zones, no still frames), loop test passes.

START PHASE 1 NOW AND STOP AFTER THE FACT TABLE, THE CHOSEN MUSIC TRACK AND THE 11 NANO BANANA PROMPTS.
```
