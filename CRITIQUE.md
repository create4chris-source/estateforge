# Three rounds of critique

Each round: look at the frames, measure the files, write down what is weak, fix it, run the tests again. The test pictures are 3D stand-ins, because Gemini cannot be reached from the build machine.

## Round 1: contact sheets of all five templates

| Weakness found | Fix |
|---|---|
| A counter never left the screen and sat under every later graphic. One setting (`to`) meant both "count to" and "leave at" | Counters now use `value`, the globe uses `origin` and `city` |
| The 3D title was buried: behind rooftops in the aerial shots, inside the ceiling in the rooms | Type picks its own depth, so at most a tenth of it can be covered |
| Rubber stamps were unreadable on pale walls | Stamps now land as a paper label with worn ink |
| The red pen circle vanished at the end of its stroke | The stroke stops before a full turn |
| The till receipt printed its last line first, and fell through the captions when it left | It unrolls from the top and leaves upwards |
| Panels were see-through and looked muddy over busy pictures | Darker panels, moved up so the room stays visible |
| The "gate shuts" line showed a gate opening | New `shut` transition |
| 6.8 seconds with only one graphic on screen | Two more framings, and the two lit windows now wait for the words "Christmas" and "Easter" |
| The word timing failed on 2 of 8 lines when the last word was short | The aligner accepts a missing last word and fills it in. Now exact on every line of every demo |
| Script: one demo ran 43 seconds | Cut from 106 words to 86 |
| Script: "half of that is land, half is the naira" was a number nobody had checked | Rewritten without the invented split |
| Music was 23 dB under the voice, close to silent | Raised to about 19 dB under |

## Round 2: first full video, then every template with its final pictures

| Weakness found | Fix |
|---|---|
| Captions jumped sideways each time a new word landed | The words already on screen stay centred and slide over |
| Captions were hard to read on pale floors and water | A soft shade sits behind the caption line on every picture, and the gold is brighter |
| The price chart held one still picture for 8 seconds | Three framings, each one tied to a price |
| The "$1M" title was still sliced by the ceiling, because a ceiling gets nearer towards the top of the frame | Depth is now checked strip by strip through the letters |
| Camera pushes carried titles off the top or side | Titles stop at a safe margin, in every template |
| A floor plan bounced out of its panel | The bounce is limited to the panel |
| Receipt rows printed below the paper before it had unrolled | Text is clipped to the paper, and the total now lands on the word "85" |
| The hook caption was already fading out on frame 0 when the first words were short | The first caption holds until its real end |
| The engine refused to plan an episode that had no voice yet if one estimated shot was slightly short | It only stops the build on real voice timings. Found by a new test that draws every demo from start to loop |
| 87 MB for 33 seconds | Lower bitrate limit |
| A stand-in picture did not match its prompt, so "every light goes on" showed daylight | The right picture is in place. This is why step 2 of the skill says to look at every image before building |

## Round 3: the finished videos, watched from start to end

| Weakness found | Fix |
|---|---|
| The last third went flat. After the reveal, one demo showed a nearly empty room for 5 seconds | Every closing section now has a graphic with a number in it: four cities side by side, a price that climbs, a price that falls |
| `guard` had passed that stretch, because it counted any small zoom on the same photo as something new | A zoom now counts only if it changes by 18% or more. A new check reports any stretch over 5 seconds without a graphic. It found weak spots in 4 of the 5 demos, all fixed |
| The sound nearly stopped before the loop, so the replay had a hole in it | The music now carries across the seam, and the ending is a tenth of a second shorter |
| The shade behind the captions looked like a grey stripe on pale floors, and stayed when no words were on screen | It is lighter and rounder, and fades in and out with the words |
| Orbit and hold shots moved so slowly they looked still behind a graphic | More movement in both |
| Titles outgrew the frame on strong zooms | Titles stop growing at a safe width |
| Coloured numbers were hard to read over red roofs | Numbers can sit on a dark card (`panel`) |
| The last render crashed. At some video lengths the music came out one sample short and the build stopped | Lengths are now rounded the same way everywhere, with a test for the lengths that failed |

## What is still weak

- Nobody has listened to these videos. Loudness, timing and gaps are measured, but pronunciation and the feel of the music need a human ear. Listen for Ikoyi, Ikate, Lekki, Bengaluru and Igbo.
- The built-in voice has no Nigerian accent.
- The demo pictures are simple 3D stand-ins. Real Gemini images will look better, but they will also bring faults the stand-ins do not have, such as bent walls.
- No video has been published yet, so there is no retention data. The timing rules come from published advice and from other channels, not from this one.
