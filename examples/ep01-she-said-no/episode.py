"""They Refused to Sell. The same file renders in either template: build noir, or build golden."""
SLUG = "estate_01_she_said_no"
SOURCES = ["https://www.historylink.org/file/11092", "https://en.wikipedia.org/wiki/Edith_Macefield",
           "https://www.kiro7.com/news/local/seattles-up-house-and-edith-macefield-read-a-qa-about-the-ballard-landmark/734292340/"]

# ---- voice: one Voicebox line each. GAPS = silence before a line, in seconds.
VOICE = "Narrator - Nicole"
LINES = ["Seattle, two thousand and six. Developers want this little house.", "They offer her a reported one million dollars.", "She says no.", "So they start building anyway...", "all the way around her."]
GAPS = {2: .30, 3: .35, 4: .55, 5: .35}
DISPLAY = "Seattle, 2006. Developers want this little house. They offer her a reported one million dollars. She says no. So they start building anyway, all the way around her."
SPOKEN = {"2006": "two thousand and six"}
KEY = ["2006", "million", "no", "anyway"]            # these words get the big metal treatment and a camera punch

# ---- photos: 01 day, 02 hands, 03 building site, 04 finished at night. Points are pixels in the photo.
# sky = brightness range of the sky. subject = outline of the house. ground = row where the foreground starts.
# road = where the wet ground starts (0..1). sway = boxes that move in the wind (x0, y0, x1, y1, pixels). sun = 0..1.
HOUSE = [(786, 1184), (1094, 1474), (1090, 1484), (1082, 1520), (1064, 1532), (1064, 1775), (506, 1775), (514, 1505), (480, 1485), (478, 1472)]
LIT = (644, 1536, 731, 1672)                          # the lit window in photo 04
IMAGES = {
    1: dict(kind="day", sky=(176, 214), horizon=.48, road=.745, sun=(.05, .41), sway=[(930, 400, 1535, 1180, 5), (0, 1560, 900, 1880, 4)], window={"from": 4, "box": LIT, "at": (659, 1338), "scale": 1.36}),
    2: dict(kind="interior"),
    3: dict(kind="day", sky=(205, 232), horizon=.42, road=.755, sun=(.5, .30), subject=HOUSE, ground=1768, window={"from": 4, "box": LIT, "at": (687, 1604)}),
    4: dict(kind="night", sky=(104, 124), horizon=.30, road=.755, sun=(.5, .20), subject=HOUSE, ground=1768, lamp=(687, 1604)),
}
# 3D type behind the house. on = {photo: (x, baseline y, size)}. The house is 1.36 times larger in photo 01 than in 03.
TYPE = [
    dict(text="$1M", at="@-2", to="developers-0.06", on={1: (768, 850, 600)}),
    dict(text="NO", at="no", to="all the-0.06", on={1: (794, 950, 900), 3: (786, 1318, 662)}),
]

# ---- shots. z = zoom from and to, c0/c1 = centre of the frame (0..1), curve = ease, out, snap, lin or dive.
# cut = hard, whip, zoom, flash or leak. Leave it out and the template chooses.
TAIL = 1.7
SHOTS = [
    dict(image=1, z=(1.15, 1.02), c0=(.50, .46), c1=(.50, .48), curve="out"),
    dict(image=1, at="2006", z=(1.10, 1.17), c0=(.50, .42), c1=(.50, .41), curve="lin"),
    dict(image=1, at="@1.75", z=(1.62, 1.82), c0=(.45, .47), c1=(.44, .48), curve="out", cut="zoom", fx={"headlights": "@1.75"}),
    dict(image=1, at="developers", z=(2.3, 2.0), c0=(.43, .49), c1=(.46, .48), curve="snap"),
    dict(image=1, at="this little", z=(1.9, 2.15), c0=(.52, .34), c1=(.52, .37), cut="whip"),
    dict(image=1, at="house", z=(1.5, 1.12), c0=(.50, .45), c1=(.50, .46), curve="snap", cut="zoom", fx={"headlights": "house-0.1"}),
    dict(image=2, at="they offer", z=(1.95, 1.7), c0=(.27, .30), c1=(.32, .34), curve="snap", focus=9),
    dict(image=2, at="reported", z=(1.5, 1.7), c0=(.60, .46), c1=(.62, .48), cut="whip"),
    dict(image=2, at="million", z=(1.0, 1.14), c0=(.52, .46), c1=(.54, .44), cut="zoom", curve="out"),
    dict(image=1, at="she says", z=(1.10, 1.10), c0=(.50, .452), cut="whip"),
    dict(image=3, at="so they", z=(1.496, 1.0), c0=(.501, .558), c1=(.50, .50), depth=.045, cut="hard", sound="site"),
    dict(image=4, at="all the", z=(1.0, 1.12), c0=(.50, .50), c1=(.50, .53), curve="out"),
    dict(image=4, at="her#2", z=(1.5, 6.5), c0=(.47, .575), c1=(.447, .583), curve="dive", cut="zoom", fx={"headlights": "her#2+0.1"}),
]
TEXT = [
    dict(kind="small", text="RECREATION", at="@0", to="developers-0.06", y=1500),
    dict(kind="count", sign="$", **{"from": 0}, value=1000000, at="a reported", to="she says-0.06", y=430),
]
TAGS = [dict(image=1, point=(745, 985), text="2 bedrooms", move=(150, -150), at="house+0.15", to="they offer-0.1")]
BEATS = ["@0", "developers", "they offer", "million", "no", "so they", "all the"]
MUSIC = .22
