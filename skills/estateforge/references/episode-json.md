# episode.json

Copy the nearest demo from `examples/v2/`. This page lists every setting.

## Top level

| Field | Meaning |
|---|---|
| `slug`, `number` | Folder and file name; episode number |
| `template` | `holdout`, `doorway`, `thennow`, `gate`, `receipt` |
| `look` | `day`, `golden`, `noir`, `harmattan`, `clean` |
| `seed` | Any new number. Changes the music, the order of cuts and the camera habits |
| `voice` | `engine`: `kokoro` (built in), `voicebox` (the app on the laptop) or `file` (the user's own recording at `voice/voice.wav`). `name`, `speed`, `lang` (`us`, `gb`), `respell` for names: `{"lekki": "lecky"}` or `{"lekki": "/lˈɛki/"}` |
| `music` | Leave out for the built-in score. Or `{"file": "...", "licence": "where the commercial licence is from", "db": -13}` |
| `images` | `{"1": {"prompt", "frame", "pair_of", "crop": [x, y], "water": [top, bottom], "wind": 0..1}}`. `pair_of` = an edit of another image from the same camera position |
| `angle`, `opinion`, `opens`, `rehook`, `pays` | What this video adds; the beats that hold your view, the open question, the second question, the answer |
| `hook_type`, `format` | Your own labels. `guard` stops you repeating them back to back |
| `facts` | `[{"claim", "sources": [two or more links]}]` |
| `worked_out` | Sums you did yourself, so every spoken number can be traced |
| `publish` | `title`, `description`, `ai_disclosure` |
| `cover` | `[beat, anchor]` for the cover picture |

## Beats

`{"id", "say", "key": [...], "gap": 0.16, "reveal": true, "hush": anchor, "shots": [...], "show": [...], "sfx": [{"at", "name", "db"}]}`

An **anchor** is a word in the line (`"Dubai"`), the second time it is said (`"50#2"`), a word plus or minus seconds (`"Dubai-0.2"`), `"start"`, `"end-0.3"`, or a number of seconds after the beat starts.

`key` words are coloured in the captions and nudge the camera.

## Shots

`{"img": 1, "at": anchor, "move", "cut", "focus": [x, y], "focus_to", "z": [from, to], "tx", "ty", "dz", "depth": 1, "fx": {}}`

- `move`: `push`, `pull`, `drift`, `orbit_l`, `orbit_r`, `crane_up`, `crane_down`, `dolly`, `dive_in`, `dive`, `hold`. Leave it out to use the template's own habits.
- `focus` and all points are 0 to 1 across and down the photo. Read them off `work/look.jpg`.
- `depth`: how strongly near things slide past far things. Lower it if edges stretch.
- `cut`: `door`, `gate`, `shut`, `weave`, `flaps`, `tear`, `burn`, `scan`, `push`, `whip`, `light`, `shade`. `rise` and `power` need a locked pair. Same photo twice gives a clean punch-in.
- `fx`: `fog` 0..1, `fog_near`, `dust`, `embers`, `ash`, `rain`, `leak`, `wind`, `sweep: anchor` (headlights), `scan: anchor`, `isolate: anchor` (background goes grey), `flicker: anchor`, `torch: {"path": [[x, y], ...], "r": 330}` with `dark`.

## Graphics (`show`)

Every one takes `at`, `to` and usually `y`.

| `do` | Settings |
|---|---|
| `solid` | 3D type standing in the photo: `text`, `on` [x, y], `size`, `enter` (`slam`, `drop`, `rise`). Leave out `z` and it stands on whatever is below it; `z: 0.02` puts it behind everything, in the sky |
| `place` | `text`, `sub` |
| `count` | `value`, `from`, `prefix`, `suffix`, `decimals`, `label`, `secs`, `panel`: true puts it on a dark card, for busy pictures |
| `big` | `text` with `\|` between lines, `hot` = line in colour |
| `tag` | `text`, `point` [x, y] on the photo, `move` [dx, dy] |
| `stamp` | `text`, `rot`, `color` |
| `plot` | `points` (corners on the photo), `text` |
| `paper` | `title`, `rows` [[label, value, "circle" or "strike"]], `every` |
| `board` | `rows` of city names |
| `globe` | `origin`, `city` [lat, lon], `country` (ISO number, Nigeria = "566"), `zoom` |
| `area` | `m2`, `before` [earlier sizes], `max`, `things`: `bed` or `cars`, `text` |
| `valueline` | `points` [[label, value]], `prefix`, `suffix`, `every`: one anchor per point |
| `casefile` | `title`, `rows`, `every` |
| `weeks` | `on` [week numbers], `every`: one anchor per light, `text` |
| `cloth` | `text`, `h` |
| `receipt` | `title`, `sub`, `rows` [[item, amount]], `total` [label, amount], `every` |
| `bars` | `items` [[name, value, label]], `hot`, `every` |
| `source`, `note` | `text`. Small lines; they do not count as something new on screen |
