"""Big Man Houses: the three most expensive houses in Nigeria. Noir."""
SLUG = "estate_03_nigeria_top_3"
SOURCES = ["https://www.pulse.ng/story/most-expensive-houses-in-nigeria-2024072707555862311",
           "https://www.legit.ng/ask-legit/top/1489230-most-expensive-house-nigeria-10-priciest-mansions-country/",
           "https://www.legit.ng/business-economy/money/1583332-report-dangotes-brother-ready-sell-luxurious-banana-island-mansion-awaits-offers/"]
SEEDS = {2: 21, 7: 21}
VOICE = "Narrator - Tunde 2A"
LINES = ["One house in Nigeria is priced at seven hundred million.", "But is it dollars, or naira?",
         "Number three. Sayyu Dantata's mansion, on Banana Island.", "Reported price? Twenty-two million dollars.",
         "Number two. Mike Adenuga's waterfront mansion.", "Reported value? Over one hundred billion naira.",
         "And number one. Folorunsho Alakija's mansion, in Ikoyi.", "One report says seven hundred million dollars.", "Another says seven hundred million naira.",
         "So, which one do you believe?"]
GAPS = {2: .40, 3: .65, 4: .35, 5: .60, 6: .35, 7: .70, 8: .40, 9: .55, 10: .55}
DISPLAY = " ".join(LINES).replace("seven hundred", "700").replace("Twenty-two", "22").replace("one hundred", "100")
SPOKEN = {"700": "seven hundred", "22": "twenty-two", "100": "one hundred", "3": "three", "2": "two", "1": "one"}
KEY = ["dollars", "naira", "22", "100", "dollars#3", "naira#3"]

# ---- photos: 01 gates open, 02 gates closed, 03 and 04 number three, 05 and 06 number two, 07 the hall of number one
PALACE = [(437, 690), (1105, 690), (1088, 775), (1432, 785), (1370, 890), (1325, 900), (1300, 1080), (1380, 1080), (1308, 1120), (1308, 1320), (1390, 1330), (1366, 1345), (1366, 1603), (1536, 1605), (1536, 2751), (0, 2751), (0, 1605), (170, 1603), (170, 1345), (148, 1330), (230, 1320), (230, 1120), (165, 1080), (236, 1080), (210, 900), (165, 890), (105, 785), (455, 775)]
WINGS = [(38, 1045), (645, 1045), (692, 1265), (876, 1265), (912, 1045), (1502, 1047), (1490, 1075), (1322, 1237), (1320, 1333), (1443, 1333), (1443, 1388), (1320, 1460), (1320, 1593), (1443, 1593), (1443, 1650), (1536, 1650), (1536, 2751), (0, 2751), (0, 1412), (220, 1535), (220, 1457), (95, 1388), (95, 1333), (222, 1333), (222, 1237), (45, 1070)]
LAGOON = [(612, 929), (931, 929), (922, 1001), (1000, 1004), (1325, 1017), (1327, 1055), (1282, 1090), (1282, 1140), (1322, 1180), (1327, 1220), (1282, 1240), (1282, 1300), (1330, 1340), (1330, 1380), (1285, 1390), (1285, 1570), (1536, 1570), (1536, 2751), (0, 2751), (0, 1570), (277, 1570), (277, 1385), (223, 1380), (223, 1340), (277, 1300), (277, 1240), (223, 1215), (223, 1180), (277, 1140), (277, 1092), (223, 1055), (223, 1020), (300, 1012), (500, 1005), (632, 1001)]
P_WIN = [(343, 987, 470, 1030), (1070, 987, 1198, 1030), (315, 1192, 444, 1275), (1097, 1192, 1225, 1275), (612, 1452, 658, 1508), (882, 1452, 930, 1508)]
P_LAMP = [(312, 1722, 150, 1.0), (1238, 1722, 150, 1.0), (768, 920, 150, .85), (768, 1160, 140, .85), (768, 1412, 130, .85), (388, 950, 110, .75), (1150, 950, 110, .75), (268, 1200, 60, .6), (485, 1200, 60, .6), (1051, 1200, 60, .6), (1269, 1200, 60, .6), (242, 1458, 60, .6), (491, 1458, 60, .6), (1047, 1458, 60, .6), (1298, 1458, 60, .6), (517, 1330, 90, .35), (1020, 1330, 90, .35)]
IMAGES = {
    1: dict(kind="day", sky=(222, 238), keep=[PALACE], horizon=.56, road=.80, lights=dict(windows=P_WIN + [(614, 1715, 660, 1840), (885, 1715, 925, 1840), (772, 1715, 815, 1870)], lamps=P_LAMP + [(770, 1680, 170, 1.0)], mirror=2130)),
    2: dict(kind="day", sky=(222, 238), keep=[PALACE], horizon=.56, road=.80, lights=dict(windows=P_WIN, lamps=P_LAMP, mirror=2130)),
    3: dict(kind="day", sky=(212, 227), keep=[WINGS], horizon=.60, road=.72, lights=dict(
        windows=[(304, 1213, 526, 1331), (1017, 1213, 1239, 1331), (304, 1448, 526, 1592), (1017, 1448, 1239, 1592), (657, 1308, 909, 1652), (657, 1656, 909, 1854)],
        lamps=[(x, y, 100, .5) for x in (260, 497, 1057, 1282) for y in (1168, 1408, 1655)] + [(x, 1870, 120, .5) for x in (350, 540, 1010, 1200)], mirror=1905, dim=(1900, .42))),
    4: dict(kind="interior", lift=.72),
    5: dict(kind="day", sky=(204, 218), keep=[LAGOON], horizon=.50, road=.62, lights=dict(
        windows=[(x0, y0, x1, y1) for x0, x1 in ((360, 542), (657, 886), (1005, 1191)) for y0, y1 in ((1083, 1176), (1243, 1341))] + [(360, 1406, 542, 1505), (657, 1406, 775, 1505)],
        lamps=[(x, y, 85, .75) for x in (328, 585, 961, 1221) for y in (1106, 1265, 1427)] + [(845, 1560, 110, .5), (1080, 1540, 110, .5), (90, 1520, 130, .45), (1430, 1520, 130, .45)], mirror=1680, dim=(1690, .40))),
    6: dict(kind="night", road=1.2),
    7: dict(kind="interior", lift=.74, road=.70, subject=[(766, 0), (771, 0), (771, 425), (826, 470), (826, 520), (950, 680), (955, 830), (768, 932), (580, 830), (590, 680), (710, 520), (710, 470), (766, 425)]),
}
GATE = dict(left=[(397, 1632), (450, 1632), (520, 1620), (570, 1598), (620, 1570), (680, 1546), (774, 1530), (774, 2126), (397, 2126)],
            right=[(1152, 1632), (1099, 1632), (1029, 1620), (979, 1598), (929, 1570), (869, 1546), (775, 1530), (775, 2126), (1152, 2126)], open=(.48, .866), eye=1830)
N = "₦"
TYPE = [
    dict(text="700M", at="@-2", to="dollars", shots=[0], on={2: (768, 640, 470)}),
    dict(text="$700M", at="dollars", to="naira", shots=[0], on={2: (768, 638, 410)}),
    dict(text=N + "700M", at="naira", shots=[0], on={2: (768, 636, 385)}),
    dict(text="3", at="number three", shots=[1], on={3: (784, 1275, 1050)}),
    dict(text="$22M", at="22", shots=[3], on={3: (768, 1045, 455)}),
    dict(text="2", at="number two", shots=[4], on={5: (768, 985, 900)}),
    dict(text=N + "100B", at="100", shots=[6], on={5: (768, 940, 390)}),
    dict(text="1", at="number one", shots=[7, 8], on={2: (768, 668, 600), 1: (768, 668, 600)}),
    dict(text="$700M", at="700#2", to="another", shots=[9], on={7: (768, 415, 385)}),
    dict(text=N + "700M", at="700#3", shots=[9], on={7: (768, 415, 370)}),
    dict(text="700M", at="so which", shots=[10], on={2: (768, 640, 470)}),
]

TAIL = 1.3
SHOTS = [
    dict(image=2, z=(1.02, 1.16), c0=(.50, .48), c1=(.50, .43), curve="lin", fx={"headlights": "@1.0"}),
    dict(image=3, at="number three", z=(1.03, 1.13), c0=(.50, .50), c1=(.50, .47), curve="lin"),
    dict(image=4, at="on banana", z=(1.06, 1.18), c0=(.46, .46), c1=(.48, .45), curve="lin"),
    dict(image=3, at="22", link="fast", z=(1.08, 1.18), c0=(.50, .47), c1=(.50, .455), curve="lin"),
    dict(image=5, at="number two", z=(1.03, 1.12), c0=(.50, .49), c1=(.50, .46), curve="lin"),
    dict(image=6, at="waterfront", z=(1.06, 1.20), c0=(.52, .54), c1=(.52, .58), curve="lin", fx={"fog": .25}),
    dict(image=5, at="over 100", link="fast", z=(1.08, 1.18), c0=(.50, .45), c1=(.50, .43), curve="lin"),
    dict(image=2, at="and number", z=(1.04, 1.12), c0=(.50, .48), c1=(.50, .48), curve="lin"),
    dict(image=1, at="folorunsho", link="gate", z=(1.08, 1.75), c0=(.50, .48), c1=(.50, .60), curve="dive"),
    dict(image=7, at="one report", z=(1.02, 1.14), c0=(.50, .48), c1=(.50, .43), curve="lin", depth=0),
    dict(image=2, at="so which", z=(1.0, 1.02), c0=(.50, .48), c1=(.50, .48), curve="lin"),
]
TEXT = [
    dict(kind="small", text="AI RECREATION. NOT THE REAL HOUSES.", at="@0", to="number three-0.1", y=1520),
    dict(kind="place", text="BANANA ISLAND", at="on banana", to="22-0.2", y=250),
    dict(kind="place", text="BANANA ISLAND", at="waterfront+0.1", to="over 100-0.2", y=250),
    dict(kind="small", text="AI RECREATION", at="number three", to="@99", y=1520),
]
BEATS = ["@0", "dollars", "number three", "on banana", "22", "number two", "waterfront", "over 100", "and number", "folorunsho", "one report", "another", "so which"]
BOLTS = ["@0.7", "number three+0.1", "number two+0.1", "number one+0.1", "so which+0.1"]
MUSIC = .22
