"""Five templates, one per niche. They share an engine and nothing else: each has its own colours, type, captions,
camera habits, transitions, signature graphics, room sound and score, so two of them never look like one template."""
import random

BASE = dict(grade=dict(contrast=.30, sat=1.0, bloom=.45), vignette=.30, grain=9, fx={}, night={}, cap_y=1392)

T = {
    "holdout": dict(
        BASE, title="The Holdout", niche="They Refused to Sell", caps="slab",
        P=dict(paper="#F3ECDD", dark="#16130F", accent="#FF6A1F", accent2="#FFC93A", green="#3E7D4F", label="slab_text", head="slab", sea=("#2B5F78", "#0F2A38"), land="#D8CDB4"),
        grade=dict(contrast=.42, sat=.88, shadow=(.012, .010, .0), high=(.03, .012, -.02), bloom=.35), vignette=.34,
        fx=dict(dust=.35), dust=(1., .86, .66), fog=(196, 188, 172),
        cuts=["scan", "whip", "push"], signature=["plot", "paper", "stamp"], moves=["crane_up", "orbit_r", "push", "orbit_l"],
        metal=dict(face=((255, 190, 130), (255, 112, 36), (188, 62, 10)), side=(70, 26, 8), bevel=120, shadow=.6), enter="slam",
        bed="site", score=dict(bpm=(88, 100), scale="minor", lead="pluck", bass="pulse", drums="march")),
    "doorway": dict(
        BASE, title="The Doorway", niche="Same Money, Different City", caps="flip",
        P=dict(paper="#FBF7EC", dark="#0D1B2A", accent="#FFC631", accent2="#5FD3C4", green="#1F8A70", label="city", head="city", sea=("#1E6E8C", "#0A2C45"), land="#F0E3C2"),
        grade=dict(contrast=.26, sat=1.10, high=(.012, .008, 0), bloom=.55), vignette=.22,
        fx=dict(dust=.25), dust=(1., .95, .85), fog=(214, 224, 232),
        cuts=["door", "door", "flaps"], signature=["board", "globe", "area"], moves=["dive_in", "push", "orbit_l", "orbit_r"],
        metal=dict(face=((255, 250, 226), (255, 206, 72), (214, 146, 22)), side=(92, 58, 8), bevel=110, shadow=.55), enter="drop",
        bed="city", score=dict(bpm=(108, 118), scale="major", lead="marimba", bass="walk", drums="light")),
    "thennow": dict(
        BASE, title="Then and Now", niche="The Mansion Nobody Wants", caps="ghost",
        P=dict(paper="#F2E9DA", dark="#170D0E", accent="#E0452F", accent2="#F3D088", green="#49604E", label="serif_i", head="serif", sea=("#3A3B45", "#15161C"), land="#A99B84"),
        grade=dict(contrast=.46, sat=.80, shadow=(.004, .0, .012), high=(.02, .006, -.012), bloom=.6), vignette=.46, grain=13,
        fx=dict(dust=.55), dust=(1., .9, .75), fog=(74, 78, 92),
        cuts=["burn", "shade", "shade"], signature=["valueline", "casefile"], moves=["push", "dolly", "drift", "orbit_l"],
        metal=dict(face=((255, 246, 224), (220, 190, 128), (138, 96, 44)), side=(44, 22, 12), bevel=150, shadow=.65), enter="rise",
        bed="wind", score=dict(bpm=(62, 72), scale="phrygian", lead="piano", bass="drone", drums="heart")),
    "gate": dict(
        BASE, title="The Gate", niche="Big Man Houses", caps="poster",
        P=dict(paper="#FFF5DC", dark="#0B2419", accent="#F7B521", accent2="#E4472B", stamp="#D7301B", green="#1F9A5F", label="naija_text", head="poster", sea=("#1D6B52", "#0B2419"), land="#E9D9AE"),
        grade=dict(contrast=.36, sat=1.18, high=(.03, .014, -.016), shadow=(.008, .0, .006), bloom=.5), vignette=.28,
        fx=dict(dust=.45), dust=(1., .80, .52), fog=(214, 170, 126),
        cuts=["weave", "whip", "push"], signature=["weeks", "cloth"], moves=["push", "crane_down", "orbit_r", "dolly"],
        metal=dict(face=((255, 244, 190), (247, 181, 33), (170, 100, 10)), side=(72, 34, 6), bevel=170, shadow=.6), enter="slam",
        bed="village", score=dict(bpm=(104, 114), scale="penta", lead="kalimba", bass="log", drums="afro")),
    "receipt": dict(
        BASE, title="The Receipt", niche="What Your Naira Gets You", caps="ticket",
        P=dict(paper="#FAF8F1", dark="#14181B", accent="#12A15F", accent2="#FF5238", stamp="#E8412A", green="#12A15F", label="naija_text", head="naija", sea=("#1C6D8A", "#0D2B3A"), land="#E6DEC6"),
        grade=dict(contrast=.30, sat=1.06, high=(.016, .010, -.006), bloom=.4), vignette=.22,
        fx=dict(dust=.2), dust=(1., .93, .8), fog=(222, 206, 180),
        cuts=["tear", "scan", "push"], signature=["receipt", "area", "bars"], moves=["crane_down", "push", "orbit_r", "orbit_l"],
        metal=dict(face=((236, 255, 244), (42, 196, 122), (8, 104, 60)), side=(6, 50, 30), bevel=130, shadow=.55), enter="drop",
        bed="street", score=dict(bpm=(98, 108), scale="dorian", lead="keys", bass="walk", drums="shaker")),
}

# A look changes the light, not the template. It is how one template stays fresh over many episodes.
LOOKS = {
    "day": {},
    "golden": dict(grade=dict(contrast=.34, sat=1.08, exposure=1.02, shadow=(.03, .008, .012), high=(.06, .015, -.05), bloom=.8), fx=dict(dust=.8, leak=.5), dust=(1., .82, .5), fog=(240, 200, 150)),
    "noir": dict(grade=dict(contrast=.56, sat=.62, exposure=.80, gamma=1.12, shadow=(-.01, .0, .03), high=(.012, .012, .02), bloom=.7), vignette=.52, fx=dict(rain=.9, fog=.35, dust=0), fog=(84, 96, 118)),
    "harmattan": dict(grade=dict(contrast=.22, sat=.86, high=(.04, .018, -.03), shadow=(.03, .018, .0), bloom=.5), fx=dict(fog=.42, dust=.7), dust=(1., .86, .62), fog=(218, 190, 150)),
    "clean": dict(grade=dict(contrast=.24, sat=1.0, bloom=.3), vignette=.16, fx=dict(dust=0)),
}


def build(name, look="day", seed=0):
    """The template for one episode. The seed shifts order, tempo and small habits, so episodes differ."""
    t = dict(T[name]); l = LOOKS[look]; t["grade"] = {**t["grade"], **l.get("grade", {})}; t["fx"] = {**t["fx"], **l.get("fx", {})}; r = random.Random(f"{name}{seed}")
    for k in ("vignette", "dust", "fog"):
        if k in l: t[k] = l[k]
    t["cuts"] = r.sample(t["cuts"], len(t["cuts"])); t["moves"] = r.sample(t["moves"], len(t["moves"])); t["seed"] = seed; return t
