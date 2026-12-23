"""Narration and word times.

kokoro     built in. Kokoro-82M (Apache-2.0) runs on the CPU; model and dictionaries download once from GitHub.
voicebox   the Voicebox app on your computer (http://127.0.0.1:17493), with your own or a licensed narrator.
file       your own recording: put it at voice/voice.wav. Your own voice is the strongest proof of an original video.
Every line is one beat, so a beat can be re-recorded alone. Word times come from forced alignment."""
import hashlib, json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

from .photo import CACHE, fetch

SR = 48000
GH = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
RAW = "https://raw.githubusercontent.com/hexgrad/misaki/fba1236595f2d2bf21d414ba6e57d25256afada3/misaki/data/"
CFG = "https://raw.githubusercontent.com/thewh1teagle/kokoro-onnx/41d70e032546ff4de48603a2ce2cbc95983baa76/src/kokoro_onnx/config.json"
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()

def words_for(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " and " + words_for(n % 100))
    for d, s in ((10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= d: r = n % d; return words_for(n // d) + " " + s + ("" if r == 0 else (" and " if r < 100 else " ") + words_for(r))

def spoken(tok, respell):
    """How one written word is said: $126 -> one hundred and twenty six dollars, 2015 -> twenty fifteen."""
    core = tok.strip(".,!?;:\"“”()…")
    if core.lower() in respell: return respell[core.lower()]
    m = re.fullmatch(r"(A\$|US\$|\$|£|€|₦)?([\d,]+)(?:\.(\d+))?(%|m²|k|m|bn)?", core)
    if not m or not re.search(r"\d", core): return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", core.replace("-", " ").replace("–", " "))
    cur, a, dec, suf = m.groups(); n = int(a.replace(",", "")); s = (" ".join([words_for(n // 100), "hundred" if n % 100 == 0 else ("oh " if n % 100 < 10 else "") + words_for(n % 100)]) if not cur and not dec and not suf and "," not in a and (1100 <= n <= 1999 or 2010 <= n <= 2099) else words_for(n))
    if dec: s += " point " + " ".join(ONES[int(c)] for c in dec)
    return " ".join(x for x in (s, {"%": "percent", "m²": "square metres", "k": "thousand", "m": "million", "bn": "billion"}.get(suf), {"$": "dollars", "US$": "dollars", "A$": "australian dollars", "£": "pounds", "€": "euros", "₦": "naira"}.get(cur)) if x)

def say_line(text, respell):
    """[(written word, spoken words)], with the currency moved behind million or billion."""
    toks = text.split(); out = []
    for t in toks: out.append([t, spoken(t, respell)])
    for i in range(len(out) - 1):
        if out[i + 1][0].strip(".,!?").lower() in ("million", "billion", "trillion", "thousand"):
            for c in (" australian dollars", " dollars", " naira", " pounds", " euros"):
                if out[i][1].endswith(c): out[i][1] = out[i][1][:-len(c)]; out[i + 1][1] += c; break
    return out


class Kokoro:
    def __init__(self, lang="us"):
        self.lex = json.loads(fetch(RAW + f"{lang}_silver.json", f"{lang}_silver.json").read_text("utf-8")); self.lex.update(json.loads(fetch(RAW + f"{lang}_gold.json", f"{lang}_gold.json").read_text("utf-8"))); self.vocab = json.loads(fetch(CFG, "kokoro_config.json").read_text("utf-8"))["vocab"]; self.voices = np.load(fetch(GH + "voices-v1.0.bin", "voices-v1.0.bin")); self.net = None; self.missing = set()
    def look(self, w):
        for k in (w, w.lower(), w.capitalize()):
            v = self.lex.get(k)
            if v is not None: return (v.get("DEFAULT") or next(iter(v.values()))) if isinstance(v, dict) else v
    def word(self, w, nxt=""):
        l = w.lower(); vow = "aeiouɪɛæʌɑɔʊəɐ"
        if w.startswith("/") and w.endswith("/"): return w[1:-1]
        if l == "a": return "ɐ"
        if l == "the": return "ði" if nxt[:1].lower() in "aeiou" and nxt else "ðə"
        p = self.look(w)
        if p: return p
        end = lambda b, d: d + (b + ("ᵻz" if b[-1] in "szʃʒʧʤ" else "s" if b[-1] in "ptkfθ" else "z"))
        for s in ("'s", "s'", "s", "es"):
            if l.endswith(s) and self.look(w[:-len(s)]): return end(self.look(w[:-len(s)]), "")
        if l.endswith("ies") and self.look(w[:-3] + "y"): return self.look(w[:-3] + "y") + "z"
        for b in (w[:-2], w[:-1], w[:-3]):
            if l.endswith("ed") and self.look(b): b = self.look(b); return b + ("ᵻd" if b[-1] in "td" else "t" if b[-1] in "pkfsʃʧθ" else "d")
        for b in (w[:-3], w[:-3] + "e", w[:-4]):
            if l.endswith("ing") and self.look(b): return self.look(b) + "ɪŋ"
        if l.endswith("ly") and self.look(w[:-2]): return self.look(w[:-2]) + "li"
        self.missing.add(w); return ""
    def line(self, pairs, voice, speed):
        """Audio for one beat, sentence by sentence, plus the phonemes of every spoken word (for alignment)."""
        mix = [(v.partition(":")[0], float(v.partition(":")[2] or 1)) for v in voice.split(",")]; pack = sum(w * self.voices[n] for n, w in mix) / sum(w for _, w in mix); out, ph, cur = [], {}, ""; flat = [(w, i, k == len(s.split()) - 1) for i, (_, s) in enumerate(pairs) for k, w in enumerate(s.split())]
        if not self.net:
            import onnxruntime as ort
            self.net = ort.InferenceSession(str(fetch(GH + "kokoro-v1.0.int8.onnx", "kokoro-v1.0.int8.onnx")), providers=["CPUExecutionProvider"])
        def flush(gap):
            nonlocal cur
            if not cur.strip(): return
            ids = [self.vocab[c] for c in cur.strip() if c in self.vocab][:500]; y = self.net.run(None, {"tokens": np.array([[0, *ids, 0]], np.int64), "style": pack[min(len(ids), len(pack) - 1)].reshape(1, 256).astype(np.float32), "speed": np.array([speed], np.float32)})[0].astype(np.float32).ravel(); on = np.flatnonzero(np.abs(y) > .012); y = y[max(on[0] - 900, 0):on[-1] + 1300]; out.append(y); out.append(np.zeros(int(gap * 24000), np.float32)); cur = ""
        for j, (w, i, last) in enumerate(flat):
            q = self.word(w, flat[j + 1][0] if j + 1 < len(flat) else ""); ph[norm(w)] = q; cur += " " + q; tail = re.search(r"[.,!?;:…]+[\"”]?$", pairs[i][0]) if last else None
            if tail: c = tail[0][0]; cur += c; c in ".!?…" and flush(.10)
        flush(0); return np.concatenate(out[:-1] if len(out) > 1 else out), ph


# ---- forced alignment
ARPA = {"ʧ": "CH", "ʤ": "JH", "ʃ": "SH", "ʒ": "ZH", "θ": "TH", "ð": "DH", "ŋ": "NG", "ɹ": "R", "j": "Y", "ɡ": "G", "ɾ": "T", "ʔ": "T", "A": "EY", "I": "AY", "O": "OW", "W": "AW", "Y": "OY", "i": "IY", "u": "UW", "ɑ": "AA", "æ": "AE", "ʌ": "AH", "ɔ": "AO", "ə": "AH", "ɛ": "EH", "ɜ": "ER", "ɪ": "IH", "ʊ": "UH", "ᵊ": "AH", "ᵻ": "IH", "ɐ": "AH", "a": "AA", "e": "EH", "o": "OW", "Q": "OW", **{c: c.upper() for c in "bdfhklmnpstvwz"}}

def align(x, sr, toks, ph):
    """Times for every spoken word: [(start, end)]. Falls back to phoneme lengths when the aligner is missing."""
    try:
        from pocketsphinx import Decoder
        from scipy.signal import resample_poly
        y = resample_poly(x, 16000, sr) if sr != 16000 else x; pcm = (np.clip(np.concatenate([np.zeros(3200), y, np.zeros(3200)]) * .9 / max(np.abs(y).max(), 1e-3), -1, 1) * 32767).astype("<i2").tobytes(); d = Decoder(samprate=16000, lm=None, loglevel="FATAL", beam=1e-80, wbeam=1e-60, pbeam=1e-80)
        for w in {t for t in toks}:
            if d.lookup_word(w) is None: p = " ".join(ARPA[c] for c in ph.get(w, "") if c in ARPA); p and d.add_word(w, p, True)
        d.set_align_text(" ".join(toks)); d.start_utt(); d.process_raw(pcm, full_utt=True); d.end_utt(); seg = [(re.sub(r"\(\d+\)$", "", s.word), s.start_frame / 100 - .2, (s.end_frame + 1) / 100 - .2) for s in d.seg() if not s.word.startswith("<") and not s.word.startswith("[")]
        k = len(seg)
        if len(toks) - 2 <= k and k and [s[0] for s in seg] == toks[:k]:   # a short last word can be missed: it fills the time that is left
            end = len(x) / sr; a = min(seg[-1][2], end - .05); m = len(toks) - k; seg += [(toks[k + i], a + (end - a) * i / m, a + (end - a) * (i + 1) / m) for i in range(m)]; return [(max(a, 0), b) for _, a, b in seg], True
    except Exception as e: print("aligner:", type(e).__name__, e, file=sys.stderr)
    n = [max(len(ph.get(t, t)), 1) for t in toks]; c = np.cumsum([0] + n) / sum(n) * len(x) / sr; return list(zip(c[:-1], c[1:])), False


def box(path, body=None):
    with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:17493" + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json"}), timeout=900) as r: return r.read()
def voicebox(name, text, seed, out):
    try: prof = {p["name"].lower(): p["id"] for p in json.loads(box("/profiles"))}
    except OSError: sys.exit("Voicebox is not running. Open the app, or set voice.engine to kokoro.")
    if name.lower() not in prof: sys.exit(f"No Voicebox profile called {name!r}. Found: {', '.join(prof)}")
    g = json.loads(box("/generate", dict(profile_id=prof[name.lower()], text=text, language="en", engine="chatterbox_turbo", seed=seed))); gid = g.get("id") or g["generation_id"]
    while True:
        s = [json.loads(l[5:]) for l in box(f"/generate/{gid}/status").decode().splitlines() if l.startswith("data:")][-1].get("status", "").lower()
        if s in ("failed", "error", "cancelled"): sys.exit("voice line failed")
        if s not in ("generating", "pending", "queued", "processing", "loading", "loading_model"): break
        time.sleep(1)
    out.write_bytes(box(f"/audio/{gid}"))


def load(p, sr=SR):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).copy()

def make(ep, root, force=False):
    """Writes voice/vo.wav (48 kHz) and words.json."""
    v = {"engine": "kokoro", "name": "am_michael", "speed": 1.05, **ep.get("voice", {})}; re_ = {k.lower(): s for k, s in v.get("respell", {}).items()}; d = root / "voice"; d.mkdir(exist_ok=True); parts, W_, t, tts, good = [], [], 0., None, 0; beats = ep["beats"]; whole = None
    if v["engine"] == "file":
        whole = load(d / "voice.wav"); on = np.flatnonzero(np.abs(whole) > .01); whole = whole[max(on[0] - 1500, 0):on[-1] + 4000]; pairs = [(b["id"], *p) for b in beats for p in say_line(b["say"], re_)]; toks = [(norm(w), i) for i, (_, _, s) in enumerate(pairs) for w in s.split()]; K = Kokoro(); ph = {w: K.word(w) for w, _ in toks}; tm, ok = align(whole, SR, [w for w, _ in toks], ph); good = ok * len(beats)
        for i, (bid, shown, _) in enumerate(pairs): q = [tm[j] for j, (_, k) in enumerate(toks) if k == i]; W_.append(dict(beat=bid, w=shown, start=round(q[0][0], 3), end=round(q[-1][1], 3)))
        parts, t = [whole], len(whole) / SR
    else:
        tts = Kokoro(v.get("lang", "us")); [tts.word(w) for b in beats for _, s in say_line(b["say"], re_) for w in s.split()]
        if tts.missing: sys.exit(f"The voice cannot say: {', '.join(sorted(tts.missing))}. Add each one to voice.respell in episode.json, as easy words or as /phonemes/.")
        for i, b in enumerate(beats):
            pairs = say_line(b["say"], re_); gap = b.get("gap", v.get("gap", .16)) if i else 0.
            if v["engine"] == "kokoro":                # a line is only spoken again when its words, voice or speed change
                f = d / f"{b['id']}_{hashlib.sha1(json.dumps([pairs, v['name'], b.get('speed', v['speed'])]).encode()).hexdigest()[:10]}.wav"; ph = {norm(w): tts.word(w) for _, s in pairs for w in s.split()}
                if force or not f.exists(): [o.unlink() for o in d.glob(f"{b['id']}_*.wav")]; sf.write(f, tts.line(pairs, v["name"], b.get("speed", v["speed"]))[0], 24000)
                x = load(f)
            else:
                f = d / f"{i + 1:02d}_{b['id']}.wav"; (force or not f.exists()) and voicebox(v["name"], " ".join(s for _, s in pairs), v.get("seed", 7) + i, f); x = load(f); on = np.flatnonzero(np.abs(x) > .006); x = x[max(on[0] - 700, 0):on[-1] + 2400]; ph = {norm(w): tts.word(w) for _, s in pairs for w in s.split()}
            toks = [(norm(w), k) for k, (_, s) in enumerate(pairs) for w in s.split() if norm(w)]; tm, ok = align(x, SR, [w for w, _ in toks], ph); good += ok; t += gap; parts += [np.zeros(int(gap * SR), np.float32), x]
            for k, (shown, _) in enumerate(pairs):
                q = [tm[j] for j, (_, m) in enumerate(toks) if m == k]
                if q: W_.append(dict(beat=b["id"], w=shown, start=round(t + q[0][0], 3), end=round(t + q[-1][1], 3)))
            t += len(x) / SR
    x = np.concatenate(parts); sf.write(d / "raw.wav", x, SR); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(d / "raw.wav"), "-af", "highpass=f=75,equalizer=f=210:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=1.2:g=2.2,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.6:attack=6:release=120:makeup=2,alimiter=limit=0.9", "-ar", str(SR), str(d / "vo.wav")], check=True)
    (root / "words.json").write_text(json.dumps(W_, indent=0, ensure_ascii=False), "utf-8"); print(f"voice: {len(x) / SR:.1f} s, {len(W_)} words, {len(W_) / (len(x) / SR) * 60:.0f} words a minute, exact word times for {good} of {len(beats)} beats")
