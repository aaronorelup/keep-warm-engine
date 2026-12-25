"""kw.melody: tunes taken from somewhere better than your own head. Steal one from a performance or a spoken line, answer it, vary it, measure it.
from kw import melody as Me

WHY  An agent that writes notes out of nothing writes scales and arpeggios. A person humming into a phone does not. Take the notes from a performance, then change them
  with the tools below. Nothing here says whether a tune is good: report() counts, people judge.
  Notes are core.Note (seconds, MIDI pitch as a float, so quarter tones are fine: 69.5 is a quarter tone above A4).

FROM SOUND
  steal(audio, grid=None, unit=.25, strength=1, at=0, scale=None, shape="marks", conf=0, fmin=65, fmax=1100, min_note=.07, split=4) -> [Note]
      audio: one voice or one instrument alone, one note at a time (path, array or V.Voice). A full mix or chords give nonsense, with low conf.
      grid=None: as performed. With a Grid: onsets and lengths move to steps of `unit` beats, `strength` 0..1 of the way; the recording starts at beat `at`.
      scale="D dorian": pitches move to it. None: as sung, cents and all.
      shape="marks": art slide_from, glide, fall, vib, vib_rate where they were heard, which every kw instrument plays.  "bend": the whole pitch line as art bend. None: bare notes.
      art conf 0..1 on every note: how clean, steady, long and loud it was. conf=.5 drops what is under. LOOK AT THE LOW ONES first. High is no promise: a clean octave error, or one note cut in two, scores 1.
      split = dB the level must jump up again to count as a new note on the same pitch: lower for soft "la la la", higher for shaky voices.
  from_speech(audio, scale="A minor", segs=None, text=None, lang="en", n=None, center=None, stretch=None, span=12, leap=7, land=1, grid=None, unit=.5, at=0, beats=None) -> [Note]
      the rise and fall of a spoken line as a tune: one note per syllable, in the scale, in the line's own rhythm. art syl = the syllable, art said = the pitch it was spoken on.
      stretch: how much the spoken jumps are widened (2) or flattened (.5). None: so that the middle jump is a step (2 semitones); lively talkers jump like a siren otherwise. span, leap: widest range and jump in semitones. center: MIDI, default 5 above the speaker. land: scale degree of the last
      note (None = wherever the voice went). With a grid every syllable gets its own step of `unit` beats; beats= makes the line that long.
      The line can sing its own tune:  segs = V.syllables(f, "the words"); V.sing(f, segs, Me.from_speech(f, "A minor", segs), length)
  rows(notes, grid) -> [(beat, dur, "A4", vel[, art]), ...]      the tune as text to paste into a song and edit; Grid.seq reads it. Quarter tones stay numbers.

CALL AND RESPONSE
  answer(notes, scale, kind="land", land=None, at=None, by=-2) -> [Note]      a reply. land = the scale degree it ends on; None: home, or the fifth if the call was home already.
      "land"    same rhythm, same beginning, bends away to another ending      "mirror"  same rhythm, up becomes down
      "move"    the same shape `by` scale steps away                            "echo"    silent until the call's last few notes, which come back and resolve
      "sparse"  only the notes that weigh most, longer
      at = when the reply starts (s). None = right after the call; for whole bars pass at=g.sec(beat).
  answers(notes, scale, **same) -> {kind: notes}      all five, to choose from.

VARIATIONS
  vary(notes, how, scale=None, **k) -> [Note]      with scale= the moves are in scale steps, otherwise in semitones.
      "invert" axis=first note      "reverse"      "displace" by=seconds, wrap=length of the loop in s or None      "fragment" n=3, times=4, start=0, move=0 (steps per repeat)
      "augment" by=2 (.5 = twice as fast)      "octave" by=1, which="all"|"last"|"odd"|"high"      "ending" land=5, n=2 (how many notes turn)      "move" by=steps

SCALES
  scale("D dorian") -> Scale      root + name; the root may carry an octave, or be a number: scale((62.5, "bayati")); your own: scale(("D", [0, 150, 350, 500, 700])) in cents.
      .snap(p)  .step(p) -> index  .pitch(index)  .degree(p) -> 1..n  .pitches(low, high)  .cents  .root
  snap(notes, scale, amount=1) -> [Note]      SCALES holds them all, in cents above the root:
      modes: major dorian phrygian lydian mixolydian minor locrian, harmonic minor, melodic minor, harmonic major, phrygian dominant, double harmonic, hungarian minor, lydian dominant, altered
      five and six notes: major pentatonic, minor pentatonic, blues, hirajoshi, insen, iwato, yo, ryukyu, whole tone      eight and more: diminished, chromatic, quarter tones
      maqam on the 24-step grid (theory; players shade the neutral notes by ear and region): rast bayati saba hijaz sikah huzam nahawand nikriz suznak, kurd (= phrygian), ajam (= major)
      gamelan, IDEALISED, no gamelan is tuned like this: slendro (5 equal steps), pelog (7 of 9 equal steps), pelog bem, pelog barang (five of those)
      others: just major, seven equal, harmonics (8th to 16th)
  Instruments that take a scale NAME of their own (V.hardtune, S.arp) know only twelve-tone ones. Give V.hardtune Notes from here instead.

FACTS
  report(notes, bpm=120, scale=None) -> dict that prints as text: range, how often the top note comes and where, share of rests, repeated cells, steps against leaps, rhythm
      values, where it starts and lands. Measurements, never a mark. Compare them with a tune you admire.

LIMITS  steal, measured on made-up voices and kw instruments: within 20 cents and 20 ms on clean lines, vibrato up to 1.3 semitones each way, 16 notes a second; sung consonants
  put starts up to 40 ms early. Soft repeats of one pitch join (lower split); breaths and ornaments inside a note can cut it (raise split). What it hears is what sounds: a lead with a sub or an organ reads an octave low; move it with
  vary "octave". On plain speech it works but conf is low: that is what from_speech is for. Without text= the syllable count is a guess: pass text or n.
  Real singers: check rows() by ear.  python -m kw.melody runs the check.
"""
from __future__ import annotations
import copy, math, re
from fractions import Fraction
import numpy as np
from .core import SR, Note, Grid, midi, p as _p
from . import voice as V
from .mouth import _segs
FP = V.FP

# ====================================================================================================== scales
SCALES = {
    "major": (0, 200, 400, 500, 700, 900, 1100), "dorian": (0, 200, 300, 500, 700, 900, 1000), "phrygian": (0, 100, 300, 500, 700, 800, 1000), "lydian": (0, 200, 400, 600, 700, 900, 1100),
    "mixolydian": (0, 200, 400, 500, 700, 900, 1000), "minor": (0, 200, 300, 500, 700, 800, 1000), "locrian": (0, 100, 300, 500, 600, 800, 1000),
    "harmonic minor": (0, 200, 300, 500, 700, 800, 1100), "melodic minor": (0, 200, 300, 500, 700, 900, 1100), "harmonic major": (0, 200, 400, 500, 700, 800, 1100),
    "phrygian dominant": (0, 100, 400, 500, 700, 800, 1000), "double harmonic": (0, 100, 400, 500, 700, 800, 1100), "hungarian minor": (0, 200, 300, 600, 700, 800, 1100),
    "lydian dominant": (0, 200, 400, 600, 700, 900, 1000), "altered": (0, 100, 300, 400, 600, 800, 1000),
    "major pentatonic": (0, 200, 400, 700, 900), "minor pentatonic": (0, 300, 500, 700, 1000), "blues": (0, 300, 500, 600, 700, 1000), "hirajoshi": (0, 200, 300, 700, 800),
    "insen": (0, 100, 500, 700, 1000), "iwato": (0, 100, 500, 600, 1000), "yo": (0, 200, 500, 700, 900), "ryukyu": (0, 400, 500, 700, 1100),
    "whole tone": (0, 200, 400, 600, 800, 1000), "diminished": (0, 200, 300, 500, 600, 800, 900, 1100), "chromatic": tuple(range(0, 1200, 100)), "quarter tones": tuple(range(0, 1200, 50)),
    "rast": (0, 200, 350, 500, 700, 900, 1050), "bayati": (0, 150, 300, 500, 700, 800, 1000), "saba": (0, 150, 300, 400, 700, 800, 1000), "hijaz": (0, 100, 400, 500, 700, 800, 1000),
    "sikah": (0, 150, 350, 550, 700, 850, 1050), "huzam": (0, 150, 350, 450, 750, 850, 1050), "nahawand": (0, 200, 300, 500, 700, 800, 1100), "nikriz": (0, 200, 300, 600, 700, 900, 1000), "suznak": (0, 200, 350, 500, 700, 800, 1100),
    "slendro": (0, 240, 480, 720, 960), "pelog": tuple(round(i * 1200 / 9, 1) for i in (0, 1, 2, 4, 5, 6, 7)), "pelog bem": tuple(round(i * 1200 / 9, 1) for i in (0, 1, 2, 5, 6)), "pelog barang": tuple(round(i * 1200 / 9, 1) for i in (1, 2, 5, 6, 7)),
    "just major": (0, 204, 386, 498, 702, 884, 1088), "seven equal": tuple(round(i * 1200 / 7, 1) for i in range(7)), "harmonics": (0, 204, 386, 551, 702, 841, 969, 1088)}
_ALIAS = {"ionian": "major", "aeolian": "minor", "natural minor": "minor", "ajam": "major", "kurd": "phrygian", "bhairav": "double harmonic", "majpent": "major pentatonic", "minpent": "minor pentatonic", "pentatonic": "major pentatonic", "octatonic": "diminished"}
class Scale:
    """steps are counted from the root: 0 = root, -1 = the note under it, len(cents) = the octave."""
    def __init__(s, root, cents, name=""):
        c = sorted({float(x) % 1200 for x in cents}); s.root, s.cents, s.name = float(root), tuple(c), name
        if not c: raise ValueError("scale: no notes")
    def __repr__(s): return f"Scale({s.root:g}, {s.name or list(s.cents)})"
    def pitch(s, k): k = int(k); n = len(s.cents); return s.root + (s.cents[k % n] + 1200 * (k // n)) / 100
    def step(s, p):
        n = len(s.cents); o = math.floor((float(p) - s.root) / 12); return min(range((o - 1) * n, (o + 2) * n), key=lambda k: (abs(s.pitch(k) - float(p)), k))
    def snap(s, p): return s.pitch(s.step(p))
    def degree(s, p): return s.step(p) % len(s.cents) + 1
    def pitches(s, low, high): low, high = _p(low), _p(high); return [q for q in (s.pitch(k) for k in range(s.step(low) - 1, s.step(high) + 2)) if low - 1e-9 <= q <= high + 1e-9]
    def near(s, degree, p, avoid=None):
        """step of that degree closest to pitch p."""
        n = len(s.cents); k0 = s.step(p); c = [k for k in range(k0 - n, k0 + n + 1) if k % n == (int(degree) - 1) % n and (avoid is None or abs(s.pitch(k) - avoid) > .01)]; return min(c, key=lambda k: abs(s.pitch(k) - p))
def scale(x):
    if isinstance(x, Scale): return x
    root, nm = x if isinstance(x, (tuple, list)) else x.strip().split(None, 1) if len(x.split()) > 1 else (x, "major")
    if isinstance(root, str): root = _p(root if re.search(r"\d$", root) else root + "4")
    if not isinstance(nm, str): return Scale(root, nm)
    k = " ".join(nm.lower().replace("_", " ").replace("-", " ").split()); k = _ALIAS.get(k, k)
    if k not in SCALES: raise ValueError(f"scale: unknown {nm!r}; there are {', '.join(sorted(SCALES))}")
    return Scale(root, SCALES[k], k)
def _copy(a, **k): z = {**dict(t=float(a.t), d=float(a.d), p=float(a.p), v=float(a.v)), **k}; return Note(z["t"], z["d"], float(z["p"]), z["v"], dict(k.get("art", a.art or {})))
def _sorted(notes): return sorted(notes, key=lambda a: (a.t, a.p))
def snap(notes, sc, amount=1.0):
    S = scale(sc); return [_copy(a, p=a.p + (S.snap(a.p) - a.p) * amount) for a in notes]

# ====================================================================================================== a performance -> notes
def _med(x, k): from scipy.ndimage import median_filter; return median_filter(np.asarray(x, float), k, mode="nearest")
def _runs(on): d = np.diff(np.concatenate([[0], np.asarray(on).astype(int), [0]])); return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))
def _levels(x, lo, pen):
    """cut a pitch line into the fewest stretches that explain it, each one level or one level with a vibrato on it (least squares, a price per stretch). -> [(start, end, centre or None)]"""
    n = len(x); k = np.arange(n + 1); sm = lambda v: np.concatenate([[0], np.cumsum(v)])
    if n < 2 * lo: return [(0, n, None)]
    a, b = sm(x), sm(x * x); C = np.full(n + 1, np.inf); C[0] = -pen; F = np.zeros(n + 1, int); M = np.full(n + 1, np.nan); W = []
    if n >= 46:
        for f in np.arange(4.0, 8.4, .6): w = 2 * math.pi * f * FP; c, s = np.cos(w * k[:n]), np.sin(w * k[:n]); W.append([sm(v) for v in (c, s, c * c, s * s, c * s, x * c, x * s)])
    for j in range(lo, n + 1):
        i = np.arange(0, j - lo + 1); c = C[i] + pen + (b[j] - b[i]) - (a[j] - a[i]) ** 2 / (j - i); q = int(c.argmin()); C[j], F[j] = c[q], q
        if W and j >= 46:
            i = np.arange(max(0, j - 260), j - 45); L = (j - i).astype(float); mx = (a[j] - a[i]) / L; vx = b[j] - b[i] - L * mx * mx
            for w in W:
                c, s, cc, ss, cs, xc, xs = (v[j] - v[i] for v in w); cc, ss, cs, xc, xs = cc - c * c / L, ss - s * s / L, cs - c * s / L, xc - c * mx, xs - s * mx; D = cc * ss - cs * cs + 1e-9
                A, B = (xc * ss - xs * cs) / D, (xs * cc - xc * cs) / D; e = C[i] + pen + 2 + vx - A * xc - B * xs + 1e3 * (A * A + B * B > 1.7 ** 2); q = int(e.argmin())
                if e[q] < C[j]: C[j], F[j], M[j] = e[q], i[q], mx[q] - (A[q] * c[q] + B[q] * s[q]) / L[q]
    o = []; j = n
    while j > 0: o.append((int(F[j]), j, None if np.isnan(M[j]) else float(M[j]))); j = int(F[j])
    return o[::-1]
def _periodic(A):
    """0..1 per frame: how much of the sound repeats from cycle to cycle (Praat harmonicity)."""
    import parselmouth
    h = parselmouth.Sound(A.x, SR).to_harmonicity_ac(.01, 75.0, .03, 4.5); q = h.values[0]; q = np.where(q < -100, -10, q); r = 10 ** (q / 10); return np.interp(np.arange(len(A.f0)) * FP, h.xs(), r / (1 + r))
def _reattacks(db, split):
    """frames where the level turns and jumps up by `split` dB within 60 ms: the same pitch, struck again. The slow swell of beating oscillators is not a jump."""
    n = len(db); o = []
    for k in range(6, n - 6):
        if db[k] <= db[max(0, k - 8):k + 9].min() + 1e-9 and db[k:k + 13].max() - db[k] >= split and np.diff(db[k:k + 13]).max() >= .3 * split and db[max(0, k - 40):k].max() - db[k] >= .4 * split and (not o or k - o[-1] > 8): o.append(k)
    return o
def _rest(z, w=.4):
    """seconds a pitch line stays inside `w` semitones at a stretch."""
    from scipy.ndimage import maximum_filter1d, minimum_filter1d; n = len(z); a, b = 0, n
    while a < b: k = (a + b + 1) // 2; h = (maximum_filter1d(z, k) - minimum_filter1d(z, k))[k // 2:n - (k - 1) // 2] if k > 1 else np.zeros(1); a, b = (k, b) if h.min() <= w else (a, k - 1)
    return a * FP
def _shake(m):
    """vibrato of a settled stretch: (depth in semitones, Hz) or None."""
    n = len(m)
    if n < 50: return None
    k = np.arange(n); x = m - np.polyval(np.polyfit(k, m, 2), k); S = np.abs(np.fft.rfft(x * np.hanning(n), 4096)) / (n / 4); f = np.fft.rfftfreq(4096, FP); q = (f > 3.8) & (f < 8.5); a = S[q].max(); r = f[q][S[q].argmax()]
    return (round(float(a), 2), round(float(r), 1)) if a > .1 and a > .8 * x.std() else None
def _simple(u, y, tol):
    """fewest points of a line that stay within tol of it."""
    if len(u) < 3: return [(float(a), float(b)) for a, b in zip(u, y)]
    e = np.abs(y - np.interp(u, [u[0], u[-1]], [y[0], y[-1]])); k = int(e.argmax()); return [(float(u[0]), float(y[0])), (float(u[-1]), float(y[-1]))] if e[k] <= tol else _simple(u[:k + 1], y[:k + 1], tol)[:-1] + _simple(u[k:], y[k:], tol)

def steal(audio, grid=None, unit=.25, strength=1.0, at=0.0, scale=None, shape="marks", conf=0.0, fmin=65.0, fmax=1100.0, min_note=.07, split=4.0):
    A = V.analyse(audio, fmin, fmax); f0 = A.f0; on = f0 > 0
    if not on.any(): return []
    m = np.full(len(f0), np.nan); m[on] = midi(f0[on]); db = np.convolve(np.pad(A.db, 1, mode="edge"), np.ones(3) / 3, "valid")[:len(m)]; top = np.percentile(db[on], 90); on &= db > top - 38; lo = max(4, int(round(min_note / FP))); per = _periodic(A); found = []
    for a, b in _runs(on):
        cuts = [a] + [a + k for k in _reattacks(db[a:b], split)] + [b]
        for i, j in zip(cuts, cuts[1:]):
            if j - i < max(4, lo // 2): continue
            x = _med(m[i:j], 5); w = _levels(x, min(lo, max(4, (j - i) // 2)), 4.0); parts = []
            for c, d, wave in w:                                             # is this stretch a note, or the way from one to the next?
                z = x[c:d]; mid = float(np.median(z)) if wave is None else wave; held = float((np.abs(z - mid) < .35).mean()); far = abs(z[-1] - z[0]); parts.append([c, d, mid, wave is None and d - c < .3 / FP and far > .8 and (held < .55 or _rest(z) < .06)])
            for q, nx in zip(parts, parts[1:]):                                   # a slow glide creeping up on the next note is part of it
                z = x[q[0]:q[1]]; q[3] = q[3] or (q[1] - q[0] < .25 / FP and abs(z[-1] - z[0]) > .4 and (z[-1] - z[0]) * (nx[2] - q[2]) > 0 and abs(z[-1] - nx[2]) < .35 and abs(q[2] - nx[2]) < 1)
            if all(q[3] for q in parts): k = max(range(len(parts)), key=lambda k: parts[k][1] - parts[k][0]); parts[k][3] = False
            notes = []; way = None
            for c, d, mid, moving in parts:
                if moving: way = [way[0] if way else c, d]; continue
                if notes and way is None and abs(notes[-1][2] - mid) < .3: u = notes[-1]; u[2] = (u[2] * (u[1] - u[0]) + mid * (d - c)) / (d - u[0]); u[1] = d; continue
                notes.append([c, d, mid, way]); way = None
            end = way                                                              # still moving at the end: a fall
            for k, (c, d, mid, wy) in enumerate(notes):
                z = x[c:d]; e = max(1, int(.2 * len(z))); core = z[e:-e] if len(z) > 8 else z; pit = float(np.median(core)) if len(core) else mid; vb = _shake(core); art = {}
                pit = mid if vb else pit; lim = .7 + (vb[0] if vb else 0); s0 = c; near = np.flatnonzero(np.abs(z - pit) < .3); land = int(near[0]) if len(near) else 0
                first = k == 0 and i == a or (k == 0 and cuts.index(i) > 0)
                if wy: s0 = wy[0]
                if first and abs(pit - x[s0]) > lim: art["slide_from"] = round(float(np.clip(x[s0] - pit, -12, 12)), 2)
                elif not first and k and (c + land - s0) * FP > .06: art["glide"] = round((c + land - s0) * FP, 3)
                e1 = d
                if k == len(notes) - 1:
                    e1 = end[1] if end else d; drop = pit - x[min(len(x), e1) - 1]
                    if end and drop > .8: art["fall"] = round(float(min(12, drop)), 2)
                if vb: art["vib"], art["vib_rate"] = vb
                L = db[i + s0:i + e1]; body = float(np.median(np.sort(L)[len(L) // 2:])); q = np.flatnonzero(L > body - 20); e1 = s0 + (int(q[-1]) + 1 if len(q) else len(L))                 # a ringing tail is not a long note
                spread = float(np.median(np.abs(core - np.median(core)))) if not vb else float(np.median(np.abs(core - pit))) - .6 * vb[0]; r = float(np.median(per[i + c:i + d]))
                sure = np.clip((r - .5) / .45, 0, 1) * math.exp(-(max(0, spread) / .45) ** 2) * min(1, (e1 - s0) * FP / .1) * float(np.clip((body - top + 34) / 20, .1, 1))
                bend = [(round(u, 3), round(y, 2)) for u, y in _simple(np.linspace(0, 1, max(2, e1 - s0)), (x[s0:s0 + max(2, e1 - s0)] - pit), .12)] if shape == "bend" else None
                art = {} if shape is None else {"bend": bend, "vib": 0} if shape == "bend" else art; art["conf"] = round(float(sure), 2); found.append(((i + s0) * FP, max(.02, (e1 - s0) * FP), pit, body, art))
    found = [q for q in found if q[4]["conf"] >= conf]
    if not found: return []
    ref = float(np.median([q[3] for q in found])); out = [Note(float(t), float(d), float(p), float(np.clip(.8 * 10 ** ((l - ref) / 28), .15, 1)), art) for t, d, p, l, art in found]
    if scale is not None: out = snap(out, scale)
    return _quantise(out, grid, unit, strength, at) if grid is not None else out

def _still(grid): g = copy.copy(grid); g.human = 0.0; return g
def _quantise(notes, grid, unit, strength, at):
    g = _still(grid); T0 = g.sec(at, swing=False); last = max(a.t + a.d for a in notes) + 4; S = []; k = 0
    while not S or S[-1] < T0 + last: S.append(g.sec(at + k * unit)); k += 1
    S = np.array(S); near = lambda t: int(np.abs(S - t).argmin()); L = [(near(T0 + a.t), a) for a in _sorted(notes)]; out = []
    for i, (k, a) in enumerate(L):
        if out and k <= out[-1][0]:                                               # two notes, one step: the second takes the next step if it is free, else the shorter goes
            if i + 1 == len(L) or L[i + 1][0] > out[-1][0] + 1: k = out[-1][0] + 1
            else:
                if a.d > out[-1][1].d: out[-1] = (out[-1][0], a)
                continue
        out.append((k, a))
    res = []
    for i, (k, a) in enumerate(out):
        t = S[k]; e = max(k + 1, near(T0 + a.t + a.d)); e = min(e, out[i + 1][0]) if i + 1 < len(out) else e; t1 = S[min(max(e, k + 1), len(S) - 1)]; q = strength; ta = T0 + a.t + (t - T0 - a.t) * q; te = T0 + a.t + a.d + (t1 - T0 - a.t - a.d) * q; res.append(_copy(a, t=float(ta), d=float(max(.02, te - ta))))
    return res

_NN = "C C# D Eb E F F# G Ab A Bb B".split()
def rows(notes, grid, tol=1 / 48):
    g = _still(grid); bs = np.arange(0, 4096, 1 / 48); out = []; ts = np.array([g.sec(b) for b in bs[:int(48 * (4 + max([0] + [_beat(g, a.t + a.d) for a in notes])))]])
    for a in _sorted(notes):
        k = int(np.abs(ts - a.t).argmin()); b = bs[k] if abs(ts[k] - a.t) < .004 else _beat(g, a.t); d = _beat(g, g.sec(b, swing=False) + a.d) - b; r = round(a.p); nm = f"{_NN[r % 12]}{r // 12 - 1}" if abs(a.p - r) < .02 else round(float(a.p), 2)
        art = {k: v for k, v in (a.art or {}).items() if k != "conf"}; out.append((round(float(b), 3), round(float(d), 3), nm, round(float(a.v), 2)) + ((art,) if art else ()))
    return out
def _beat(g, t): return float(np.interp(t - g.t0, g._t, g._b))

def from_speech(audio, scale="A minor", segs=None, text=None, lang="en", n=None, center=None, stretch=None, span=12.0, leap=7.0, land=1, grid=None, unit=.5, at=0.0, beats=None):
    A = V.analyse(audio); S = globals()["scale"](scale); G = _segs(A, segs, text, lang, n)
    if not G: return []
    said = []
    for q in G: f = A.f0[int(q[2] / FP):int(q[3] / FP) + 1]; f = f[f > 0]; said.append(float(midi(np.median(f))) if len(f) > 2 else np.nan)
    said = np.array(said); ok = np.isfinite(said); said = np.interp(np.arange(len(G)), np.flatnonzero(ok), said[ok]) if ok.any() else np.full(len(G), A.pitch)       # a whispered syllable goes between its neighbours
    if stretch is None: j = np.abs(np.diff(said)); stretch = float(np.clip(2.0 / max(.1, float(np.median(j)) if len(j) else 2.0), .4, 2.5))
    x = (said - np.median(said)) * stretch; x *= min(1.0, span / max(1e-6, np.ptp(x))); c = A.pitch + 5 if center is None else _p(center); c -= (x.max() + x.min()) / 2; P = []
    for v in x: k = S.step(c + v); k = k if not P or abs(S.pitch(k) - S.pitch(P[-1])) <= leap else S.step(S.pitch(P[-1]) + math.copysign(leap - .51, S.pitch(k) - S.pitch(P[-1]))); P.append(k)
    if land is not None: P[-1] = S.near(land, S.pitch(P[-1]))
    t = np.array([q[2] for q in G]); e = np.array([q[1] for q in G]); nx = np.append(t[1:], e[-1]); gap = nx - e; d = np.where(gap < .12, nx - t, e - t); d[-1] = max(d[-1], .25)
    db = np.array([A.db[int(q[2] / FP):int(q[3] / FP) + 1].max() for q in G]); v = np.clip(.8 + (db - np.median(db)) / 40, .5, 1)
    if grid is not None:
        g = _still(grid); b = np.array([_beat(g, g.t0 + q) for q in t - t[0]]); end = _beat(g, g.t0 + float(t[-1] - t[0] + d[-1])); k = 1.0 if beats is None else beats / max(end, 1e-6); b = b * k / unit; end = end * k / unit
        M = max(len(G), int(math.ceil(end)) if beats is None else int(round(beats / unit))); C = np.full((len(G), M), 1e18); F = np.zeros((len(G), M), int); C[0] = (np.arange(M) - b[0]) ** 2      # one step each, in order, least movement
        for i in range(1, len(G)):
            best = np.minimum.accumulate(C[i - 1]); arg = np.maximum.accumulate(np.where(C[i - 1] <= best, np.arange(M), 0)); C[i, 1:] = best[:-1] + (np.arange(1, M) - b[i]) ** 2; F[i, 1:] = arg[:-1]
        k = [int(C[-1].argmin())]
        for i in range(len(G) - 1, 0, -1): k.append(int(F[i, k[-1]]))
        k = k[::-1]; long = [max(1, int(round(float(q) * 1.0))) for q in np.array([_beat(g, g.t0 + float(z)) for z in d]) * (1.0 if beats is None else beats / max(1e-6, _beat(g, g.t0 + float(t[-1] - t[0] + d[-1])))) / unit]; T = []; D = []
        for i, s in enumerate(k): e_ = s + long[i]; e_ = min(e_, k[i + 1]) if i + 1 < len(k) else e_; e_ = k[i + 1] if i + 1 < len(k) and k[i + 1] - e_ == 1 and gap[i] < .12 else e_; T.append(g.sec(at + s * unit)); D.append(max(.03, g.sec(at + e_ * unit) - T[-1]))
        t, d = np.array(T), np.array(D)
    return [Note(float(a), float(b), S.pitch(k), float(w), {**({"syl": q.syl} if q.syl else {}), "said": round(float(sd), 2)}) for a, b, k, w, q, sd in zip(t, d, P, v, G, said)]

# ====================================================================================================== replies and variations
def _bare(art): return {k: v for k, v in (art or {}).items() if k not in ("syl", "said", "conf")}
def _turn(K, S, target, n):
    """bend the last n of a list of scale steps so the last one is `target`; the ones before lean towards it."""
    K = list(K); n = min(n, len(K)); D = target - K[-1]
    for j in range(n): i = len(K) - n + j; K[i] += int(round(D * (j + 1) / n))
    return K
KINDS = ("land", "mirror", "move", "echo", "sparse")
def answer(notes, scale, kind="land", land=None, at=None, by=-2):
    if kind not in KINDS: raise ValueError(f"answer: kind is one of {KINDS}")
    N = _sorted(notes); S = globals()["scale"](scale)
    if not N: return []
    t0 = N[0].t; end = max(a.t + a.d for a in N); K = [S.step(a.p) for a in N]; land = (1 if S.degree(N[-1].p) != 1 else min(5, len(S.cents))) if land is None else land; shift = (end if at is None else at) - t0; keep = list(range(len(N))); L = [a.d for a in N]
    if kind == "mirror": K = [2 * K[0] - k for k in K]
    elif kind == "move": K = [k + by for k in K]
    elif kind == "echo": keep = keep[-max(2, min(4, len(N) // 2)):]
    elif kind == "sparse":
        w = [a.d * (.5 + a.v) for a in N]; m = max(2, (len(N) + 1) // 2); keep = sorted(set(sorted(range(len(N) - 1), key=lambda i: -w[i])[:m - 1]) | {len(N) - 1})
        for a, b in zip(keep, keep[1:] + [None]): L[a] = min(1.6 * N[a].d, (N[b].t - N[a].t) if b is not None else 1.6 * N[a].d)
    K = [K[i] for i in keep]; near = S.pitch(K[-1]); same = N[-1].p if kind in ("land", "echo") else None; K = _turn(K, S, S.near(land, near, same), max(1, len(K) // 2) if kind != "sparse" else 1); out = []
    for i, k in zip(keep, K): a = N[i]; p = a.p if k == S.step(a.p) and kind in ("land", "echo", "sparse") else S.pitch(k); out.append(Note(a.t + shift, L[i], float(p), a.v, _bare(a.art)))
    return out
def answers(notes, scale, **k): return {q: answer(notes, scale, q, **k) for q in KINDS}

HOWS = ("invert", "reverse", "displace", "fragment", "augment", "octave", "ending", "move")
def vary(notes, how, scale=None, by=None, axis=None, wrap=None, n=None, times=4, start=0, move=0, which="all", land=5):
    if how not in HOWS: raise ValueError(f"vary: how is one of {HOWS}")
    N = [_copy(a) for a in _sorted(notes)]; S = globals()["scale"](scale) if scale is not None else None
    if not N: return []
    t0 = N[0].t; end = max(a.t + a.d for a in N); up = (lambda p, k: S.pitch(S.step(p) + int(round(k)))) if S else (lambda p, k: p + k)
    flip = lambda art: {k: ([(u, -y) for u, y in v] if k == "bend" else -v if k == "slide_from" else v) for k, v in art.items() if k not in ("scoop", "fall")}
    if how == "invert":
        ax = N[0].p if axis is None else _p(axis)
        for a in N: a.p = S.pitch(2 * S.step(ax) - S.step(a.p)) if S else 2 * ax - a.p; a.art = flip(a.art)
    elif how == "reverse":
        for a in N: a.t = t0 + end - (a.t + a.d); a.art = {k: v for k, v in a.art.items() if k not in ("slide_from", "glide", "fall", "scoop", "bend")}
        N = _sorted(N)
    elif how == "displace":
        by = .25 if by is None else by
        for a in N: a.t = a.t + by if wrap is None else t0 + (a.t - t0 + by) % wrap
        if wrap is not None:
            N = _sorted(N)
            for a in N: a.d = min(a.d, t0 + wrap - a.t)
    elif how == "fragment":
        c = N[start:start + (n or 3)]; nx = N[start + len(c)].t if start + len(c) < len(N) else c[-1].t + c[-1].d; T = nx - c[0].t; N = [_copy(a, t=t0 + a.t - c[0].t + k * T, p=up(a.p, k * move) if move else a.p) for k in range(times) for a in c]
    elif how == "augment":
        k = 2.0 if by is None else by
        for a in N: a.t = t0 + (a.t - t0) * k; a.d *= k
    elif how == "octave":
        k = 12.0 * (1 if by is None else by); md = float(np.median([a.p for a in N]))
        for i, a in enumerate(N): a.p += k if which == "all" or (which == "last" and i == len(N) - 1) or (which == "odd" and i % 2) or (which == "high" and a.p >= md) else 0
    elif how == "ending":
        if S is None: raise ValueError("vary ending: pass scale=")
        K = [S.step(a.p) for a in N]; Q = _turn(K, S, S.near(land, N[-1].p, N[-1].p), n or 2)
        for a, k, q in zip(N, K, Q): a.p = a.p if k == q else S.pitch(q)
    elif how == "move":
        for a in N: a.p = up(a.p, 1 if by is None else by)
    return N

# ====================================================================================================== facts
_VALUES = sorted({Fraction(a, b) for a, b in ((1, 8), (1, 6), (1, 4), (1, 3), (3, 8), (1, 2), (2, 3), (3, 4), (1, 1), (4, 3), (3, 2), (2, 1), (5, 2), (3, 1), (7, 2), (4, 1), (6, 1), (8, 1), (12, 1), (16, 1))})
_LV = np.log([float(q) for q in _VALUES])
def _value(beats): return _VALUES[int(np.abs(_LV - math.log(max(beats, .05))).argmin())]
class Report(dict):
    def __str__(s): return "\n".join(f"{k.replace('_', ' '):22s} {v}" for k, v in s.items())
def report(notes, bpm=120.0, scale=None):
    N = _sorted([a for a in notes if a.d > 0]); R = Report(notes=len(N))
    if not N: return R
    P = np.array([a.p for a in N]); t0 = N[0].t; end = max(a.t + a.d for a in N); T = end - t0; b = 60.0 / bpm; I = np.diff(P); io = [_value((y.t - x.t) / b) for x, y in zip(N, N[1:])]; busy = 0.0; e = t0
    for a in N: busy += max(0, a.t + a.d - max(e, a.t)); e = max(e, a.t + a.d)
    top = [i for i in range(len(N)) if P[i] > P.max() - .3]; heads = [i for i in top if i == 0 or i - 1 not in top]
    R.update(length_beats=round(T / b, 2), range_semitones=round(float(np.ptp(P)), 2), lowest=round(float(P.min()), 2), highest=round(float(P.max()), 2), top_note_reached=len(heads), one_peak=len(heads) == 1, first_peak_at=round((N[top[0]].t - t0) / T, 2), rest_share=round(1 - busy / T, 3), notes_per_beat=round(len(N) / (T / b), 2))
    if len(I): a = np.abs(I); R.update(repeated_notes=round(float((a < .25).mean()), 2), steps=round(float(((a >= .25) & (a <= 2.5)).mean()), 2), leaps=round(float((a > 2.5).mean()), 2), biggest_leap=round(float(I[a.argmax()]), 2), turns=int((np.diff(np.sign(I[a >= .25])) != 0).sum()))
    tok = [(round(float(i) * 2) / 2, str(q)) for i, q in zip(I, io)]; cover = set(); best = (0, 0, 0)       # a cell = 3 notes or more whose jumps and rhythm come again, on any pitch
    for L in range(2, len(tok) // 2 + 1):
        seen = {}; [seen.setdefault(tuple(tok[i:i + L]), []).append(i) for i in range(len(tok) - L + 1)]
        for w, at in seen.items():
            o = []; [o.append(i) for i in at if not o or i >= o[-1] + L]
            if len(o) > 1:
                for i in o: cover.update(range(i, i + L + 1))
                if (L + 1) * len(o) > best[0] * best[1]: best = (L + 1, len(o), o[0])
    R.update(repeated_cell=f"{best[0]} notes, {best[1]} times, first at note {best[2] + 1}" if best[1] else "none", share_in_repeated_cells=round(len(cover) / len(N), 2)); c = {}
    for q in io: c[str(q)] = c.get(str(q), 0) + 1
    R.update(rhythm_values=dict(sorted(c.items(), key=lambda q: -q[1])), longest_note_beats=round(max(a.d for a in N) / b, 2), starts_on=round(float(P[0]), 2), lands_on=round(float(P[-1]), 2), last_note_beats=round(N[-1].d / b, 2))
    if scale is not None: S = globals()["scale"](scale); R.update(start_degree=S.degree(P[0]), landing_degree=S.degree(P[-1]), notes_outside_scale=int(sum(abs(S.snap(p) - p) > .2 for p in P)))
    return R

# ====================================================================================================== check
def _check():
    import tempfile, time; V.CACHE = tempfile.mkdtemp(prefix="kw_melody_"); t0 = time.time(); bad = []; from . import synth as Sy, mouth as Mo; from .core import THEME, n_
    def ok(name, c, info=""): print(f"{'ok  ' if c else 'FAIL'} {time.time() - t0:5.1f}s  {name}  {info}", flush=True); bad.extend([] if c else [name])
    def match(got, want):
        if len(got) != len(want): return 999., 999.
        return max(abs(a.p - b.p) * 100 for a, b in zip(got, want)), max(abs(a.t - b.t) * 1000 for a, b in zip(got, want))
    P = lambda N: [round(a.p, 2) for a in N]; T = lambda N: [round(a.t, 3) for a in N]
    # ---- scales
    S = scale("D bayati"); ok("scales: bayati has its neutral second; steps and pitches agree", S.pitch(1) == 63.5 and S.snap(63.4) == 63.5 and S.degree(75.5) == 2 and all(scale(("C", k)).step(scale(("C", k)).pitch(i)) == i for k in SCALES for i in range(-9, 12)) and scale("C pelog").pitches(60, 72)[-1] == 72, f"{len(SCALES)} scales")
    N = snap([Note(0, 1, 63.4), Note(1, 1, 69.2, .5, {"vib": .2})], "D bayati"); ok("snap: moves the pitch and nothing else", P(N) == [63.5, 69.0] and N[1].art == {"vib": .2} and N[1].v == .5)
    # ---- steal
    g = Grid(108, t0=.2); W = g.seq(THEME) + [g.note(29, .9, 67), g.note(30, .9, 67), g.note(31, 1, 69.5)]; y = Sy.lead(W, g.sec(33), style="mono", sub=0, vib=0, glide=0, space=0); q = steal(y); c, m = match(q, W); ok("steal: a tune with rests, a repeated note and a quarter tone", c < 30 and m < 40, f"{len(q)} of {len(W)} notes, at most {c:.0f} cents and {m:.0f} ms off; last {q[-1].p:.2f}")
    x = V.osc(g.seq(THEME, transpose=-12), g.sec(30), vib=.3); q = steal(x); c, m = match(q, g.seq(THEME, transpose=-12)); ok("steal: from a made-up voice with vibrato", c < 30 and m < 40, f"{len(q)} notes, {c:.0f} cents, {m:.0f} ms, vibrato found on {sum('vib' in a.art for a in q)}")
    wide = [Note(.2 + i * .9, .85, p, .8, {"vib": 1.0, "vib_delay": .1}) for i, p in enumerate((60, 64, 62.5, 67))]; q = steal(V.osc(wide, 4.2, vib=0)); c, m = match(q, wide); ok("steal: a wide vibrato is one note, not many", c < 30 and m < 40 and all(a.art.get("vib", 0) > .6 for a in q), f"{len(q)} notes, {c:.0f} cents")
    late = [Note(a.t + (-1) ** i * .03, a.d, a.p + .15, a.v) for i, a in enumerate(g.seq(THEME))]; q = steal(Sy.lead(late, g.sec(30), sub=0, vib=0, glide=0, space=0), Grid(108, t0=0), at=0, unit=.25, scale="G chromatic"); want = [(round((a.t - .2) / (60 / 108) / .25) * .25) for a in g.seq(THEME)]; h = Grid(108); r = [round(_beat(h, a.t) / .25) * .25 for a in q]
    ok("steal: on a grid and in a scale", len(q) == len(THEME) and max(abs(_beat(h, a.t) / .25 - round(_beat(h, a.t) / .25)) for a in q) < 1e-3 and [round(a.p) for a in q] == [round(_p(z[2])) for z in THEME] and all(abs(a - b - .36) < .3 for a, b in zip(r, want)), "every onset on a sixteenth")
    G = [Note(.2, .6, 62, .8, {"slide_from": -3, "slide_time": .12}), Note(.8, .8, 67, .8, {"glide": .2}), Note(2.0, .7, 64, .8, {"vib": .4, "vib_delay": .05})]; q = steal(Sy.lead(G, 3, sub=0, space=0, vib=0, glide=0)); ok("steal: the slide, the glide and the vibrato are written down", len(q) == 3 and -4 < q[0].art.get("slide_from", 0) < -1 and "glide" in q[1].art and .2 < q[2].art.get("vib", 0) < .6 and match(q, G)[0] < 40, [a.art for a in q])
    q2 = steal(V.osc(G, 3, vib=0)); ok("steal: a slow voice glide is not a note", len(q2) == 3 and match(q2, G)[0] < 40, P(q2))
    b = steal(Sy.lead(G, 3, sub=0, space=0, vib=0, glide=0), shape="bend"); z = steal(Sy.lead(b, 3, sub=0, space=0, vib=0, glide=0)); ok("steal: shape='bend' plays back as the same tune", len(z) == 3 and match(z, q)[0] < 40 and b[0].art["bend"][0][1] < -1)
    rng = np.random.default_rng(0); nz = y.mean(1) + rng.standard_normal(len(y)) * .07; a, b = [float(np.mean([k.art["conf"] for k in steal(v)] or [0])) for v in (y, nz)]; ok("steal: noise lowers the confidence; silence gives nothing", a > .7 and b < a - .1 and steal(np.zeros(n_(1))) == [], f"{a:.2f} -> {b:.2f}")
    r = rows(W, g); ok("rows: text that Grid.seq turns back into the tune", match(g.seq(r), W)[0] < 1 and match(g.seq(r), W)[1] < 5 and r[0][2] == "D4" and r[-1][2] == 69.5, r[:2])
    # ---- speech
    x, segs = Mo.babble("ba di gu la mo ta ni so", [50, 53, 55, 51, 49, 52, 50, 46]); A = V.analyse(x); q = from_speech(A, "D dorian", segs); said = np.array([a.art["said"] for a in q]); r = float(np.corrcoef(said[:-1], [a.p for a in q][:-1])[0, 1]); S = scale("D dorian")
    ok("from_speech: one note per syllable, in the scale, same rise and fall, own rhythm, lands home", len(q) == 8 and report(q)["leaps"] < .5 and all(abs(S.snap(a.p) - a.p) < 1e-6 for a in q) and r > .8 and S.degree(q[-1].p) == 1 and max(abs(a.t - s[2]) for a, s in zip(q, segs)) < 1e-6 and np.ptp(P(q)) <= 12.01, f"{P(q)} said {np.round(said, 1)}, r = {r:.2f}")
    h = Grid(100); k = from_speech(A, "D dorian", segs, grid=h, unit=.5, beats=8); z = [_beat(h, a.t) * 2 for a in k]; ok("from_speech: on a grid each syllable has its own step", max(abs(v - round(v)) for v in z) < 1e-3 and len({round(v) for v in z}) == 8 and all(a.t + a.d <= b.t + 1e-6 for a, b in zip(k, k[1:])) and P(k) == P(q), np.round(z).tolist())
    y = V.sing(A, segs, [Note(a.t + .2, a.d, a.p, a.v) for a in q], 3.2); c = V.track(y, [Note(a.t + .2, a.d, a.p) for a in q]); ok("from_speech: the line sings its own tune", np.nanmedian(np.abs(c)) < 25, f"median {np.nanmedian(np.abs(c)):.0f} cents"); ok("from_speech: finds syllables by itself", 5 <= len(from_speech(A, "A minor", n=8)) <= 8)
    # ---- replies and variations
    C = Grid(120).seq([(0, 1, "D4"), (1, .5, "F4"), (1.5, .5, "G4"), (2, 1, "A4"), (3, 1, "C5")]); Q = answers(C, "D minor", at=2.0); io = lambda N: np.round(np.diff([a.t for a in N]), 4).tolist()
    ok("answer: rhythm kept, start kept, lands home, call untouched", io(Q["land"]) == io(C) and P(Q["land"])[:2] == P(C)[:2] and all(scale("D minor").degree(v[-1].p) == 1 and v[0].t >= 2 - 1e-9 for v in Q.values()) and P(C) == [62, 65, 67, 69, 72], {k: P(v) for k, v in Q.items()}); z = answer(Q["land"], "D minor"); ok("answer: a call that was home gets a reply that is not", scale("D minor").degree(z[-1].p) == 5)
    ok("answer: mirror turns the line round, echo and sparse leave room", Q["mirror"][1].p < Q["mirror"][0].p and len(Q["echo"]) < len(C) and len(Q["sparse"]) < len(C) and io(Q["mirror"]) == io(C)); B = [Note(0, .5, 62), Note(.5, .5, 63.5), Note(1, 1, 67)]; ok("answer, vary: quarter tones stay", all(abs(scale("D bayati").snap(a.p) - a.p) < 1e-9 for v in answers(B, "D bayati").values() for a in v) and vary(B, "invert", "D bayati")[1].p == 60)
    i = vary(C, "invert"); ok("vary: invert, twice is the original", P(i) == [62, 59, 57, 55, 52] and P(vary(i, "invert")) == P(C)); ok("vary: reverse, twice is the original", P(vary(C, "reverse")) == P(C)[::-1] and T(vary(vary(C, "reverse"), "reverse")) == T(C))
    d = vary(C, "displace", by=.25); w = vary(C, "displace", by=.25, wrap=2.0); ok("vary: displace moves the time, wrap keeps the loop", io(d) == io(C) and d[0].t == .25 and len(w) == 5 and all(a.t + a.d <= 2 + 1e-9 for a in w)); f = vary(C, "fragment", "D minor", n=3, times=3, move=-1); ok("vary: fragment repeats a cell, stepping down", len(f) == 9 and P(f)[:3] == P(C)[:3] and P(f)[3:6] == [60, 64, 65] and abs(f[3].t - 1.0) < 1e-9)
    ok("vary: augment, octave, ending, move", io(vary(C, "augment")) == [2 * v for v in io(C)] and P(vary(C, "octave", which="last")) == [62, 65, 67, 69, 84] and P(vary(C, "ending", "D minor", land=1))[:3] == P(C)[:3] and P(vary(C, "ending", "D minor", land=1))[-1] == 74 and P(vary(C, "move", "D minor", by=1)) == [64, 67, 69, 70, 74])
    # ---- facts
    R = report(C, 120, "D minor"); ok("report: counts are right", R["range_semitones"] == 10 and R["one_peak"] and R["rest_share"] == 0 and R["leaps"] == .5 and R["landing_degree"] == 7 and R["biggest_leap"] == 3 and R["length_beats"] == 4)
    c = [(0, .5, "C4"), (.5, .5, "D4"), (1, 1, "E4")]; h = Grid(120); two = h.seq(c) + h.seq(c, 4, 5) + h.seq([(8, 1, "F4")]); R = report(two); ok("report: finds a cell that returns on another pitch, and the silence", R["repeated_cell"].startswith("3 notes, 2 times") and R["share_in_repeated_cells"] == .86 and abs(R["rest_share"] - 4 / 9) < .01 and R["top_note_reached"] == 1); print(str(R))
    print("MELODY OK" if not bad else f"FAILED: {bad}"); return bool(bad)
if __name__ == "__main__": raise SystemExit(_check())
