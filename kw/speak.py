"""speak.py: somebody says a line, on this machine, for nothing, and you are told when every syllable of it happens.
That second half is why it is here: kw.voice and kw.sung need to know where each vowel starts, and guessing it from the sound is what goes wrong most.

    from kw import speak, sung, voice as V
    x, S = speak.say("Stairs again.", "bf_isabella", speed=.8)          # x mono float32 48 kHz; S = [kw.voice.Seg], one per syllable
    y = sung.croon(x, S, notes, 8)          # or V.sing(x, S, notes, 8), V.chops(x, S), mouth.syllable_kit: they all take the pair

NEEDS (nothing is in the repository): the open speech model Kokoro-82M in its version that also gives out phoneme lengths.
    pip install onnxruntime kokoro-onnx            (kokoro-onnx turns English text into phonemes; not needed if you always pass ph=)
    python -m kw.speak --get                       (model.onnx 326 MB + eight voices of .5 MB, from huggingface.co/onnx-community, into instruments/speech)
    python -m kw.speak --get bm_lewis if_sara      (more voices; `python -m kw.speak --list` names all 55)
No key, no service, no GPU. A line is made once and stays in out/cache.

say(text, voice="bf_isabella", speed=1, ph=None, lang="en-gb", late=.075, level=.8) -> (x, [Seg])
    voice   first letter: a American, b British, e Spanish, f French, h Hindi, i Italian, j Japanese, p Portuguese, z Chinese; second: f or m.
            A mixture is somebody who does not exist: {"bm_george": .6, "bm_lewis": .4} or "bm_george*.6+bm_lewis*.4".
    speed   .7 to .85 for singing (long vowels stretch better), 1 for talking.
    ph      the phonemes yourself (IPA, ˈ before a stressed vowel, ː after a long one), when the text comes out wrong. Then text is not used.
            A | between syllables sets the cuts by hand: ph="stˈeəz| ɐ|ɡˈɛn." Otherwise syllables() cuts.
    Each Seg carries .syl (its phonemes) .cons .vow .word. ALWAYS print S once and compare the count with your notes.
younger(x, S, st=4) -> (x, S)      the tape run st semitones faster: a shorter throat, not a shifted formant. Ask for the line slowly
    (speed .7) and play it back faster: 4 is about seven years old, 10 is a doll, -3 is a bigger man.
syllables(tokens, x=None, cuts=None) -> [Seg]      tokens = [(phoneme sign, start s, end s), ...] with " " and punctuation between words, from any aligner
    that writes espeak-style IPA. With x (mono 48 kHz) the edges are hung on what is heard: vowels start where the voice starts after p t k f s h.
repair(x, tokens, late=.075) -> tokens      this model's own clock runs late by 60 to 100 ms. It is put back and b d g p t k are moved to their real bursts.
words(S) -> [(start, end)] of every word.

LIMITS  English is what this was used for; other languages speak, but the syllable cutter only knows English onsets. The model reads, it does not act. Lines beyond 500 phonemes must be split.
The lateness was measured twice (75 ms on 150 consonants, 85 ms on 28 lines). If your consonants sit off, measure and pass late=.
Check: python -m kw.speak"""
from __future__ import annotations
import hashlib, json, os, sys
import numpy as np
from scipy import signal as sg
from .core import SR, HOME, WORK
from . import voice as V
DIR = os.path.join(HOME, "instruments", "speech", "kokoro")
URL = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX-timestamped/resolve/main/"
START = "bf_isabella bf_emma bf_lily bm_george bm_fable af_heart af_bella am_michael".split()
NAMES = ("af_alloy af_aoede af_bella af_heart af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa bf_alice bf_emma bf_isabella bf_lily bm_daniel bm_fable bm_george bm_lewis "
         "ef_dora em_alex em_santa ff_siwis hf_alpha hf_beta hm_omega hm_psi if_sara im_nicola jf_alpha jf_gongitsune jf_nezumi jf_tebukuro jm_kumo pf_dora pm_alex pm_santa zf_xiaobei zf_xiaoni zf_xiaoxiao zf_xiaoyi zm_yunjian zm_yunxi zm_yunxia zm_yunyang").split()
VOW = set("aɑɐɒæəɚɛɜeiɪoɔuʊʌᵻɘɨᵊ"); STRESS = set("ˈˌ"); LONG = "ː"; UNV = set("ptkfsʃθhʧ"); BURST = set("bdɡptkʤʧ"); SEP = set(" ,.?!;:\"()\u2026\u2014\u201c\u201d")
ONSET = set("θɹ kw tw st fl pl tɹ kɹ bɹ dɹ sp sk sl sm sn sw kl ɡl ɡɹ pɹ fɹ hj".split())
NAME = [("ɑː", "a"), ("iː", "i"), ("uː", "u"), ("ɔː", "o"), ("ɜː", "er"), ("aɪ", "a"), ("aʊ", "a"), ("eɪ", "e"), ("əʊ", "o"), ("oʊ", "o"), ("eə", "e"), ("ɪə", "i"), ("ɔɪ", "o"), ("æ", "ae"), ("ɛ", "e"), ("e", "e"), ("ʌ", "a"), ("ɐ", "a"), ("ɒ", "o"), ("ʊ", "u"),
        ("ɪ", "i"), ("i", "i"), ("ə", "er"), ("a", "ae"), ("ɑ", "a"), ("ɔ", "o"), ("u", "u"), ("o", "o")]
_PAIR = {n for n, _ in NAME}; _M = {}

# ---------------------------------------------------------------- the model
def _need(f):
    p = os.path.join(DIR, f)
    if not os.path.exists(p): raise FileNotFoundError(f"kw.speak: {f} is not in {DIR}. `python -m kw.speak --get{' ' + os.path.basename(f)[:-4] if f.endswith('.bin') else ''}` fetches it")
    return p

def _model():
    if "s" not in _M:
        f = _need("model.onnx")
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.inter_op_num_threads = 1; _M["s"] = ort.InferenceSession(f, o, providers=["CPUExecutionProvider"])
    return _M["s"]

def _ids(ph):
    if "v" not in _M: _M["v"] = json.load(open(_need("tokenizer.json"), encoding="utf-8"))["model"]["vocab"]
    bad = sorted({c for c in ph if c not in _M["v"]})
    if bad: raise ValueError(f"kw.speak: the model has no sign for {bad} in {ph!r}")
    if len(ph) > 505: raise ValueError(f"kw.speak: {len(ph)} phonemes in one line, 505 at most; split it")
    return [_M["v"][c] for c in ph]

def phonemes(text, lang="en-gb"):
    """English text -> the signs the model reads."""
    try: from kokoro_onnx.tokenizer import Tokenizer
    except ImportError as e: raise ImportError("kw.speak: turning text into phonemes needs `pip install kokoro-onnx`; or write them yourself and pass ph=") from e
    if "t" not in _M: _M["t"] = Tokenizer()
    return _M["t"].phonemize(text, lang)

def _style(voice, n):
    if isinstance(voice, str): voice = {a.split("*")[0].strip(): float(a.split("*")[1]) if "*" in a else 1.0 for a in voice.split("+")}
    t = sum(voice.values()); return sum(np.fromfile(_need(f"voices/{k}.bin"), np.float32).reshape(-1, 256)[n] * (w / t) for k, w in voice.items()).astype(np.float32).reshape(1, 256)

def _run(ph, voice, speed):
    """-> 24 kHz waveform, [(sign, start, end)] by the model's own clock"""
    ids = _ids(ph); w, d = _model().run(None, dict(input_ids=np.array([[0, *ids, 0]], np.int64), style=_style(voice, len(ids)), speed=np.array([speed], np.float32)))[:2]
    w = np.asarray(w, float).ravel(); d = np.asarray(d, float).ravel(); e = np.concatenate([[0], np.cumsum(d)]) * (len(w) / d.sum()) / 24000; return w, [(c, float(e[i + 1]), float(e[i + 2])) for i, c in enumerate(ph)]

def say(text=None, voice="bf_isabella", speed=1.0, ph=None, lang="en-gb", late=.075, level=.8):
    hand = None
    if ph and "|" in ph: hand = ph.split("|"); ph = ph.replace("|", "")
    d = os.path.join(WORK, "out", "cache"); f = os.path.join(d, "speak_" + hashlib.sha1(json.dumps([text if ph is None else None, ph, voice, speed, lang], sort_keys=True).encode()).hexdigest()[:16] + ".npz")
    if os.path.exists(f): z = np.load(f); x, tok = z["x"], [(c, float(a), float(b)) for c, (a, b) in zip(str(z["ph"]), z["t"])]
    else:
        ph = ph or phonemes(text, lang); w, tok = _run(ph, voice, speed); x = sg.resample_poly(w, 2, 1).astype(np.float32); x /= max(1e-6, float(np.abs(x).max())); os.makedirs(d, exist_ok=True)
        np.savez(f[:-4] + ".part.npz", x=x, ph="".join(q[0] for q in tok), t=np.array([q[1:] for q in tok])); os.replace(f[:-4] + ".part.npz", f)
    return x * np.float32(level), syllables(repair(x, tok, late) if late is not None else tok, x, hand)

def younger(x, S, st=4.0):
    import soxr
    r = 2 ** (st / 12); return soxr.resample(np.asarray(x, np.float32), SR * r, SR, quality="VHQ"), [V.Seg(*(q / r for q in z), syl=z.syl, cons=z.cons, vow=z.vow, word=z.word, tight=z.tight) for z in S]

# ---------------------------------------------------------------- when things happen
def repair(x, tokens, late=.075):
    x = np.asarray(x, float); f0 = V.analyse(x.astype(np.float32)).f0; q = lambda z, n: np.sqrt(np.convolve(z ** 2, np.ones(n) / n, "same")) + 1e-5
    lv = q(x, 480); on = np.flatnonzero(lv > lv.max() * .06)[0] / SR; h = 20 * np.log10(q(sg.sosfilt(sg.butter(2, 2000, "highpass", fs=SR, output="sos"), x), 192)[::48]); d = np.concatenate([h[8:] - h[:-8], np.zeros(8)])
    out = [[c, max(0., a - late), max(0., b - late)] for c, a, b in tokens]; quiet = SEP | STRESS; k = next(i for i, z in enumerate(out) if z[0] not in quiet)
    if out[k][0] not in UNV:                                        # the breath before the first word is not the word
        v = [i for i in range(max(0, int((out[k][1] - .2) / .005)), len(f0) - 5) if (f0[i:i + 5] > 0).all()]; on = v[0] * .005 if v else on
    out[k][1] = min(max(on - .008, out[k][1] - .2), out[k][2] - .02)
    for i, z in enumerate(out):
        if z[0] in BURST and i + 1 < len(out) and i > k:
            a, e = int((z[1] - .03) * 1000), int((z[2] + .05) * 1000); j = a + int(np.argmax(d[a:e])) if e > a and a < len(d) else a
            if e > a and j < len(d) and d[j] > 12: b = (j + 4) / 1000; z[1] = min(z[1], b - .035); z[2] = max(b + (.03 if z[0] in UNV else .012), z[1] + .03)
    for a, b in zip(out, out[1:]):                                  # no gaps and no overlaps
        if b[0] not in STRESS and a[2] != b[1]: b[1] = a[2] if a[0] not in SEP else b[1]; b[2] = max(b[2], b[1] + .01)
    m = 0.
    for z in out: s = z[0] in SEP; z[1] = z[1] if s else max(z[1], m); z[2] = max(z[2], z[1] + .005); m = m if s else z[2]
    return [tuple(z) for z in out]

def _cut(W):
    """one word's tokens -> its syllables' tokens. A cluster at the start stays whole; inside, one consonant (or a real English onset) opens the next syllable."""
    nuc, i = [], 0
    while i < len(W):
        if W[i][0] in VOW:
            k = i + 1
            while k < len(W) and (W[k][0] in VOW and W[k - 1][0] != LONG and "".join(x[0] for x in W[i:k + 1]) in _PAIR or W[k][0] == LONG): k += 1
            nuc.append((i, k)); i = k
        else: i += 1
    if not nuc: return []
    st = [0]
    for (_, a1), (b0, _) in zip(nuc, nuc[1:]):
        cs = [q for q in range(a1, b0) if W[q][0] not in STRESS]; s = cs[-2] if len(cs) >= 2 and W[cs[-2]][0] + W[cs[-1]][0] in ONSET else cs[-1] if cs else b0
        mk = [q for q in range(a1, b0) if W[q][0] in STRESS]; st.append(min(s, mk[-1]) if mk and mk[-1] <= s else s)
    return [W[a:b] for a, b in zip(st, st[1:] + [len(W)])]

def syllables(tokens, x=None, cuts=None):
    T = [(c, float(a), float(b)) for c, a, b in tokens]; G = []; wi = 0
    if cuts is not None:
        flat = "".join(c for c, *_ in T); i = 0
        if "".join(cuts) != flat: raise ValueError(f"kw.speak: the cuts {'|'.join(cuts)} are not the line {flat}")
        for c in cuts:
            z = T[i:i + len(c)]; i += len(c); lead = next((k for k, q in enumerate(z) if q[0] not in SEP), len(z)); wi += bool(G) and (lead > 0 or T[i - len(c) - 1][0] in SEP); z = [q for q in z if q[0] not in SEP]
            if z: G.append((wi, z))
    else:
        w = []
        for q in T + [(" ", 0, 0)]:
            if q[0] in SEP: C = _cut(w); G += [(wi, z) for z in C]; wi += bool(C); w = []
            else: w.append(q)
    A = V.analyse(np.asarray(x, np.float32)) if x is not None else None; fr = lambda s: max(0, int(s / .005)); out = []
    for n, (wi, z) in enumerate(G):
        v = [i for i, q in enumerate(z) if q[0] in VOW]
        if not v: raise ValueError(f"kw.speak: no vowel in {''.join(q[0] for q in z)!r}")
        j0 = j1 = v[0]
        while j1 + 1 < len(z) and (z[j1 + 1][0] in VOW or z[j1 + 1][0] == LONG): j1 += 1
        s0 = j0 - 1 if j0 and z[j0 - 1][0] in STRESS else j0; a, e, vs, ve = z[0][1], z[-1][2], z[s0][1], z[j1][2]; pre = [q[0] for q in z[:s0] if q[0] not in STRESS]; coda = [q[0] for q in z[j1 + 1:] if q[0] not in STRESS]
        core = "".join(q[0] for q in z[j0:j1 + 1]); last = n == len(G) - 1; wend = last or G[n + 1][0] != wi
        if A is not None:
            F = A.f0
            if wend and not set(coda) & UNV: q = np.flatnonzero(F[fr(vs):fr(e) + 1] > 0); e = min(e, vs + (q[-1] + 6) * .005) if len(q) else e      # the voice may stop before the model's edge
            if pre and pre[-1] in UNV:                              # the vowel starts where the voice starts
                k = [q for q in range(fr(vs) - 12, fr(vs) + 14) if 0 <= q < len(F) - 3 and (F[q:q + 3] > 0).all() and (q == 0 or F[q - 1] == 0)]
                if k: vs = min(k[0] * .005 + .004, ve - .04)
            if pre and pre[-1] in "jw": vs = min(vs, max(a, z[s0 - 1][1]) + .055)      # "you" lands in the middle of its y, not after it
            D = A.db[fr(vs):fr(ve) + 1]
            if last and len(D):                                     # nor does a vowel go on once it has died away
                k = int(np.argmax(D)); pk = D[k]
                while k < len(D) - 1 and D[k] > pk - 11: k += 1
                if k < len(D) - 1: ve = max(vs + k * .005, vs + .06); e = min(e, ve + .05) if not coda else e
        out.append(V.Seg(a, max(e, ve), min(vs, ve - .02) if not pre else vs, max(ve, vs + .03), syl="".join(q[0] for q in z if q[0] not in STRESS), cons="".join(pre), vow=next((m for k, m in NAME if core.startswith(k)), "a"), word=wi))
    return out

def words(S): return [(min(s[0] for s in S if s.word == w), max(s[1] for s in S if s.word == w)) for w in sorted({s.word for s in S})]

# ---------------------------------------------------------------- getting it, checking it
def get(voices=()):
    import urllib.request
    for f, src in [("model.onnx", "onnx/model.onnx"), ("tokenizer.json", "tokenizer.json")] + [(f"voices/{v}.bin", f"voices/{v}.bin") for v in dict.fromkeys(voices or START)]:
        p = os.path.join(DIR, f)
        if os.path.exists(p): continue
        os.makedirs(os.path.dirname(p), exist_ok=True); print("fetching", f, flush=True)
        with urllib.request.urlopen(URL + src, timeout=60) as r, open(p + ".part", "wb") as o:
            size = int(r.headers.get("Content-Length") or 0); n = 0
            while b := r.read(1 << 20): o.write(b); n += len(b)
        if size and n != size: raise OSError(f"{f}: {n} of {size} bytes came; run it again")
        os.replace(p + ".part", p)
    print("speech is in", DIR)

def _selftest():
    T = lambda s, d=.08: [(c, .1 + d * i, .1 + d * (i + 1)) for i, c in enumerate(s)]; n = lambda s: [z.syl for z in syllables(T(s))]
    a = n("stˈeəz ɐɡˈɛn, ˈɪndʌstɹi pˈəʊɪt."); ok = a == ["steəz", "ɐ", "ɡɛn", "ɪn", "dʌ", "stɹi", "pəʊ", "ɪt"] or a == ["steəz", "ɐ", "ɡɛn", "ɪn", "dʌs", "tɹi", "pəʊ", "ɪt"]; print("syllables", a, ok)
    b = [z.syl for z in syllables(T("stˈeəz ɐɡˈɛn"), cuts=["stˈeəz", " ɐɡ", "ˈɛn"])]; ok &= b == ["steəz", "ɐɡ", "ɛn"]; print("by hand  ", b)
    if os.path.exists(os.path.join(DIR, "model.onnx")): x, S = say(ph="stˈeəz ɐɡˈɛn."); ok &= len(S) == 3 and len(x) > SR // 2; print("model    ", S, round(len(x) / SR, 2), "s")
    else: print("model     not here; python -m kw.speak --get")
    print("SPEAK OK" if ok else "SPEAK FAILED"); return ok

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--get" in a: get([v for v in a if not v.startswith("-")])
    elif "--list" in a: print("\n".join(f"{'here ' if os.path.exists(os.path.join(DIR, 'voices', v + '.bin')) else '     '}{v}" for v in NAMES))
    else: sys.exit(not _selftest())
