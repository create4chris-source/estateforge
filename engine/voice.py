"""Voicebox narration, mastering and word timing."""
import difflib, json, re, sys, time, urllib.request
from pathlib import Path

import numpy as np, soundfile as sf

from light import SR, load_audio, run

HERE = Path(__file__).resolve().parent
VOICEBOX = "http://127.0.0.1:17493"

class Words:
    def __init__(self, root): self.w = json.loads((root / "words.json").read_text("utf-8")); self.tok = [x["w"].lower().strip(".,:;!?") for x in self.w]
    def at(self, a):
        if a.startswith("@"): return float(a[1:])
        m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)$", a); off = 0.
        if m: a, off = m[1], float(m[2])
        a, _, n = a.partition("#"); q = a.lower().split(); hit = [i for i in range(len(self.tok)) if self.tok[i:i + len(q)] == q]
        if len(hit) < int(n or 1): sys.exit(f"anchor not found in DISPLAY: {a!r}")
        return self.w[hit[int(n or 1) - 1]]["start"] + off


def call(path, body=None):
    with urllib.request.urlopen(urllib.request.Request(VOICEBOX + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"}), timeout=900) as r: return r.read()
def voice(ep, root):
    try: prof = {p["name"].lower(): p["id"] for p in json.loads(call("/profiles"))}
    except OSError: sys.exit("Voicebox is not running. Open the Voicebox app and run this again.")
    if ep.VOICE.lower() not in prof: sys.exit(f"No Voicebox profile called {ep.VOICE!r}. Found: {', '.join(prof)}")
    (root / "audio").mkdir(exist_ok=True)
    for i, text in enumerate(ep.LINES, 1):
        g = json.loads(call("/generate", dict(profile_id=prof[ep.VOICE.lower()], text=text, language="en", engine="chatterbox_turbo", seed=getattr(ep, "SEEDS", {}).get(i, 7)))); gid = g.get("id") or g["generation_id"]
        while True:
            last = [json.loads(l[5:]) for l in call(f"/generate/{gid}/status").decode().splitlines() if l.startswith("data:")][-1].get("status", "").lower()
            if last in ("failed", "error", "cancelled"): sys.exit(f"voice line {i} failed")
            if last not in ("generating", "pending", "queued", "processing", "loading", "loading_model"): break
            time.sleep(1)
        (root / f"audio/line_{i:02d}.wav").write_bytes(call(f"/audio/{gid}")); print("voice line", i, "done", flush=True)

def prep(ep, root):
    parts = []
    for i in range(1, len(ep.LINES) + 1):
        x = load_audio(root / f"audio/line_{i:02d}.wav"); on = np.flatnonzero(np.abs(x) > .004); x = x[max(on[0] - 480, 0):on[-1] + 2400]
        if i > 1: parts.append(np.zeros(int(ep.GAPS.get(i, .4) * SR), np.float32))
        parts.append(x)
    sf.write(root / "audio/vo_raw.wav", np.concatenate(parts), SR); run(sys.executable, HERE.parent / "tools/sfxmix.py", "master-vo", root / "audio/vo_raw.wav", root / "audio/vo_final.wav")
    from faster_whisper import WhisperModel
    norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower()); spoken = {norm(k): v.split() for k, v in getattr(ep, "SPOKEN", {}).items()}; disp = ep.DISPLAY.split(); want = [(norm(p), i) for i, d in enumerate(disp) for p in spoken.get(norm(d), [d])]; got = []
    for s in WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(load_audio(root / "audio/vo_final.wav", 16000), word_timestamps=True, language="en")[0]:
        for w in s.words:
            q = spoken.get(norm(w.word), [w.word]); d = (w.end - w.start) / len(q); got += [(norm(p), w.start + k * d, w.start + (k + 1) * d) for k, p in enumerate(q)]
    t = [None] * len(want)
    for a, b, n in difflib.SequenceMatcher(a=[w[0] for w in want], b=[g[0] for g in got], autojunk=False).get_matching_blocks():
        for k in range(n): t[a + k] = got[b + k][1:]
    known = [i for i, v in enumerate(t) if v]
    if len(known) < .8 * len(t): sys.exit("The voice does not match DISPLAY: " + " ".join(g[0] for g in got))
    S = np.interp(range(len(t)), known, [t[i][0] for i in known]); N = np.interp(range(len(t)), known, [t[i][1] for i in known]); ix = [[k for k, w in enumerate(want) if w[1] == i] for i in range(len(disp))]
    (root / "words.json").write_text(json.dumps([dict(w=d, start=round(float(S[k[0]]), 3), end=round(float(N[k[-1]]), 3)) for d, k in zip(disp, ix)], indent=1), "utf-8"); print(f"matched {len(known)} of {len(t)} spoken words")
