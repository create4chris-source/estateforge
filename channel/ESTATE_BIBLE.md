# ESTATE BIBLE: Real Estate Documentary Shorts

Permanent rules for every episode. An episode prompt adds only the story.

## 1. The look

A raw, natural, documentary Short made from realistic images.

- Full-screen realistic images carry every shot. **No drawings, no illustration, no cartoon, no motion graphics, no 3D diagrams.**
- It must look like somebody stood there with a camera: natural light, real weather, worn surfaces, small imperfections.
- Text on screen is only the word captions, and a small plain place-and-year line such as `SEATTLE, 2006`. Prices appear as plain text when they are spoken.
- **No progress bar, timer line or bar of any kind that shows how far the video has played.**

## 2. The special part: the locked camera

Two or more images share exactly the same camera position. The video cuts between them, and the viewer sees only the thing that changed. Each template uses the locked camera in its own way.

| Template | Locked camera | Story shape | Use it for |
|---|---|---|---|
| **A. The Holdout** | Same house, same spot, years apart. The street changes and the house does not. | Walled-in house, back to the start, the offer, the refusal, the building, the twist | They Refused to Sell |
| **B. The Doorway** | Same front-door framing in every city. Each door opens into the next home. | One budget, 3 to 5 homes, the biggest surprise last | Same Money Different City, What Your Naira Gets You |
| **C. Then and Now** | Same room, first in its glory, then as it is today. | The best feature, the tour, the price, then what went wrong | The Mansion Nobody Wants, Big Man Houses |

How to get a locked pair in Gemini: generate the first image, upload it back, and ask for the same photo with one change. The prompt says: "Keep the exact same camera position, lens, framing and house. Change only ...".

## 3. Workflow

### Phase 1: Plan, then STOP
1. Offer 2 or 3 angles and wait for a choice.
2. Fact table: claim, number, sources, and Solid / Reported / Disputed. Cut or soften disputed claims.
3. Script, one line per beat.
4. 9 to 12 numbered Gemini prompts, each in its own code block. Mark the locked pairs.
5. Name the image folder and wait for "images ready".

### Phase 2: Check the images
- Look at every image. Ask for a new one if it is landscape, under 1080 px wide, has text or a watermark, or looks drawn.
- Compare each locked pair. If the house or the framing moved, ask for a new one.
- Never fill a gap with a placeholder or a drawing.

### Phase 3: Voice
- Use the Voicebox narrator in the episode prompt. If Voicebox is down, ask the user to open it.
- Generate one beat per call. Master to -16 LUFS. Get word timings with faster-whisper.

### Phase 4: Build
Build from the images with the same kind of image engine as the dark countdown Shorts:
- Slow push-in or pull-out with a light handheld drift. No frame stays still for more than 2 seconds.
- Movement that belongs in the photo: dust in light, rain, curtains, leaves, smoke, water, a flickering bulb.
- Locked pairs change with a hard cut on a spoken word, or a slow dissolve for passing time.
- Natural colour. Light film grain. No neon, no glow, no glitch.
- Real sound under every shot: traffic, birds, a door, footsteps, construction, wind, room tone.

### Phase 5: Check
- Look at frames from the start, each beat and the last second.
- 1080x1920, 30 fps, 35 to 50 seconds, -14 LUFS (+-1), true peak -1 dBTP or lower.
- No progress bar. The last line runs into the first line.

### Phase 6: Package
Title (50 characters or less), description with the sources, 3 hashtags, pinned question, cover frame, and the "AI use" answer.

## 4. Images

- **Real photos:** use your own photos, or photos with a licence that allows commercial use. Keep the credit. Listing photos, Google images and other creators' videos are not free to use.
- **Gemini images of a real house or event:** these are recreations. Put `RECREATION` in small text on the first one, and select Yes under "AI use" when you upload.

Prompt formula:

`Realistic documentary photo of [building and its age and materials], [street or land around it], [weather and time of day], [one detail the story needs], shot at eye level on a 35mm lens from across the street, natural light, muted true-to-life colours, visible wear and dirt, slight film grain, vertical 9:16, house in the middle third, not a render, not an illustration, no text, no logo, no watermark.`

## 5. Monetization rules

YouTube decides what gets monetized, and no template can guarantee it. It does not pay for repetitive or template-made videos, and it judges the whole channel.

1. At least 2 sources for each main claim.
2. Each episode shows one thing other videos do not: a locked pair, a number we worked out, or a myth we corrected.
3. At least one line is an opinion or a joke.
4. Never publish the same template twice in a row. Change the hook, the number of beats and the ending each time.
5. Use only music with a commercial licence. Keep the proof.
6. Clone only your own voice, or the voice of a person who agreed in writing.
7. Name an owner only if reliable news did. Never show a private address. Say "reported" when a price is not official.
8. Explain prices. Never tell viewers what to buy.

## 6. Nigerian episodes

- Make the images look like the real place: the right roofs, fences, gates, generators, water tanks, roads and light. Reject anything that looks like an American suburb.
- Prices move fast and sources disagree. Say the month and year, and say "asking price" when it is one.

## 7. Hard bans

- No animation or illustrated graphics.
- No progress bar.
- No invented prices, offers or quotes.
- No uncleared music, footage or photos.
- No outro and no "like and subscribe".
