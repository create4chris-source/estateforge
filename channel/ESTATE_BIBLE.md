# ESTATE BIBLE: real estate Shorts

Permanent rules for every episode. An episode adds only the story.

## 1. The look

A short film made from realistic images, with camera movement, effects, animated graphics, type and sound that belong to the story.

- Every shot is a realistic image. Animated graphics sit on top of it and carry a fact: a price, a size, a date, a document. No cartoon people and no drawn house in place of a photo.
- **No progress bar, timer line or bar of any kind that shows how far the video has played.**
- One niche, one template: `holdout`, `doorway`, `thennow`, `gate`, `receipt`. The classic Noir and Golden Hour templates stay in `engine/`.
- One video uses one template from start to finish.
- Something new lands at least every 3 seconds, on the word being spoken. The picture never stands still.
- Transitions belong to the story. A door opens onto the next home, a receipt tears, a gate shuts. Plain fast cuts are for moments when the story speeds up.

## 2. The locked camera

Two images share exactly the same camera position, and only one thing changed between them. It is the strongest picture trick in this niche, and very few channels do it well.

Generate the first image. Upload it back to Gemini and ask for one change, with the camera, lens and framing kept. `python -m forge prompts` writes these edit prompts for you. On screen, `rise` grows the change out of the ground and `power` switches the lights on or off.

## 3. Finding a story worth making

These five niches already have videos with millions of views, so the topic is proven and the plain version of each story is taken. Copying it fails twice: viewers have seen it, and YouTube and Meta both refuse retellings that add nothing.

Before writing, answer one question: what will this video show that the others do not? Good answers so far:

- **Check the famous number.** The Sydney family's "50 million dollar offer" goes back to an agent's estimate. We found no confirmed offer.
- **Do the sum nobody did.** 50 million naira in Lekki Phase 1 bought 118 square metres in 2022 and buys 33 now.
- **Draw it to scale.** A 16 square metre flat drawn next to a 357 square metre one.
- **Follow the debt, not the pool.** What The One owed matters more than its bathrooms.
- **Ask why.** Why build a mansion you only sleep in at Christmas?

## 4. The script

60 to 100 spoken words, about 22 to 38 seconds.

| Part | Job |
|---|---|
| Hook, 12 words or fewer | The question or the strongest fact. No greeting |
| Setup | Where, when, who. One line |
| Build | Two or three facts, each with its own picture or graphic |
| Second question, near the middle | A new reason to stay |
| Answer, after the halfway point | One short hush, then the reveal |
| Your view | A joke, an opinion or a rule you learned |
| Last line | Runs straight back into the hook, so the replay feels like the same sentence |

Write the way people talk. One idea per sentence, 20 words at most. Name the source out loud once if it helps the story.

## 5. What we know about keeping viewers, and how sure we are

| Claim | How sure |
|---|---|
| YouTube counts how many people choose to watch and how much of it they watch | Certain, YouTube says so |
| The first 3 seconds decide most of it | Strong. It is the common finding, and one study of 92,000 Shorts is built on it |
| A question that stays open until late, and an ending that loops, raise time watched | Likely. Many creators report it; no controlled study found |
| A change every 2 to 4 seconds suits this niche | Likely. It matches channels that do well with narrated 3D stories |
| 30 seconds is the best length | Not proven. Use the length the story needs, then check your own retention graph |

**Views we checked ourselves, on 23 December 2026, all in the "They Refused to Sell" niche:**

| Short | Views | Posted |
|---|---|---|
| [Family turns down $60 million](https://www.youtube.com/shorts/XWWlPpO5nGQ) | 26.9 million | May 2026 |
| [Family turns down $50 million](https://www.youtube.com/shorts/x5cmS8Yr3QM) | 21.9 million | Dec 2025 |
| [China's "Stubborn Nail"](https://www.youtube.com/shorts/xgr8aDhzO3I) | 6.9 million | Sep 2024 |
| [Owner refuses $33 million](https://www.youtube.com/shorts/uIIDmTc7kAo) | 5.4 million | Jul 2023 |
| [Nail house against development](https://www.youtube.com/shorts/0TviOl_wiwc) | 1.0 million | Sep 2024 |
| [The highway went around it](https://www.youtube.com/shorts/XAduUHXaqBk) | 107,000 | Dec 2025 |
| [China's famous nail house](https://www.youtube.com/shorts/kDNlrqcb7Ns) | 38,000 | Jun 2026 |
| [You refused to sell your house](https://www.youtube.com/shorts/K1C7D1kGH9I) | 34,000 | Dec 2026 |

The topic can travel very far, but it does not do the work alone: three of the eight stayed near 100,000 or below. The two biggest are about one family, one house and one huge number. We have not checked view counts for the other four niches.

After every upload, open the retention graph. Find the first steep drop, look at what was on screen and being said there, and write it in the plan of the next episode.

## 6. Monetization rules

YouTube and Meta decide who earns, and people review the whole channel. No template can promise it. These rules avoid the reasons they have published for refusing.

**YouTube** pays for original content. It does not pay for mass-produced or repetitive videos, and it names image slideshows, templated storylines and AI videos with little narrative, commentary or educational value. AI tools are allowed. The page warns about content that "looks like it's made with a template", and says that if you use templates "the final product must still demonstrate your creative vision". It also refuses AI personas that give financial or investment advice. ([channel monetization policies](https://support.google.com/youtube/answer/1311392), [AI disclosure](https://support.google.com/youtube/answer/14328491), [spam policy](https://support.google.com/youtube/answer/2801973))

**Meta** counts content as original when you made it or added real information, analysis or story. Narrating what is already on screen, borders, captions and speed changes do not count. Accounts that mostly post unoriginal content can lose reach and earnings. Content Monetization is by invitation. ([Meta, March 2026](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/), [monetization help](https://www.facebook.com/business/help/169845596919485))

What that means here:

1. At least 2 different sources for each main claim, one named on screen.
2. One new thing per video (`angle`) and one line of your own view (`opinion`). `guard` blocks a plan without them.
3. Never publish the same template twice in a row with the same look and story shape. `guard --record` remembers what you published and compares.
4. Change the questions, the number of beats and the order. Never swap the city name into an old script.
5. Mix the channel. Use at least three of the five templates in any ten uploads, and put your own voice or face in some of them if you can. Your own voice is the strongest proof of a real creator.
6. New music each time. The built-in score is written fresh from the seed. A licensed track needs its licence noted.
7. Label realistic AI images: "Altered or synthetic content" on YouTube, "AI info" on Facebook. YouTube says the label alone does not limit reach or earnings; we found no such statement from Meta.
8. Clone only your own voice, or the voice of a person who agreed in writing.
9. Upload the clean file to each app. No TikTok watermark, and no re-upload of the same video.
10. No engagement bait. Ask a real question instead.
11. The AI voice explains prices and tells stories. It never plays an expert, and never tells anyone to buy, sell or invest. This matters most in "What Your Naira Gets You".

## 7. Truth and privacy

- Name an owner only if reliable news did. Never show a private address. Say "reported" when a price is not official.
- AI pictures of a real house are illustrations. Say so in the description, and on screen when a viewer could take it for the real one.
- Never show a real house as ruined, burnt or abandoned if it is not.
- Explain prices. Never tell viewers what to buy.

## 8. Nigerian episodes

- Make the images look like the real place: the right roofs, fences, gates, generators, water tanks, roads and light. Reject anything that looks like an American suburb.
- Prices move fast and sources disagree. Say the month and year, and say "asking price" or "average" when it is one.
- Kokoro has no Nigerian accent. For these two niches your own voice will do better.

## 9. Images

- Use Gemini images, your own photos, or photos with a commercial licence. Listing photos, Google images and other creators' videos are not free to use.
- Vertical 9:16, at least 768 pixels wide, 1080 or more is better. Something near the camera, the subject in the middle, something far behind: that is what the 3D camera needs.
- No text, logos or watermarks. Plain ground in the bottom quarter, open space near the top.

## 10. Hard bans

- No progress bar.
- No invented prices, offers or quotes.
- No uncleared music, footage or photos.
- No outro and no "like and subscribe".
