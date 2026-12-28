"""check.py: ears for somebody who has none. It measures what goes wrong when music is written as numbers: clashing notes, a sample that is flat, a part that speaks late,
a tune nobody can make out, a click, words that got lost. It says what is measurably off, never what sounds good.

    from kw import check as C
    C.clashes({"tune": tune, "chords": chords})                          # before rendering: notes only
    C.report({"tune": y1, "bass": y2}, {"tune": tune, "bass": bass})     # after rendering: one line per part, prints and returns it
    C.heard(y1, y2 + y3, tune)                                           # is the tune on top?

BEFORE RENDERING: parts = {name: [Note]} (seconds, MIDI)
  clashes(parts, least=.12, sevenths=False) -> [(t, length, "tune:F#5", "chords:G4")]     every minor second and minor ninth that sounds for `least` seconds; sevenths=True adds major sevenths (jazz wants them)
  counterpoint(parts, order=None) -> [(t, kind, text)]      for single lines written from high to low: parallel fifths and octaves, crossings, a line that overlaps itself, clashes. Rules of a style, not of music:
      a rock song is full of parallels.
AFTER RENDERING: x = (n,) or (n, 2) at 48 kHz, the part ALONE and before its reverb if you can
  pitch(x, notes, least=.3) -> [(Note, cents)]      how far the sound is from the note, from the strongest of its first four partials; works inside chords too. Only within +-60 cents of the note, only notes of at least `least` seconds.
      Vibrato averages out; a slide or a bend is measured as it lands.
  in_tune(fn, notes, length_s, leave=.25, **settings) -> audio      for instruments whose recordings are sharp or flat: plays the part, measures every note (one line, from .08 s) and plays it again corrected. leave = how much of the
      error stays. Notes with slide_from or bend are left alone. in_tune.report = {"before", "after"} median cents.
  late(x, notes) -> [(Note, ms)]      when the sound has 40 % of its power against where it is written. Notes that start while something louder still rings are left out. The
      engine's sax speaks about 25 ms after the written start, its violin 40, a piano 10, a synth 3: what counts is that the parts agree, so move the late ones forward by their median.
  heard(part, rest, notes=None, lo=300, hi=8000) -> [(t, bands, lead)]      note by note (or every half second): in how many of the third-octave bands the part is stronger than everything else together, and how many dB its best three stand
      out. A tune with 0 bands is not there. For a voice take lo=1000, hi=5000, where words live. who(part, others, t0, t1) names what covers it.
  clicks(x) -> [(t, size)]      single samples that jump where nothing around them does. Real clicks of a hi-hat or a vinyl crackle are found as well.
  small(x, times) -> {"full", "laptop", "phone"}      how many dB the mix rises at these moments (the kicks) with everything, with nothing under 180 Hz and with nothing under 350: is the beat still there on a phone?
  sections(parts, cuts) -> {name: [LUFS per section]}      cuts = [(name, t0, t1)]; prints a table, loudest part first in every column marked
  pulse(x, lo=60, hi=190) -> (beats a minute, steadiness 0..1)      the strongest tempo in the sound alone, without the score: what a dancer finds. Expect half or double as well.
WORDS (pip install faster-whisper; the first call fetches the model)
  words(x, model="small.en") -> [(word, start, end, probability)]      read(x, "the words") -> (share found, [(wanted, heard)])
      A recogniser knows language and guesses well: a word it misses is unclear, a word it finds is not proof. Compare with the bare voice before blaming the mix.
report(audio, notes=None, quiet=False) -> {name: {...}}      pitch, lateness and clicks of every part, one line each.

Check: python -m kw.check"""
from __future__ import annotations
import difflib, itertools, re
import numpy as np
from scipy import signal as sg
from scipy.ndimage import uniform_filter1d
from .core import SR, Note, hz, n_
_N = "C C# D Eb E F F# G Ab A Bb B".split(); _M = {}
def name(p):
    q = int(round(p)); c = round(100 * (p - q)); return _N[q % 12] + str(q // 12 - 1) + (f"{c:+d}c" if c else "")
def _mono(x): x = np.asarray(x, np.float64); return x.mean(1) if x.ndim == 2 else x

# ---------------------------------------------------------------- notes
def clashes(parts, least=.12, sevenths=False):
    parts = parts if isinstance(parts, dict) else {"": parts}; N = sorted(((q.t, q.t + q.d, q.p, k) for k, l in parts.items() for q in l)); out = []; on = []
    for a in N:
        on = [b for b in on if b[1] > a[0] + 1e-9]
        for b in on:
            d = abs(a[2] - b[2]); m = d % 12; L = min(a[1], b[1]) - a[0]
            if L >= least and (.6 < m < 1.4 or sevenths and 10.6 < m < 11.4): hi, lo = (a, b) if a[2] > b[2] else (b, a); out.append((round(a[0], 3), round(L, 3), f"{hi[3]}:{name(hi[2])}".lstrip(":"), f"{lo[3]}:{name(lo[2])}".lstrip(":")))
        on.append(a)
    return out

def counterpoint(parts, order=None):
    V = list(order or parts); out = []; T = sorted({round(q.t, 4) for k in V for q in parts[k]})
    def at(k, t): return next((q.p for q in parts[k] if q.t - 1e-3 <= t < q.t + q.d - 1e-3), None)
    G = [{k: at(k, t) for k in V} for t in T]
    for k in V:
        l = sorted(parts[k], key=lambda q: q.t); out += [(round(b.t, 3), "overlap", f"{k} starts {name(b.p)} while {name(a.p)} still sounds") for a, b in zip(l, l[1:]) if b.t < a.t + a.d - .02]
    for u, v in itertools.combinations(V, 2):
        last = None
        for t, g in zip(T, G):
            a, b = g[u], g[v]
            if a is None or b is None: last = None; continue
            if a < b and (last is None or last[:2] != (a, b)): out.append((t, "crossing", f"{u} {name(a)} is under {v} {name(b)}"))
            if last and (a - last[0]) * (b - last[1]) > 0 and round(a - b) % 12 == round(last[0] - last[1]) % 12 and round(a - b) % 12 in (0, 7):
                out.append((t, "parallel", f"{'fifths' if round(a - b) % 12 else 'octaves'} {u}/{v} {name(last[0])}/{name(last[1])} -> {name(a)}/{name(b)}"))
            last = (a, b)
    return sorted(out + [(t, "clash", f"{a} against {b} for {L:g} s") for t, L, a, b in clashes({k: parts[k] for k in V})])

# ---------------------------------------------------------------- one part
def pitch(x, notes, least=.3):
    x = _mono(x); out = []; N = 1 << 18
    for q in notes:
        if q.d < least: continue
        w = x[n_(q.t + .35 * q.d):n_(q.t + .92 * q.d)][:N]
        if len(w) < n_(.1) or np.abs(w).max() < 1e-4: continue
        X = np.abs(np.fft.rfft(w * np.hanning(len(w)), N)); r = []
        for h in (1, 2, 3, 4):
            f = float(hz(q.p)) * h
            if f > SR * .45: break
            a, b = int(f * 2 ** (-60 / 1200) * N / SR), int(f * 2 ** (60 / 1200) * N / SR) + 2; k = a + int(X[a:b].argmax()); l, m, n = np.log(X[k - 1:k + 2] + 1e-15); d = .5 * (l - n) / (l - 2 * m + n) if l - 2 * m + n < 0 else 0.; r.append((X[k], 1200 * np.log2((k + float(np.clip(d, -.5, .5))) * SR / N / f)))
        top = max(m for m, _ in r); out.append((q, round(float(np.median([c for m, c in r if m > .25 * top])), 1)))
    return out

def _praat(x, notes):
    import parselmouth
    lo, hi = float(hz(min(q.p for q in notes))) * .8, float(hz(max(q.p for q in notes))) * 1.25; pt = parselmouth.Sound(_mono(x), SR).to_pitch_ac(time_step=.005, pitch_floor=lo, pitch_ceiling=max(hi, lo * 2), voicing_threshold=.3); t, f = pt.xs(), pt.selected_array["frequency"]; out = []
    for q in notes: a, b = np.searchsorted(t, (q.t + min(.03, q.d * .3), q.t + max(.07, q.d * .85))); w = f[a:b]; w = w[w > 0]; c = 1200 * np.log2(np.median(w) / float(hz(q.p))) if len(w) > 2 else np.nan; out.append(c if abs(c) < 90 else np.nan)
    return np.array(out)

def in_tune(fn, notes, length_s, leave=.25, **kw):
    N = sorted(notes, key=lambda q: (q.t, q.p)); c = _praat(fn(N, length_s, **kw), N); by = {}
    for q, z in zip(N, c): by.setdefault(round(q.p), []).append(z)
    med = {p: float(np.nanmedian(v)) if np.isfinite(v).any() else 0. for p, v in by.items()}; d = [z if np.isfinite(z) else med[round(q.p)] for q, z in zip(N, c)]
    y = fn([q if {"slide_from", "bend"} & set(q.art or {}) else Note(q.t, q.d, q.p - (1 - leave) * z / 100, q.v, q.art) for q, z in zip(N, d)], length_s, **kw); e = _praat(y, N); in_tune.report = {k: round(float(np.nanmedian(v)), 1) if np.isfinite(v).any() else None for k, v in (("before", c), ("after", e))}; return y

def late(x, notes, lo=200, hi=6000, w=.18):
    e = np.convolve(sg.sosfiltfilt(sg.butter(2, [lo, hi], "bp", fs=SR, output="sos"), _mono(x)) ** 2, np.ones(96) / 96, "same")[::24]; out = []; seen = set()
    for q in sorted(notes, key=lambda q: q.t):
        k = round(q.t, 3)
        if k in seen: continue
        seen.add(k); i = int(q.t * 2000); a = e[max(0, i - 100):max(0, i - 20)]; s = e[max(0, i - 20):i + int(w * 2000)]
        if len(s) < 100: continue
        base = float(np.median(a)) if len(a) >= 40 else 0.; pk = float(s.max())
        if pk <= max(base * 6, 1e-10): continue
        out.append((q, round((int(np.argmax(s > base + .4 * (pk - base))) - min(i, 20)) / 2, 1)))
    return out

def clicks(x, sens=40.0, size=.004):
    x = np.asarray(x, np.float64); x = x[:, None] if x.ndim == 1 else x; w = []
    for c in range(x.shape[1]):
        d = np.abs(np.diff(x[:, c], 4)); r = d / (uniform_filter1d(d, 481) + 2e-5)
        for i in np.flatnonzero((r > sens) & (d > size)): w.append((int(i) + 2, float(d[i])))
    out = []
    for i, d in sorted(w):
        if out and i - out[-1][0] <= 480: out[-1] = max(out[-1], (i, d), key=lambda a: a[1])
        else: out.append((i, d))
    return [(round(i / SR, 4), round(d, 4)) for i, d in out]

# ---------------------------------------------------------------- one part among the others
def _bands(x, lo, hi, hop=1200, n=4096):
    fc = lo * 2 ** (np.arange(int(np.floor(3 * np.log2(hi / lo) + 1e-6)) + 1) / 3); m = max(1, (len(x) - n) // hop + 1); x = np.pad(x, (0, max(0, n - len(x)))); f = np.fft.rfftfreq(n, 1 / SR); ix = [np.flatnonzero((f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))) for c in fc]; w = np.hanning(n); out = np.zeros((m, len(fc)))
    F = np.lib.stride_tricks.sliding_window_view(x, n)[::hop]
    for a in range(0, m, 500): X = np.abs(np.fft.rfft(F[a:a + 500] * w, axis=1)) ** 2; out[a:a + len(X)] = np.stack([X[:, i].sum(1) for i in ix], 1)[:m - a]
    return out, (np.arange(m) * hop + n / 2) / SR

def heard(part, rest, notes=None, lo=300, hi=8000):
    a, b = _mono(part), _mono(rest); n = min(len(a), len(b)); A, t = _bands(a[:n], lo, hi); B, _ = _bands(b[:n], lo, hi); r = np.clip(10 * np.log10(A / (B + 1e-9) + 1e-6), -60, 60); on = A.sum(1) > A.sum(1).max() * 1e-3; out = []
    spans = sorted({(q.t, q.t + min(q.d, 1.5)) for q in notes}) if notes else [(k, k + .5) for k in np.arange(0, n / SR, .5)]
    for u, v in spans:
        k = np.flatnonzero((t >= u) & (t < max(v, u + .06)) & on)
        if len(k): out.append((round(float(u), 3), round(float((r[k] > 0).sum(1).mean()), 1), round(float(np.sort(r[k], 1)[:, -3:].mean()), 1)))
        elif notes: out.append((round(float(u), 3), 0.0, -60.0))
    return out

def who(part, others, t0, t1, lo=1000, hi=5000, top=4):
    """[(name, dB against the part)] of the loudest others between lo and hi"""
    s = sg.butter(4, [lo, hi], "band", fs=SR, output="sos"); a, b = n_(t0), n_(t1); e = lambda y: 10 * np.log10(np.mean(sg.sosfilt(s, _mono(y)[max(0, a - 2400):b])[min(a, 2400):] ** 2) + 1e-12); m = e(part)
    return sorted(((k, round(float(e(y) - m), 1)) for k, y in others.items()), key=lambda q: -q[1])[:top]

def small(x, times):
    x = _mono(x); out = {}; rms = lambda y: 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9) if len(y) else np.nan
    for k, f in (("full", 0), ("laptop", 180), ("phone", 350)): y = sg.sosfilt(sg.butter(4, f, "hp", fs=SR, output="sos"), x) if f else x; out[k] = round(float(np.nanmedian([min(60., rms(y[n_(t):n_(t + .05)]) - rms(y[n_(max(0, t - .06)):n_(max(.001, t - .012))])) for t in times])), 1)
    return out

def sections(parts, cuts, quiet=False):
    from . import fx as F
    R = {k: [round(F.lufs(np.asarray(y)[n_(a):n_(b)]), 1) if n_(b) - n_(a) > 4800 and np.abs(np.asarray(y)[n_(a):n_(b)]).max(initial=0) > 1e-5 else None for _, a, b in cuts] for k, y in parts.items()}
    if not quiet:
        top = [max((r[i] for r in R.values() if r[i] is not None), default=None) for i in range(len(cuts))]; w = max(map(len, R), default=4); print(" " * w, *(f"{c[0][:8]:>8s}" for c in cuts))
        for k, r in R.items(): print(f"{k:{w}s}", *(f"{'.' if v is None else f'{v:.1f}' + ('*' if v == top[i] else ''):>8s}" for i, v in enumerate(r)))
    return R

def pulse(x, lo=60, hi=190):
    x = _mono(x); o = 0
    for a, b in ((35, 120), (2000, 9000)):
        y = sg.sosfiltfilt(sg.butter(3, (a, b), "bandpass", fs=SR, output="sos"), x); m = len(y) // 240; e = (y[:m * 240].reshape(m, 240) ** 2).mean(1)
        if e.max() < 1e-12: continue
        d = np.maximum(0, np.diff(np.log(e + 1e-6 * e.max()))); o = o + d / (d.std() + 1e-9)
    if np.ndim(o) == 0: return 0.0, 0.0
    o = o - o.mean(); ac = sg.fftconvolve(o, o[::-1])[len(o) - 1:]; B = np.arange(lo, hi, .25); s = [sum(np.interp(k * 60 / b * 200, np.arange(len(ac)), ac) for k in (1, 2, 4)) / ac[0] / 3 for b in B]; i = int(np.argmax(s)); return float(B[i]), round(float(s[i]), 2)

# ---------------------------------------------------------------- words
def words(x, model="small.en", prompt=None, lang="en"):
    try: from faster_whisper import WhisperModel
    except ImportError as e: raise ImportError("kw.check.words needs `pip install faster-whisper`") from e
    if model not in _M: _M[model] = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=2)
    y = _mono(x); y = sg.resample_poly(y / (np.abs(y).max() + 1e-9) * .6, 1, 3).astype(np.float32); s, _ = _M[model].transcribe(y, language=lang, beam_size=5, word_timestamps=True, temperature=0., max_new_tokens=60 if len(y) < 12 * 16000 else 220, condition_on_previous_text=False, initial_prompt=prompt)      # the token limit keeps it from looping on held notes
    return [(w.word.strip(), round(float(w.start), 2), round(float(w.end), 2), round(float(w.probability), 2)) for z in s for w in z.words or []]

_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); _TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
def _plain(t):
    say = lambda n: _ONES[n] if n < 20 else _TENS[n // 10 - 2] + (" " + _ONES[n % 10] if n % 10 else "") if n < 100 else str(n)
    t = re.sub(r"\[[^\]]*\]", " ", t.lower().replace("\u2019", "'").replace("-", " ")); t = re.sub(r"\d+", lambda m: say(int(m[0])), t); return [re.sub(r"in'$", "ing", w).strip("'") for w in re.sub(r"[^\w' ]", " ", t).split() if w.strip("'")]

def read(x, text, model="small.en", lang="en"):
    a, b = _plain(text), _plain(" ".join(w[0] for w in words(x, model, lang=lang))); m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return round(sum(k.size for k in m.get_matching_blocks()) / max(1, len(a)), 3), [(" ".join(a[i:j]), " ".join(b[k:l])) for op, i, j, k, l in m.get_opcodes() if op != "equal"]

# ---------------------------------------------------------------- all of it
def report(audio, notes=None, quiet=False):
    out = {}; notes = notes or {}
    for k, x in audio.items():
        r = dict(clicks=clicks(x)); s = f"{k:16s} clicks {len(r['clicks'])}" + (f" (first {r['clicks'][0][0]} s)" if r["clicks"] else "")
        if notes.get(k):
            p, l = pitch(x, notes[k]), late(x, notes[k]); c = np.array([v for _, v in p]); m = np.array([v for _, v in l])
            if len(c): w = max(p, key=lambda q: abs(q[1])); r.update(cents=float(np.median(c)), spread=float(np.percentile(np.abs(c - np.median(c)), 75)), worst=(w[0].t, w[0].p, w[1])); s += f" | pitch {r['cents']:+5.1f} cents +-{r['spread']:.1f}, worst {name(w[0].p)} at {w[0].t:.2f} s {w[1]:+.0f} (n={len(c)})"
            if len(m): r.update(ms=float(np.median(m)), ms_spread=float(np.percentile(np.abs(m - np.median(m)), 75))); s += f" | speaks {r['ms']:+.1f} ms +-{r['ms_spread']:.1f} (n={len(m)})"
        out[k] = r
        if not quiet: print(s)
    return out

def _tone(notes, L, cents=0.0, ms=0.0):
    x = np.zeros(n_(L))
    for q in notes: a = n_(q.t + ms / 1000); t = np.arange(n_(q.d)) / SR; f = float(hz(q.p + cents / 100)); y = sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, 7)) * np.minimum(1, t / .003) * np.minimum(1, (q.d - t) / .01) * q.v * .2; x[a:a + len(y)] += y[:len(x) - a]
    return x

def _selftest():
    ns = [Note(.2 + .6 * i, .5, p, .8) for i, p in enumerate((60, 64, 67, 72))]; x = _tone(ns, 3, 14, 12); x[n_(1.234)] += .3; r = report({"a": x}, {"a": ns}); ok = abs(r["a"]["cents"] - 14) < 1 and abs(r["a"]["ms"] - 14) < 2 and [round(t, 3) for t, _ in r["a"]["clicks"]] == [1.234]
    lo = _tone([Note(0, 3, 40, .8)], 3); h = heard(x, lo, ns); g = heard(x * .001, x + lo, ns); ok &= min(b for _, b, _ in h) > 5 and max(b for _, b, _ in g) == 0; print("heard on top:", h[0], " covered:", g[0], who(x * .1, {"same": x, "low": lo}, .2, .7))
    c = clashes({"a": [Note(0, 1, 60)], "b": [Note(.5, 1, 73), Note(.5, 1, 64)]}); ok &= [q[2:] for q in c] == [("b:C#5", "a:C4")]; k = [q[1] for q in counterpoint({"s": [Note(0, 1, 67), Note(1, 1, 69)], "b": [Note(0, 1, 60), Note(1, 1, 62)]})]; ok &= k == ["parallel"]; print(c, k)
    t = np.arange(0, 12, .5); y = np.zeros(n_(12.5)); d = np.arange(n_(.2)) / SR
    for u in t: y[n_(u):n_(u) + len(d)] += np.sin(2 * np.pi * 60 * d) * np.exp(-d / .05) + .2 * np.sin(2 * np.pi * 4000 * d) * np.exp(-d / .01)
    q = pulse(y); s = small(y, t[1:]); ok &= min(abs(q[0] - v) for v in (60, 120)) < 1 and s["full"] > 20; print("pulse", q, "small speakers", s); sections({"a": np.stack([x, x], 1), "low": np.stack([lo, lo], 1)}, [("one", 0, 1.5), ("two", 1.5, 3)]); print("CHECK OK" if ok else "CHECK FAILED"); return bool(ok)

if __name__ == "__main__":
    import sys
    sys.exit(not _selftest())
