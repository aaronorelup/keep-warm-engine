"""kw.bass: every bass. All functions: fn(notes, length_s, ...) -> float32 (n_(length_s), 2), peak <= 0.95, no
state, deterministic by seed. Low end is mono below about 120 Hz. Pitch comes from core.hz().
After any edit of this file the first call compiles for 20 to 60 s. Then a 2-minute part costs 12 s (upright),
20 s (slap, finger) or 31 s (growl) of CPU; on a fully loaded laptop the clock says 40 to 75 s.

    from kw import bass; from kw.core import *
    g = Grid(108, swing=.56); y = bass.electric(g.seq(RIFF), g.sec(8) + .5, "slap", seed=1)

electric(notes, length_s, tone="slap", seed=0, amp=None, engine="hybrid", room=None, human=1.0, hands=1.0, gain=1.0)
    tone    "slap" funk, scooped and bright | "finger" round with a growl | "pick" driven, wiry | "motown" flatwounds, short highs
    human   0..2 timing push and pull (about 5 ms), uneven force and length. Use 0 against machine drums or for unison with a sequencer.
    hands   0..2 dead-string touches in the gaps, hiss, 50 Hz hum. 0 = clean.
    room    0..1 short stereo air above 280 Hz (default about .15). 0 = pure mono, leave space to the mix.
    amp     dict, any of: low, scoop, mid, high (dB), drive 0..1, comp (ratio), cab 0..1. e.g. amp=dict(drive=.6, cab=.8, high=0)
    engine  "hybrid" (default) | "samples" | "model" (needs no sample files; used automatically when they are missing)
    Art keys on each Note (all optional):
      tech        slap | pop | finger | pick | ghost | ham | harm | slide. Default is the tone's own. ghost = dead percussive note
                  (its pitch hardly matters). ham = no new pluck: the string before it changes pitch, so put it right after a note
                  (gap < 90 ms); works for pull-offs too. harm = natural harmonic (best from G3 up). slide = slide_from -2.
      slide_from  semitones, e.g. -1 or -12. Under 3 st the slide starts on the beat; from 3 st up it starts EARLY and lands on the
                  beat ("in from nowhere"): leave about .13 to .4 s of room before the note. slide_time (s) overrides the length.
      growl       0..1 the BWOWW: a mouth opens and shuts over the note's length, with drive and lower string action. Give it > .4 s.
      vib         depth in semitones peak to peak (.2 to .5), vib_rate (5.3 Hz), vib_delay (s)
      bend        [(0..1 of the note, semitones), ...]      fall  semitones dropped at the end      acc  0..1 extra weight
      glide       seconds: slide on the same string from the previous note, no pluck (fretless feel)
    Two notes at once ring together (double-stops, tenths). Overlapping notes less than 3 st apart cut each other.
    Best range E1..C4. Works down to Ab0 (slack, dark) and up to about G4 (thin).
    v matters: .3 to .5 ghosts and pickups, .7 to .85 lines, .9 to 1 slaps and pops. It changes the tone, not only the level.

upright(notes, length_s, seed=0, wood=1.0, amp=None, room=.22, human=1.0, bright=0.0, gain=1.0)
    jazz pizzicato double bass. wood 0..2 finger, fingerboard and dead-note noise. bright 0..1. amp keys: low, growl, air (dB), drive.
    Same art keys: slide_from (smooth, no frets), vib, ham, ghost, harm, fall, bend, glide. Best range C1..C4. No bow.
    upright(g.seq([(0, .95, 'E1', .8), (1, .95, 'G1', .85, {"slide_from": -2})]), 2)      # walk with d of .9 to .95 beats

sub(notes, length_s, shape="warm", glide=0.0, drive=None, punch=0.0, decay=0.0, gain=1.0)
    shape sine | warm (more harmonics) | tri | square | organ | 808 (pitch knock, decays; decay = s). glide s.
    Notes with no gap are one unbroken wave. On a phone every sub vanishes (even warm at Db1 is
    29 dB down above 300 Hz): put a growl, reese or electric on top of it.

reese(notes, length_s, detune=16, cutoff=1600, res=.7, move=.5, drive=.6, sub=.8, width=.8, glide=0.0, seed=0, gain=1.0)
    five detuned saws, slow phaser, own mono sub. detune cents (8 slow roll .. 35 angry), cutoff Hz, both take paths; move 0..1.

growl(notes, length_s, vowels=None, rate=6.0, drive=.7, boil=.6, patch="talk", octave="auto", sub=.8, bubble=.35, width=.7,
      closed="w", glide=0.0, ott_=.6, steam=.5, seed=0, gain=1.0)
    the boiling voice. FM + saw + formant oscillators -> drive -> mouth filter -> OTT, clean mono sub under it, bubbles on top.
    An LFO opens the mouth from `closed` to the current vowel and pops it shut.
    vowels  path [(t_seconds, 'a'), ...]; letters: a e i o u A(ae) O(aw) r y w m x(scream), or a tuple (F1, F2, F3) in Hz
    rate    mouth speed in Hz: number or [(t, hz), ...]. Synced: bpm/60 * 1, 1.5, 2, 3, 4. 0 = mouth held open (then use vowels).
    boil    0 = exact machine LFO .. 1 = rice: every bubble its own length and height. Use 0 to .3 for tight riffs, .6 to 1 for the pot
            (bubbles then swell, climb in pitch and snap shut). The boiling is mostly heard from bubble: .8 to 1 when it must read.
    patch   talk | yoi (clean vowels) | metal | machine (comb) | gurgle (half-pitch, wet) | scream
    octave  "auto" puts the talking layer up an octave when the note is under 52 Hz (at 35 Hz a growl is a zipper). 0, 1, 2 to force.
    bubble 0..1, steam 0..2, sub 0..1.2, drive 0..1, ott_ 0..1
    Art keys: vowel "wa", "oi", "ieaou" (spread over the note), lfo (Hz or [(0..1, hz), ...]), patch, growl 0..1 (FM depth),
    slide_from, bend, fall, glide. In every synth here (growl, sub, reese, organ, acid) slides start ON the beat.
    q = 142/60; growl(g.seq([(0,1.4,'Db1',1,{"vowel":"wa","lfo":q}), (2,.45,'Db1',.95,{"vowel":"oi","patch":"yoi","lfo":0})]), 2)
    Phrase it like speech: gaps between words, a different patch or vowel per word. Non-stop notes turn to mush. Duck it under kicks.

bubbles(length_s, density=9, size=.6, key=None, simmer=.35, seed=0, gain=1.0)
    butsu butsu on its own. density = events per s (2 first trickle .. 25 rolling boil), size 0 fizz .. 1.2 porridge, simmer = water
    bed, key = MIDI pitch to tune the plops to its harmonics. density, size and key take paths [(t, v), ...].

organ_bass(notes, length_s, bright=.5, perc=.6, drive=.45, sub=.7, release=.045, room=.08, gain=1.0)
    garage M1-style organ: hollow, knocking, short. Play it staccato (d .2 to .5 beat) between E1 and G2, and double with sub().

acid(notes, length_s, cutoff=420, res=.82, env=.55, decay=.45, accent=.86, drive=.35, wave="saw", slide_t=.06, delay=None, gain=1.0)
    TB-303: 4-pole ladder with real accent build-up. cutoff (Hz), res 0..1 (sings above .85), env and decay all take paths.
    v >= accent (or art acc) accents. art slide=1 on a note glides INTO it from the note before with no new attack.
    wave "square" too. delay=(seconds, amount) ping-pong. Write 16ths with d about .13 beat.

Helpers: duck(x, kick_times, depth=.75, hold=.03, rel=.16) sidechain; ott(x, depth) for any (n,2); rig(mono, tone, **amp) the
amplifier for anything mono; string(key, dur, tech, v) -> (mono, lead_s) one modelled note; SLAP_SOLO rows for Grid.seq (32 beats, 108).

How it is made: slap, finger, pick and motown are real multisamples (Rickenbacker, Squier Jazz, flatwound Ibanez; upright: 1958 Otto
Rubner) re-pitched from measured f0. Above about 1.1 kHz the slap and pop attacks come from a physical string (up to 230 modes, 20
frets the string really hits, thumb and pull forces in newtons), so no two notes repeat. Three-way A/B files: out/demo/bass/ab
(x1 samples, x2 model, x3 hybrid). Tone was fitted to real slap recordings (IDMT single-track set): within 3 dB of two of the three takes up to 5 kHz,
brighter above. Real players vary their level more (3 to 4 dB against 2.4 here): write wider v than you think.
Honest limits: no bow, no tapping or strummed chords beyond two notes, no feedback. Long held slap notes over 3 s go dull like the real
thing. Slides over 12 st sound like a sampler. growl is loud in 300 to 800 Hz: keep vocals and other mids out of its way.
core.cached() is worth it for growl phrases (4 MB per 10 s); a 2-minute part writes 46 MB, and the disk is nearly full.
Self-test and demos: python -m kw.bass
"""
from __future__ import annotations
import os, json, math, functools
from concurrent.futures import ThreadPoolExecutor
import numpy as np, numba as nb, soundfile as sf
from scipy.signal import sosfilt, sosfiltfilt, butter, resample_poly, fftconvolve
from .core import SR, HOME, hz, midi, db, n_, p, Note, Grid, RIFF, to_stereo, fade, save

TAU = 2 * math.pi
DIR = os.path.join(HOME, "instruments", "bass")

# ================================================================ small tools
def _path(x, t, default=0.0):
    """scalar | [(t, value), ...] | callable -> array over t (linear interpolation, held ends)"""
    t = np.asarray(t, float)
    if x is None: x = default
    if callable(x): return np.asarray(x(t), float) * np.ones_like(t)
    if np.isscalar(x): return np.full(t.shape, float(x))
    a = sorted((float(q[0]), float(q[1])) for q in x)
    return np.interp(t, [q[0] for q in a], [q[1] for q in a])

def _rbj(kind, f, g=0.0, q=0.7071):
    A = 10 ** (g / 40); w = TAU * min(f, SR * .49) / SR; c, s = math.cos(w), math.sin(w); al = s / (2 * q); r = 2 * math.sqrt(A) * al
    if kind == "peak": b, a = (1 + al * A, -2 * c, 1 - al * A), (1 + al / A, -2 * c, 1 - al / A)
    elif kind == "low": b, a = (A * ((A + 1) - (A - 1) * c + r), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - r)), ((A + 1) + (A - 1) * c + r, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - r)
    elif kind == "high": b, a = (A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)), ((A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r)
    elif kind == "lp": b, a = ((1 - c) / 2, 1 - c, (1 - c) / 2), (1 + al, -2 * c, 1 - al)
    elif kind == "hp": b, a = ((1 + c) / 2, -(1 + c), (1 + c) / 2), (1 + al, -2 * c, 1 - al)
    return np.array([[b[0] / a[0], b[1] / a[0], b[2] / a[0], 1.0, a[1] / a[0], a[2] / a[0]]])
def _eq(x, *bands): return sosfilt(np.concatenate([_rbj(*b) for b in bands]), x, axis=0)
def _split(x, f):
    """zero-phase complementary split: low + high == x"""
    lo = sosfiltfilt(butter(2, f, fs=SR, output="sos"), x, axis=0); return lo, x - lo
def _sat(x, drive, asym=0.0, os_=2):
    """oversampled tanh with even harmonics; unity gain for small signals divided by drive"""
    if drive <= 0: return x
    y = resample_poly(x, os_, 1, axis=0) if os_ > 1 else x; y = np.tanh(y * drive + asym) - math.tanh(asym); y = resample_poly(y, 1, os_, axis=0)[:len(x)] if os_ > 1 else y
    return y / drive / (1 - math.tanh(asym) ** 2)

@nb.njit(cache=True, fastmath=True)
def _comp(x, sc, thr, ratio, att, rel, knee, sr):
    a = math.exp(-1 / (att * sr)); r = math.exp(-1 / (rel * sr)); g = 0.0; out = np.empty(len(x)); pw = 0.0; ap = math.exp(-1 / (.004 * sr))
    for i in range(len(x)):
        pw = ap * pw + (1 - ap) * sc[i] * sc[i]; l = 10 * math.log10(pw * 2 + 1e-12) - thr
        if l > knee: t = l * (1 / ratio - 1)
        elif l > -knee: t = (1 / ratio - 1) * (l + knee) ** 2 / (4 * knee)
        else: t = 0.0
        g = a * g + (1 - a) * t if t < g else r * g + (1 - r) * t
        out[i] = x[i] * 10 ** (g / 20)
    return out
def comp(x, thr=-18, ratio=4, att=.008, rel=.1, makeup=0.0, sc_hp=60):
    x = np.asarray(x, float); return _comp(x, sosfilt(butter(1, sc_hp, "hp", fs=SR, output="sos"), x), float(thr), float(ratio), att, rel, 4.0, SR) * 10 ** (makeup / 20)
def _limit(x, c=.95):
    """smooth lookahead limiter, x (n,) or (n,2)"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    pk = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    if pk.max() <= c: return x
    w = 2 * int(.002 * SR) + 1; g = np.minimum(1, c / np.maximum(maximum_filter1d(pk, w), 1e-9)); g = uniform_filter1d(uniform_filter1d(g, w // 2), w // 2)
    return x * (g if x.ndim == 1 else g[:, None])

@functools.lru_cache(8)
def _room_ir(t60=.22, seed=5):
    r = np.random.default_rng(seed); n = int(t60 * 1.2 * SR); t = np.arange(n) / SR
    ir = r.normal(size=(n, 2)) * np.exp(-6.91 * t / t60)[:, None]; ir[:int(.003 * SR)] *= .0
    for k in range(9):
        i = int(r.uniform(.003, .03) * SR); ir[i, k % 2] += r.choice([-1, 1]) * 9 * math.exp(-6.91 * i / SR / t60)
    ir = sosfilt(np.concatenate([butter(2, 280, "hp", fs=SR, output="sos"), butter(1, 6500, fs=SR, output="sos")]), ir, axis=0)
    return ir / np.sqrt((ir ** 2).sum(0))
def _stereo(m, room=.1, t60=.22):
    """mono + short stereo air above 280 Hz. Below that the two channels are identical."""
    y = np.stack([m, m], 1)
    if room > 0: y = y + room * .5 * fftconvolve(np.stack([m, m], 1), _room_ir(t60), axes=0)[:len(m)]
    return _mono_low(y) if room > 0 else y
def _out(x, length_s, o=.005):
    n = n_(length_s); x = x[:n] if len(x) >= n else np.concatenate([x, np.zeros((n - len(x), 2))]); return fade(np.nan_to_num(x), .0005, o)
def _mono_low(y, f=170):
    """keep the two channels identical below about 120 Hz"""
    m = y.mean(1); sd = sosfiltfilt(butter(3, f, "hp", fs=SR, output="sos"), (y[:, 0] - y[:, 1]) * .5); return np.stack([m + sd, m - sd], 1)
def _notes(notes): return sorted([q for q in notes if q.d > 0], key=lambda q: (q.t, q.p))

# ================================================================ pitch gestures (shared by every instrument)
def _gesture(note, tau, dur, fretted=True):
    """semitone offset of one note over tau (s from its nominal start, may be negative during a slide pre-roll)"""
    a = note.art; s = np.zeros_like(tau); rel = np.clip(tau / max(dur, .01), 0, 1)
    sf_ = a.get("slide_from", 0) or (-2 if a.get("tech") == "slide" else 0) or a.get("scoop", 0)
    if sf_:
        T, pre = _slide_time(note); x = np.clip((tau + pre) / T, 0, 1); x = x * x * (3 - 2 * x) if abs(sf_) < 3 else x ** (.8)
        c = sf_ * (1 - x)
        if fretted and abs(sf_) >= 2: f = np.floor(c); u = c - f; c = .3 * c + .7 * (f + np.clip((u - .5) / .3 + .5, 0, 1))
        s += c
    if a.get("bend"): s += _path(a["bend"], rel)
    v = a.get("vib", 0)
    if v:
        dl = a.get("vib_delay", min(.16, dur * .3)); r = a.get("vib_rate", 5.3); w = np.clip((tau - dl) / .18, 0, 1); s += v * .5 * w * np.sin(TAU * (r * (tau - dl) + .25 * np.sin(1.7 * tau)))
    if a.get("fall"):
        T = min(.4, dur * .5); x = np.clip((tau - (dur - T)) / T, 0, 1); s -= abs(a["fall"]) * x ** 1.6
    return s
def _slide_time(note):
    s = abs(note.art.get("slide_from", 0) or (2 if note.art.get("tech") == "slide" else 0) or note.art.get("scoop", 0))
    if not s: return .05, 0.0
    T = note.art.get("slide_time", float(np.clip(.05 + .026 * s, .06, .42))); return T, min(T, note.art.get("_pre", T if s >= 3 else 0.0))

class _Voice:
    """one string: a plucked note plus everything played legato on it (ham, glide)"""
    fretted = True
    def __init__(s, note, tech): s.n = [note]; s.tech = tech; note.art["_pre"] = min(_slide_time(note)[1], note.t); s.pre = note.art["_pre"]; s.t0 = note.t - s.pre
    @property
    def end(s): return max(q.t + q.d for q in s.n)
    def curve(s, t):
        """absolute MIDI pitch at times t (s from voice start)"""
        T = t + s.t0; o = np.full(t.shape, s.n[0].p, float)
        for i, q in enumerate(s.n):
            if i:
                g = q.art.get("glide", 0) or .005; x = np.clip((T - q.t) / g, 0, 1); x = x * x * (3 - 2 * x); o = np.where(T >= q.t, s.n[i - 1].p + (q.p - s.n[i - 1].p) * x, o)
        for i, q in enumerate(s.n):
            stop = s.n[i + 1].t if i + 1 < len(s.n) else 1e9; m = (T >= q.t - (s.pre if i == 0 else 0)) & (T < stop); o[m] += _gesture(q, T[m] - q.t, q.d, s.fretted)
        return o
def _voices(notes, tech0, choke=3):
    """group into strings; overlapping notes closer than `choke` semitones cut each other (same string), wider ones ring"""
    V = []
    for q in _notes(notes):
        k = q.art.get("tech", tech0); k = {"slide": tech0}.get(k, k)
        if V and (k == "ham" or q.art.get("glide")):
            L = V[-1]
            if abs(L.end - q.t) < .09 or L.end > q.t: L.n[-1].d = max(.01, q.t - L.n[-1].t); L.n.append(q); continue
        q2 = Note(q.t, q.d, q.p, q.v, dict(q.art)); q2.art["tech"] = k if k != "ham" else tech0; v = _Voice(q2, q2.art["tech"])
        for w in V[-4:]:
            l = w.n[-1]
            if w.end > v.t0 and q.t - w.t0 > .035 and abs(l.p - q.p) < choke: l.d = max(.01, min(l.d, v.t0 - l.t))
        V.append(v)
    return V

# ================================================================ samples
class _Bank:
    idx = None; mem = {}
    @classmethod
    def ok(c): return os.path.exists(os.path.join(DIR, "index.json"))
    @classmethod
    def set(c, name):
        if c.idx is None:
            c.idx = {}
            for i, r in enumerate(json.load(open(os.path.join(DIR, "index.json")))): r["id"] = i; c.idx.setdefault(r["set"], []).append(r)
        return c.idx[name]
    @classmethod
    def wav(c, r):
        if r["id"] not in c.mem:
            y, sr = sf.read(os.path.join(DIR, r["file"]), dtype="float32"); c.mem[r["id"]] = _clean(np.asarray(y, float), sr) if r["set"] in ("slap", "finger", "pick", "motown", "upright") else np.asarray(y, float)
        return c.mem[r["id"]]
def _clean(y, sr):
    """samples carry stray fret noises long after the attack: hold the band above 2.2 kHz to a falling envelope"""
    if len(y) < sr * .4: return y
    lo = sosfiltfilt(butter(2, 2200, fs=sr, output="sos"), y); hi = y - lo; w = int(.012 * sr); m = len(y) // w
    e = np.sqrt(np.mean(hi[:m * w].reshape(m, w) ** 2, 1)) + 1e-7; k = int(.09 * sr / w); lim = e.copy(); lim[k:] = np.minimum.accumulate(np.maximum(e[k:], 1e-6)) * 1.8
    s = e[:k].max(); lim[k:] = np.minimum(lim[k:], s); g = np.minimum(1, lim / e); g = np.interp(np.arange(len(y)), (np.arange(m) + .5) * w, g); return lo + hi * g

_PH = 512; _TP = 16
def _sinc():
    x = (np.arange(_TP) - _TP // 2 + 1)[None] - (np.arange(_PH + 1) / _PH)[:, None]; w = np.i0(7 * np.sqrt(np.clip(1 - (x / (_TP / 2)) ** 2, 0, 1))) / np.i0(7); h = np.sinc(x) * w; return h / h.sum(1, keepdims=True)
_SINC = _sinc()
@nb.njit(cache=True, fastmath=True)
def _read(y, pos, H):
    out = np.zeros(len(pos)); N = len(y); P = H.shape[0] - 1; T = H.shape[1]
    for i in range(len(pos)):
        j = int(pos[i]); a = j - T // 2 + 1
        if a < 0 or a + T >= N:
            if j < 0 or j + 1 >= N: continue
            f = pos[i] - j; out[i] = y[j] * (1 - f) + y[j + 1] * f; continue
        f = (pos[i] - j) * P; k = int(f); u = f - k; s = 0.0
        for m in range(T): s += y[a + m] * (H[k, m] * (1 - u) + H[k + 1, m] * u)
        out[i] = s
    return out

def _choose(name, key, v, rng, last, rr=None, layers=None):
    """nearest pitch, velocity layer with dither, never the same file twice running; neighbours up to +-1.6 st count as round robins"""
    S = _Bank.set(name); nl = max(r["vel"] for r in S); want = np.clip(v * nl + .5 + rng.normal(0, .28), 1, nl) if layers is None else layers
    best, bs = None, 1e9
    for r in S:
        if rr and r["rr"] not in rr: continue
        s = max(0, abs(r["key"] - key) - .3) * .62 + abs(r["vel"] - want) * .9 + rng.uniform(0, .55) + (3.0 if r["id"] in last else 0) + (.35 if r["key"] - key > .5 else 0)
        if s < bs: best, bs = r, s
    last.append(best["id"]); del last[:-6]; return best

def _sample_voice(voice, name, rng, last, rr=None, offset=0.0, tail=.09, vel=None):
    q = voice.n[0]; r = _choose(name, q.p, q.v if vel is None else vel, rng, last, rr); y = _Bank.wav(r); n = int((voice.end - voice.t0 + tail) * SR)
    c = np.arange(0, n + 64, 32); cur = voice.curve(c / SR); rate = hz(np.interp(np.arange(n), c, cur)) / r["f0"] * r["sr"] / SR
    x = _read(y, np.concatenate([[0], np.cumsum(rate)[:-1]]) + offset * r["sr"], _SINC); k = int(.0006 * SR) if offset == 0 else int(.004 * SR); x[:k] *= np.linspace(0, 1, k)
    return x * .1 / max(r["rms"], .02), r

# ================================================================ physical model: stiff string on 20 frets, in millimetres and newtons
@nb.njit(cache=True, fastmath=True)
def _run(n, M, c1, c2, seg, phiF, bF, phiE, fext, phiP, phiD, KF, beta, ext_on, out):
    q = np.zeros(M); p_ = np.zeros(M); nf = phiF.shape[0]; quiet = 0; uo = np.zeros(nf); force = np.zeros(nf)
    for i in range(n):
        s = min(i // seg, c1.shape[0] - 1); act = False
        if quiet < 6000:
            for j in range(nf):
                u = 0.0
                for m in range(M): u += q[m] * phiF[j, m]
                d = bF[j] - u; F = 0.0
                if d > 0: F = KF * d * min(2.0, max(0.0, 1.0 + beta * (uo[j] - u) * 48000.0))
                force[j] = F; act = act or F > 0; uo[j] = u
            quiet = 0 if (act or i < ext_on) else quiet + 1
        e = fext[i] if i < fext.shape[0] else 0.0; y = 0.0; a = c1[s]; b = c2[s]
        for m in range(M):
            z = a[m] * q[m] - b[m] * p_[m] + e * phiE[m]; p_[m] = q[m]; q[m] = z
        if act:
            for j in range(nf):
                g = force[j]
                if g > 0:
                    for m in range(M): q[m] += g * phiF[j, m] * phiD[m]
        for m in range(M): y += (q[m] - p_[m]) * phiP[m]
        out[i] = y
    return out
_OPEN = np.array([28., 33., 38., 43.])
_XC = {"slap": 245, "pop": 205, "finger": 135, "pick": 100, "ghost": 215, "harm": 95}
def string(key, dur, tech="slap", v=.9, rng=None, action=1.8, bright=1.0, pickups=((62, .6), (150, .9)), rel=.07, curve=None, seed=0):
    """one modelled note, mono. Returns (audio, lead) where `lead` is the seconds of finger motion before the string is let go."""
    rng = rng or np.random.default_rng(seed); dn = 1
    if tech == "harm": dn = 4 if key >= 52 else 3 if key >= 47 else 2; key0 = key; key = key - 12 * math.log2(dn)
    o = [x for x in _OPEN if x <= key + .05] or [min(key, 28.)]; op = o[-1] if tech not in ("pop",) else max([x for x in o if x >= key - 17] or [o[-1]]); op = o[0] if tech == "slap" and key - o[0] <= 7 else op
    fr = 0.0 if tech == "harm" else max(0., key - op); f0 = float(hz(key)); fo = float(hz(op)); L = 864.0 * 2 ** (-fr / 12)
    n = int((dur + rel + .02) * SR); B = 2.2e-4 * (fo / 41) ** -.9 * 2 ** (fr / 6) * .6; M = 1
    while f0 * (M + 1) * math.sqrt(1 + B * (M + 1) ** 2) < 11500: M += 1
    M = min(M, 230); k = 1 / SR; nn = np.arange(1, M + 1); mm = (.0185 * (41 / fo) ** 1.3 + .002) * (L / 1000) / 2; seg = 64; ns = n // seg + 1; tt = np.arange(ns) * seg / SR
    f = f0 * 2 ** ((curve(tt) if curve is not None else np.zeros(ns)) / 12); W = np.minimum(TAU * f[:, None] * nn * np.sqrt(1 + B * nn ** 2), math.pi * SR * .94); F = W / TAU
    sg = (.5 + f0 * .006) + (.6 * (F / 1000) + 1.7 * (F / 1000) ** 2) / bright; sg = sg * np.exp(rng.normal(0, .14, M))
    if tech == "ghost": sg = sg + 55 + F * .06
    if tech == "harm": sg = sg * .6 + np.where(nn % dn == 0, 0, 60)
    sg = sg + np.clip((tt - dur) / .012, 0, 1)[:, None] * (30 + F * .05); e = np.exp(-sg * k); c1 = 2 * e * np.cos(W * k); c2 = e * e
    phi = lambda x, w=0: np.sin(math.pi * nn * x) * np.sinc(nn * w / L)
    js = np.arange(1, max(2, int(23 - round(fr))) + 1); xf = 1 - 2.0 ** (-js / 12); d = xf * L
    clear = np.maximum(.05, action * d / 432 + .10 - .09 * np.sin(math.pi * np.minimum(1, (d + 864 - L) / 600)) + rng.normal(0, .02, len(js)))
    phiF = np.stack([phi(x, 1.5) for x in xf]); Dn = np.full(M, k * k / mm * 1000.0); fe = np.zeros(n); x0 = lambda w: 1 - min(_XC[tech] + rng.normal(0, 7), L * .6) / L
    if tech in ("slap", "ghost"):
        T = .0032 - .0014 * v; m = int(T * SR); pu = np.sin(math.pi * np.arange(m) / m) ** 2; fe[:m] = -pu / pu.sum() * (.012 + .10 * v ** 1.5) * SR * (.6 if tech == "ghost" else 1); w, lead, ext = 14, 0.0, m
    else:
        w, F0, up, dnw = {"pop": (9, 8 + 34 * v ** 1.4, .009, .0005), "pick": (3, 2 + 13 * v ** 1.4, .004, .0004)}.get(tech, (13, 2 + 17 * v ** 1.5, .012, .0024 - .0014 * v)); r = int(up * SR); q = int(dnw * SR)
        r = min(r, n - q - 1); fe[:r] = F0 * np.linspace(0, 1, r) ** 2; fe[r:r + q] = F0 * np.cos(np.linspace(0, math.pi / 2, q)) ** 2; ext = r + q; lead = r / SR
    ph = sum(g * phi(1 - min(d_, L * .9) / L, 20) for d_, g in pickups)
    out = _run(n, M, c1, c2, seg, phiF, -clear, phi(x0(w), w) * Dn, fe, ph, Dn, min(240.0, .5 / (Dn[0] * M / 2)), 2.5e-4, ext, np.zeros(n))
    return np.clip(out, -5, 5), lead

# ================================================================ electric bass
_TONES = {  # sample set, (pickup rr), crossover of model highs, model gain, pickup mix, rig
    "slap":   dict(set="slap", rr=(1,), xo=1100, hi=1.0, pk=((62, .8), (150, .8)), bright=1.15, action=1.5),
    "finger": dict(set="finger", rr=None, xo=1500, hi=.55, pk=((62, .9), (155, .7)), bright=.9, action=1.7),
    "pick":   dict(set="pick", rr=(1,), xo=1300, hi=.8, pk=((62, 1.), (150, .5)), bright=1.0, action=1.8),
    "motown": dict(set="motown", rr=None, xo=1200, hi=.0, pk=((150, 1.),), bright=.35, action=2.4),
}
_AMP = {
    "slap":   dict(low=3.0, scoop=-10.0, mid=-3.5, high=7.0, drive=.15, comp=2.0, cab=.25, room=.16),
    "finger": dict(low=5.0, scoop=0.0, mid=1.0, high=1.5, drive=.35, comp=3.0, cab=.55, room=.16),
    "pick":   dict(low=7.0, scoop=-1.0, mid=1.5, high=2.5, drive=.55, comp=3.5, cab=.60, room=.16),
    "motown": dict(low=7.5, scoop=-1.5, mid=0.0, high=-4.0, drive=.45, comp=4.0, cab=.80, room=.14),
}
def rig(x, tone="finger", **amp):
    """mono string signal -> EQ, compressor, tube drive, cabinet, limiter -> mono"""
    a = dict(_AMP[tone]); a.update({k: v for k, v in amp.items() if v is not None}); x = np.asarray(x, float)
    x = sosfilt(butter(2, 32, "hp", fs=SR, output="sos"), x)
    x = _eq(x, ("low", 105, a["low"], .7), ("peak", 420 if tone != "slap" else 950, a["scoop"], .6 if tone != "slap" else .45), ("peak", 1500 if tone != "slap" else 1900, a["mid"], .8), ("high", 4600, a["high"], .7))
    x = comp(x, -18, a["comp"], .012, .11, 3.0, 90)
    if a["drive"] > 0:
        lo, hi = _split(x, 160); d = a["drive"]; w = _sat(hi, 1.5 + 9 * d, .18, 4); h2 = _eq(_sat(lo, 1.2 + 3 * d, .35), ("hp", 85), ("lp", 420)); x = lo * (1 + .1 * d) + hi * (1 - .55 * d) + w * (.55 * d + .1) * (1 + d) + h2 * .55 * d
    if a["cab"] > 0: x = (1 - a["cab"]) * x + a["cab"] * _eq(x, ("hp", 48, 0, .9), ("peak", 110, 2.5, .9), ("peak", 750, -2.5, .8), ("peak", 2100, 4, .9), ("lp", 4600, 0, .75), ("lp", 6500, 0, .6))
    return x
def _wow(x, voice, amt, n):
    """the BWOWW: the mouth opening on a held note. A resonant sweep (300 -> 1300 -> 420 Hz) into drive, blended over 150 Hz"""
    d = max(.12, voice.end - voice.t0); t = np.arange(n) / SR; u = np.clip(t / d, 0, 1); f1 = np.interp(u, [0, .10, .32, .75, 1], [260, 330, 820, 520, 330]); f2 = np.interp(u, [0, .10, .32, .75, 1], [620, 700, 1500, 980, 700])
    lo, hi = _split(x, 140); y = _sat(hi, 5 + 14 * amt, .25, 4); w = _svf2(y, f1, f2, 5.5); w = _sat(w, 2.2, .1); r = np.sqrt((hi ** 2).mean() / max((w ** 2).mean(), 1e-12)); return lo + hi * (1 - .75 * amt) + w * r * 1.25 * amt
@nb.njit(cache=True, fastmath=True)
def _svf2(x, f1, f2, q):
    a1 = b1 = a2 = b2 = 0.0; out = np.empty(len(x)); k = 1 / q
    for i in range(len(x)):
        g = math.tan(math.pi * f1[i] / 48000.0); h = 1 / (1 + g * (g + k)); v3 = x[i] - b1; v1 = h * (a1 + g * v3); v2 = b1 + g * v1; a1 = 2 * v1 - a1; b1 = 2 * v2 - b1; o = v1 * k * 1.6 + .35 * v2
        g = math.tan(math.pi * f2[i] / 48000.0); h = 1 / (1 + g * (g + k)); v3 = x[i] - b2; v1 = h * (a2 + g * v3); v2 = b2 + g * v1; a2 = 2 * v1 - a2; b2 = 2 * v2 - b2; out[i] = o + v1 * k
    return out
def _tick(rng, n, f=2600, bw=.6, T=.004):
    t = np.arange(n) / SR; return _eq(rng.normal(size=n) * np.exp(-t / T), ("hp", f * (1 - bw)), ("lp", f * (1 + bw)))

def _human(notes, seed, amt=1.0):
    """a player, not a grid: slow push and pull (AR noise, about 5 ms), uneven force, ghosts lay back, slides and pops lean in"""
    r = np.random.default_rng([seed, 77]); a = 0.0; out = []
    for q in _notes(notes):
        a = .7 * a + r.normal(0, .0036); k = q.art.get("tech"); dt = a + r.normal(0, .0016) + {"ghost": .004, "pop": -.002}.get(k, 0.0); out.append(Note(max(0.0, q.t + amt * dt), max(.02, q.d * (1 + amt * r.normal(-.02, .03))), q.p, float(np.clip(q.v * (1 + amt * r.normal(0, .09)), .05, 1.0)), dict(q.art)))
    for i in range(1, len(out)):      # legato and chords must stay attached after the jitter
        a_, b_ = out[i - 1], out[i]
        if b_.art.get("tech") == "ham" or b_.art.get("glide"): a_.d = b_.t - a_.t if b_.t - a_.t > .02 else a_.d
    return out
def _hands(notes, N, seed, amt):
    """what the hands do between the notes: dead-string touches, fingering, pickup hiss. Real recordings (Swagbass noises)."""
    y = np.zeros(N); q = _notes(notes); r = np.random.default_rng([seed, 9])
    if amt <= 0 or not q: return y
    if _Bank.ok():
        for a, b in zip(q, q[1:] + [Note(q[-1].t + q[-1].d + 1.5, .1, q[-1].p)]):
            gap = b.t - (a.t + a.d); L = []
            if gap > .05: L.append((a.t + a.d + r.uniform(-.01, .02), .8))
            if gap > .16 or abs(b.p - a.p) >= 5: L.append((b.t - r.uniform(.03, .09), .55))
            for t, g in L:
                if r.uniform() < .72 and t > 0:
                    w = _Bank.wav(_bank_pick("noise", r)); m = min(len(w), int(r.uniform(.04, .16) * 44100)); w = fade(_eq(w[:m], ("hp", 180)), .002, .03); i = n_(t); m = min(len(w), N - i)
                    if m > 0: y[i:i + m] += w[:m] * g * r.lognormal(0, .4) * .016 / max(.02, np.sqrt((w ** 2).mean())) * .5
    on = np.zeros(N // 480 + 2)
    for a in q: on[int(a.t * 100):int((a.t + a.d) * 100) + 25] = 1
    e = np.interp(np.arange(N) / 480, np.arange(len(on)), np.convolve(on, np.hanning(41) / np.hanning(41).sum(), "same")); t = np.arange(N) / SR
    hiss = sosfilt(butter(1, [200, 5200], "bp", fs=SR, output="sos"), r.normal(size=N)) * .0011; hum = sum(h * np.sin(TAU * 50 * k * t + k) for k, h in ((1, .3), (3, .5), (5, .25), (7, .12))) * .0009
    return (y + (hiss + hum) * e) * amt
def _warn(): import warnings; warnings.warn("no bass recordings here: kw.bass plays the string model instead of the real basses (upright becomes a modelled electric)")
def _strings(notes, length_s, tone, seed, engine):
    T = _TONES[tone]; V = _voices(notes, tone if tone != "motown" else "finger"); N = n_(length_s); buf = np.zeros(N + SR); last = []; eng = engine if _Bank.ok() else "model"
    if eng != engine: _warn()
    for iv, vo in enumerate(V):
        q = vo.n[0]; rng = np.random.default_rng([seed, iv, int(q.p * 10)]); v = float(np.clip(q.v * (1 + rng.normal(0, .04)), .05, 1)); tech = vo.tech; dur = vo.end - vo.t0; pop = tech == "pop"; g = v ** 1.8 * 1.1
        cv = lambda t, k0=q.p: vo.curve(t) - k0
        tail = .085; n = int((dur + tail) * SR); x = np.zeros(n)
        if tech == "ghost":
            y, ld = string(q.p if q.p > 26 else 28, .05, "ghost", .35 + .6 * v, rng, rel=.05, pickups=T["pk"]); y = y / .1; m = min(len(y), n); x[:m] = y[:m]
            if eng != "model":
                r = _choose("slaps", q.p, v * .6, rng, last); s = _Bank.wav(r); m = min(int(.06 * SR), n); pos = np.arange(m) * float(hz(q.p)) / r["f0"] * r["sr"] / SR; s = _read(s, pos, _SINC) * np.exp(-np.arange(m) / SR / .013); x[:m] = x[:m] * .5 + s * .1 / max(r["rms"], .03) * 1.7
            x *= np.minimum(1, (np.arange(n)[::-1]) / 480); x *= .9 * g ** .7; ld = 0.0
        else:
            st = tech if tech in ("slap", "pop", "finger", "pick", "harm") else tone if tone != "motown" else "finger"
            y, ld = string(q.p, dur if eng == "model" or tech == "harm" else min(dur, 1.1), st, v, rng, T["action"] * (1 - .35 * q.art.get("growl", 0)), T["bright"], T["pk"], rel=tail - .02, curve=cv); k = int(ld * SR); mod = y[k:k + n]; mod = np.concatenate([mod, np.zeros(n - len(mod))]); mod = mod / {"slap": .0143, "pop": .016, "finger": .0143, "pick": .0101, "harm": .0045}[st] * .1
            if eng == "model" or tech == "harm": x = mod
            else:
                name = {"slap": "slap", "pop": "slap", "finger": T["set"] if tone in ("finger", "motown") else "finger", "pick": "pick"}[st]
                x, r = _sample_voice(vo, name, rng, last, (1,) if name in ("slap", "pick") else None, tail=tail, vel=v if not pop else .55 + .45 * v); x = x[:n]
                if eng == "hybrid" and T["hi"]:
                    lo, _ = _split(x, T["xo"]); hx = x - lo; _, hi = _split(mod, T["xo"]); x = lo + hx * .55 + hi * T["hi"] * (.75 if st == "finger" else 1)
            for q2 in vo.n[1:]:      # hammer-ons: the finger lands on the fret, the string gets a little energy back
                i = int((q2.t - vo.t0) * SR)
                if 0 < i < n - 400: m = min(int(.03 * SR), n - i); x[i:i + m] += _tick(rng, m, 1500, .7, .003) * .035 * q2.v; e = np.ones(n - i) * (1 + .55 * q2.v * np.exp(-np.arange(n - i) / SR / .25)); e[:240] = 1 + (e[240] - 1) * np.linspace(0, 1, 240); x[i:] *= e
            s_ = abs(q.art.get("slide_from", 0) or (2 if q.art.get("tech") == "slide" else 0))
            if s_ >= 2:              # winding squeak and fret ticks follow the hand
                TT, pre = _slide_time(q); m = min(int(TT * SR), n); c = cv(np.arange(m) / SR); sp = np.abs(np.gradient(c)) * SR; nz = _eq(rng.normal(size=m), ("hp", 1500), ("peak", 2800, 8, 1.5), ("lp", 5200)); x[:m] += nz * np.minimum(1, sp / 60) * .010 * np.sin(np.linspace(0, math.pi, m)) ** .5
                for j in np.nonzero(np.diff(np.floor(c + .5)))[0]: h = min(n - j, 500); x[j:j + h] += _tick(rng, h, 2200, .7, .0018) * .022
                if pre: x[:m] *= np.interp(np.arange(m) / m, [0, .5, 1], [.55, .7, 1])
            if q.art.get("growl"): x = _wow(x, vo, float(q.art["growl"]), n)
            x *= g * (1.12 if pop else 1.0) * (1 + .35 * q.art.get("acc", 0))
            k = int(tail * SR); r_ = np.ones(n); r_[-k:] = np.cos(np.linspace(0, math.pi / 2, k)) ** 1.6; x *= r_
            if eng != "model" and tone != "slap" and dur > .12:   # the fretting hand lets go
                r = _bank_pick("rel", rng); y = _Bank.wav(r); m = min(len(y), int(.2 * SR)); y = _eq(y[:m], ("hp", 300)) * np.linspace(1, 0, m); i0 = n_(vo.end - .006); y = y[:max(0, len(buf) - i0)]; buf[i0:i0 + len(y)] += y * .02 * v
        i = n_(vo.t0); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += x
    return buf
def _bank_pick(name, rng): S = _Bank.set(name); return S[int(rng.integers(len(S)))]

def electric(notes, length_s, tone="slap", seed=0, amp=None, engine="hybrid", room=None, human=1.0, hands=1.0, gain=1.0):
    notes = _human(notes, seed, human); x = _strings(notes, length_s, tone, seed, engine); x = x + _hands(notes, len(x), seed, hands); a = dict(amp or {}); rm = _AMP[tone]["room"] if room is None else room
    a.pop("room", None); x = _sat(rig(x, tone, **a) * (1.45 if tone == "slap" else 1.8), .6) * gain; return _out(_limit(_stereo(x, rm)), length_s)

# ================================================================ upright (jazz pizzicato)
def upright(notes, length_s, seed=0, wood=1.0, amp=None, room=.22, human=1.0, bright=0.0, gain=1.0):
    if not _Bank.ok(): _warn(); return electric(notes, length_s, "motown", seed, engine="model")
    notes = _human(notes, seed, human * 1.35); V = _voices(notes, "finger", choke=4); N = n_(length_s); buf = np.zeros(N + SR); nz = np.zeros(N + SR); last = []
    for iv, vo in enumerate(V):
        vo.fretted = False; q = vo.n[0]; rng = np.random.default_rng([seed, iv, 3]); v = float(np.clip(q.v * (1 + rng.normal(0, .04)), .05, 1)); g = v ** 1.25; i = n_(vo.t0); tail = .11
        if vo.tech == "ghost":       # dead note: palm on the string, mostly wood
            x, r = _sample_voice(vo, "upright", rng, last, tail=.05, vel=.5); m = min(len(x), int(.09 * SR)); x = x[:m] * np.exp(-np.arange(m) / SR / .020); w = _Bank.wav(_bank_pick("upperc", rng)); k = min(len(w), int(.07 * SR)); w = fade(w[:k], .001, .04); x[:min(m, k)] += (w[:min(m, k)] / max(.05, np.abs(w).max()) * .10 * wood); x = fade(x * g * 1.1, .0005, .015)
        else:
            if vo.tech == "harm": x, _ = string(q.p, vo.end - vo.t0, "harm", v, rng, rel=.09); x = _eq(x / .0045 * .07, ("lp", 2500)); n = len(x)
            else: x, r = _sample_voice(vo, "upright", rng, last, tail=tail, vel=v); n = len(x)
            k = int(tail * SR); e = np.ones(n); e[-k:] = np.cos(np.linspace(0, math.pi / 2, k)) ** 1.8; x = x * e * g
            for q2 in vo.n[1:]:
                j = int((q2.t - vo.t0) * SR)
                if 0 < j < n - 600: h = np.ones(n - j) * (1 + .45 * q2.v * np.exp(-np.arange(n - j) / SR / .3)); h[:400] = 1 + (h[400] - 1) * np.linspace(0, 1, 400); x[j:] *= h; nz[i + j:i + j + 900] += _tick(rng, 900, 500, .7, .006) * .03 * q2.v
            sm = abs(q.art.get("slide_from", 0) or (2 if q.art.get("tech") == "slide" else 0))
            if sm >= 1: m = min(int(_slide_time(q)[0] * SR), n); nz[i:i + m] += _eq(rng.normal(size=m), ("hp", 700), ("peak", 1500, 7, 1.2), ("lp", 3200)) * np.sin(np.linspace(0, math.pi, m)) * .012 * min(1, sm / 4)
            # flesh leaving the string, then the string's kiss on the fingerboard when dug in
            m = int(.022 * SR); a = max(0, i - int(.012 * SR)); s = _eq(rng.normal(size=m), ("hp", 350), ("peak", 900, 6, 1.2), ("lp", 2600)) * np.hanning(m) ** 1.5; nz[a:a + m] += s * .030 * (.4 + .6 * v) * rng.lognormal(0, .3)
            if v > .7 and rng.uniform() < .75: nz[i:i + 1400] += _tick(rng, 1400, 1100, .55, .006) * .10 * (v - .7) / .3 * rng.lognormal(-.4, .5)
            if q.d > .1: nz[n_(vo.end - .01):][:1500] += _tick(rng, 1500, 420, .6, .009)[:max(0, len(nz) - n_(vo.end - .01))] * .035 * v
        x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += x
    x = buf + nz * wood; a = dict(low=-1.5, growl=5.5, drive=.22, air=6.5); a.update(amp or {}); x = sosfilt(butter(2, 30, "hp", fs=SR, output="sos"), x)
    x = _eq(x, ("low", 75, a["low"], .7), ("peak", 210, -2.0, .9), ("peak", 780, a["growl"] + bright * 3, .8), ("high", 2400, a["air"] + bright * 5, .7)); x = comp(x, -20, 2.6, .018, .16, 2.5, 80)
    lo, hi = _split(x, 150); h2 = _eq(_sat(lo, 2.0, .45), ("hp", 95), ("lp", 420)); x = lo + _sat(hi, 1 + 6 * a["drive"], .2) + h2 * (.25 + a["drive"]); return _out(_limit(_stereo(_sat(x * 2.4, .6) * gain, room, .42)), length_s)

# ================================================================ mono synth line (sub, reese, growl, acid share it)
class _Line:
    """last-note-priority mono line at audio rate: f (Hz), midi, env (declicked gate), vel, on (onset samples), idx"""
    def __init__(s, notes, length_s, glide=0.0, a=.004, r=.018, tail=0.0):
        N = n_(length_s); s.N = N; L = [Note(q.t, q.d, q.p, q.v, q.art) for q in _notes(notes) if n_(q.t) < N]; s.notes = L; C = 16; ct = np.arange(0, N + C, C) / SR; s.mid = np.full(len(ct), L[0].p if L else 33.0); s.gate = np.zeros(N); s.vel = np.zeros(N); s.idx = np.zeros(N, np.int64); s.on = []
        prev = None
        for i, q in enumerate(L):
            e = L[i + 1].t if i + 1 < len(L) else length_s + 1; q.d = min(q.d, max(.004, e - q.t)); m = (ct >= q.t) & (ct < e); tau = ct[m] - q.t; q2 = Note(q.t, q.d, q.p, q.v, dict(q.art, _pre=0.0)); q2.art.setdefault("slide_time", float(np.clip(.03 + .02 * abs(q.art.get("slide_from", 0)), .04, .3))) if q.art.get("slide_from") else None
            c = np.full(m.sum(), q.p) + _gesture(q2, tau, q.d, False); g = q.art.get("glide", glide)
            if g and prev is not None: c += (prev - q.p) * np.exp(-tau / max(g / 3.5, 1e-4))
            s.mid[m] = c; prev = q.p; j0, j1, je = n_(q.t), min(N, n_(q.t + q.d)), min(N, n_(e)); s.gate[j0:j1] = 1; s.vel[j0:je] = q.v; s.idx[j0:je] = i; s.on.append(j0)
        s.mid = np.interp(np.arange(N) / SR, ct, s.mid); s.f = np.asarray(hz(s.mid)); s.legato = [i > 0 and L[i].t - (L[i - 1].t + L[i - 1].d) < .006 for i in range(len(L))]
        s.env = _ar(s.gate, a, r + tail, SR); s.v = _ar2(s.vel, .003, SR)
@nb.njit(cache=True)
def _ar(g, a, r, sr):
    """linear-in-dB-ish smooth gate: raised cosine attack and release without clicks"""
    o = np.zeros(len(g)); x = 0.0; ia = 1 / max(1.0, a * sr); ir = 1 / max(1.0, r * sr)
    for i in range(len(g)):
        x = min(1.0, x + ia) if g[i] > 0 else max(0.0, x - ir); o[i] = .5 - .5 * math.cos(math.pi * x)
    return o
@nb.njit(cache=True)
def _ar2(g, a, sr):
    o = np.empty(len(g)); k = 1 - math.exp(-1 / (a * sr)); x = g[0] if len(g) else 0.0
    for i in range(len(g)): x += k * (g[i] - x); o[i] = x
    return o
def _phase(f, ph0=0.0): return ph0 + np.concatenate([[0], np.cumsum(f)[:-1]]) / SR

def sub(notes, length_s, shape="warm", glide=0.0, drive=None, punch=0.0, decay=0.0, gain=1.0, seed=0):
    L = _Line(notes, length_s, glide, .006, .022 if shape != "808" else .05); f = L.f.copy(); N = L.N; t = np.arange(N); since = np.full(N, 9.0)
    for j, lg in zip(L.on, L.legato):
        if not lg: since[j:] = (t[j:] - j) / SR
    pn = punch if punch else (1.0 if shape == "808" else 0.0); f = f * 2 ** (pn * 1.3 * np.exp(-since / .018)); ph = _phase(f); dc = decay or (.9 if shape == "808" else 0); e = L.env * (np.exp(-since / dc) if dc else 1) * L.v ** 1.1
    h = {"sine": (1,), "warm": (1, .30, .17, .09, .05, .03), "tri": (1, 0, -.111, 0, .04), "808": (1, .14, .05), "square": (1, 0, .30, 0, .14, 0, .07), "organ": (1, .55, .2, .12)}[shape]; x = sum(a * np.sin(TAU * k * ph) for k, a in enumerate(h, 1) if a) * e
    d = {"808": .9, "warm": .35, "sine": 0.0}.get(shape, .2) if drive is None else drive
    if d: x = _sat(x, .6 + 2.4 * d, .22 * d); x = sosfilt(butter(1, 18, "hp", fs=SR, output="sos"), x)
    return _out(to_stereo(_limit(x * (.95 if shape == "808" else .72) * gain).astype(np.float32)).astype(float), length_s)

@nb.njit(cache=True, fastmath=True)
def _saws(f, det, ph, w):
    n = len(f); o = np.zeros(n); V = len(det); ph = ph.copy()
    for i in range(n):
        s = 0.0
        for v in range(V):
            d = f[i] * det[v] / 48000.0; p_ = ph[v] + d; p_ -= math.floor(p_); ph[v] = p_; y = 2 * p_ - 1
            if p_ < d: u = p_ / d; y -= u + u - u * u - 1
            elif p_ > 1 - d: u = (p_ - 1) / d; y -= u * u + u + u + 1
            s += y * w[v]
        o[i] = s
    return o
@nb.njit(cache=True, fastmath=True)
def _lp4(x, fc, q):
    z = np.zeros(4); o = np.empty(len(x)); k1 = 1 / max(.5, q); k2 = 1.4
    for i in range(len(x)):
        g = math.tan(math.pi * min(20000.0, max(20.0, fc[i])) / 48000.0); y = x[i]
        for s in range(2):
            k = k1 if s else k2; h = 1 / (1 + g * (g + k)); v3 = y - z[2 * s + 1]; v1 = h * (z[2 * s] + g * v3); v2 = z[2 * s + 1] + g * v1; z[2 * s] = 2 * v1 - z[2 * s]; z[2 * s + 1] = 2 * v2 - z[2 * s + 1]; y = v2
        o[i] = y
    return o
@nb.njit(cache=True, fastmath=True)
def _phaser(x, fc, fb, mix):
    a = np.zeros(6); y = 0.0; o = np.empty(len(x))
    for i in range(len(x)):
        g = math.tan(math.pi * min(18000.0, fc[i]) / 48000.0); c = (g - 1) / (g + 1); s = x[i] + y * fb
        for k in range(6): t = c * s + a[k]; a[k] = s - c * t; s = t
        y = s; o[i] = x[i] * (1 - mix * .5) + s * mix * .5
    return o

def reese(notes, length_s, detune=16.0, cutoff=1600.0, res=.7, move=.5, drive=.6, sub=.8, width=.8, glide=0.0, seed=0, gain=1.0):
    r = np.random.default_rng(seed); L = _Line(notes, length_s, glide, .008, .05); t = np.arange(L.N) / SR; ch_ = []; fc = _path(cutoff, t) * (.55 + .45 * L.v / .8); D = _path(detune, t).mean(); ph0 = r.uniform(size=5)
    for c in (0, 1):
        s = 1 if c else -1; det = 2 ** (np.array([0, D, -D, D * .53, -D * .61]) * np.array([1, 1, 1, 1 + .12 * s * width, 1 - .12 * s * width]) / 1200); ph = ph0 + np.array([0, .0, .0, .23, .31]) * s * width * .5
        x = _saws(L.f, det, ph % 1, np.array([.35, .6, .6, .4 + .2 * s * width, .4 - .2 * s * width])); m = 2 ** (move * (np.sin(TAU * .11 * t + 1.3 * c * width) + .6 * np.sin(TAU * .27 * t + c * .8)))
        x = _phaser(x, 420 * m ** 1.7, .45, .85 * min(1, move * 1.4)); x = _lp4(x, fc * m ** .5, .6 + res * 2.2); x = _sat(x * .5, .8 + 5 * drive, .12, 4); x = _lp4(x, np.minimum(fc * 5, 15000.0), .7); ch_.append(x)
    y = np.stack(ch_, 1) * (L.env * L.v ** .8)[:, None]; y = y / (np.sqrt((y ** 2).mean() / max((L.env ** 2).mean(), 1e-9)) + 1e-9) * .21; y = _mono_low(sosfiltfilt(butter(2, 115, "hp", fs=SR, output="sos"), y, axis=0))
    s = np.sin(TAU * _phase(L.f)) + .10 * np.sin(2 * TAU * _phase(L.f)); y = y + (s * L.env * L.v * .33 * sub)[:, None]; return _out(_limit(y * gain), length_s)

# ================================================================ growl
VOWELS = {"a": (760, 1180, 2550), "e": (520, 1900, 2600), "i": (290, 2350, 3100), "o": (540, 880, 2450), "u": (310, 760, 2250), "A": (680, 1750, 2500), "r": (460, 1250, 1650), "y": (270, 1850, 2300), "w": (270, 560, 2100), "m": (230, 950, 2100), "O": (640, 1000, 2500), "x": (900, 2900, 4200)}
#            saw  fm  fof  ratio index fold comb  F-scale
PATCH = {"talk": (.30, .35, 1.0, 1.0, 1.6, 1.0, .25, 1.0), "metal": (.35, 1.0, .35, 2.0, 4.2, 2.3, .55, 1.25), "yoi": (.15, .25, 1.25, 1.0, 1.2, 1.3, .15, 1.0),
         "machine": (1.0, .45, .30, 1.5, 2.6, 1.8, .85, 1.1), "gurgle": (.25, .9, .75, .5, 2.8, 1.2, .35, .75), "scream": (.5, .8, .9, 3.0, 5.0, 2.8, .45, 1.45)}
def _vpath(x, t):
    """vowel path -> (n,3) log-formants. x: 'a' | 'oai' (spread over the time axis) | [(t, 'a'), ...]"""
    if isinstance(x, str): q = [(t[0] + (t[-1] - t[0]) * (i / max(1, len(x) - 1)), c) for i, c in enumerate(x)]
    else: q = sorted(x, key=lambda z: z[0])
    F = np.log(np.array([VOWELS[c] if isinstance(c, str) else c for _, c in q], float)); T = np.array([z[0] for z in q], float)
    u = np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 1); v = np.minimum(u + 1, len(T) - 1); w = np.clip((t - T[u]) / np.maximum(T[v] - T[u], 1e-6), 0, 1); w = w * w * (3 - 2 * w); return F[u] + (F[v] - F[u]) * w[:, None]
@nb.njit(cache=True)
def _boiling(rate, reset, boil, seed, n):
    """bubbling LFO: every cycle has its own length, height and sometimes a trill inside, and pops shut faster than it opens"""
    np.random.seed(seed); o = np.zeros(n); u = 0.0; k = 1.0; dep = 1.0; tr = 0.0; trf = 30.0; rise = .45; ri = 0
    for i in range(n):
        if reset[i]: u = 0.0; dep = 1.0; k = 1.0; tr = 0.0; rise = .30
        u += rate[i] * k / 48000.0
        if u >= 1:
            u -= math.floor(u); k = math.exp(boil * np.random.normal() * .45); dep = 1 - boil * .75 * np.random.random() ** 1.5; rise = (1 - boil) * (.25 + .4 * np.random.random()) + boil * (.60 + .28 * np.random.random()); tr = (np.random.random() < .13 * boil) * 1.0; trf = 14 + 14 * np.random.random()
        if u < rise: w = u / rise; y = w * w * (3 - 2 * w) * (1 - .5 * boil) + .5 * boil * w ** 4
        else: w = 1 - (u - rise) / (1 - rise); y = w ** 1.35
        if tr > 0: y *= .55 + .45 * math.sin(TAU * trf * u / max(rate[i] * k, .3))
        o[i] = y * dep
    return o
@nb.njit(cache=True, fastmath=True, nogil=True)
def _growl_core(f, F, op, saw, fmw, fof, ratio, index, fold, comb, combf, drive, ph0, fshift):
    n = len(f); out = np.empty(n); OS = 4; sr = 48000.0 * OS; ph = ph0; pm = ph0 * .37; last = 0.0; z = np.zeros(6); D = np.zeros(8192); w = 0; l1 = 0.0; l2 = 0.0
    fcd = 17500.0; g_ = math.tan(math.pi * fcd / sr); q1, q2 = .5412, 1.3066; d1 = np.zeros(4); y = 0.0; lpz = np.zeros(2); y6 = np.zeros(6)
    for i in range(n):
        f1 = F[i, 0] * fshift; f2 = F[i, 1] * fshift; f3 = F[i, 2] * fshift; ff = f[i]; dp = ff / sr; dm = ff * ratio[i] / sr; I = index[i] * (.25 + .75 * op[i]); dr = drive * (.6 + .9 * op[i]); fo = fold[i]
        ga = math.tan(math.pi * f1 / sr); gb = math.tan(math.pi * f2 / sr); gc = math.tan(math.pi * f3 / sr); ka, kb = 1 / 7.0, 1 / 9.0; ha = 1 / (1 + ga * (ga + ka)); hb = 1 / (1 + gb * (gb + kb)); fcl = 420 + 13000 * op[i] ** 1.7; gl = math.tan(math.pi * min(fcl, 16000.0) / sr); hl = 1 / (1 + gl * (gl + 1.1)); dl = sr / max(60.0, combf[i])
        for _ in range(OS):
            ph += dp; ph -= math.floor(ph); pm += dm; pm -= math.floor(pm); s = 2 * ph - 1
            if ph < dp: u = ph / dp; s -= u + u - u * u - 1
            elif ph > 1 - dp: u = (ph - 1) / dp; s -= u * u + u + u + 1
            last = math.sin(TAU * pm + .8 * last); fm = math.sin(TAU * ph + I * last)
            tm = ph / ff; wn = (1 - math.exp(-ph * 60)) * (.5 + .5 * math.cos(math.pi * ph)); v = wn * (math.exp(-tm * 260) * math.sin(TAU * f1 * tm) + .75 * math.exp(-tm * 330) * math.sin(TAU * f2 * tm) + .35 * math.exp(-tm * 480) * math.sin(TAU * f3 * tm))
            x = saw[i] * s * .5 + fmw[i] * fm * .6 + fof[i] * v * 1.5
            v3 = x - z[1]; b = ha * (z[0] + ga * v3); lo = z[1] + ga * b; z[0] = 2 * b - z[0]; z[1] = 2 * lo - z[1]; v3 = x - z[3]; c = hb * (z[2] + gb * v3); lo2 = z[3] + gb * c; z[2] = 2 * c - z[2]; z[3] = 2 * lo2 - z[3]
            x = math.tanh(dr * (.42 * x + .40 * b * ka * 5 + .42 * c * kb * 6))
            rd = w - dl; j = int(math.floor(rd)); fr = rd - j; de = D[j & 8191] * (1 - fr) + D[(j + 1) & 8191] * fr; D[w & 8191] = x + de * .45 * comb[i]; w += 1; x = x + comb[i] * de * .8
            x = (1 - .5 * min(1.0, fo - 1)) * x + .5 * min(1.0, fo - 1) * math.sin(x * fo * 1.7) if fo > 1 else x
            t_ = 0.0       # the mouth again, after the distortion: this is what makes it speak
            for s3 in range(3):
                gg, kk, am = (ga, 1 / 4.5, 1.25) if s3 == 0 else (gb, 1 / 6.5, 1.35) if s3 == 1 else (gc, 1 / 7.0, .9)
                hh = 1 / (1 + gg * (gg + kk)); v3 = x - y6[2 * s3 + 1]; b = hh * (y6[2 * s3] + gg * v3); lo = y6[2 * s3 + 1] + gg * b; y6[2 * s3] = 2 * b - y6[2 * s3]; y6[2 * s3 + 1] = 2 * lo - y6[2 * s3 + 1]; t_ += b * kk * am * 1.6
            x = math.tanh(1.3 * (t_ + .26 * x)); v3 = x - lpz[1]; b = hl * (lpz[0] + gl * v3); lo = lpz[1] + gl * b; lpz[0] = 2 * b - lpz[0]; lpz[1] = 2 * lo - lpz[1]; x = lo
            for s2 in range(2):
                k = 1 / (q1 if s2 == 0 else q2); h = 1 / (1 + g_ * (g_ + k)); v3 = x - d1[2 * s2 + 1]; b = h * (d1[2 * s2] + g_ * v3); lo = d1[2 * s2 + 1] + g_ * b; d1[2 * s2] = 2 * b - d1[2 * s2]; d1[2 * s2 + 1] = 2 * lo - d1[2 * s2 + 1]; x = lo
        out[i] = x
    return out
@nb.njit(cache=True, fastmath=True)
def _ott1(x, sc, thr, up, dn, att, rel, mx):
    a = math.exp(-1 / (att * 48000)); r = math.exp(-1 / (rel * 48000)); e = 1e-6; o = np.empty_like(x); g = 0.0
    for i in range(len(x)):
        p_ = sc[i] * sc[i]; e = (a * e + (1 - a) * p_) if p_ > e else (r * e + (1 - r) * p_); l = 10 * math.log10(e + 1e-9) - thr
        t = l * (1 / dn - 1) if l > 0 else min(mx, -l * (1 - 1 / up)) * min(1.0, max(0.0, (l + 48) / 14)); g += (t - g) * .004; o[i] = x[i] * 10 ** (g / 20)
    return o
def ott(x, depth=.7):
    """three-band upward + downward compression (the modern bass-music glue). x (n,2)"""
    lo, r = _split(x, 260); mi, hi = _split(r, 2600); out = np.zeros_like(x)
    for b, thr, gn in ((lo, -20, 1.1), (mi, -22, 1.15), (hi, -26, 2.1)):
        sc = np.abs(b).max(1); out += np.stack([_ott1(b[:, c].copy(), sc, thr, 3.0, 4.0, .003, .07, 16.0) for c in (0, 1)], 1) * gn
    return x * (1 - depth) + out * depth
@nb.njit(cache=True, fastmath=True)
def _blobs(N, t, f, a, pan, tau, rise):
    o = np.zeros((N, 2))
    for k in range(len(t)):
        i0 = int(t[k] * 48000); m = min(N - i0, int(tau[k] * 7 * 48000)); ph = 0.0; l = math.cos((pan[k] + 1) * math.pi / 4) * a[k]; r = math.sin((pan[k] + 1) * math.pi / 4) * a[k]
        for i in range(m):
            s = i / 48000.0; ph += f[k] * (1 + rise[k] * (1 - math.exp(-s / (tau[k] * 1.2)))) / 48000.0; e = math.exp(-s / tau[k]) * min(1.0, s / .0012) * min(1.0, (m - i) / 200); y = (math.sin(TAU * ph) + .25 * math.sin(2 * TAU * ph)) * e; o[i0 + i, 0] += y * l; o[i0 + i, 1] += y * r
    return o
def bubbles(length_s, density=9.0, size=.6, key=None, simmer=.35, seed=0, gain=1.0):
    r = np.random.default_rng([seed, 41]); N = n_(length_s); g = np.arange(0, length_s, .002); d = _path(density, g); sz = _path(size, g); on = g[r.uniform(size=len(g)) < d * .002]; T = []
    for t in on:                     # 'butsu' comes in twos and threes, the second one a little smaller
        for j in range(1 + int(r.uniform() < .55) + int(r.uniform() < .25)): T.append((t + j * r.uniform(.055, .13), float(np.interp(t, g, sz)) * r.uniform(.75, 1.25) * .9 ** j))
    T = [x for x in T if x[0] < length_s - .02]; y = np.zeros((N, 2))
    if T:
        t = np.array([x[0] for x in T]); s = np.clip(np.array([x[1] for x in T]), .05, 1.4); f = 175 * 2 ** ((1.3 - s) * 2.1) * r.lognormal(0, .13, len(t)); n = len(t)
        if key is not None: f0 = np.asarray(hz(_path(key, t))); f = f0 * np.maximum(1, np.round(f / f0)) * 2 ** (r.normal(0, 8, n) / 1200)
        am = .26 * r.lognormal(0, .5, n) * (.35 + .8 * s); pan = r.uniform(-.8, .8, n) * (1 - .5 * np.minimum(1, s)); tau = (.0055 + .013 * s) * r.uniform(.7, 1.4, n)
        y = _blobs(N, t, f, am, pan, tau, r.uniform(.05, .32, n)) + .45 * _blobs(N, t + .004, f * r.uniform(2.1, 2.9, n), am, pan, tau * .45, r.uniform(-.1, .2, n))
        cl = np.zeros((N, 2)); i = (t * SR).astype(int); np.add.at(cl, (i, 0), am * (1 - pan) * .5); np.add.at(cl, (i, 1), am * (1 + pan) * .5); w = r.normal(size=(int(.012 * SR), 1)) * np.exp(-np.arange(int(.012 * SR)) / SR / .0028)[:, None]
        y += _eq(fftconvolve(cl, w, axes=0)[:N], ("hp", 700), ("peak", 1500, 5, 1), ("lp", 4200)) * .55     # the film breaking: a small wet click
    if simmer:                       # the bed: water moving against the pot, never steady
        w = sosfilt(butter(2, [240, 2600], "bp", fs=SR, output="sos"), r.normal(size=(N, 2)), axis=0); c = np.arange(0, N + 960, 960); m = np.exp(np.convolve(r.normal(size=len(c) + 8), np.hanning(9) / 2.2, "valid")[:len(c)] * .9); y += w * (np.interp(np.arange(N), c, m) * np.minimum(1.6, _path(density, np.arange(N) / SR) / 10) ** .5)[:, None] * .045 * simmer
    y = .55 * _eq(y, ("peak", 330, 4, 3), ("peak", 790, 4, 4), ("peak", 1420, 3, 5), ("hp", 120)); return _out(_limit(_mono_low(y, 300) * gain), length_s)

def growl(notes, length_s, vowels=None, rate=6.0, drive=.7, boil=.6, patch="talk", octave="auto", sub=.8, bubble=.35, width=.7, closed="w", glide=0.0, ott_=.6, steam=.5, seed=0, gain=1.0):
    L = _Line(notes, length_s, glide, .003, .030); N = L.N; t = np.arange(N) / SR; C = 32; ct = np.arange(0, N + C, C) / SR; F = np.repeat(np.log(np.array(VOWELS["a"], float))[None], len(ct), 0); cl = np.log(np.array(VOWELS[closed], float)); rt = _path(rate, t)
    if vowels: F = _vpath(vowels, ct)
    P = np.zeros((7, N)); fs_ = np.ones(N); reset = np.zeros(N, np.bool_)
    for i, q in enumerate(L.notes):
        a, b = L.on[i], (L.on[i + 1] if i + 1 < len(L.notes) else N); pt = PATCH[q.art.get("patch", patch)]; P[:, a:b] = np.array(pt[:7])[:, None]; fs_[a:b] = pt[7]; reset[min(a, N - 1)] = not L.legato[i]
        va = q.art.get("vowel"); m = (ct >= q.t) & (ct < (b / SR))
        if va and m.any(): F[m] = _vpath(va, np.minimum(ct[m], q.t + q.d)) if len(va) == 1 else _vpath([(q.t + q.d * j / (len(va) - 1), c) for j, c in enumerate(va)], ct[m])
        lf = q.art.get("lfo")
        if lf is not None: rt[a:b] = _path(lf, np.linspace(0, 1, b - a)) if not np.isscalar(lf) else lf
        if q.art.get("growl") is not None: P[4, a:b] *= .5 + q.art["growl"]
    F = np.stack([np.interp(t, ct, F[:, k]) for k in range(3)], 1) + np.log(_ar2(fs_, .004, SR))[:, None]; P = np.stack([_ar2(x, .0025, SR) for x in P]); P[3] = np.round(P[3] * 2) / 2
    op = _ar2(_boiling(np.maximum(rt, .01), reset, boil, int(seed) + 11, N), .0035, SR); op = np.where(rt < .05, 1.0, op); Fx = np.exp(cl[None] + (F - cl[None]) * (op ** .8)[:, None]); r = np.random.default_rng(seed); cf = 190 * 2 ** (1.6 * op + .5 * np.sin(TAU * .23 * t)) ; ph0 = r.uniform()
    dv = 1.2 + 7.5 * drive ** 1.4; amp = L.env * L.v ** .7 * (.42 + .58 * op); up = np.ones(N)      # a 35 Hz growl is a zipper: the talking layer sits an octave up, the sub keeps the written note
    for i, q in enumerate(L.notes): k = (1 if hz(q.p) < 52 else 0) if octave == "auto" else octave; up[L.on[i]:(L.on[i + 1] if i + 1 < len(L.notes) else N)] = 2.0 ** k
    up = up * 2.0 ** (boil * .42 * op ** 2.5 * (rt > .05))     # blup: the pitch climbs as the bubble swells
    one = lambda s: _growl_core(L.f * up, Fx, op, P[0], P[1], P[2], np.maximum(.5, P[3]), P[4], P[5], P[6], cf * (1 + .11 * s * width), dv, ph0, 1 + .035 * s * width) * amp
    with ThreadPoolExecutor(2) as ex: ch_ = list(ex.map(one, (-1, 1)))
    y = np.stack(ch_, 1); y = sosfilt(butter(4, 125, "hp", fs=SR, output="sos"), y, axis=0); y = ott(y * .32, ott_); 
    bd = _lp4(_saws(L.f * up, np.array([1.0, 1.004]), np.array([.1, .6]), np.array([.5, .5])), 260 + 420 * op, 1.1); bd = _sat(bd, 2.2, .3, 1) * L.env * L.v ** .8; y = y + bd[:, None] * .20      # chest
    st = np.random.default_rng([seed, 5]).normal(size=(N, 2)); st = sosfilt(butter(2, [4800, 14500], "bp", fs=SR, output="sos"), st, axis=0) * (L.env * L.v * op ** 2.2)[:, None]; y = y + st * .030 * steam      # steam
    if bubble > 0: y = y + bubbles(length_s, [(a, max(2.0, b * 1.3)) for a, b in zip(t[::2400], (rt * L.gate)[::2400])], [(a, b) for a, b in zip(t[::2400], (1.0 - .35 * np.clip(rt / 16, 0, 1))[::2400])], [(a, b) for a, b in zip(t[::2400], L.mid[::2400])], .3, seed) * bubble * (.25 + .75 * _ar(L.gate, .01, .18, SR))[:, None] * 1.6
    y = _mono_low(y, 240); y = sosfiltfilt(butter(2, 118, "hp", fs=SR, output="sos"), y, axis=0); y = _eq(y, ("high", 5500, 3, .7))
    s = np.sin(TAU * _phase(L.f)); s = _sat(s + .12 * np.sin(2 * TAU * _phase(L.f)), .9, .15, 1) * L.env * L.v ** .9 * (.88 + .12 * op); return _out(_limit(y * 2.0 * gain + (s * .44 * sub * gain)[:, None]), length_s)

def duck(x, times, depth=.75, hold=.03, rel=.16):
    """sidechain: pull x down by `depth` (0..1) at each time in seconds (kicks), release in `rel` s"""
    t = np.arange(len(x)) / SR; g = np.ones(len(x))
    for a in times:
        i = max(0, n_(a - .004)); j = min(len(x), n_(a + hold + rel * 5)); u = t[i:j] - a; g[i:j] = np.minimum(g[i:j], np.where(u < 0, 1 - depth * (u + .004) / .004, 1 - depth * np.exp(-np.maximum(0, u - hold) / rel * 2.2)))
    return (x * g[:, None]).astype(np.float32)

# ================================================================ organ bass and acid
def organ_bass(notes, length_s, bright=.5, perc=.6, drive=.45, sub=.7, release=.045, seed=0, room=.08, gain=1.0):
    N = n_(length_s); buf = np.zeros(N + SR); r = np.random.default_rng(seed); H = np.array([.5, 1, 2, 3, 4, 6, 8, 12, 16, 24]); A = np.array([.55 * sub, 1.0, .85, .50, .42, .26, .30, .17, .15, .06]) * np.array([1, 1, 1] + [.35 + 1.3 * bright] * 7); K = np.array([0, 0, .5, 1.6, 2.2, 3.5, 4.5, 6, 8, 11]) * perc
    for q in _notes(notes):
        n = int((q.d + release + .01) * SR); t = np.arange(n) / SR; c = np.arange(0, n + 64, 64); cur = q.p + _gesture(Note(q.t, q.d, q.p, q.v, dict(q.art, _pre=0.0)), c / SR, q.d, False); ph = _phase(np.asarray(hz(np.interp(np.arange(n), c, cur)))); v = q.v; x = np.zeros(n)
        for h, a, k in zip(H, A, K): x += a * np.sin(TAU * h * ph + .05 * h) * ((1 - .62 * min(1, k)) + .9 * min(1, k) * np.exp(-t * (4 + 3.2 * k))) * (v ** (.25 * min(h, 4)) if h > 1 else 1)
        x += _tick(r, n, 1900, .7, .0022) * .22 * v * (.5 + bright) + np.sin(TAU * 4 * ph) * np.exp(-t / .012) * .5 * v * perc
        e = np.minimum(1, t / .0018) * np.clip((q.d + release - t) / release, 0, 1) ** 1.5; x *= e * v * (.82 + .18 * np.exp(-t / .12)); i = n_(q.t); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += x
    x = _sat(buf * .42, .8 + 3.2 * drive, .15); x = _eq(x, ("low", 90, 3, .7), ("peak", 1300, 2 + 4 * bright, .7), ("high", 2200, 3 + 6 * bright, .7), ("lp", 5000 + 7000 * bright, 0, .7), ("hp", 30)); return _out(_limit(_stereo(comp(x, -14, 3, .01, .09) * 1.15 * gain, room)), length_s)

@nb.njit(cache=True, fastmath=True)
def _tb303(f, gate, acc, cut, res, envm, dec, sq, trig, drive):
    n = len(f); o = np.empty(n); OS = 4; sr = 48000.0 * OS; ph = 0.0; z = np.zeros(4); me = 0.0; va = 0.0; ac = 0.0; hp = 0.0; d = np.zeros(4); g_ = math.tan(math.pi * 17000.0 / sr); hpz = 0.0; amp = 0.0
    for i in range(n):
        if trig[i]: me = 1.0; va = 1.0
        A = acc[i]; me *= math.exp(-1 / ((dec[i] if A < .5 else .16) * 48000)); va *= math.exp(-1 / (2.2 * 48000)); ac += ((me * A) - ac) * .0011
        tg = va * (1 + .55 * A * me) if gate[i] > 0 else 0.0; amp += (tg - amp) * (.012 if tg > amp else .0045); fc = min(15000.0, cut[i] * 2 ** (envm[i] * 4.2 * me * (1 + .4 * A) + ac * 2.1 * envm[i])); r = min(1.03, res[i] * (1 + .10 * ac)); g = math.tan(math.pi * fc / sr); G = g / (1 + g); k = 4.05 * r * r ** .3
        for _ in range(OS):
            dp = f[i] / sr; ph += dp; ph -= math.floor(ph); s = 2 * ph - 1
            if ph < dp: u = ph / dp; s -= u + u - u * u - 1
            elif ph > 1 - dp: u = (ph - 1) / dp; s -= u * u + u + u + 1
            if sq > 0: 
                q = ph + .46; q -= math.floor(q); s2 = 2 * q - 1
                if q < dp: u = q / dp; s2 -= u + u - u * u - 1
                elif q > 1 - dp: u = (q - 1) / dp; s2 -= u * u + u + u + 1
                s = (1 - sq) * s + sq * (s - s2) * .9
            S = (((z[0] * G + z[1]) * G + z[2]) * G + z[3]) / (1 + g); S = (z[0] * G ** 3 + z[1] * G ** 2 + z[2] * G + z[3]) / (1 + g); y4 = (G ** 4 * s + S) / (1 + k * G ** 4); fbk = y4 - hpz; hpz += (y4 - hpz) * (TAU * 95 / sr); x = math.tanh(1.15 * (s * (1 + .35 * k) - k * fbk)); x3 = 0.0
            for m in range(4):
                v = (x - z[m]) * G; y = v + z[m]; z[m] = y + v; x = y
                if m == 2: x3 = y
            x = (.62 * x + .38 * x3) * amp; x = x * (1 - drive) + drive * math.tanh(x * (1.5 + 11 * drive) + .15) * .75
            for s2_ in range(2):
                kk = 1 / (.5412 if s2_ == 0 else 1.3066); h = 1 / (1 + g_ * (g_ + kk)); v3 = x - d[2 * s2_ + 1]; b = h * (d[2 * s2_] + g_ * v3); lo = d[2 * s2_ + 1] + g_ * b; d[2 * s2_] = 2 * b - d[2 * s2_]; d[2 * s2_ + 1] = 2 * lo - d[2 * s2_ + 1]; x = lo
        o[i] = x
    return o
def acid(notes, length_s, cutoff=420.0, res=.82, env=.55, decay=.45, accent=.86, drive=.35, wave="saw", slide_t=.06, delay=None, seed=0, gain=1.0):
    ns = [Note(q.t, q.d, q.p, q.v, dict(q.art)) for q in _notes(notes)]
    for i, q in enumerate(ns):
        sl = q.art.get("tech") == "slide" or q.art.get("slide") or q.art.get("glide")
        q.art.pop("tech", None); q.art["sl"] = bool(sl and i)
        if q.art["sl"]: q.art["glide"] = float(q.art["glide"]) if q.art.get("glide") else slide_t; ns[i - 1].d = q.t - ns[i - 1].t
    L = _Line(ns, length_s); N = L.N; t = np.arange(N) / SR; tr = np.zeros(N, np.bool_); ac = np.zeros(N)
    for i, q in enumerate(L.notes):
        a, b = L.on[i], (L.on[i + 1] if i + 1 < len(L.notes) else N); tr[a] = not q.art["sl"]; ac[a:b] = q.art.get("acc", 1.0 if q.v >= accent else 0.0)
    x = _tb303(L.f, L.gate, ac, _path(cutoff, t), _path(res, t), _path(env, t), _path(decay, t), 1.0 if wave == "square" else 0.0, tr, float(drive)); x = _eq(x, ("hp", 45), ("low", 110, 1.0, .7)) * .58 * gain; y = np.stack([x, x], 1)
    if delay:                        # (seconds, amount): ping-pong above 250 Hz
        d, am = delay; h = sosfilt(butter(2, [250, 5000], "bp", fs=SR, output="sos"), x); k = n_(d)
        for j in range(1, 7):
            if j * k < N: y[j * k:, j % 2] += h[:N - j * k] * am ** j; y[j * k:, 1 - j % 2] += h[:N - j * k] * am ** j * .25
    return _out(_limit(_mono_low(y)), length_s)


# ================================================================ demos and self-test
S_={"tech":"slap"};P={"tech":"pop"};G={"tech":"ghost"};H={"tech":"ham"};F={"tech":"finger"}
def _solo():
    R=[]; a=lambda bar,L:R.extend([(bar*4+x[0],x[1],x[2],x[3],x[4]) for x in L])
    # 1: nowhere -> the low G, octave answer
    a(0,[(0,.9,'G1',1,{"tech":"slap","slide_from":-3}),(1,.2,'G1',.45,G),(1.25,.2,'G1',.5,G),(1.5,.35,'G2',.95,P),(2,.22,'G1',.85,S_),(2.25,.2,'G1',.4,G),(2.5,.3,'F2',.9,P),(2.75,.25,'G2',.8,H),(3.25,.2,'G1',.45,G),(3.5,.22,'Bb1',.85,S_),(3.75,.25,'B1',.8,H)])
    a(1,[(0,.45,'C2',.95,S_),(.75,.2,'C2',.4,G),(1,.3,'C3',.95,P),(1.5,.22,'Bb2',.85,P),(1.75,.25,'G2',.75,F),(2.25,.2,'G1',.45,G),(2.5,.22,'F2',.85,P),(2.75,.22,'D2',.8,F),(3,.22,'C2',.85,S_),(3.25,.22,'B1',.75,F),(3.5,.22,'Bb1',.8,F),(3.75,.22,'G#1',.8,F)])
    # 3: double stops (tenths and tritone+sixth)
    a(2,[(0,.4,'G1',1,S_),(.75,.3,'F3',.8,P),(.75,.3,'B2',.8,P),(1.25,.2,'G1',.4,G),(1.5,.5,'F3',.9,{"tech":"pop","slide_from":-1}),(1.5,.5,'B2',.85,{"tech":"pop","slide_from":-1}),(2.25,.2,'G1',.45,G),(2.5,.22,'G1',.9,S_),(2.75,.2,'D2',.4,G),(3,.22,'E3',.85,P),(3,.22,'Bb2',.8,P),(3.5,.3,'D3',.85,P),(3.5,.3,'G2',.8,P)])
    a(3,[(0,.22,'G1',.95,S_),(.25,.2,'G1',.4,G),(.5,.22,'G2',.95,P),(.75,.2,'G1',.45,G),(1,.22,'A1',.9,S_),(1.25,.2,'A1',.4,G),(1.5,.22,'A2',.95,P),(1.75,.2,'A1',.4,G),(2,.22,'Bb1',.9,S_),(2.25,.2,'Bb1',.4,G),(2.5,.22,'Bb2',.95,P),(2.75,.2,'B1',.45,G),(3,.22,'B1',.95,S_),(3.25,.2,'B1',.4,G),(3.5,.35,'B2',1,P)])
    # 5: slide in from nowhere, high, singing, then fall
    a(4,[(0,1.4,'D3',.95,{"tech":"finger","slide_from":-12,"vib":.4,"growl":.5}),(1.5,.4,'F3',.85,{"tech":"finger"}),(2,.25,'E3',.8,H),(2.25,.6,'D3',.8,H),(3,.22,'C3',.8,F),(3.25,.22,'Bb2',.75,H),(3.5,.22,'G2',.8,F),(3.75,.22,'F2',.75,F)])
    a(5,[(0,.22,'E2',.9,S_),(.25,.2,'E2',.4,G),(.5,.25,'G2',.9,P),(.75,.22,'G#2',.75,H),(1,.45,'A2',.85,H),(1.5,.2,'A1',.45,G),(1.75,.22,'C#2',.75,F),(2,.45,'D2',.9,S_),(2.5,.22,'D3',.95,P),(2.75,.2,'D2',.4,G),(3,.22,'C3',.85,P),(3.25,.22,'A2',.75,F),(3.5,.22,'F#2',.8,F),(3.75,.22,'F2',.8,F)])
    # 7: triplet rake into the riff's BWOWW
    a(6,[(0,.3,'G1',1,S_),(.5,.3,'G2',1,P),(1,.15,'G1',.5,G),(1.1667,.15,'D2',.5,G),(1.3333,.15,'G2',.5,G),(1.5,.4,'G2',1,P),(2,.22,'D2',.8,F),(2.25,.22,'E2',.8,F),(2.5,1.4,'F2',1,{"tech":"slap","slide_from":-1,"vib":.45,"growl":1})])
    a(7,[(0,.22,'F1',.9,S_),(.25,.22,'F#1',.85,H),(.5,.22,'G1',.95,S_),(.75,.2,'G1',.4,G),(1,.3,'G2',.95,P),(1.5,.22,'F2',.8,F),(1.75,.22,'D2',.8,F),(2,.25,'C2',.8,F),(2.25,.25,'B1',.75,F),(2.5,.22,'Bb1',.85,F),(2.75,.22,'G#1',.8,F),(3,.95,'G1',1,{"tech":"slap","vib":.25,"fall":0})])
    return R
SLAP_SOLO = _solo()
_WALK = [(i, .93, k, .72 + .1 * (i % 2) + .08 * (i % 8 == 0), {"slide_from": -2} if i == 8 else {}) for i, k in enumerate("E1 G1 A1 A#1 B1 F#1 A1 B1 C2 E2 G2 F#2 E2 D2 C2 B1 A1 C2 E2 G2 F#2 D#2 C2 B1 E2 B1 G1 F#1 E1 B1 E1".split())] + [
    (3.5, .3, 'A#1', .4, G), (10.5, .3, 'G2', .4, G), (15.5, .4, 'C2', .6), (23.5, .3, 'E2', .4, G), (27.5, .3, 'F#1', .45, G), (31, 2.6, 'E1', .85), (31.02, 2.6, 'B2', .6, {"slide_from": -5, "vib": .25})]
_LINE = [(0, .7, 'E1', .9), (.75, .2, 'E1', .4, G), (1, .45, 'G1', .8), (1.5, .45, 'A1', .85), (2, .7, 'B1', .9), (2.75, .22, 'D2', .7), (3, .45, 'E2', .85, {"slide_from": -2}), (3.5, .45, 'D2', .7), (4, 1.2, 'C2', .9, {"vib": .25}), (5.5, .22, 'B1', .7), (5.75, .22, 'C2', .7, H), (6, .45, 'D2', .8), (6.5, .45, 'F#2', .8), (7, .9, 'B1', .85, {"slide_from": 2}),
    (8, .7, 'E1', .95), (9, .22, 'E2', .8), (9.25, .22, 'D2', .6), (9.5, .45, 'B1', .75), (10, .7, 'A1', .9), (10.75, .2, 'A1', .4, G), (11, .45, 'C2', .8), (11.5, .45, 'C#2', .75), (12, 1.9, 'D2', .9, {"vib": .3}), (14, .45, 'G2', .85), (14.5, .45, 'F#2', .75), (15, .9, 'E2', .85, {"fall": 5})]
def _boil_rows(q):
    return [(0, 1.4, 'Db1', 1, {"vowel": "wa", "lfo": q}), (2, .45, 'Db1', .95, {"vowel": "oi", "patch": "yoi", "lfo": 0}), (2.5, .45, 'Db1', .95, {"vowel": "oi", "patch": "yoi", "lfo": 0}), (3, .9, 'E1', 1, {"vowel": "oai", "patch": "metal", "lfo": q * 1.5}), (4.5, .4, 'Db2', .9, {"vowel": "ia", "patch": "yoi", "lfo": 0, "slide_from": -5}), (5, .95, 'B0', 1, {"vowel": "iO", "patch": "machine", "lfo": q * 4}),
        (6.5, 1.4, 'Ab0', 1, {"vowel": "ua", "patch": "metal", "lfo": [(0, q), (1, q * 6)]}), (8, 1.4, 'Db1', 1, {"vowel": "wa", "lfo": q}), (10, .45, 'Db1', .95, {"vowel": "ie", "patch": "yoi", "lfo": 0}), (10.5, .45, 'G1', .95, {"vowel": "ai", "patch": "scream", "lfo": 0}), (11, .7, 'E1', 1, {"vowel": "oai", "patch": "metal", "lfo": q * 3}), (12, 3.4, 'Db1', 1, {"vowel": "woaeaou", "lfo": [(0, q), (.5, q * 3), (1, q * 9)], "patch": "gurgle", "fall": 5})]

def _cents(y, key):
    """pitch error of a held note against the score: harmonic comb over partials 1..4 (an autocorrelation tracker would miss 50 Hz)"""
    m = y.mean(1)[int(.18 * SR):int(.95 * SR)]; X = np.abs(np.fft.rfft(m * np.hanning(len(m)), 1 << 18)); fr = SR / (1 << 18); X /= X.max(); best = max((sum(np.log1p(X[int(k * float(hz(key + c / 100)) / fr)] * 100) for k in range(1, 9)), c) for c in np.arange(-70, 71, 2.)); f = float(hz(key + best[1] / 100)); P = []
    for k in range(1, 5): lo, hi = int(k * f * .99 / fr), int(k * f * 1.012 / fr) + 1; j = lo + int(np.argmax(X[lo:hi])); P.append((1200 * math.log2(j * fr / k / float(hz(key))), X[j]))
    return sum(a * b for a, b in P) / sum(b for _, b in P)
def _check(name, y, sec, phone=-26):
    import time
    n = len(y); m = y.mean(1); X = np.abs(np.fft.rfft(m)) ** 2; Sd = np.abs(np.fft.rfft((y[:, 0] - y[:, 1]) / 2)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); lf = f < 120; side = 10 * math.log10(Sd[lf].sum() / X[lf].sum() + 1e-15); ph = 10 * math.log10(X[(f > 300) & (f < 8000)].sum() / X.sum() + 1e-15); pk = float(np.abs(y).max()); jump = float(np.abs(y[-1]).max())
    assert np.isfinite(y).all() and y.dtype == np.float32 and n == n_(sec) and .02 < pk <= .96 and jump < 1e-3, (name, pk, n, n_(sec), jump); assert side < -45, (name, "low end not mono", side); assert ph > phone, (name, "vanishes on a phone", ph)
    rms = 20 * math.log10(np.sqrt((m ** 2).mean())); print(f"  {name:12s} peak {pk:.2f} rms {rms:6.1f} crest {20 * math.log10(pk) - rms:5.1f}  side<120Hz {side:6.0f} dB  300Hz-8k {ph:6.1f} dB"); save(f"out/demo/bass/{name}.wav", y)
def main():
    import time
    t0 = time.time(); N1 = lambda k, **a: [Note(0, 1.1, k, .85, a)]; print("pitch, cents off the score:")
    T = {"slap": (31, 40, 53), "finger": (28, 38, 50), "pick": (31, 43), "motown": (29, 41)}; runs = [(f"{t} {k}", electric(N1(k), 1.3, t, human=0, hands=0), k) for t, ks in T.items() for k in ks] + [("model 31", electric(N1(31), 1.3, "slap", engine="model", human=0, hands=0), 31), ("pop 43", electric(N1(43, tech="pop"), 1.3, "slap", human=0, hands=0), 43), ("harm 62", electric(N1(62, tech="harm"), 1.3, "finger", human=0, hands=0), 62)]
    runs += [(f"upright {k}", upright(N1(k), 1.3, human=0), k) for k in (28, 36, 47)] + [("sub", sub(N1(25), 1.3), 25), ("reese", reese(N1(31), 1.3, detune=4, move=0), 31), ("growl", growl(N1(31, vowel="a"), 1.3, rate=0, boil=0, bubble=0, octave=0), 31), ("organ", organ_bass(N1(31), 1.3), 31), ("acid", acid(N1(31), 1.3, res=.4), 31)]
    for nm, y, k in runs:
        c = _cents(y, k); print(f"  {nm} {c:+.1f}", end=" |"); assert abs(c) < 14, (nm, c)
    m = growl([Note(0, 4, 31, 1, {"vowel": "a"})], 4.1, rate=6, boil=0, bubble=0, steam=0).mean(1); e = sosfiltfilt(butter(2, 25, fs=SR, output="sos"), np.abs(sosfiltfilt(butter(4, 1500, "hp", fs=SR, output="sos"), m)))[SR // 2:-SR // 2:480]; X = np.abs(np.fft.rfft((e - e.mean()) * np.hanning(len(e)), 4096)); r = np.fft.rfftfreq(4096, .01)[int(np.argmax(X))]; assert abs(r - 6) < .4, r; print(f"\ngrowl mouth asked 6 Hz, measured {r:.2f} Hz")
    print("edge cases:", end=" ")
    for fn in (electric, upright, sub, reese, growl, organ_bass, acid): y = fn([], .5); assert y.shape == (n_(.5), 2) and np.isfinite(y).all(); y = fn([Note(0, .02, 24, .1), Note(.01, .3, 66, 1.0, {"slide_from": -7}), Note(.31, .05, 60, .5, {"tech": "ham"}), Note(.45, .4, 31, .9, {"fall": 5, "vib": .5})], .6); assert np.isfinite(y).all() and np.abs(y).max() <= .96, fn.__name__
    a = electric([Note(0, .3, 31, .9, {"tech": "slap"})], .5, seed=4); assert np.array_equal(a, electric([Note(0, .3, 31, .9, {"tech": "slap"})], .5, seed=4)); print("ok. demos:")
    g = Grid(108, swing=.56); L = g.sec(16) + .5; N = g.seq(RIFF) + g.seq(RIFF, at=8); _check("riff", electric(N, L, "slap", seed=1), L)
    for nm, e in (("x1", "samples"), ("x2", "model"), ("x3", "hybrid")): save(f"out/demo/bass/ab/{nm}.wav", electric(N, L, "slap", seed=1, engine=e))
    L = g.sec(32) + .8; _check("slap_solo", electric(g.seq(SLAP_SOLO), L, "slap", seed=3), L)
    g = Grid(96, swing=.58); L = g.sec(16) + .5
    for t in ("finger", "motown", "pick"): _check(t, electric(g.seq(_LINE), L, t, seed=4), L)
    g = Grid(132, swing=.62, swing_unit=.5, seed=2); L = g.sec(35); _check("upright", upright(g.seq(_WALK), L), L)
    g = Grid(142); L = g.sec(16) + .5; _check("growl", growl(g.seq(_boil_rows(142 / 60)), L, boil=.45), L); _check("reese", reese(g.seq([(0, 4, 'Db1', .9), (4, 3, 'E1', .9), (7, 1, 'B0', .9, {"glide": .12}), (8, 4, 'Db1', .9), (12, 4, 'Ab0', .9)]), L, cutoff=[(0, 500), (3.4, 2600), (6.8, 700)]), L)
    N = [(0, 7.6, 'Db1', 1, {"vowel": "wouaoeau", "lfo": [(0, 2), (.35, 6), (.7, 11), (1, 17)], "patch": "gurgle"}), (8, 3.6, 'Db1', 1, {"vowel": "oaeo", "lfo": [(0, 8), (1, 3)]}), (12, 1.8, 'E1', 1, {"vowel": "uai", "lfo": 9.5, "patch": "gurgle"}), (14, 1.8, 'Ab0', 1, {"vowel": "ao", "lfo": [(0, 14), (1, 2.4)], "patch": "metal", "fall": 4})]; _check("boil", growl(g.seq(N), L, boil=1.0, bubble=.8), L); _check("bubbles", bubbles(8, [(0, 2), (4, 9), (8, 22)], .75, seed=2), 8)
    N = g.seq([(0, 1.5, 'Db1', 1), (2, .5, 'Db1', .9), (2.5, 1.5, 'E1', .9), (4, 1, 'Ab1', .9, {"glide": .1}), (5, 3, 'Db1', 1)]); L = g.sec(8) + .3; _check("sub_warm", sub(N, L), L, -32); _check("sub_808", sub(N, L, "808"), L, -45)
    g = Grid(132, swing=.6); R = [(0, .4, 'E1', .95), (.75, .3, 'E1', .8), (1.5, .4, 'G1', .85), (2.25, .2, 'E2', .8), (2.5, .5, 'D2', .85), (3.25, .5, 'B1', .8), (4, .4, 'C2', .95), (4.75, .3, 'C2', .8), (5.5, .4, 'B1', .85), (6.25, .2, 'B2', .8), (6.5, .5, 'A1', .85), (7.25, .5, 'D#1', .8)]; L = g.sec(16) + .3; _check("organ", organ_bass(g.seq(R) + g.seq(R, at=8), L), L)
    g = Grid(148); A = {0, 3, 7, 10, 14}; Sl = {2, 5, 8, 12, 15}; R = [(r * 4 + i * .25, .13, x, .95 if i in A else .7, {"slide": 1} if i in Sl else {}) for r in range(4) for i, x in enumerate("G1 G1 G2 G1 Bb1 G1 F1 G1 G1 C2 G1 C#2 D2 G1 F2 G2".split())]; L = g.sec(16) + .4; _check("acid", acid(g.seq(R), L, cutoff=[(0, 180), (4, 700), (6.4, 1600)], res=.88, delay=(60 / 148 * .75, .35)), L)
    print(f"all passed in {time.time() - t0:.0f} s")
if __name__ == "__main__": main()
