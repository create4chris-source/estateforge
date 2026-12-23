"""Checks a plan before any image is made: YouTube and Meta originality rules, facts, and retention craft.

PASS = fine. FIX = change it. BLOCK = do not publish like this. The command exits with 1 on any BLOCK.
It cannot promise monetization: people at YouTube and Meta review the whole channel. It stops the known mistakes."""
import difflib, json, re, sys
from pathlib import Path

from .gfx import DEVICES, QUIET
from .templates import T
from . import cuts

RULES = dict(yt_policy="https://support.google.com/youtube/answer/1311392", yt_ai="https://support.google.com/youtube/answer/14328491", yt_spam="https://support.google.com/youtube/answer/2801973", meta="https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/", meta_monet="https://www.facebook.com/business/help/169845596919485")
BAIT = r"\b(comment (yes|amen|below|your)|like and (share|follow|subscribe)|share (this|if)|tag (a|your|someone)|type (yes|amen|1)|follow for|smash|don'?t forget to|link in bio)\b"
FINANCE = r"\b(guaranteed|risk[- ]free|double your money|get rich|you should (buy|invest)|will definitely|can'?t lose|sure (profit|bet))\b"
VAGUE = r"\b(experts say|studies show|sources say|it is said|they say)\b"
STOCK = r"\b(let that sink in|here'?s the kicker|but wait|you won'?t believe|insane|mind[- ]blowing|game[- ]?changer|nestled|testament|delve|little did|buckle up|hidden gem)\b"
words = lambda s: re.findall(r"[a-z0-9']+", s.lower())


def shingles(s, n=3): w = words(s); return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def check(ep, root=None, past=()):
    """[(PASS|FIX|BLOCK, area, message)]"""
    R = []; add = lambda ok, area, good, bad, lvl="FIX": R.append(("PASS" if ok else lvl, area, good if ok else bad)); B = ep.get("beats", []); say = " ".join(b["say"] for b in B); n = len(words(say)); ids = [b["id"] for b in B]; im = ep.get("images", {})
    # ---- originality
    add(ep.get("template") in T, "template", ep.get("template"), f"unknown template; use one of {', '.join(T)}", "BLOCK")
    if ep.get("template") not in T or not B: return R
    add(len(ep.get("angle", "").split()) >= 10, "own angle", "says what this video adds", "write `angle`: one sentence on what this video adds that the other videos on this story do not. Without one it is a retelling, which both platforms count as low value", "BLOCK")
    op = ep.get("opinion"); add(op in ids, "own view", f"beat {op!r}", "set `opinion` to the beat where you give your own view, joke or conclusion", "BLOCK")
    F = ep.get("facts", []); add(bool(F), "facts", f"{len(F)} checked claims", "list the claims in `facts`, each with sources", "BLOCK"); thin = [f["claim"][:50] for f in F if len(set(re.sub(r"^https?://(www\.)?", "", s).split("/")[0] for s in f.get("sources", []))) < 2]
    add(not thin, "two sources", "every claim has two different sites behind it", "needs a second, different site: " + "; ".join(thin), "BLOCK" if any(not f.get("sources") for f in F) else "FIX")
    nums = {x.rstrip(".,") for x in re.findall(r"[\d][\d,.]*", say)}; seen = " ".join(f["claim"] for f in F) + " " + " ".join(ep.get("worked_out", [])); loose = [x for x in nums if x.replace(",", "") not in seen.replace(",", "")]
    add(not loose, "numbers", "every number spoken is in `facts` or `worked_out`", "these spoken numbers are not in `facts`: " + ", ".join(sorted(loose)) + ". Add the source, or show the sum in `worked_out`")
    add(any(q["do"] == "source" for b in B for q in b.get("show", [])), "source on screen", "named", "show the source once with a `source` graphic")
    pub = ep.get("publish", {}); add("ai_disclosure" in pub, "AI label", "decided: " + ("tick 'Altered or synthetic content' on YouTube and 'AI info' on Facebook" if pub.get("ai_disclosure") else "not needed"), "set publish.ai_disclosure. Realistic AI pictures of places must be labelled. The label does not reduce reach or earnings", "BLOCK"); real = any("illustration" in str(q.get("text", "")).lower() for b in B for q in b.get("show", [])) or "illustration" in pub.get("description", "").lower()
    add(real, "pictures", "described as illustrations", "say in the description that the pictures are illustrations. A realistic AI image of a real address can mislead")
    m = ep.get("music", {}); add(not m.get("file") or bool(m.get("licence")), "music", "scored fresh for this episode" if not m.get("file") else "licensed file", "music.file needs music.licence", "BLOCK")
    for rx, area, why, lvl in ((BAIT, "engagement bait", "Meta demotes this. Ask a real question instead", "BLOCK"), (FINANCE, "money promises", "reads as investment advice or a promise", "BLOCK"), (VAGUE, "vague source", "name who said it", "FIX"), (STOCK, "stock phrase", "sounds like every other AI voice-over", "FIX")):
        h = re.search(rx, say + " " + pub.get("title", "") + " " + pub.get("description", ""), re.I); add(not h, area, "none", f"{h and h[0]!r}: {why}", lvl)
    # ---- against the last episodes: channel level sameness is what gets a channel refused
    if past:
        me = shingles(say); worst = max(past, key=lambda p: len(me & shingles(p["say"])) / max(len(me), 1)); s = len(me & shingles(worst["say"])) / max(len(me), 1); add(s < .12, "script against past", f"{s:.0%} shared with {worst['slug']}", f"{s:.0%} of the phrases repeat {worst['slug']}. Rewrite them", "BLOCK" if s > .3 else "FIX")
        hk = max(difflib.SequenceMatcher(None, words(B[0]["say"]), words(p["hook"])).ratio() for p in past); add(hk < .6, "hook against past", f"{hk:.0%} alike at most", "this hook follows the same sentence pattern as an earlier one")
        last = past[-1]; same = [k for k in ("template", "look", "hook_type", "format") if ep.get(k) == last.get(k)]; add(len(same) < 3, "after the last one", "different enough: " + (", ".join(same) + " repeats" if same else "nothing repeats"), f"{', '.join(same)} are all the same as {last['slug']}. Change at least one")
        run = [p["template"] for p in past[-2:]] + [ep["template"]]; add(len(run) < 3 or len(set(run)) > 1, "template run", "varied", "third time in a row with this template. Use another one")
        sd = [p for p in past if p.get("seed") == ep.get("seed") and p["template"] == ep["template"]]; add(not sd, "seed", "new", f"same template and seed as {sd and sd[0]['slug']}: score and camera order would repeat. Change `seed`", "BLOCK"); tr = [p for p in past if m.get("file") and p.get("music") == m.get("file")]; add(not tr, "track", "not used before", "this track was used before", "FIX")
    # ---- retention craft
    hook = B[0]["say"]; add(len(words(hook)) <= 12, "hook length", f"{len(words(hook))} words", f"{len(words(hook))} words. Say it in 12 or fewer, about 3 seconds"); add(not re.match(r"^(hi|hey|hello|welcome|in this video|today)\b", hook, re.I), "hook start", "starts on the subject", "do not greet or introduce. Start on the subject", "BLOCK")
    add(any(q.get("at", 0) == 0 for q in B[0].get("show", [])), "frame 0", "has a graphic from the first frame", "put a graphic or 3D title at 0 in the hook: the first frame is also the picture people see in the feed")
    o, p, r = (ids.index(ep[k]) if ep.get(k) in ids else None for k in ("opens", "pays", "rehook")); tot = sum(len(words(b["say"])) for b in B); pos = lambda i: sum(len(words(b["say"])) for b in B[:i]) / tot
    add(o is not None and p is not None and p > o, "open question", f"opened in {ep.get('opens')!r}, answered in {ep.get('pays')!r}", "set `opens` and `pays`: the beat that raises the question and the beat that answers it"); p is not None and add(.45 <= pos(p) <= .9, "answer timing", f"answer starts at {pos(p):.0%}", f"the answer starts at {pos(p):.0%}. Between 45% and 90% keeps people without cheating them")
    add(r is not None and .2 <= pos(r) <= .75, "second hook", "in the middle", "set `rehook` to a line near the middle that raises a new question. That is where viewers leave"); add(45 <= n <= 115, "length", f"{n} words, about {n / 2.75:.0f} s", f"{n} words. 60 to 100 words is about 22 to 36 s"); long = [s for s in re.split(r"[.?!]", say) if len(words(s)) > 20]; add(not long, "sentences", "short enough to follow by ear", "over 20 words: " + (long[0].strip()[:60] if long else ""))
    q = {x["do"] for b in B for x in b.get("show", [])}; bad = q - set(DEVICES) - {"solid"}; add(not bad, "graphics", ", ".join(sorted(q)), f"unknown graphic: {', '.join(bad)}", "BLOCK"); sig = q & set(T[ep["template"]]["signature"]); add(bool(sig), "signature graphic", ", ".join(sig), f"use at least one of this template's own graphics: {', '.join(T[ep['template']]['signature'])}"); add(len(q - QUIET) >= 3, "mix of graphics", f"{len(q - QUIET)} kinds", "use at least 3 kinds of graphic")
    S = [s for b in B for s in b.get("shots", [])]; add(len(im) >= 3, "images", f"{len(im)} images, {len(S)} shots", "use at least 3 images"); bc = [s["cut"] for s in S if s.get("cut") not in (None, "jump", *cuts.CUTS)]; add(not bc, "transitions", "known", f"unknown: {bc}", "BLOCK"); ring = str(B[0]["shots"][0]["img"]) == str(S[-1].get("img", "")); add(ring, "loop", "ends on the picture it starts with", "end on the first image, so the replay has no visible seam"); add(not re.search(r"\b(thanks|bye|see you|subscribe)\b", B[-1]["say"], re.I), "last line", "leads back into the hook", "no goodbye: the last line should run back into the hook")
    if root and (Path(root) / "words.json").exists(): R += timeline(root)
    return R


def timeline(root):
    """After the voice exists: how long does the screen ever go without something new?"""
    from .film import Film
    F = Film(root, plan=True); S_ = F.shots; fresh = [b for a, b in zip([None] + S_, S_) if a is None or b.get("cut") or a["img"] != b["img"] or abs(F.cam(b, b["t0"])[0] / F.cam(a, b["t0"])[0] - 1) > .18]      # a nudge on the same photo is not something new
    on = sorted((q["t0"], q["t1"]) for q in F.gfx + F.solids if q["do"] not in QUIET); bare, end = (0., 0.), 0.
    for a, b in on + [(F.total, F.total)]: bare = max(bare, (a - end, end)); end = max(end, b)
    ev = sorted({0., F.total, *(s["t0"] for s in fresh), *(q["t0"] for q in F.gfx + F.solids if q["do"] not in QUIET), *(q["t0"] + e for q in F.gfx for e in (q["every"] if isinstance(q.get("every"), list) else [i * q.get("every", .45) + .3 for i in range(len(q.get("rows", q.get("items", []))))] if q["do"] != "board" else []) if q["t0"] + e < F.total)}); gap, at = max((b - a, a) for a, b in zip(ev, ev[1:])); w = len(F.words) / F.words[-1]["end"] * 60; first = next(e for e in ev if e > 0)
    return [("PASS" if gap <= 3.2 else "FIX", "something new", f"longest wait {gap:.1f} s, at {at:.1f} s" + ("" if gap <= 3.2 else ". Add a shot or a graphic there")), ("PASS" if bare[0] <= 5 else "FIX", "bare picture", f"longest stretch without a graphic {bare[0]:.1f} s, at {bare[1]:.1f} s"), ("PASS" if first <= 3.2 else "FIX", "first change", f"at {first:.1f} s"), ("PASS" if 20 <= F.total <= 45 else "FIX", "running time", f"{F.total:.1f} s, {w:.0f} words a minute"), ("PASS" if len(ev) / F.total >= .45 else "FIX", "pace", f"{len(ev) - 1} changes, one every {F.total / (len(ev) - 1):.1f} s")]


def ledger(root):
    """history.json sits next to the episode folders and remembers what was published."""
    p = Path(root).parent / "history.json"; return p, json.loads(p.read_text("utf-8")) if p.exists() else []


def main(root, args=()):
    ep = json.loads((root / "episode.json").read_text("utf-8")); path, H = ledger(root); past = [h for h in H if h["slug"] != ep["slug"]]; R = check(ep, root, past); w = max(len(r[1]) for r in R)
    for lvl in ("BLOCK", "FIX", "PASS"): [print(f"{l:<6}{a:<{w + 2}}{m}") for l, a, m in R if l == lvl]
    c = {k: sum(r[0] == k for r in R) for k in ("BLOCK", "FIX", "PASS")}; print(f"\n{c['PASS']} pass, {c['FIX']} to fix, {c['BLOCK']} blocking. Compared with {len(past)} earlier episodes.\nThis is a check against the published rules, not a promise. Reviewers judge the whole channel.")
    if "--record" in args and not c["BLOCK"]:
        H = past + [dict(slug=ep["slug"], template=ep["template"], look=ep.get("look", "day"), seed=ep.get("seed"), hook_type=ep.get("hook_type"), format=ep.get("format"), hook=ep["beats"][0]["say"], say=" ".join(b["say"] for b in ep["beats"]), music=ep.get("music", {}).get("file"))]; path.write_text(json.dumps(H, indent=1, ensure_ascii=False), "utf-8"); print("recorded in", path.name)
    if c["BLOCK"]: sys.exit(1)
