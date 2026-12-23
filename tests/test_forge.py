"""Fast checks, no models or downloads needed:  python -m pytest -q tests"""
import copy, json, sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from forge import H, W, cuts, guard, gfx, prompts
from forge.audio import SFX, Synth, score
from forge.ink import CAPS, FONTS, Ink
from forge.templates import LOOKS, T, build
from forge.voice import say_line, spoken

DEMOS = sorted((ROOT / "examples/v2").glob("*/episode.json")); load = lambda p: json.loads(p.read_text("utf-8"))
level = lambda R, area: [r[0] for r in R if r[1] == area]


def test_five_templates_have_a_demo(): assert {load(p)["template"] for p in DEMOS} == set(T)

@pytest.mark.parametrize("p", DEMOS, ids=lambda p: p.parent.name)
def test_demo_passes_guard(p): R = guard.check(load(p)); assert not [r for r in R if r[0] == "BLOCK"], [r for r in R if r[0] != "PASS"]

def test_guard_blocks_what_platforms_refuse():
    ep = load(DEMOS[0])
    for key, area in (("angle", "own angle"), ("opinion", "own view"), ("facts", "facts"), ("publish", "AI label")): q = copy.deepcopy(ep); q.pop(key); assert "BLOCK" in level(guard.check(q), area), key
    q = copy.deepcopy(ep); q["beats"][-1]["say"] += " Comment yes if you agree."; assert level(guard.check(q), "engagement bait") == ["BLOCK"]
    q = copy.deepcopy(ep); q["beats"][1]["say"] += " Returns are guaranteed."; assert level(guard.check(q), "money promises") == ["BLOCK"]
    q = copy.deepcopy(ep); q["music"] = dict(file="x.mp3"); assert level(guard.check(q), "music") == ["BLOCK"]

def test_guard_catches_a_near_copy():
    ep = load(DEMOS[0]); past = [dict(slug="old", template=ep["template"], look=ep["look"], seed=ep["seed"], hook_type=ep["hook_type"], format=ep["format"], hook=ep["beats"][0]["say"], say=" ".join(b["say"] for b in ep["beats"]))]; R = guard.check(ep, past=past)
    assert level(R, "script against past") == ["BLOCK"] and level(R, "seed") == ["BLOCK"] and level(R, "after the last one") == ["FIX"]

def test_templates_do_not_look_alike():
    for key in ("caps", "bed"): assert len({t[key] for t in T.values()}) == 5
    assert len({t["P"]["accent"] for t in T.values()}) == 5 and len({t["P"]["head"] for t in T.values()}) == 5 and len({t["score"]["lead"] for t in T.values()}) == 5

def test_seed_changes_the_score():
    c = T["gate"]["score"]; a, b = score(c, 1, 6, [], 3), score(c, 2, 6, [], 3); assert a.shape == b.shape and abs(np.corrcoef(a[:, 0], b[:, 0])[0, 1]) < .4

@pytest.mark.parametrize("name", list(T))
def test_look_and_files(name):
    for l in LOOKS: t = build(name, l, 1); assert t["caps"] in CAPS and all(c in cuts.SPEC for c in t["cuts"]) and (FONTS / f"{t['P']['head']}.ttf").exists() and (FONTS / f"{t['P']['label']}.ttf").exists() and set(t["signature"]) <= set(gfx.DEVICES)

def test_every_cut_starts_on_a_and_ends_on_b():
    A, B = np.full((H, W, 3), 60, np.float32), np.full((H, W, 3), 200, np.float32); Z = np.tile(np.linspace(0, 1, H, dtype=np.float32)[:, None], (1, W)); P = T["gate"]["P"]
    for n, f in cuts.CUTS.items():
        a, b = (np.asarray(f(A.copy(), B.copy(), Z, Z, p, 0., P)) for p in (0., 1.)); assert abs(np.median(a) - 60) < 12 and abs(np.median(b) - 200) < 12, (n, np.median(a), np.median(b))

def test_every_sound_exists():
    y = Synth(1); names = {n for d, s in cuts.SPEC.values() for _, n, _ in s} | {"boom", "car", "sweep-long"} | {n for k, q in dict(stamp={}, paper=dict(rows=[["a", "b", "circle"]]), plot=dict(points=[1, 2]), board=dict(rows=["AB"]), globe={}, count={}, area={}, valueline=dict(every=[0, 1]), casefile=dict(rows=[1]), weeks=dict(on=[1]), cloth={}, receipt=dict(rows=[1], total=1), bars=dict(items=[1]), big={}, tag={}, place={}).items() for _, n, _ in gfx.cues(k, q)}
    for n in names: assert (SFX / f"{n}.wav").exists() or hasattr(y, n), n

@pytest.mark.parametrize("w,s", [("$126", "one hundred and twenty six dollars"), ("2015", "twenty fifteen"), ("2.45", "two point four five"), ("₦421,000", "four hundred and twenty one thousand naira"), ("33%", "thirty three percent"), ("BusinessDay", "Business Day"), ("52.", "fifty two")])
def test_numbers_are_said(w, s): assert spoken(w, {}) == s
def test_currency_goes_last(): assert " ".join(s for _, s in say_line("It sold for $126 million.", {})) == "It sold for one hundred and twenty six million dollars"

def test_prompts_put_edits_after_their_base():
    for p in DEMOS:
        im = load(p)["images"]; o = prompts.order(im); assert sorted(o) == sorted(im) and all(o.index(str(q["pair_of"])) < o.index(n) for n, q in im.items() if q.get("pair_of")); assert "do not move" in prompts.write(load(p)) or not any(q.get("pair_of") for q in im.values())

CACHE = {}

@pytest.fixture(params=[p.parent.name for p in DEMOS])
def film(request, tmp_path_factory):
    """Each demo drawn on plain gradient pictures with a made-up depth map, so no model is needed."""
    if request.param in CACHE: return CACHE[request.param]
    import hashlib
    from PIL import Image
    from forge.film import Film
    ep = load(ROOT / "examples/v2" / request.param / "episode.json"); d = tmp_path_factory.mktemp("ep"); (d / "images/.depth").mkdir(parents=True); (d / "episode.json").write_text(json.dumps(ep), "utf-8")
    for i, n in enumerate(ep["images"]):
        y = np.linspace(0, 1, 1280)[:, None, None]; a = (np.ones((1280, 720, 3)) * (60 + 25 * i + 90 * y)).astype(np.uint8); p = d / f"images/{n}.png"; Image.fromarray(a).save(p); np.save(d / "images/.depth" / f"{hashlib.sha1(p.read_bytes()).hexdigest()[:16]}.npy", np.repeat(y[..., 0], 720, 1).astype(np.float16))
    CACHE.clear(); CACHE[request.param] = Film(d); return CACHE[request.param]

def test_demo_draws_from_start_to_loop(film):
    ts = {0.} | {q["t0"] + .4 * (q["t1"] - q["t0"]) for q in film.gfx + film.solids} | {(a + b) / 2 for a, b, *_ in film.links}
    for t in sorted(ts): f = film.frame(t); assert f.shape == (H, W, 4) and f[..., :3].std() > 3
    for q in film.gfx: assert 0 < q["t1"] - q["t0"] < 9, q                 # nothing may stay on screen after its beat
    a = film.frame(0., text=False)[..., :3].astype(int).copy(); b = film.frame(film.total - 1 / 30, text=False)[..., :3].astype(int); assert abs(a - b).mean() < 12

def test_music_is_exactly_as_long_as_the_film():
    """Any frame count: one sample too few used to stop the build."""
    from forge import FPS
    from forge.audio import SR, score
    from forge.templates import build
    T = build("thennow", "noir", 3)
    bad = [n for n in range(600, 1350) if int(n / FPS * SR) != round(n / FPS * SR)]; assert bad
    for n in bad[:2] + [bad[-1], 1014]: assert len(score(T["score"], 5, n / FPS, [], 12.)) == round(n / FPS * SR)
