"""glide.py: notes that travel. An 808 whose pitch slides while it keeps ringing, and wide saw chords whose voices slide into the next chord.
Both keep their oscillators running through the whole part, so a slide is one sound moving and not two notes cross-faded. That is the difference to kw.bass.sub(shape="808") and kw.synth.supersaw_chords,
which start every note anew.

    from kw import glide
    y = glide.low([Note(0, .9, 29), Note(.9, .5, 36, .8, {"glide": .09}), Note(1.5, .5, 29, .9, {"bend": [(.5, 0), (.9, 12)]})], 2.2)
    z = glide.chords([(0, .25, ["F3", "A3", "C4", "E4"], .9), (.5, 1.4, ["E3", "G3", "C4", "D4"], .9, .2, "oi")], 2.2)          # the second one pulses every .2 s and says "oi"

low(notes, length_s, punch=9, decay=1.3, glide=.06, dirt=.4, say=None, split=False) -> (n, 2), the same in both channels (or (floor, dirt), two mono arrays, with split=True)
    One line at a time. Every struck note starts at the same phase, so repeated notes hit alike.
    punch  semitones the pitch falls through at the start of a struck note; decay  seconds; dirt  how much of the folded upper layer (130 Hz to 3.2 kHz) is mixed in: without it a phone plays nothing under about 200 Hz.
    say    vowels for the dirt, one string for all notes ("oa") or art {"say": "uo"} per note: the layer opens and closes like a mouth (a e i o u).
    art    glide=s: no new hit, the pitch travels from the note before within about s seconds and the ringing goes on (leave no gap between the notes); slide_from=semitones: a new hit that starts off its pitch;
           bend=[(0..1, semitones), ...]; knock=0..2 scales punch; swell=s fades in; dirt=0..2 scales the upper layer of one note.
    split  when the mix should place floor and dirt itself: floor in the middle and ducked by the kick, dirt wide.
chords(hits, length_s, voices=7, detune=15, width=.9, glide=.035, lo=350, hi=9000, floor=.12, res=.75, attack=.004, release=.05, octave=.35, sub=0, air=.04, mouth=.5, seed=0) -> (n, 2)
    hits = [(t, dur, [pitches low to high], vel, shape, say), ...]; shape and say may be left out. Pitches are MIDI or names. The lowest note of a chord slides to the lowest of the next, and so on: write them in that order.
    shape  None: struck, sinks a little | seconds: pulses that open filter and loudness together, one every so many seconds | (first, last): pulses that speed up or slow down | "swell": grows to its end | "breath": in and out | "hold": open
    say    vowels spread over the chord, mixed in by `mouth` 0..1.
    floor  how far a pulse shuts (0 = silence); lo, hi  the filter shut and open in Hz, also paths [(t, Hz), ...]; octave, sub, air  the upper double, a saw an octave under the lowest line, noise.
    Duck it with the kick yourself (kw.fx.duck). Peak is about .3 to .6: turn it up in the mix.

LIMITS  low() is monophonic. Chords with different numbers of notes double their top note. A pulse is counted from the start of its chord, not from the bar.
Check: python -m kw.glide"""
from __future__ import annotations
import math
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt
from .core import SR, Note, hz, n_, p as _p
from . import synth as S
from .bass import _limit, _out

# ---------------------------------------------------------------- one low line
def _mouth(y, F, q, amt):
    """formant peaks that travel: F = four paths in Hz as long as y"""
    out = np.zeros_like(y)
    for f, g, k in zip(F, (1, .95, .6, .35), q): out += g * np.stack([S._k_svf(np.ascontiguousarray(y[:, c]), f, np.full(len(y), float(k)), 1, float(SR)) for c in range(y.shape[1])], 1)
    return y * (1 - .55 * amt) + amt * 1.5 * out

def _vowels(spans, n):
    """[(t0, t1, "oa")] -> four formant paths; a vowel stays until the next one"""
    P = []
    for a, b, w in spans:
        k = [c for c in w if c in S.VOWEL]; u = [0.] if len(k) == 1 else [.04, .5] if len(k) == 2 else np.linspace(0, 1, len(k)); P += [(a + (b - a) * x, S.VOWEL[c]) for x, c in zip(u, k)]
    t = np.arange(n) / SR; P.sort(key=lambda q: q[0]); return [np.exp(np.interp(t, [q[0] for q in P], [math.log(q[1][j]) for q in P])) for j in range(4)] if P else None

def low(notes, length_s, punch=9.0, decay=1.3, glide=.06, dirt=.4, say=None, split=False):
    n = n_(length_s); f = np.zeros(n); a = np.zeros(n); g = np.zeros(n); ns = sorted((q for q in notes if q.d > 0), key=lambda q: q.t); starts = []; prev = 0.; spans = []
    for i, q in enumerate(ns):
        e = q.art or {}; i0, i1 = n_(q.t), min(n_(q.t + q.d), n); i0 = max(0, i0)
        if i + 1 < len(ns): i1 = min(i1, max(i0, n_(ns[i + 1].t)))
        if i1 <= i0: continue
        u = np.arange(i1 - i0) / SR; pc = np.full(i1 - i0, float(q.p)); was = a[i0 - 1] if i0 else 0.; tied = "glide" in e and was > 1e-4
        if tied: pc += (prev - q.p) * np.exp(-u / max(.003, e["glide"]) * 2.5); top = max(was, q.v * .92); env = (was + (top - was) * (1 - np.exp(-u / .012))) * np.exp(-u / decay)
        else:
            pc += punch * e.get("knock", 1.) * (.6 + .4 * q.v) * np.exp(-u / .016); env = q.v * np.exp(-u / decay) * np.sin(np.pi / 2 * np.minimum(1, u / .0035)) ** 2; starts.append(i0)
            if e.get("slide_from"): pc += e["slide_from"] * np.exp(-u / max(.003, e.get("glide", glide)) * 2.5)
            if e.get("swell"): env *= np.clip(u / e["swell"], 0, 1) ** 1.5
        if e.get("bend"): x, y = zip(*e["bend"]); b = np.interp(u / q.d, (0, *x), (0, *y)); k = max(1, n_(.01)); pc += np.convolve(np.pad(b, (k, k), "edge"), np.hanning(2 * k + 1) / k, "valid")
        nx = ns[i + 1] if i + 1 < len(ns) else None
        if not (nx and "glide" in (nx.art or {}) and nx.t - (q.t + q.d) < .02): r = min(n_(.018), len(u) // 2); env[len(u) - r:] *= .5 + .5 * np.cos(np.pi * np.arange(r) / max(1, r))
        elif n_(nx.t) > i1: j = min(n, n_(nx.t)); f[i1:j] = pc[-1]; a[i1:j] = env[-1]          # a hair of a gap before a slide is closed
        f[i0:i1] = pc; a[i0:i1] = env; g[i0:i1] = e.get("dirt", 1.); prev = pc[-1]; w = e.get("say", say)
        if w: spans.append((q.t, q.t + q.d, w))
    ph = np.cumsum(np.where(a > 0, hz(f), 0)) / SR; base = np.zeros(n)
    for i, j in zip(starts, starts[1:] + [n]): base[i:j] = ph[i]
    ph = 2 * np.pi * (ph - base); s = np.sin(ph); s2 = np.sin(2 * ph + .35) - math.sin(.35); fl = np.tanh(1.5 * a * (s + .22 * s2)) / math.tanh(1.5); d = np.tanh(5.5 * a * (s + .32 * s2) + .35 * a) - np.tanh(.35 * a); d += .5 * np.sin(2.2 * d * np.pi * a)
    k = np.ones(480) / 480; d = d * np.convolve(np.pad(g, 240, mode="edge"), k, "valid")[:n]; d = sosfilt(butter(2, 3200, "lp", fs=SR, output="sos"), sosfilt(butter(2, 130, "hp", fs=SR, output="sos"), d)) * .5; F = _vowels(spans, n)
    if F: d = _mouth(d[:, None], F, (6, 8, 8, 9), .75)[:, 0]
    fl = sosfilt(butter(1, 18, "hp", fs=SR, output="sos"), fl) * .8
    if split: return fl.astype(np.float32), d.astype(np.float32)
    y = _limit(fl + dirt * d); return _out(np.stack([y, y], 1), length_s).astype(np.float32)

# ---------------------------------------------------------------- chords whose lines slide
@njit(cache=True, fastmath=True)
def _crowd(P, G, cents, pan, gain, ph, out):
    """P: Hz per line per ms; every saw band-limited (polyblep)"""
    L, M = P.shape; V = cents.shape[1]
    for l in range(L):
        for v in range(V):
            r = 2 ** (cents[l, v] / 1200); a = ph[l, v]; gl = gain[l, v] * math.cos((pan[l, v] + 1) * math.pi / 4); gr = gain[l, v] * math.sin((pan[l, v] + 1) * math.pi / 4)
            for m in range(M - 1):
                g0, g1 = G[m], G[m + 1]
                if g0 <= 1e-5 and g1 <= 1e-5: continue
                f0 = P[l, m] * r / 48000; f1 = P[l, m + 1] * r / 48000
                for i in range(48):
                    f = f0 + (f1 - f0) * i / 48; a += f
                    if a >= 1: a -= 1
                    y = 2 * a - 1
                    if a < f: x = a / f; y -= x + x - x * x - 1
                    elif a > 1 - f: x = (a - 1) / f; y -= x * x + x + x + 1
                    o = m * 48 + i
                    if o < out.shape[0]: out[o, 0] += y * gl; out[o, 1] += y * gr

def _path(v, t): return np.full(len(t), float(v)) if np.isscalar(v) else np.exp(np.interp(t, [q[0] for q in v], np.log([q[1] for q in v])))

def chords(hits, length_s, voices=7, detune=15.0, width=.9, glide=.035, lo=350.0, hi=9000.0, floor=.12, res=.75, attack=.004, release=.05, octave=.35, sub=0.0, air=.04, mouth=.5, seed=0):
    n = int(length_s * SR); M = n // 48 + 2; t = np.arange(M) / 1000; rng = np.random.default_rng(seed); H = [(h[0], h[1], sorted(_p(q) for q in h[2]), h[3] if len(h) > 3 else .8, h[4] if len(h) > 4 else None, h[5] if len(h) > 5 else "") for h in sorted(hits, key=lambda h: h[0])]
    if not H: return np.zeros((n, 2), np.float32)
    L = max(len(h[2]) for h in H); tgt = np.zeros((L, M)); g = np.zeros(M); w = np.ones(M); prev = 0
    for k, (a, d, q, v, shape, _) in enumerate(H):
        z = H[k + 1][0] if k + 1 < len(H) else length_s; q = np.array(q + [q[-1]] * (L - len(q)))[:, None]; j0, j1 = int(a * 1000), min(M, int((a + d) * 1000)); i1 = min(M, int(z * 1000)) if k + 1 < len(H) else M
        if k == 0: tgt[:, :j0] = q
        tgt[:, j0:i1] = q; x = t[j0:j1] - a; g[j0:j1] = np.minimum(1, x / attack + .02) * v; r = np.arange(j1, min(M, j1 + int(release * 6000)))
        if len(r): g[r] = np.maximum(g[r], v * np.exp(-(r - j1) / 1000 / release))
        u = np.clip(x / d, 0, 1)
        if isinstance(shape, str): c = {"swell": .05 + .95 * u ** 1.7, "breath": np.sin(np.pi * u ** .62) ** 1.15, "hold": np.ones(len(u))}[shape]; w[j0:j1] = floor + (1 - floor) * c
        elif shape: w0, w1 = shape if isinstance(shape, (tuple, list)) else (shape, shape); ph = d * (np.log(w0 / (w0 + (w1 - w0) * u)) / (w0 - w1) if w0 != w1 else u / w0); w[j0:j1] = floor + (1 - floor) * (.5 + .5 * np.cos(2 * np.pi * (ph % 1) ** .85))
        else: w[j0:j1] = .55 + .45 * np.exp(-x / .16)
        w[j1:] = w[max(0, j1 - 1)]
    P = tgt.copy(); a = 1 - math.exp(-1 / max(1e-3, glide * 1000 / 2.5))
    for m in range(1, M): P[:, m] = P[:, m - 1] + (tgt[:, m] - P[:, m - 1]) * a
    drift = np.array([np.convolve(rng.standard_normal(M + 800), np.hanning(800) / 20, "valid")[:M] for _ in range(L)]) * .03; f = hz(P + drift)
    c = np.linspace(-1, 1, voices) * detune if voices > 1 else np.zeros(1); D = max(detune, 1e-9); cents = np.array([np.sign(c) * np.abs(c / D) ** 1.25 * detune + rng.normal(0, 1.1, voices) for _ in range(L)]); pan = np.array([rng.permutation(np.linspace(-1, 1, voices)) * width for _ in range(L)]); gain = np.array([(1 - .45 * np.abs(c) / D) for _ in range(L)]) / math.sqrt(voices * L) * .5
    out = np.zeros((n, 2)); _crowd(f, g, cents, pan, gain, rng.random((L, voices)), out)
    if octave: _crowd(f * 2, g, cents * 1.1, -pan, gain * octave, rng.random((L, voices)), out)
    if sub: _crowd(f[:1] / 2, g, np.zeros((1, 1)), np.zeros((1, 1)), np.full((1, 1), sub * .3), np.zeros((1, 1)), out)
    if air: out += rng.standard_normal((n, 2)) * air * .4 * np.interp(np.arange(n) / 48, np.arange(M), g)[:, None]
    T = np.arange(n) / 48; k = np.interp(T, np.arange(M), np.convolve(np.pad(w, 3, mode="edge"), np.ones(7) / 7, "valid")); lo_, hi_ = _path(lo, t), _path(hi, t); fc = np.minimum(np.interp(T, np.arange(M), lo_) * np.interp(T, np.arange(M), hi_ / lo_) ** (k ** .8), 19000.)
    y = np.stack([S.svf(S.svf(out[:, c], fc, res), fc, .6) for c in (0, 1)], 1); F = _vowels([(h[0], h[0] + h[1], h[5]) for h in H if h[5]], n) if mouth else None
    if F:                                                           # only the chords that have something to say go through the mouth
        on = np.zeros(M)
        for i, h in enumerate(H): on[int(h[0] * 1000):min(M, int((H[i + 1][0] if i + 1 < len(H) else length_s) * 1000) + 1)] = bool(h[5])
        on = np.interp(T, np.arange(M), np.convolve(np.pad(on, 4, mode="edge"), np.ones(9) / 9, "valid"))[:, None]; y = y + (_mouth(y.astype(np.float64), F, (5, 7, 8, 9), mouth) - y) * on
    return (y * (.25 + .75 * k)[:, None]).astype(np.float32)

def _selftest():
    ok = True; f = lambda x, a, b, lo, hi: (lambda s: float((np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 19))[int(lo * (1 << 19) / SR):int(hi * (1 << 19) / SR)].argmax() + int(lo * (1 << 19) / SR)) * SR / (1 << 19)))(np.asarray(x, float).reshape(len(x), -1)[n_(a):n_(b), 0])
    x = low([Note(0, .8, 33), Note(.8, .8, 40, .8, {"glide": .08}), Note(1.7, .6, 33)], 2.5, say="oa"); c = [1200 * math.log2(f(x, a, b, 30, 120) / float(hz(q))) for a, b, q in ((.25, .75, 33), (1.1, 1.55, 40), (1.9, 2.2, 33))]; ok &= max(map(abs, c)) < 12; print("low: cents off", np.round(c, 1))
    fl, d = low([Note(0, .8, 33), Note(.8, .8, 40, .8, {"glide": .08})], 1.7, split=True); j = np.abs(np.diff(fl)); ok &= j[n_(.78):n_(.82)].max() < 1.6 * j[n_(.4):n_(.7)].max(); print("     no jump at the slide:", round(float(j[n_(.78):n_(.82)].max() / j[n_(.4):n_(.7)].max()), 2)); S_ = np.abs(np.fft.rfft(d)) ** 2; ok &= S_[int(200 * len(d) / SR):].sum() > .3 * S_.sum()
    y = chords([(0, .5, [57], .9, "hold"), (.5, 1., [64], .9, .25, "oi")], 1.6, voices=1, octave=0, air=0, glide=.05, detune=0); c = [1200 * math.log2(f(y, a, b, q0, q1) / float(hz(q))) for a, b, q, q0, q1 in ((.1, .45, 57, 180, 260), (.9, 1.4, 64, 280, 380))]; ok &= max(map(abs, c)) < 15; print("chords: cents off", np.round(c, 1)); e = np.abs(y[n_(.5):n_(1.5)]).max(1).reshape(20, -1).max(1); ok &= e.max() > 2.5 * e.min(); print("     pulses", np.round(e, 2))
    print("GLIDE OK" if ok else "GLIDE FAILED"); return bool(ok)

if __name__ == "__main__":
    import sys
    sys.exit(not _selftest())
