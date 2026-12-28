"""sung.py: real speech and real singing moved onto your notes and your beat with the person left in it.
kw.voice.sing takes a voice apart and builds a singer from it: any pitch, any length, but words can get lost. Here the recording runs through once, in order,
its own cycles are moved (overlap-add), consonants keep their speed and only the vowels give way.

WHICH ONE
  a spoken line has to be sung, the words matter            croon(audio, segments, notes, length_s)
  the same, but far from the speaker's pitch or as an effect    kw.voice.sing / music_voice / hardtune
  a sung take is nearly right: a hair late, a hair flat     tuck(x, marks, times, pitches)
  a spoken line has to sit on the beat, not be sung         pocket(x, segments, targets, strong)
  you know exactly which second goes where                  retime(x, points, pitch)

    from kw import speak, sung
    x, S = speak.say("Stairs again.", "bf_isabella", speed=.75)
    y = sung.croon(x, S, [Note(.5, .9, 62), Note(1.5, .4, 64), Note(2, 1.4, 67)], 4)                  # one note per syllable; note.t = where the vowel starts

croon(audio, segments, notes, length_s, level=.16, even=.7, swell=1, crisp=2, rush=.5, vib=.25, porta=.07, scoop=.35, jitter=1, tune=0, inhale=.4, presence=1,
      air=0, comp=.35, breath=0, human=.006, detune=0, seed=0) -> (n, 2)      audio: path, array or kw.voice.Voice. segments: [kw.voice.Seg] from kw.speak or kw.voice.syllables.
      art syl "-" holds the last vowel on another note; the art keys of kw.voice.sing for pitch (scoop, fall, bend, slide_from, glide, vib) work here too.
      even 0..1 how far notes are brought to one loudness; swell the small rise inside long notes; crisp dB on unvoiced sounds; rush how much of the time between two notes consonants may take.
      Measured on 14 spoken lines sung on made-up tunes: a speech recogniser read back 88 of 98 words from the speech, 57 from kw.voice.sing, 69 from croon; both were 5 to 6 cents off the notes.
      Leave .4 s before the first note for its consonant and breath. Best within about 7 semitones of the speaker (kw.voice.analyse(x).pitch): the mouth keeps its size, the cycles get sparse or crowded.
tuck(x, marks, times, pitches, free=1, straight=.75, lo=150, hi=900, smin=.55, smax=1.9, glide=.045) -> (y, marks in y, slide, shifts)
      x mono. marks = where each syllable starts in x (seconds; rough marks: refine(x, marks) first); times = where the song wants them; pitches = MIDI or None (None: only to the nearest semitone of what was sung).
      Place y at (where x stood) + slide. free: how loosely the singer may stay around the grid (1 = up to 50 ms, 0 = none). straight: how much of a small pitch error (under .45 st) is taken out.
      lo is the LOWEST pitch sung here: too low and the tracker hears a third of a high note, and the edit triples it. Vibrato, slides and breath stay: each syllable is shifted as a whole.
pocket(x, segments, targets, strong=None, human=.22, lo=65, hi=400, hold=None) -> (y, start)
      a reading put on the beat. targets = the second each vowel should start; strong = True for the syllables that carry the beat. The line is cut only between words, preferably at the reader's own pauses,
      each piece keeps its own tempo as far as it can (within 72 to 130 %), then every vowel goes to its place. human = how much of the reader's own lateness stays (at most 14 ms). hold = {index: seconds} for longer vowels.
      y starts at `start` seconds of the song: place(mix, y, start) (start can be below 0 when the first target is under .3 s).
retime(x, points, pitch=None, lo=70, hi=500, mul=1) -> y      points = [(second in x, second in the result), ...], both rising; y runs from the first to the last. pitch = (times in the result, MIDI) or None; mul = the speaker's
      own melody higher or lower. The other two are built on it or like it.
refine(x, marks, reach=.085) -> marks      moves rough marks to the steepest rise between 250 and 3500 Hz nearby.

LIMITS  One voice at a time, dry and mono: reverb and a second singer smear the cycles. Stretching a vowel past about 4 times its length starts to buzz: ask for the line slower. Praat scatters the pulses
of breath at random; it is seeded here, so the same call gives the same sound.
Check: python -m kw.sung"""
from __future__ import annotations
import math
import numpy as np
from scipy import signal as sg
from .core import SR, Note, fade, hz
from . import voice as V
FP = V.FP

def _mono(x):
    x = np.asarray(x, np.float64); return x.mean(1) if x.ndim == 2 else x

# ---------------------------------------------------------------- words first
def croon(audio, segments, notes, length_s, level=.16, vib=.25, porta=.07, scoop=.35, jitter=1.0, tune=0.0, even=.7, swell=1.0, inhale=.4, seed=0, detune=0.0, human=.006, presence=1.0, air=0.0, comp=.35, crisp=2.0, rush=.5, breath=0.0):
    A = V.analyse(audio); rng = np.random.default_rng(seed + 11); hr = np.random.default_rng(seed + 23); notes = sorted(notes, key=lambda a: a.t); n = int(length_s * SR)
    if not notes: return np.zeros((n, 2), np.float32)
    S = V._expand(segments, notes); notes = [Note(a.t + (float(hr.normal(0, human)) if i else 0), a.d, a.p + detune / 100, a.v, a.art or {}) for i, a in enumerate(notes)]; K = n // V.HOP + 2; q = np.zeros(K); on = np.zeros(K); vow = np.zeros(K); who = np.zeros(K, int)
    G = [i for i, z in enumerate(S) if z is not None] + [len(notes)]; f = lambda t: int(round(t / FP)); seg = []
    def lay(t0, t1, s0, s1, v=0., i=0):                             # result t0..t1 plays source s0..s1
        a, b = max(0, f(t0)), min(K, f(t1))
        if b > a: q[a:b] = np.linspace(s0, s1, b - a, endpoint=False) / FP; on[a:b] = 1; vow[a:b] = v; who[a:b] = i
    c0 = min(.3, S[0][2] - S[0][0]); lay(notes[0].t - c0, notes[0].t, S[0][2] - c0, S[0][2])
    for i, j in zip(G, G[1:]):
        s, a, z = S[i], notes[i], notes[j - 1]; end = z.t + z.d; nxt = j < len(notes)
        if nxt: u, D = S[j], notes[j].t - a.t; ons = u[2] - u[0]; gap = u[0] - s[1]; coda = s[1] - s[3]; rest = notes[j].t - ons - end > .1 or gap > .25
        if not nxt or rest:                                         # the phrase breathes here
            coda = min(max(0., s[1] - s[3]), .32); co = min(coda, .5 * (end - a.t) + .06) if nxt else coda; ve = max(a.t + .03, end - .4 * co); lim = notes[j].t - min(ons, .3) if nxt else 1e9; stop = min(ve + co, lim)
            if nxt: o = min(ons, .3); lay(notes[j].t - o, notes[j].t, u[2] - o, u[2], i=j)
            seg.append((a.t, ve)); tail = (ve, stop, s[3], s[3] + coda * (stop - ve) / max(1e-6, co))
        else:                                                       # what lies between two vowels, at speaking speed if there is room
            bet = u[2] - s[3]; pause = max(0., gap - .05); bet -= pause; o = min(bet, rush * D); ve = notes[j].t - o; seg.append((a.t, ve)); w = o / max(1e-6, bet)
            if pause: m = ve + (coda + .025) * w; lay(ve, m, s[3], s[1] + .025, i=i); lay(m, notes[j].t, u[0] - .025, u[2], i=j)
            else: lay(ve, notes[j].t, s[3], u[2], i=i)
            tail = None
        L, m = s[3] - s[2], ve - a.t; k = np.arange(max(0, f(a.t)), min(K, f(ve))); x = (k * FP - a.t).clip(0)
        if m <= 1.2 * L: y = x / m * L
        else:                                                       # start and end of the vowel at their own speed, the middle drawn out, wandering a little so that it is never the same cycle twice in a row
            h, t = .3 * L, .42 * L; y = np.interp(x, [0, h, m - t, m], [0, h, L - t, L]); mid = (x > h) & (x < m - t)
            if mid.sum() > 30: y[mid] += .1 * L * np.tanh(V._lp_noise(rng, int(mid.sum()), 1.1)) * np.sin(np.pi * np.linspace(0, 1, mid.sum())) ** .5
        q[k] = (s[2] + y) / FP; on[k] = 1; vow[k] = 1; who[k] = i
        if tail: lay(*tail, i=i)
    f0 = np.clip(hz(V.pitch_curve(notes, K, 0., porta, .5, vib, 5.6, .24, scoop, jitter, tune, seed)), 25, 4000); qi = np.clip(np.round(q).astype(int), 0, len(A.f0) - 1)
    vo = np.maximum((A.f0 > 0)[qi] * 1., vow * .999); vo = np.convolve(np.pad(vo, 1, mode="edge"), [.25, .5, .25], "valid"); e = np.convolve(np.pad(on, 2, mode="edge"), np.ones(5) / 5, "valid") * on; g = np.ones(K)
    for i, (t0, t1) in zip(G, seg):                                 # one loudness for the notes, a small swell on the long ones, let go at the end
        z = S[i]; m = np.sqrt(np.mean(A.x[int(z[2] * SR):max(int(z[2] * SR) + 480, int(z[3] * SR))] ** 2)) + 1e-6; g[who == i] = (level * 1.1 * (notes[i].v / .85) ** 1.5 / m) ** even * (level * 1.1 / .1) ** (1 - even)
        kk = np.arange(max(0, f(t0)), min(K, f(t1))); x = np.linspace(0, 1, len(kk)); g[kk] *= 10 ** (swell * min(1., (t1 - t0) / .7) * (2.4 * np.sin(np.pi * x) ** .8 - 2.4 * x) / 20)
    md = np.median(g[vow > 0]); g = np.clip(g, md / 2.2, md * 2.2); g = np.exp(np.convolve(np.pad(np.log(g), 4, mode="edge"), np.ones(9) / 9, "valid")) * e
    if not hasattr(A, "_mk"): A._mk = V._marks(sg.sosfiltfilt(sg.butter(2, 1200, "lp", fs=SR, output="sos"), A.x), A.f0)
    y, _ = V._psola(n, A.x, A._mk, A.f0, f0, q, np.ones(K), vo * g, .5 + .2 * (rng.random(4096) - .5)); y = y + V._copy(n, A.x, q, (1 - vo) * g * 10 ** (crisp / 20))
    if breath: y = y + breath * level * sg.sosfiltfilt(sg.butter(2, [1800, 9000], "bp", fs=SR, output="sos"), rng.standard_normal(n)) * np.interp(np.arange(n) / V.HOP, np.arange(K), e * vow)
    if comp: y = V.compress(V._nd(y), level * 1.6, 1 + 3 * comp)
    y = V._tone(y, presence, air)[:n]
    if inhale and notes[0].t > .3:                                  # a small breath in before the first sound
        m = int(.24 * SR); b = sg.sosfiltfilt(sg.butter(2, [1500, 7500], "bp", fs=SR, output="sos"), rng.standard_normal(m)) * np.sin(np.pi * np.linspace(0, 1, m) ** 1.5) ** 1.5; o = int((notes[0].t - c0 - .27) * SR)
        if o > 0: y[o:o + m] += b * inhale * level * .22
    return fade((y[:, None] * np.ones(2)).astype(np.float32), .003, .01)

# ---------------------------------------------------------------- a light hand on a real take
def _seeded():
    from parselmouth.praat import call, run
    run("random_initializeWithSeedUnsafelyButPredictably (5489)"); return call

def _track(x, lo, hi):
    import parselmouth as pm
    p = pm.Sound(x, SR).to_pitch_ac(time_step=.005, pitch_floor=lo, pitch_ceiling=hi, voicing_threshold=.42, octave_jump_cost=.6, octave_cost=.02); f = p.selected_array["frequency"]
    return p.xs(), np.where(f > 0, 69 + 12 * np.log2(np.maximum(f, 1) / V.hz(69)), np.nan)

def refine(x, marks, reach=.085):
    b = sg.sosfiltfilt(sg.butter(4, [250, 3500], "band", fs=SR, output="sos"), _mono(x)); e = 10 * np.log10(np.convolve(b ** 2, np.hanning(720) / 360, "same")[::48] + 1e-12); e = np.maximum(e, e.max() - 40); d = np.zeros(len(e)); d[12:-12] = e[24:] - e[:-24]; o = []
    for m in marks:
        k = np.arange(max(0, int((m - reach) * 1000)), min(len(e), int((m + reach) * 1000))); w = d[k] * np.exp(-.5 * ((k / 1000 - m) / (reach * .62)) ** 2); j = int(np.argmax(w)); n = k[j] / 1000 + .006 if w[j] > 3.5 else m
        if o and n < o[-1] + .06: n = max(m, o[-1] + .06)
        o.append(float(n))
    return o

def tuck(x, marks, times, pitches, free=1.0, straight=.75, lo=150, hi=900, smin=.55, smax=1.9, glide=.045, endmark=None):
    import parselmouth as pm
    x = _mono(x); N = len(marks); marks = np.maximum.accumulate(np.asarray(marks, float) + np.arange(N) * 1e-3); own = marks - np.asarray(times, float); own = .05 * free * np.tanh((own - np.median(own)) / (.11 * max(free, 1e-6)))
    want = np.asarray(times, float) + own; T = len(x) / SR; t, m = _track(x, lo, hi); en = np.sqrt(np.interp(t, np.arange(len(x)) / SR, np.convolve(x ** 2, np.ones(960) / 960, "same"))); sh = []; ends = list(marks[1:]) + [endmark or T]
    for i in range(N):                                              # one shift per syllable
        a, b = marks[i], ends[i]; k = (t > a + min(.035, (b - a) * .25)) & (t < b - min(.03, (b - a) * .15)); g = m[k & (en > en[k].max() * .12 if k.any() else k)]; g = g[~np.isnan(g)]
        if len(g) < 3: sh.append(None); continue
        med = np.median(g[:max(6, int(len(g) * .8))]); d = (pitches[i] if pitches[i] is not None else round(med)) - med; sh.append(d if abs(d) > .45 else d * straight)
    known = [s for s in sh if s is not None] or [0]
    for i in range(N):
        if sh[i] is None: sh[i] = next((sh[j] for j in range(i + 1, N) if sh[j] is not None), known[-1])
    S = np.full(len(t), sh[0], float)
    for i in range(1, N): u = np.clip((t - (marks[i] - glide)) / glide, 0, 1); u = u * u * (3 - 2 * u); S = np.where(t >= marks[i] - glide, sh[i - 1] + (sh[i] - sh[i - 1]) * u, S)      # it changes during the consonant
    call = _seeded(); man = call(pm.Sound(x, SR), "To Manipulation", .005, lo, hi); pt = call(man, "Extract pitch tier"); call(pt, "Remove points between", 0, T)
    for a, b in zip(t, m + S):
        if b == b: call(pt, "Add point", float(a), float(hz(b)))
    call([pt, man], "Replace pitch tier"); dt = call("Create DurationTier", "d", 0, T); out = [marks[0]]; call(dt, "Add point", max(marks[0] - .002, .0001), 1.0)
    for i in range(N - 1):                                          # one bend between syllable starts
        r = float(np.clip((want[i + 1] - want[0] + marks[0] - out[-1]) / (marks[i + 1] - marks[i]), smin, smax)); out.append(out[-1] + r * (marks[i + 1] - marks[i])); call(dt, "Add point", marks[i] + .001, r); call(dt, "Add point", marks[i + 1] - .001, r)
    call(dt, "Add point", min(marks[-1] + .002, T - .001), 1.0); call([dt, man], "Replace duration tier"); y = call(man, "Get resynthesis (overlap-add)").values[0].astype(np.float32)
    return y, np.array(out), float(want[0] - marks[0]), np.array(sh)

def retime(x, points, pitch=None, lo=70, hi=500, mul=1.0):
    import parselmouth as pm
    x = _mono(x); pts = [(float(a), float(b)) for a, b in points]; A = np.array([q[0] for q in pts]); B = np.array([q[1] for q in pts])
    if len(pts) < 2 or not ((np.diff(A) > 0).all() and (np.diff(B) > 0).all()): raise ValueError(f"kw.sung.retime: the points must rise in both columns: {pts}")
    a0 = max(0, A[0] - .15); a1 = min(len(x) / SR, A[-1] + .15); s = pm.Sound(x[int(a0 * SR):int(a1 * SR)], SR); call = _seeded(); m = call(s, "To Manipulation", .005, lo, hi); dt = call("Create DurationTier", "d", 0, s.duration); e = 3e-4
    for (p, q), (r, t) in zip(pts, pts[1:]): k = (t - q) / (r - p); w = min(2e-4, (r - p) / 4); call(dt, "Add point", p - a0 + w, k); call(dt, "Add point", r - a0 - w, k)
    if A[0] - a0 > e: call(dt, "Add point", A[0] - a0 - e, 1)
    if a1 - A[-1] > e: call(dt, "Add point", A[-1] - a0 + e, 1)
    call([m, dt], "Replace duration tier")
    if mul != 1.0: pt = call(m, "Extract pitch tier"); call(pt, "Multiply frequencies", 0, s.duration, float(mul)); call([m, pt], "Replace pitch tier")
    if pitch is not None:
        t, mi = np.asarray(pitch[0], float), np.asarray(pitch[1], float); src = np.interp(t, B, A); k = (t >= B[0]) & (t <= B[-1]); pt = call("Create PitchTier", "p", 0, s.duration)
        for u, v in zip(src[k], mi[k]): call(pt, "Add point", float(u - a0), float(hz(v)))
        call([m, pt], "Replace pitch tier")
    z = call(m, "Get resynthesis (overlap-add)").values[0]; i = int(round((A[0] - a0) * SR)); n = int(round((B[-1] - B[0]) * SR)); z = z[i:i + n]; return np.pad(z, (0, max(0, n - len(z)))).astype(np.float32)

# ---------------------------------------------------------------- a reading on the beat
def _pieces(S, t, strong, cut_cost=.045, limit=.10):
    """where to cut: dynamic programme over word starts; a piece costs what is left after its best tempo and offset"""
    n = len(S); v = np.array([s[2] for s in S]); w = np.where(strong, 2., 1.); best = [0.] + [1e9] * n; frm = [0] * (n + 1)
    def fit(i, j):
        a, b, c = v[i:j], t[i:j], w[i:j]
        if j - i < 3 or a[-1] - a[0] < .25: k = 1. if j - i < 2 else np.clip((b[-1] - b[0]) / max(.05, a[-1] - a[0]), .72, 1.3)
        else: k = np.clip(np.polyfit(a, b, 1, w=c)[0], .72, 1.3)
        o = np.average(b - k * a, weights=c); r = k * a + o - b; return float((c * r ** 2).sum() + 4 * np.maximum(np.abs(r) - limit, 0).sum() * .05 + .002 * abs(np.log(k)) * (j - i)), k, o
    for j in range(1, n + 1):
        for i in range(j):
            if i and S[i].word == S[i - 1].word: continue
            pen = 0 if i == 0 else cut_cost ** 2 * (.15 if S[i][0] - S[i - 1][1] > .05 else 4); c = best[i] + fit(i, j)[0] + pen
            if c < best[j]: best[j] = c; frm[j] = i
    out = []; j = n
    while j: out.append((frm[j], j)); j = frm[j]
    return [(i, j) + fit(i, j)[1:] for i, j in out[::-1]]

def pocket(x, segments, targets, strong=None, human=.22, lo=65, hi=400, hold=None, cut_cost=.045, mul=1.0):
    x = _mono(x); S = [s if isinstance(s, V.Seg) else V.Seg(*s, word=i) for i, s in enumerate(segments)]; t = np.asarray(targets, float); n = len(S)
    if len(t) != n: raise ValueError(f"kw.sung.pocket: {n} syllables, {len(t)} targets")
    if (np.diff(t) <= 0).any(): raise ValueError("kw.sung.pocket: targets must rise")
    P = _pieces(S, t, np.ones(n, bool) if strong is None else np.asarray(strong, bool), cut_cost); start = t[0] - .30; out = np.zeros(int((t[-1] + 1.2 - start) * SR) + 1, np.float32)
    for i, j, k, o in P:
        r = k * np.array([s[2] for s in S[i:j]]) + o - t[i:j]; tt = t[i:j] + np.clip(r * human, -.014, .014); pts = []; lim = t[j] - min(.16, S[j][2] - S[j][0]) if j < n else 1e9
        for q, s in enumerate(S[i:j]):
            on, c = tt[q], s[2] - s[0]; c2 = min(c * min(1.05, max(.75, k)), .16 + .5 * c, max(.012, .55 * (on - tt[q - 1]) if q else 1.)); pts = [p for p in pts if p[1] < on - c2 - .004 and p[0] < s[0] - .003] + [(s[0], on - c2), (s[2], on)]
            if q + 1 == j - i:                                      # last syllable of a piece: its own length, unless the next piece is already there
                coda = max(0., s[1] - s[3]); v2 = (hold or {}).get(i + q) or (s[3] - s[2]) * np.clip(k, .85, 1.12); cd = coda * .97; av = lim - .012 - on
                if v2 + cd > av: cd = min(cd, .45 * av); v2 = max(.03, av - cd)
                pts += [(s[3], on + v2)] + ([(s[1], on + v2 + cd)] if coda > .008 else [])
        q = [pts[0]]
        for p in pts[1:]:
            if p[0] > q[-1][0] + .002 and p[1] > q[-1][1] + .002: q.append(p)
        lead = max(min(.02, S[i][0] - (S[i - 1][1] if i else 0)), .004); q = [(max(0, q[0][0] - lead), q[0][1] - lead)] + q; tail = .05 if j == n or S[j][0] - S[j - 1][1] > .05 else .008; tail = min(tail, max(.004, lim - .004 - q[-1][1])); q.append((min(len(x) / SR - .001, q[-1][0] + tail), q[-1][1] + tail))
        if q[1][0] <= q[0][0]: q = q[1:]
        y = retime(x, q, None, lo, hi, mul); f0 = min(len(y) // 4, int(.004 * SR)); f1 = min(len(y) // 3, int((.03 if tail > .02 else .012) * SR)); y[:f0] *= np.linspace(0, 1, f0); y[-f1:] *= np.linspace(1, 0, f1)
        at = int((q[0][1] - start) * SR); y = y[max(0, -at):]; at = max(0, at); out[at:at + len(y)] += y[:len(out) - at]
    return out, float(start)

# ---------------------------------------------------------------- check
def _line(ps=(57, 59, 55, 57, 60), step=.32):
    """a test singer: vowel-like tones with noise consonants in front, so that nothing has to be downloaded"""
    n = int((len(ps) * step + .5) * SR); t = np.arange(n) / SR; x = np.zeros(n); S = []; rng = np.random.default_rng(1)
    for i, p in enumerate(ps):
        a = .2 + i * step; vs, ve = a + .06, a + step - .05; k = (t >= vs) & (t < ve); u = (t[k] - vs) / (ve - vs); f = float(hz(p)); ph = 2 * np.pi * np.cumsum(f * 2 ** (.15 * np.sin(2 * np.pi * 5.5 * t[k]) / 12)) / SR
        x[k] += sum(np.sin(h * ph) * np.exp(-((h * f - 650) / 500) ** 2) + .3 * np.sin(h * ph) / h for h in range(1, 14)) * np.minimum(1, np.minimum(u / .08, (1 - u) / .15)) * .2; c = (t >= a) & (t < vs); x[c] += rng.normal(0, .05, int(c.sum())) * np.hanning(int(c.sum())); S.append(V.Seg(a, ve, vs, ve, "sa", "s", "a", i))
    return x.astype(np.float32), S

def _selftest():
    x, S = _line(); ok = True
    N = [Note(.5 + .5 * i, .45, p, .8) for i, p in enumerate((60, 62, 57, 59, 64))]; y = croon(x, S, N, 3.4, vib=0, scoop=0, human=0); c = V.track(y, N); a = np.nanmax(np.abs(c)); ok &= a < 25; print("croon   worst note", round(float(a), 1), "cents")
    marks = [s[2] for s in S]; want = [.3 + .36 * i for i in range(5)]; z, m, d, sh = tuck(x, marks, want, [58, 60, 56, 58, 61], free=0, lo=120, hi=500); e = np.abs(np.diff(m) - .36).max(); ok &= e < .002 and np.abs(np.array(sh) - 1).max() < .3; print("tuck    spacing off by", round(1000 * float(e), 2), "ms; shifts", np.round(sh, 2))
    t = [.5, .75, 1.25, 1.5, 2.0]; w, s0 = pocket(x, S, t, human=0, lo=100, hi=400); f = V.analyse(w).f0; on = [i * FP + s0 for i in range(3, len(f)) if f[i] > 0 and not f[i - 3:i].any()]; e = max(min(abs(o - q) for o in on) for q in t); ok &= e < .03; print("pocket  vowels start within", round(1000 * e, 1), "ms of the beat")
    print("SUNG OK" if ok else "SUNG FAILED"); return bool(ok)

if __name__ == "__main__":
    import sys
    sys.exit(not _selftest())
