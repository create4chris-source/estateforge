"""The Holdout. Golden Hour until she refuses, then the sun goes down on the word "no"."""
SLUG = "estate_01_golden_to_noir"
SOURCES = ["https://www.historylink.org/file/11092", "https://en.wikipedia.org/wiki/Edith_Macefield",
           "https://www.kiro7.com/news/local/seattles-up-house-and-edith-macefield-read-a-qa-about-the-ballard-landmark/734292340/"]

# ---- voice: one Voicebox line each. GAPS = silence before a line, in seconds.
VOICE = "Narrator - Nicole"
LINES = ["Seattle, two thousand and six. Developers want this little house.", "They offer her a reported one million dollars.", "She says no.", "So they start building anyway...", "all the way around her."]
GAPS = {2: .45, 3: .55, 4: .70, 5: .55}
DISPLAY = "Seattle, 2006. Developers want this little house. They offer her a reported one million dollars. She says no. So they start building anyway, all the way around her."
SPOKEN = {"2006": "two thousand and six"}

# ---- photos. Points are pixels in the photo. 01 day, 02 hands, 03 building site, 04 finished at night.
# sky = brightness range of a pale sky. subject = outline of the house. ground = row where the foreground starts.
HOUSE = [(786, 1184), (1094, 1474), (1090, 1484), (1082, 1520), (1064, 1532), (1064, 1775), (506, 1775), (514, 1505), (480, 1485), (478, 1472)]
LIT = (644, 1536, 731, 1672)                       # the lit window in photo 04
IMAGES = {
    1: dict(kind="day", sky=(176, 214), horizon=.48, window={"from": 4, "box": LIT, "at": (659, 1338), "scale": 1.36}),
    2: dict(kind="interior"),
    3: dict(kind="day", sky=(205, 232), horizon=.42, subject=HOUSE, ground=1768, window={"from": 4, "box": LIT, "at": (687, 1604)}),
    4: dict(kind="night", subject=HOUSE, ground=1768),
}
# The house is 1.36 times larger in photo 01 than in 03, so the type is scaled to match across the cut.
PLATES = {
    "price": dict(image=1, look="golden", type=("$1M", 640, (768, 850)), behind="sky"),
    "day": dict(image=1, look="golden"),
    "hands": dict(image=2, look="golden"),
    "no": dict(image=1, look="noir", lit=True, type=("NO", 960, (794, 960)), behind="sky"),
    "site": dict(image=3, look="noir", lit=True, type=("NO", 706, (786, 1325)), wall=.35),
    "end": dict(image=4, look="noir"),
}

# ---- shots. z = zoom from and to, c0/c1 = centre of the frame (0..1), mix = dissolve, focus = focus pull, depth = background moves separately
TAIL = 2.4
LOCK = dict(z=(1.10, 1.10), c0=(.50, .452))
SHOTS = [
    dict(plate="price", z=(1.20, 1.06), c0=(.50, .44), c1=(.50, .47), curve="out", sound="street"),
    dict(plate="day", at="developers", z=(2.1, 1.9), c0=(.53, .385), c1=(.50, .40), focus=11, sound="street"),
    dict(plate="day", at="this little", mix=.35, z=(1.75, 1.6), c0=(.60, .52), c1=(.58, .50), focus=7, sound="street"),
    dict(plate="hands", at="they offer", mix=.4, z=(1.75, 1.6), c0=(.30, .34), c1=(.33, .36), focus=11, sound="room"),
    dict(plate="hands", at="reported", mix=.4, z=(1.12, 1.24), c0=(.54, .46), c1=(.57, .45), sound="room"),
    dict(plate="day", at="she says", sound="street", vol=.1, **LOCK),
    dict(plate="no", at="no", mix=.14, **LOCK),                                    # sunset to night on one word
    dict(plate="site", at="so they", z=(1.496, 1.0), c0=(.501, .558), c1=(.50, .50), depth=.035, sound="site", vol=.12),
    dict(plate="end", at="all the", mix=.6, z=(1.0, 1.65), c0=(.50, .50), c1=(.47, .575), depth=.03, sound="wind", vol=.2),
]
TEXT = [
    dict(text="SEATTLE  2006", at="@0", to="developers", y=1270, style="Place"),
    dict(text="RECREATION", at="@0", to="developers", y=1490, style="Small"),
    dict(text="$1,000,000", at="one", to="she says-0.06", y=360, style="GoldenPrice"),
]
LEAKS = ["developers-0.05", "they offer+0.1"]
HITS = [("whoosh-cinematic", "they offer-0.3", .05), ("impact-bass-2", "no", .09), ("impact-bass-1", "so they-0.06", .07)]
BEATS = ["@0", "developers", "they offer", "one", "no", "so they", "all the"]
MUSIC = .18
