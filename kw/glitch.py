"""glitch: the DJ's hands and every glitch.   from kw import glitch as G

THE ONE RULE   Every op has the same shape and returns a new array of the same length:
    G.op(x, grid, beat, beats, **params)      musical: window [beat, beat+beats) on a core.Grid
    G.op(x, t, dur, **params)                 no grid: everything (div too) is in seconds
Outside the window the audio is untouched, bit for bit; the record keeps running underneath and is back in time at the
end. Splices happen in the 2.5-10 ms BEFORE each beat, so attacks land whole and on the sample. div = slice length in
beats: 1/4 = a 16th, 1/8 = a 32nd (on a swung grid 16ths follow the swing, finer repeats are even). A window past the end of x makes x longer (apply() never does).
Shared params, on every op: band=(lo, hi) only that band is edited, the rest keeps time (None = open end; (2500, None) = just
the highs) | sweep=("hp"|"lp"|"bp", f0, f1[, q]) filter over the window | gain dB | mix 0..1 | pan -1..1 | seed | xf ms.
Peaks are held to 1.12 x the source, so nothing jumps out. Ops that repeat something take src=beat to grab elsewhere; by
default, if the window starts in silence they grab the strongest hit within 4 beats.

THE TABLE   how to write dozens of edits
    G.apply(stems, grid, rows) -> new dict.  row = (beat, beats, "op"[, {params}[, "stems"]])
      stems selector: None = all | "bass" | "drums" (also takes drums-kick, drums-hats...) | "a,b" | "*,-bass" (all but bass)
      rows run in order; a later row hears the earlier ones. A bare array works too: G.apply(x, grid, rows).
      G.apply(S, g, [(3, 1, "roll", {"land": "G4"}, "drums"), (3.5, .5, "mute", {}, "bass")])
    G.wild(stems, grid, beat, len_beats, density=.6, seed=0, keep=("drums-kick",), lands=("G3","D3","F3"), fills=True) -> (stems, rows)
      phrased A A' B fill; at most two stems edited at once outside fills; `keep` is never touched, give it something
      steady; if no such stem exists the drums are only edited above 180 Hz, so the kick still keeps time.
      lands = notes the rolls end on (chord tones!). Rows are plain data: print, edit, replay with apply. density .3 spice, .6 busy, 1 mad.
    G.edit(x, grid, beat, beats, "op", **params) one row.   G.SHOWPIECE = 56 rows to steal from (made for G._loop(Grid(120, swing=.54))).

REPEATS      common: gains "flat|up|down|accent|swell|breathe" or list; pitch semitones or list (cycled); climb semitones added per hit;
             gate 0..1; rev False|True|"alt"|list; bounce 0..1 ping-pong pan; thin .3 = how much fast repeats back off and darken (0 = raw)
  stutter      div=1/4 | n=hits            G.stutter(x, g, 7, 1, div=1/8, pitch=[0,0,3,7])     G.stutter(x, 1.5, div=.06, n=8)
  roll         divisions=(1/4,1/8,1/16,1/32,1/64) land=None|"G4" tone=.3 glide=.35 body=.45 bright=6500 scan=9
               accelerates, melts into a tone and lands exactly on `land` for the last `tone` of the window. Give it 1-4 beats.
  tuplet       n=5 | [5,7,11] (window shared equally) hits="x.xx." climb      G.tuplet(x, g, 3, 1, n=7, climb=1)
  beat_repeat  every=1/2 divs=(...) prob=.5 pitch=(0,)      dice per `every` beats: dry, or repeat its own first slice
  slip_roll    divs=(1/2,1/4,1/8) bleed=.3 cut=600          each loop grabs what is playing now; the track murmurs below
SLICES
  reorder      order="0 1 0 3" div=1/4 source=None    tokens: 2 | 2r backwards | 2/3 hit three times | - rest. The pattern moves on when it loops.
  juggle       order="a0 b0 a1 b1" div=1/2 offset=1/2       two copies of the record, deck b `offset` beats ahead   (beat_juggle)
  displace     by=3 div=1/4    the whole window late by odd 16ths, wrapping round     (displacement)
  shuffle      div amount keep_first=True | transients order="shuffle|reverse|loud"|list: re-deals the detected hits onto the same rhythm
  G.slices(x, grid, div, beat=0, beats=None) -> list of arrays (also G.slice) | G.onsets(x, t0, t1) -> attack times, sample-accurate
HANDS ON THE RECORD
  speed        pitch=0 to=None semitones; sync=True splices the start and ends in time, False starts smooth and splices the end
  tape_stop    curve=1 (<1 holds then drops) stop=1 | tape_start curve=1, comes up to speed exactly at the window end
  spinback     throw=5.5 friction=3.2     thrown backwards, ends in silence | backspin back=1.5 beats: pulled back, catches up in time
  reverse      pull=0..1 decay=1        backwards; pull adds a reversed-reverb swell into the next downbeat | pull amount=.7: only the swell
  censor       tone=None|"D6"           plays backwards from the word's start (1/2 to 1 beat)
  catch_up     hold=.5                  freezes on a buzz, then runs fast (x2 at .5) to be on time   (freeze_frame)
  scratch      phrase="baby:1/2 chirp:1/4x2" cue=beat|None sample=None|array energy=1 needle=.005     the stem itself under the hand;
               a phrase longer than the window is cut, a shorter one leaves silence
  G.scratch(sample, phrase, grid=None, beat=0, cue=0, energy=1) -> audio, to place() at grid.sec(beat)
      phrase tokens  gesture[clicks]:beats[xtimes][*reach]  e.g. "baby:1/2 chirp:1/4x2 flare2:1/4x2 crab4:1/4 -:1/4 tear3:1*1.4"
      baby | scribble6 | tear2 | chirp | flare1 flare2 (one stroke, direction alternates) | orbit1 orbit2 (both strokes) | transformer4 |
      crab4 | drag | stab | back | play (let it run) | spin (rewind) | - (rest, record back to the cue). Duration carries on if left out.
      Best on 0.2-0.6 s of voice or brass with a hard attack. G.scratch_curves(...) -> (record position s, fader) to look at or reuse.
  G.vari(x, speed, start=0, length=None)  speed: 1.2 | [(out_s, speed), ...] | array per sample; negative = backwards (from the end
               if start=0). 32-tap sinc that narrows above 1x, so fast playback does not alias.
BROKEN MACHINES
  skip         groove=3/4 n=None tick=.25 | cd_skip div=1/8 mute=.35 jump=.35 | underrun block=.0107 s bad=.55 run=3   (seed!)
  gate         pattern="x.x." (x o . = or (hits, steps) euclid) div=1/4 duty=.55 shape="square|decay|ramp" depth=1     (transformer)
  crush        bits=5 rate=None mu=0 ; bits and rate take (from, to). With band=(2000, 8000) only that band degrades (the rest moves by < -33 dB)
  decimate     rate=(24000, 2500)  sample-rate path
  dub_out      div=3/4 send=1 feedback=.66 lp hp ping=.7 spill=0 dry=False   cuts the dry, echoes the last `send` beats; spill = beats of tail past the window
  mute         silence. The cheapest and best edit: half a beat before a downbeat.
  reprint      chain=((op, params), ...) n=3 loss=.25 | G.resample(x, chain, n) whole clip   prints it and plays it back n times
FROZEN AND BLURRED
  freeze       drift=.02 s, size=4096 (8192 for dense low chords), at=ms into the window (43), mode="auto|tone|wash", width=.25, fade dB
               the attack plays, then the sound stands still but keeps breathing. auto: tones hold, breath noise stays noise.
  G.unfreeze(x, t, hold=4, melt=3) -> (audio, live_out_s, live_src_s)   x to t, frozen, melts back up to speed; from live_out_s on it
               is the original recording again, sample for sample.
  G.thaw(frozen, original, t, melt=2, order="low|high|random")          morph between two aligned recordings, each frequency at its own moment
  granular     density=45/s size=.07 pitches=(0,) spray=.02 path="follow|hold|back" sync=0..1 rev=.2 | G.grains(x, length, ...) free-standing cloud
  smear        decay=1.4 blur=.6     partials ring on | phase_scramble amount=1 or (.01, 1) size=8192    time dissolves
TWO DECKS      (equal-length mixes; both return one array)
  G.freq_swap(a, b, grid, [(beat, lo, mid, hi), ...])   0 = a, 1 = b per band: [(12,0,0,0),(14,0,0,1),(16,0,1,1),(16,1,1,1)] swaps bass on 16
  G.crossfade(a, b, t0, t1, curve="equal|linear|s|cut|dip|scoop", grid=None) | G.cuts(a, b, grid, beat, beats, "aabb", div=1/4)   a b + -
BY NAME IN A TABLE you may also write beat_juggle displacement transformer transform freeze_frame buffer_underrun record_skip bitcrush echo_out
spectral_smear sample_rate transient_shuffle.   G.band_stutter(x, g, beat, beats, lo=5000) = stutter with band.   G.split3(x) lo/mid/hi.
BEST SETTINGS  A bar reads best with 4-8 edits, the kick left alone and the downbeat clean. Rolls: snare or voice, last 1-2 beats, land on a
chord tone, then mute 1/4-1/2 beat. Bass: stutter with pitch=[0,12], gate, band=(220,None) so the sub stays.
Highs: many short repeats of hats and snares pile up; keep thin=.3 or sweep=("lp", 12000, 5000).
LIMITS   Not a time-stretcher (only unfreeze/freeze hold pitch). roll's landed tone is a bright buzz plus a sine, not an instrument. Very low notes
(< 60 Hz) sliced faster than 1/16 lose their pitch. transients needs real attacks. Grid.human is ignored here, on purpose. CPU: 5-150 ms per
edit, freeze and grains about 0.1-0.3 s per second of sound. `python -m kw.glitch [1|2]` measures all of it again (two halves for a busy laptop).
"""
from __future__ import annotations
import copy, functools, math, re
from dataclasses import dataclass
import numpy as np
from numba import njit
from scipy.signal import butter, lfilter, sosfilt, sosfiltfilt, fftconvolve
from .core import SR, Grid, hz, db, n_, p as _p, to_stereo, place, save, WORK

PI = math.pi
OPS: dict = {}                       # name -> op, every one callable as op(x, grid, beat, beats, **params)

# ------------------------------------------------------------------------------------------------ kernels
_W, _OS = 16, 512                    # zero crossings each side, table oversampling


def _sinc_table():
    a = np.arange(_W * _OS + 2) / _OS
    w = np.i0(8.6 * np.sqrt(np.clip(1 - (a / _W) ** 2, 0, 1))) / np.i0(8.6)
    t = np.sinc(a) * w; t[a >= _W] = 0
    return t


_TAB = _sinc_table()


@njit(cache=True)
def _rd(x, pos, out, tab, W, OS):
    n = x.shape[0]; m = pos.shape[0]
    for i in range(m):
        q = pos[i]
        if m > 1:
            v = abs(pos[i + 1] - q) if i == 0 else (abs(q - pos[i - 1]) if i == m - 1 else 0.5 * (abs(pos[i + 1] - q) + abs(q - pos[i - 1])))
        else:
            v = 1.0
        if q < -W or q > n + W: continue
        fl = math.floor(q); fr = q - fl
        if v <= 1.0000001 and fr < 1e-9:
            j = int(fl)
            if 0 <= j < n: out[i, 0] = x[j, 0]; out[i, 1] = x[j, 1]
            continue
        fc = 1.0 if v <= 1.0 else max((1.0 - 0.12 * min(1.0, (v - 1.0) * 8)) / v, 1 / 40.0)
        h = W / fc
        lo = max(0, int(math.ceil(q - h))); hi = min(n - 1, int(math.floor(q + h)))
        a0 = 0.0; a1 = 0.0
        for j in range(lo, hi + 1):
            a = abs(q - j) * fc * OS; k = int(a)
            if k > W * OS: continue
            w = tab[k] + (a - k) * (tab[k + 1] - tab[k])
            a0 += w * x[j, 0]; a1 += w * x[j, 1]
        out[i, 0] = a0 * fc; out[i, 1] = a1 * fc


def _read(x, pos):
    """Band-limited read of stereo x at fractional sample positions (32-tap sinc, wider above 1x). Outside x = silence."""
    pos = np.ascontiguousarray(pos, np.float64); out = np.zeros((len(pos), 2))
    if len(x) and len(pos): _rd(x, pos, out, _TAB, _W, _OS)
    return out


@njit(cache=True)
def _svf(x, fc, q, mode, sr):
    n = x.shape[0]; out = np.empty_like(x); k = 1.0 / q
    for c in range(x.shape[1]):
        s1 = 0.0; s2 = 0.0
        for i in range(n):
            g = math.tan(math.pi * min(fc[i], 0.45 * sr) / sr); a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2
            v3 = x[i, c] - s2; v1 = a1 * s1 + a2 * v3; v2 = s2 + a2 * s1 + a3 * v3
            s1 = 2 * v1 - s1; s2 = 2 * v2 - s2
            out[i, c] = v2 if mode == 0 else (x[i, c] - k * v1 - v2 if mode == 1 else k * v1)
    return out


@njit(cache=True)
def _sah(x, rate, sr):
    """sample-and-hold at a time-varying rate; each new value enters at its fractional time (less gritty top than naive)."""
    n = x.shape[0]; out = np.empty_like(x); ph = 1.0; h0 = 0.0; h1 = 0.0
    for i in range(n):
        inc = rate[i] / sr
        if inc >= 1.0: out[i, 0] = x[i, 0]; out[i, 1] = x[i, 1]; h0 = x[i, 0]; h1 = x[i, 1]; continue
        ph += inc
        if ph >= 1.0:
            ph -= 1.0; f = ph / inc; a = f if i > 0 else 0.0
            if a > 1.0: a = 1.0
            n0 = x[i, 0] * (1 - a) + (x[i - 1, 0] if i else x[i, 0]) * a; n1 = x[i, 1] * (1 - a) + (x[i - 1, 1] if i else x[i, 1]) * a
            out[i, 0] = h0 * (1 - a) + n0 * a; out[i, 1] = h1 * (1 - a) + n1 * a; h0 = n0; h1 = n1
        else:
            out[i, 0] = h0; out[i, 1] = h1
    return out


@njit(cache=True)
def _echo(inp, D, fb, lp, hp, drive, ping, n):
    """feedback delay with filters and soft saturation inside the loop. D = delay in samples per output sample."""
    buf = np.zeros((n, 2)); out = np.zeros((n, 2)); l0 = l1 = h0 = h1 = 0.0; m = inp.shape[0]
    for i in range(n):
        q = i - D[i]; e0 = e1 = 0.0
        if q > 1:
            j = int(q); f = q - j
            if j + 2 < n and j >= 1:
                for c in range(2):
                    a, b, cc, d = buf[j - 1, c], buf[j, c], buf[j + 1, c], buf[j + 2, c]
                    y = b + 0.5 * f * (cc - a + f * (2 * a - 5 * b + 4 * cc - d + f * (3 * (b - cc) + d - a)))
                    if c == 0: e0 = y
                    else: e1 = y
        l0 += lp * (e0 - l0); l1 += lp * (e1 - l1); h0 += hp * (l0 - h0); h1 += hp * (l1 - h1)
        y0 = l0 - h0; y1 = l1 - h1
        out[i, 0] = y0; out[i, 1] = y1
        f0 = fb * (y0 * (1 - ping) + y1 * ping); f1 = fb * (y1 * (1 - ping) + y0 * ping)
        x0 = inp[i, 0] if i < m else 0.0; x1 = inp[i, 1] if i < m else 0.0
        if ping > 0: mo = 0.5 * (x0 + x1) * ping; x0 = x0 * (1 - ping) + 1.6 * mo; x1 = x1 * (1 - ping)
        buf[i, 0] = x0 + math.tanh(f0 * drive) / drive; buf[i, 1] = x1 + math.tanh(f1 * drive) / drive
    return out


def _hann2(m): return np.sin((np.arange(m) + 0.5) / max(m, 1) * PI / 2)[:, None] ** 2


def _join(a, b):
    """crossfade a->b whose gain law follows how alike they are: linear for the same audio, equal-power for strangers."""
    m = len(a)
    if m == 0: return b
    f = _hann2(m); g = 1 - f
    r = float(np.clip((a * b).sum() / math.sqrt((a * a).sum() * (b * b).sum() + 1e-20), 0, 1))
    return (a * g + b * f) / np.sqrt(g * g + f * f + 2 * r * g * f)


def _get(x, i, j):
    """x[i:j] with silence outside the array."""
    out = np.zeros((max(0, j - i), 2)); a, b = max(i, 0), min(j, len(x))
    if b > a: out[a - i:b - i] = x[a:b]
    return out


def _lp0(x, f):
    """zero-phase 4th-order low-pass; x - _lp0(x) is its exact complement."""
    if f >= SR * 0.45: return np.array(x, np.float64)
    if f <= 5: return np.zeros(np.shape(x))
    pad = min(len(x) - 1, int(SR * 0.05)); return sosfiltfilt(butter(2, f / (SR / 2), output="sos"), x, axis=0, padlen=max(pad, 0))


def _band(x, lo, hi):
    y = np.asarray(x, np.float64)
    if hi: y = _lp0(y, hi)
    return y - _lp0(y, lo) if lo else y


def split3(x, f_lo=250.0, f_hi=2500.0):
    """(low, mid, high) DJ-isolator split; the three sum back to x exactly."""
    lo = _lp0(x, f_lo); lm = _lp0(x, f_hi); return lo, lm - lo, np.asarray(x) - lm


def _rms(x): return math.sqrt(float(np.mean(np.square(x))) + 1e-20) if len(x) else 0.0


def _pan(y, pan):
    if pan is None or np.ndim(pan) == 0 and pan == 0: return y
    pan = np.clip(pan, -1, 1); a = (np.asarray(pan) + 1) * PI / 4
    g = np.stack([np.cos(a), np.sin(a)], -1) * math.sqrt(2)
    return y * np.minimum(g, 1.0) if g.ndim == 1 else y * np.minimum(g, 1.0)


# ------------------------------------------------------------------------------------------------ the op contract
class _Clk:
    """beats -> samples. With no grid the 'beats' are seconds. Ignores Grid.human, so edits are exact and repeatable."""
    def __init__(s, g):
        s.g = None
        if g is not None: s.g = copy.copy(g); s.g.human = 0.0
    def t(s, b): return float(b) if s.g is None else s.g.sec(b)
    def i(s, b): return n_(s.t(b))


class _C:
    """what an op sees: source x, window [i0, i1) in samples / [b0, b1) in beats, crossfade xf, rng."""
    def __init__(s, x, clk, b0, b1, xf, seed):
        s.x, s.clk, s.b0, s.b1, s.i0, s.i1, s.xf, s.seed = x, clk, b0, b1, clk.i(b0), clk.i(b1), xf, seed
        s.ref = 0.0; s.L = s.b1 - s.b0; s.rng = np.random.default_rng(int(seed))      # same seed = same dice, wherever the edit sits
    def i(s, b): return s.clk.i(b)
    def heard(s, y):
        """tell the level guard about audio read from elsewhere, so an edit in a silent stretch is not scaled to nothing."""
        s.ref = max(s.ref, float(np.abs(y).max(initial=0))); return y
    def even(s, a, b, div):
        """starts of the repeats filling beats [a, b): on the swung grid for 16ths and longer, evenly spaced between a and b when finer."""
        m = max(1, int(math.ceil((b - a) / div - 1e-6))); g = s.clk.g
        if g is None or g.swing == 0.5 or div >= g.u - 1e-9: return [s.i(a + k * div) for k in range(m)]
        t0, t1 = s.clk.t(a), s.clk.t(b); return [n_(t0 + (t1 - t0) * k * div / (b - a)) for k in range(m)]
    @property
    def n(s): return s.i1 - s.i0
    def u(s): return (np.arange(-s.xf, s.n) / max(1, s.n)).clip(0, 1)        # 0..1 across the window, one per wet sample
    def dry(s): return _get(s.x, s.i0 - s.xf, s.i1)


def _auto_xf(x, i0, i1):
    """2.5 ms on bright or percussive audio, up to 10 ms on bass, so a splice never thumps."""
    ms = 2.5
    for i in (i0, i1):
        s = _get(x, i - 2400, i + 2400).sum(1); e = float((s * s).sum())
        if e > 1e-9: ms = max(ms, min(10.0, 1100.0 / (SR / (2 * PI) * math.sqrt(float((np.diff(s) ** 2).sum()) / e) + 1)))
    return n_(ms / 1000)


def _sweep(y, sweep):
    kind, f0, f1 = sweep[:3]; q = sweep[3] if len(sweep) > 3 else 0.9
    f = f0 * (f1 / f0) ** np.linspace(0, 1, len(y)); return _svf(np.ascontiguousarray(y, np.float64), f, float(q), {"lp": 0, "hp": 1, "bp": 2}[kind], SR)


def _op(tight=False, xfm=1.0, alias=()):
    """Turn a wet-maker f(ctx, **own) -> audio for [i0-xf, i1 + tail) into a public op with the shared parameters."""
    def deco(f):
        name = f.__name__.rstrip("_")
        @functools.wraps(f)
        def op(x, grid=None, beat=None, beats=None, *, band=None, mix=1.0, gain=0.0, pan=0.0, sweep=None, xf=None, seed=0, _into=False, **kw):
            if isinstance(grid, (int, float, np.integer, np.floating)): beat, beats, grid = float(grid), beat if beat is not None else beats, None
            clk = _Clk(grid); beat = 0.0 if beat is None else float(beat)
            if beats is None:
                if "n" in kw and "div" in kw and np.isscalar(kw["n"]): beats = kw["n"] * kw["div"]
                else: beats = (max(0.0, len(x) / SR - beat) if grid is None else 1.0)
            x = to_stereo(x); i0, i1 = clk.i(beat), clk.i(beat + beats)
            if i1 <= i0: return x if _into else np.array(x)
            if i1 > len(x): x = np.concatenate([x, np.zeros((i1 - len(x), 2), np.float32)])
            elif not _into: x = np.array(x, np.float32)
            w = _auto_xf(x, i0, i1) * xfm if xf is None else xf * SR / 1000
            w = int(min(w, (i1 - i0) // 3)); src = x
            if band is not None:
                lo, hi = band; a, b = max(0, i0 - 8 * SR), min(len(x), i1 + 4 * SR); src = np.zeros_like(x); src[a:b] = _band(x[a:b], lo, hi)
            c = _C(src, clk, beat, beat + beats, w, seed); wet = np.asarray(f(c, **kw), np.float64); core = w + c.n
            if len(wet) < core: wet = np.concatenate([wet, np.zeros((core - len(wet), 2))])
            if sweep is not None: wet = _sweep(wet, sweep)
            wet = _pan(wet, pan) * db(gain)
            ref = float(np.abs(src[max(0, i0 - SR):i1 + SR]).max()) if len(src) else 0.0; ref = max(ref, c.ref); pk = float(np.abs(wet).max())
            if pk > 1.12 * ref * max(1.0, db(gain)) and pk > 1e-6: wet = wet * (1.12 * ref * max(1.0, db(gain)) / pk)
            dry = _get(src, i0 - w, i1); y = wet[:core].copy(); y[:w] = _join(dry[:w], wet[:w]); extra = wet[core:]
            if len(extra): y[core - w:] = wet[core - w:core] + dry[core - w:] * _hann2(w)
            else: y[core - w:] = _join(wet[core - w:], dry[core - w:])
            d = (y - dry) * mix
            if tight and band is not None: d = _band(np.concatenate([np.zeros((2400, 2)), d, np.zeros((2400, 2))]), *band)[2400:-2400]
            if tight and band is not None and w: d[:w] *= _hann2(w); d[-w:] *= 1 - _hann2(w)
            a = max(0, i0 - w); x[a:i1] = x[a:i1] + d[a - (i0 - w):]
            if len(extra):
                m = min(len(extra), len(x) - i1)
                if m > 0: e = extra[:m] * mix; k = min(m, 2400); e[-k:] *= 1 - _hann2(k); x[i1:i1 + m] += e
            return x
        op.wet = f
        for k in (name,) + tuple(alias): OPS[k] = op
        return op
    return deco


# ------------------------------------------------------------------------------------------------ segments (all cutting ops)
@dataclass
class _S:
    a: int; b: int; src: float       # output start, end (samples); source position heard at a
    v: float = 1.0; g: float = 1.0; end: float | None = None; pan: float = 0.0; dark: float = 0.0     # speed (negative = backwards), gain, early stop, pan, how much of the top is taken off


def _soft_in(y, w):
    """backwards audio must not flash the attack that sits just behind its starting point: silent lead-in, 1.5 ms fade."""
    k = min(72, max(1, (len(y) - w) // 3)); y[:w] = 0; y[w:w + k] *= _hann2(k); return y


_POLE = math.exp(-2 * PI * 3800 / SR)


def _thin(ln, thin):
    """(gain, darkness) for a repeat ln samples long: under 115 ms it backs off, under 80 ms it also loses top, as a hand on the filter would."""
    return min(1.0, ln / (0.115 * SR)) ** thin, min(0.75, 2.4 * thin) * max(0.0, 1 - ln / (0.08 * SR))


def _render(c, segs, upto=None):
    """play a list of segments back to back over [i0-xf, i1). Every join happens in the xf BEFORE the beat, so attacks stay whole."""
    x, xf, i0 = c.x, c.xf, c.i0; upto = c.i1 if upto is None else upto; buf = np.zeros((upto - i0 + xf, 2)); prev = None
    for s in segs:
        s.b = min(s.b, upto)
        if s.b <= s.a: continue
        w = xf if prev is None else min(xf, (s.b - s.a) // 3, prev // 3)
        t = np.arange(-w, s.b - s.a); y = c.heard(_read(x, s.src + t * s.v)) if s.g else np.zeros((len(t), 2))
        if s.v < 0: _soft_in(y, w)
        if s.dark > 0.01: lo = lfilter([1 - _POLE], [1, -_POLE], y, axis=0, zi=y[:1] * _POLE)[0]; y = y * (1 - s.dark) + lo * s.dark
        if s.end is not None and s.end < s.b - s.a:
            e = max(1, int(s.end)); k = min(n_(0.004), max(1, e // 3)); y[w + e:] = 0; y[w + e - k:w + e] *= 1 - _hann2(k)
        y = _pan(y * s.g, s.pan); o = s.a - i0 + xf - w
        if prev is None: buf[o:o + len(y)] = y
        else: buf[o:o + w] = _join(buf[o:o + w], y[:w]); buf[o + w:o + len(y)] = y[w:]
        prev = s.b - s.a
    return buf


def _cyc(v, k):
    return v if np.isscalar(v) or v is None else v[k % len(v)]


def _shape(gains, k, n):
    u = k / max(1, n - 1)
    if gains is None or gains == "flat": return 1.0
    if isinstance(gains, str): return {"up": 0.45 + 0.55 * u, "down": 1 - 0.7 * u, "accent": 1.0 if k % 4 == 0 else 0.66, "swell": 0.4 + 0.6 * math.sin(PI * u),
                                       "breathe": 0.75 + 0.25 * math.cos(2 * PI * k / 3)}[gains]
    return float(_cyc(gains, k))


def _grab(c, src, near=4.0):
    """sample index of the slice to repeat: `src` beat if given, the window start if it speaks, else the strongest hit within `near` beats."""
    if src is not None: return c.i(src)
    here = _rms(_get(c.x, c.i0, c.i0 + n_(0.06))); a, b = max(0, c.i(max(0.0, c.b0 - near)) if c.clk.g is not None else c.i0 - 2 * SR), min(len(c.x), c.i(c.b1 + near / 2) if c.clk.g is not None else c.i1 + SR); m = n_(0.06); k = (b - a) // m
    if k < 2: return c.i0
    e = np.sqrt((c.x[a:a + k * m].astype(float).reshape(k, -1) ** 2).mean(1))
    if here > 0.1 * e.max() or e.max() < 1e-6: return c.i0
    ts = onsets(c.x, a / SR, b / SR); return c.i0 if not len(ts) else n_(max(ts, key=lambda t: _rms(_get(c.x, n_(t), n_(t + 0.08))) - 1e-4 * abs(t - c.i0 / SR)))


def _repeats(c, starts, src=None, slice_n=None, gains=None, pitch=0, climb=0.0, gate=1.0, rev=False, pan=0.0, vary=0.0, upto=None, thin=0.3):
    """the same slice fired at every start (sample indices). thin: how much faster repeats back off in level, so a roll does not turn into a wall."""
    src = c.i0 if src is None else src; upto = c.i1 if upto is None else upto; out = []; N = len(starts); slice_n = slice_n or (starts[1] if N > 1 else upto) - starts[0]
    for k, a in enumerate(starts):
        b = starts[k + 1] if k + 1 < N else upto; ln = b - a; sl = min(ln, slice_n)
        v = 2 ** ((float(_cyc(pitch, k)) + climb * k) / 12); r = {"alt": k % 2 == 1, "all": True, True: True, False: False, None: False}[rev] if not isinstance(rev, (list, tuple)) else bool(_cyc(rev, k))
        tg, dk = _thin(ln, thin); g = _shape(gains, k, N) * tg * (1 + vary * c.rng.uniform(-0.18, 0.1)); q = pan * (1 if k % 2 else -1) if np.isscalar(pan) else float(_cyc(pan, k))
        end = min(ln * float(_cyc(gate, k)), sl if v <= 1 else sl / v); end = None if end >= ln - 1 else end
        out.append(_S(a, b, src + sl if r else src, -v if r else v, g, end, q, dk))
    return out


# ------------------------------------------------------------------------------------------------ repeats and rolls
@_op()
def stutter(c, div=1 / 4, n=None, gains=None, pitch=0, climb=0.0, gate=1.0, rev=False, bounce=0.0, vary=0.0, src=None, thin=0.3):
    if n: div = c.L / int(n)
    return _render(c, _repeats(c, c.even(c.b0, c.b1, div), _grab(c, src), None, gains, pitch, climb, gate, rev, bounce, vary, thin=thin))


def _buzz(c, s0, a, b, P0, P1, nglide, scan, body, lvl):
    """repeats so fast they are a note: grains of the slice at period P0 gliding to exactly P1 samples. Covers [a-xf, b)."""
    n = b - a; out = np.zeros((n + c.xf, 2)); T = [float(-c.xf)]; Ps = []
    while T[-1] < n + 2 * P0:
        u = min(1.0, max(0.0, T[-1]) / max(1, nglide)); P = P0 * (P1 / P0) ** (u * u * (3 - 2 * u)); Ps.append(P); T.append(T[-1] + P)
    ph = np.interp(np.arange(-c.xf, n), T, np.arange(len(T)))
    for k, P in enumerate(Ps):
        f = 0.4 * P; g = 0.4 * Ps[k + 1] if k + 1 < len(Ps) else f; lo = max(-c.xf, int(math.ceil(T[k] - f))); hi = min(n, int(math.floor(T[k + 1])) + 1)
        if hi <= lo: continue
        t = np.arange(lo, hi) - T[k]; w = np.where(t < 0, np.sin(np.clip((t + f) / f, 0, 1) * PI / 2) ** 2, 1.0) * np.cos(np.clip((t - (P - g)) / g, 0, 1) * PI / 2) ** 2
        z = min(1.0, max(0.0, T[k]) / n); out[lo + c.xf:hi + c.xf] += (_read(c.x, s0 + t) * (1 - z) + _read(c.x, s0 + scan * SR / 1000 + t) * z) * w[:, None]
    out -= out.mean(0); r = _rms(out)
    if r > 1e-9: out *= lvl / r
    if body: out = out * math.sqrt(1 - body * body) + (body * 1.41 * lvl * np.sin(2 * PI * ph) * np.clip(np.arange(-c.xf, n) / max(1, nglide), 0, 1))[:, None]
    return out


@_op()
def roll(c, divisions=(1 / 4, 1 / 8, 1 / 16, 1 / 32, 1 / 64), land=None, tone=0.3, glide=0.35, body=0.45, scan=9.0, gains="up", pitch=0, gate=1.0, rev=False, bounce=0.0, level=0.0, bright=6500.0, src=None, thin=0.3):
    s0 = _grab(c, src)
    d1 = divisions[-1]; R = c.L if land is None else max(d1, round(c.L * (1 - tone) / d1) * d1); b = c.b0; st = []
    for k, d in enumerate(divisions):
        left = c.b0 + R - b
        if left < 1e-9: break
        span = left if k == len(divisions) - 1 else min(left, max(d, round(left / 2 / d) * d)); st += c.even(b, b + span, d); b += span
    it = c.i(c.b0 + R) if land is not None else c.i1; segs = _repeats(c, st, s0, gains=gains, pitch=pitch, gate=gate, rev=rev, pan=bounce, upto=it, thin=thin)
    y = _render(c, segs, upto=it)
    if land is None: return y
    P0 = max(64.0, c.i(c.b0 + R) - c.i(c.b0 + R - d1)); lvl = max(_rms(_get(c.x, s0, s0 + n_(0.06))) * 0.6, _rms(y) * 0.8) * db(level)
    z = _buzz(c, s0, it, c.i1, P0, SR / float(hz(_p(land))), int(glide * (c.i1 - it)), scan, body, lvl); w = c.xf
    if bright: z = _svf(np.ascontiguousarray(z), 18000 * (bright / 18000) ** np.linspace(0, 1.6, len(z)).clip(0, 1), 0.7, 0, SR)
    out = np.concatenate([y, z[w:]]); out[len(y) - w:len(y)] = _join(y[len(y) - w:], z[:w]); return out


@_op()
def tuplet(c, n=5, hits=None, gains="accent", pitch=0, climb=0.0, gate=0.95, rev=False, bounce=0.0, src=None, thin=0.3):
    ns = [n] if np.isscalar(n) else list(n); st = []; a = c.clk.t(c.b0); T = c.clk.t(c.b1) - a
    for j, m in enumerate(ns): st += [n_(a + T * (j + k / m) / len(ns)) for k in range(int(m)) if hits is None or hits[k % len(hits)] not in ("-", ".", 0)]
    return _render(c, ([_S(c.i0, st[0], 0, g=0)] if st[0] > c.i0 else []) + _repeats(c, st, _grab(c, src), slice_n=int(T * SR / len(ns) / min(ns)), gains=gains, pitch=pitch, climb=climb, gate=gate, rev=rev, pan=bounce, thin=thin))


@_op()
def beat_repeat(c, every=1 / 2, divs=(1 / 4, 1 / 8, 1 / 8, 1 / 16), prob=0.5, pitch=(0,), gate=1.0, gains="down"):
    segs = []; b = c.b0
    while b < c.b1 - 1e-9:
        e = min(b + every, c.b1); hit = c.rng.random() < prob; d = divs[int(c.rng.integers(len(divs)))]; pp = pitch[int(c.rng.integers(len(pitch)))]; a = c.i(b)
        segs += _repeats(c, c.even(b, e, d), src=a, gains=gains, pitch=pp, gate=gate, upto=c.i(e)) if hit else [_S(a, c.i(e), a)]
        b = e
    return _render(c, segs)


@_op()
def slip_roll(c, divs=(1 / 2, 1 / 4, 1 / 8), bleed=0.3, cut=600.0, gains=None, bounce=0.0):
    segs = []; m = len(divs); edges = [c.b0 + round(c.L * (1 - 0.5 ** k) / divs[k]) * divs[k] if k else c.b0 for k in range(m)] + [c.b1]
    for k in range(m):
        a, e = edges[k], edges[k + 1]
        if e - a > 1e-9: segs += _repeats(c, c.even(a, e, divs[k]), src=c.i(a), gains=gains, pan=bounce, upto=c.i(e))
    y = _render(c, segs)
    if bleed: y = y * (1 - 0.35 * bleed) + bleed * _svf(c.dry(), np.full(len(y), float(cut)), 0.7, 0, SR)
    return y


# ------------------------------------------------------------------------------------------------ slices
def parse_order(order):
    """'0 0 2r - 3 5/2 b1' or a list of the same -> [(index|None, reversed, retrig, deck)]. 5/2 = slice 5 hit twice."""
    out = []
    for q in (order.split() if isinstance(order, str) else order):
        if q is None or q == "-" or q == ".": out.append((None, False, 1, "a")); continue
        if isinstance(q, (int, float, np.integer)): out.append((float(q), False, 1, "a")); continue
        m = re.fullmatch(r"([ab]?)(-?[\d.]+)(r?)(?:/(\d+))?", str(q).lower())
        if not m: raise ValueError(f"glitch: cannot read slice token {q!r}")
        out.append((float(m[2]), bool(m[3]), int(m[4] or 1), m[1] or "a"))
    return out


def _slots(c, order, div, base=None, offset=0.0):
    segs = []; base = c.b0 if base is None else base; m = max(1, int(math.ceil(c.L / div - 1e-6))); toks = parse_order(order)
    for k in range(m):
        idx, r, h, deck = toks[k % len(toks)]; wrap = (k // len(toks)) * len(toks)
        for j in range(h):
            b = c.b0 + (k + j / h) * div; a, e = c.i(b), c.i(min(c.b1, c.b0 + (k + (j + 1) / h) * div))
            if e <= a: continue
            if idx is None: segs.append(_S(a, e, 0, g=0.0)); continue
            sb = base + (idx + wrap) * div + (offset if deck == "b" else 0.0); s, z = c.i(sb), c.i(sb + div / h); segs.append(_S(a, e, z if r else s, -1.0 if r else 1.0, end=z - s if z - s < e - a - 1 else None))
    return segs


@_op()
def reorder(c, order="0 1 0 3", div=1 / 4, source=None): return _render(c, _slots(c, order, div, source))


@_op()
def displace(c, by=3, div=1 / 4):
    m = max(1, int(round(c.L / div))); return _render(c, _slots(c, [(k - by) % m for k in range(m)], div))


@_op()
def juggle(c, order="a0 b0 a1 b1", div=1 / 2, offset=0.5, source=None): return _render(c, _slots(c, order, div, source, offset))


@_op()
def shuffle(c, div=1 / 4, amount=1.0, keep_first=True):
    m = max(1, int(round(c.L / div))); o = np.arange(m); k = [j for j in range(1 if keep_first else 0, m) if c.rng.random() < amount]; o[k] = c.rng.permutation(o[k])
    return _render(c, _slots(c, [int(q) for q in o], div))


def onsets(x, t0=0.0, t1=None, sens=2.2, gap=0.045):
    """sample-accurate attack times (s) in x[t0:t1]: 1 ms peak envelope rising `sens` x above the last 25 ms, refined to the first sample over 20 % of the hit."""
    a = n_(t0); y = np.abs(to_stereo(x)[a:None if t1 is None else n_(t1)]).max(1); h = 48; m = len(y) // h
    if m < 4: return np.zeros(0)
    e = y[:m * h].reshape(m, h).max(1); pre = np.concatenate([np.zeros(25), e]); run = np.lib.stride_tricks.sliding_window_view(pre, 25)[:m].max(1); top = e.max(); out = []; last = -1e9
    for k in np.nonzero((e > sens * run + 0.03 * top))[0]:
        if (k - last) * h / SR < gap: continue
        pk = y[k * h:k * h + 240].max(); j = k * h + int(np.argmax(y[k * h:k * h + 240] > 0.2 * pk)); b = max(0, k * h - 48)
        if y[b:k * h].max(initial=0) > 0.2 * pk: j = b + int(np.argmax(y[b:k * h] > 0.2 * pk))
        out.append((a + j) / SR); last = k
    return np.array(out)


@_op()
def transients(c, order="shuffle", sens=2.0):
    ts = [int(round(t * SR)) for t in onsets(c.x, c.i0 / SR, c.i1 / SR, sens)]; ts = [t for t in ts if c.i0 + 240 < t < c.i1 - 480]; ed = [c.i0] + ts + [c.i1]; m = len(ed) - 1
    if m < 2: return c.dry()
    if order == "shuffle": o = np.concatenate([[0], 1 + c.rng.permutation(m - 1)])
    elif order == "reverse": o = np.arange(m)[::-1]
    elif order == "loud": o = np.argsort([-np.abs(c.x[ed[k]:ed[k] + 1200]).max() for k in range(m)], kind="stable")
    else: o = [int(q) % m for q in order]
    return _render(c, [_S(ed[k], ed[k + 1], ed[int(q)], end=ed[int(q) + 1] - ed[int(q)]) for k, q in enumerate(o[:m])])


def slices(x, grid, div=1 / 4, beat=0.0, beats=None, xf=2.0):
    """cut x into a list of faded arrays, one per div."""
    clk = _Clk(grid); x = to_stereo(x); out = []; b = beat; w = n_(xf / 1000)
    while (beats is None and clk.i(b + div) <= len(x)) or (beats is not None and b < beat + beats - 1e-9):
        y = _get(x, clk.i(b), clk.i(b + div)); y[-w:] *= 1 - _hann2(w); out.append(y.astype(np.float32)); b += div
    return out


# ------------------------------------------------------------------------------------------------ the hand on the record
def _speed_path(speed, n):
    if np.isscalar(speed): return np.full(n, float(speed))
    s = np.asarray(speed, float)
    if s.ndim == 1: return np.interp(np.arange(n), np.linspace(0, n - 1, len(s)), s) if len(s) != n else s
    return np.interp(np.arange(n) / SR, s[:, 0], s[:, 1])


def vari(x, speed, start=0.0, length=None):
    """play x from `start` s at a varying speed. speed: number | [(output second, speed), ...] | one value per output sample."""
    x = to_stereo(x); n = n_(length) if length else (int((len(x) - start * SR) / max(1e-3, abs(speed))) if np.isscalar(speed) else (n_(speed[-1][0]) if np.ndim(speed) == 2 else len(speed)))
    v = _speed_path(speed, n); pos = start * SR + np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)]) if n else np.zeros(0)
    if n and np.isscalar(speed) and speed < 0: pos += len(x) - 1 if start == 0 else 0
    return _read(x, pos).astype(np.float32)


def _needle(v):
    """a cartridge hears velocity: a still record is silent, a fast one a little louder, a very fast one pushed back so rewinds don't shriek."""
    a = np.abs(v); return a * a / (a * a + 0.008) * np.minimum(1.12, 0.45 + 0.6 * a) * np.minimum(1, 2 / np.maximum(a, 1e-3)) ** 0.4


@_op()
def speed(c, pitch=0.0, to=None, sync=True):
    """varispeed bend: semitones `pitch` -> `to` over the window; sync=True makes it end on the right source sample."""
    n = c.n; to = pitch if to is None else to; v = 2 ** (np.linspace(pitch, to, n) / 12); q = np.concatenate([[0], np.cumsum(v)[:-1]]); s = c.i1 - q[-1] - v[-1] if sync else c.i0
    q = s + q; return _read(c.x, np.concatenate([q[0] + np.arange(-c.xf, 0) * v[0], q]))


@_op()
def tape_stop(c, curve=1.0, stop=1.0):
    n = c.n; u = np.arange(n) / (n * stop); v = np.clip(1 - u, 0, 1) ** curve; q = c.i0 + np.concatenate([[0], np.cumsum(v)[:-1]])
    y = _read(c.x, np.concatenate([c.i0 + np.arange(-c.xf, 0.0), q])); return y * np.concatenate([np.ones(c.xf), np.minimum(1, v / 0.12)])[:, None]


@_op()
def tape_start(c, curve=1.0):
    n = c.n; v = ((np.arange(n) + 1) / n) ** curve; q = c.i1 - np.cumsum(v[::-1])[::-1]
    return _read(c.x, np.concatenate([np.full(c.xf, q[0]) + np.arange(-c.xf, 0) * 1e-3, q])) * np.concatenate([np.zeros(c.xf), np.minimum(1, v / 0.12)])[:, None]


@_op()
def spinback(c, throw=5.5, friction=3.2, grab=0.05):
    n = c.n; t = np.arange(n) / SR; T = n / SR; g = np.clip(t / grab, 0, 1); g = g * g * (3 - 2 * g); f = np.exp(-friction * t / T) - math.exp(-friction) * t / T
    v = (1 - g) + g * (-throw * f); q = c.i0 + np.concatenate([[0], np.cumsum(v)[:-1]]); hi = max(c.i0 + 1.0, 2.0); q = np.abs(q) if q.min() > -hi else np.abs((q + hi) % (2 * hi) - hi)
    y = _read(c.x, np.concatenate([c.i0 + np.arange(-c.xf, 0.0), q])); return y * np.concatenate([np.ones(c.xf), np.minimum(1, _needle(v))])[:, None]


@_op()
def backspin(c, back=1.5, snap=0.42):
    n = c.n; u = np.arange(n) / n; a, b = 2.2 * snap / 0.42, 2.2 * (1 - snap) / 0.58; k = u ** a * (1 - u) ** b; k = k / k.max(); amt = c.i(c.b0) - c.i(c.b0 - back)
    q = c.i0 + u * n - amt * k; v = np.gradient(q); y = _read(c.x, np.concatenate([c.i0 + np.arange(-c.xf, 0.0), q])); return y * np.concatenate([np.ones(c.xf), np.minimum(1, _needle(v) * 1.6)])[:, None]


def _rev_verb(tail, n, decay, seed):
    """a swell of n samples that grows out of nothing into the first instant of `tail` (reversed reverb)."""
    rng = np.random.default_rng(seed); t = np.arange(n) / n; ir = rng.normal(0, 1, (n, 2)) * (10 ** (-3 * t / decay) * np.clip(t * 60, 0, 1))[:, None]
    dark = _svf(ir, 9000 * (0.12 ** t), 0.7, 0, SR); y = fftconvolve(tail[::-1], dark, axes=0)[len(tail) - 1:len(tail) + n - 1][::-1]; y = _band(y, 180, None); y *= _hann2(n) ** 0.4
    r = np.abs(y).max(); return y / r if r > 0 else y


@_op()
def reverse(c, pull=0.0, decay=1.0):
    y = _soft_in(_read(c.x, np.arange(c.i1 - 1 + c.xf, c.i0 - 1, -1.0)), c.xf)
    if pull: r = _rev_verb(_get(c.x, c.i1, c.i1 + n_(0.35)), len(y), decay, c.seed); y = y * (1 - 0.4 * pull) + r * pull * max(0.05, np.abs(_get(c.x, c.i1, c.i1 + n_(0.2))).max()) * 0.8
    return y


@_op()
def pull(c, amount=0.7, decay=1.0, duck=0.5):
    y = c.dry(); r = _rev_verb(_get(c.x, c.i1, c.i1 + n_(0.35)), len(y), decay, c.seed); lv = max(0.05, np.abs(_get(c.x, c.i1, c.i1 + n_(0.2))).max())
    return y * (1 - duck * c.u()[:, None]) + r * amount * lv * 0.85


@_op()
def censor(c, tone=None, level=0.25):
    y = _soft_in(_read(c.x, c.i0 - np.arange(-c.xf, c.n, 1.0)), c.xf)
    if tone is not None:
        t = np.arange(-c.xf, c.n) / SR; w = np.minimum(1, np.minimum((np.arange(len(t)) + 1) / 240, np.arange(len(t), 0, -1) / 240)); y = 0.15 * y + (np.sin(2 * PI * float(hz(_p(tone))) * t) * w * level)[:, None]
    return y


@_op()
def catch_up(c, hold=0.5, grain=0.035, ratio=None):
    m = int(c.n * hold); it = c.i0 + m; g = n_(grain); st = list(range(c.i0, it, g)); s = c.i0; y = _render(c, _repeats(c, st, src=s, upto=it), upto=it)
    v = c.n / max(1, c.n - m); q = c.i0 + np.arange(-c.xf, c.n - m) * v; z = _read(c.x, q); w = c.xf
    out = np.concatenate([y, z[w:]]); out[len(y) - w:len(y)] = _join(y[len(y) - w:], z[:w]); return out


# ------------------------------------------------------------------------------------------------ broken machines
def _tick(rng, amt, n=900):
    t = np.arange(n) / SR; y = np.sin(2 * PI * 85 * t * (1 - 3 * t)) * np.exp(-t * 130) * 0.8 + _band(rng.normal(0, 1, (n, 1)), 1500, 7000)[:, 0] * np.exp(-t * 900) * 1.4
    y[:24] *= np.linspace(0, 1, 24); y[-48:] *= np.linspace(1, 0, 48); return (y * amt)[:, None]


@_op()
def skip(c, groove=3 / 4, n=None, tick=0.25):
    m = int(n) if n else max(1, int(math.floor(c.L / groove + 1e-6))); bs = [c.b0 + k * groove for k in range(m) if c.b0 + k * groove < c.b1 - 1e-9]; st = [c.i(b) for b in bs]
    e = c.i(min(c.b1, bs[-1] + groove)); segs = _repeats(c, st, upto=e)
    if e < c.i1: segs.append(_S(e, c.i1, e))
    y = _render(c, segs); lv = np.abs(c.dry()).max()
    for a in st[1:]:
        k = _tick(c.rng, tick * lv * c.rng.uniform(0.7, 1.1)); o = a - c.i0 + c.xf; m = min(len(k), len(y) - o); y[o:o + m] += k[:m]
    return y


@_op()
def cd_skip(c, div=1 / 8, mute=0.35, jump=0.35, thin=0.3):
    segs = []; m = max(1, int(math.ceil(c.L / div - 1e-6))); src = c.i0; left = 0
    for k in range(m):
        a, e = c.i(c.b0 + k * div), c.i(min(c.b1, c.b0 + (k + 1) * div))
        if left == 0: left = int(c.rng.integers(2, 6)); src = c.i(c.b0 + int(c.rng.integers(0, max(1, k + 1))) * div) if c.rng.random() < jump else a
        tg, dk = _thin(e - a, thin) if left > 1 or src != a else (1.0, 0.0); segs.append(_S(a, e, src, g=tg, dark=dk, end=(e - a) * (1 - mute * c.rng.uniform(0.4, 1)) if left > 1 else None)); left -= 1
    return _render(c, segs)


@_op()
def underrun(c, block=0.0107, bad=0.55, run=3):
    B = n_(block); segs = []; a = c.i0; last = a; st = 0
    while a < c.i1:
        if st == 0: st = int(c.rng.integers(1, run + 1)) * (1 if c.rng.random() < bad else -1); last = a
        e = min(c.i1, a + B); segs.append(_S(a, e, a) if st < 0 else _S(a, e, last, g=1.0 if c.rng.random() < 0.72 else 0.0)); st += 1 if st < 0 else -1; a = e
    return _render(c, segs)


@_op()
def gate(c, pattern="x.x.", div=1 / 4, duty=0.55, shape="square", depth=1.0, attack=1.2):
    n = c.n; g = np.zeros(n + c.xf); m = int(math.ceil(c.L / div - 1e-6)); pat = euclid(*pattern) if isinstance(pattern, tuple) else pattern; g[:c.xf] = 1.0 if str(pat[0]) not in ".-0" else 0.0
    for k in range(m):
        q = pat[k % len(pat)]; lv = {"x": 1.0, "X": 1.0, "o": 0.5, "=": 1.0, ".": 0.0, "-": 0.0}.get(q, q) if isinstance(q, str) else float(q)
        if not lv: continue
        a, e = c.i(c.b0 + k * div) - c.i0, min(n, c.i(c.b0 + (k + 1) * div) - c.i0); d = 1.0 if q == "=" else duty; t = np.arange(e - a) / max(1, e - a)
        g[c.xf + a:c.xf + e] = lv * (t < d) * {"square": 1.0, "decay": np.exp(-3.5 * t / d), "ramp": np.clip(t / d, 0, 1) ** 1.5}[shape]
    k = max(3, n_(attack / 1000)) | 1; h = np.hanning(k + 2)[1:-1]; g = np.convolve(np.concatenate([np.full(k, g[0]), g, np.full(k, g[-1])]), h / h.sum(), "same")[k + k // 2:][:len(g)] if k > 3 else g
    return c.dry() * (1 - depth + depth * g[:, None])


def euclid(k, n, rot=0):
    """euclid(5, 16) -> 'x..x..x..x..x...' : k hits spread over n steps."""
    s = "".join("x" if (j * k) % n < k else "." for j in range(n)); return s[rot % n:] + s[:rot % n]


def _path(v, n): return np.full(n, float(v)) if np.isscalar(v) else (v[0] * (v[-1] / v[0]) ** np.linspace(0, 1, n) if len(v) == 2 else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(v)), v))


@_op(tight=True)
def crush(c, bits=5.0, rate=None, mu=0.0):
    y = c.dry(); pk = np.abs(y).max() + 1e-9; z = y / pk; n = len(y)
    if rate is not None: z = _sah(np.ascontiguousarray(z), _path(rate, n), SR)
    if mu: z = np.sign(z) * np.log1p(mu * np.abs(z)) / math.log1p(mu)
    q = 2.0 ** (_path(bits, n) - 1)[:, None]; z = np.round(z * q) / q
    if mu: z = np.sign(z) * ((1 + mu) ** np.abs(z) - 1) / mu
    return z * pk


@_op(tight=True)
def decimate(c, rate=(24000, 2500)): return _sah(np.ascontiguousarray(c.dry()), _path(rate, c.n + c.xf), SR)


@_op()
def dub_out(c, div=3 / 4, send=1.0, feedback=0.66, lp=3200.0, hp=220.0, drive=1.6, wow=0.0012, ping=0.7, spill=0.0, level=0.0, dry=False):
    a = c.i(c.b0 - send); D = c.i(c.b0 + div) - c.i0; end = c.i(c.b1 + spill); n = end - a; inp = c.heard(_get(c.x, a, c.i0)); k = min(n_(0.004), len(inp) // 2); inp[-k:] *= 1 - _hann2(k); inp[:k] *= _hann2(k)
    t = np.arange(n) / SR; Dn = D * (1 + wow * np.sin(2 * PI * 0.7 * t + 1) + 0.4 * wow * np.sin(2 * PI * 4.3 * t)); al = 1 - math.exp(-2 * PI * lp / SR); ah = 1 - math.exp(-2 * PI * hp / SR)
    e = _echo(inp, Dn, float(feedback), al, ah, float(drive), float(ping), n)[c.i0 - a - c.xf:] * db(level) * 1.25
    if dry: e[:c.n + c.xf] += c.dry()
    return e


@_op()
def mute(c): return np.zeros((c.n + c.xf, 2))


# ------------------------------------------------------------------------------------------------ scratching
def _push(m, a=0.45, b=0.85):
    """hand stroke 0 -> 1 in m samples: quick attack, softer landing, zero speed at both ends."""
    u = (np.arange(m) + 0.5) / max(1, m); w = u ** a * (1 - u) ** b; q = np.cumsum(w); return q / q[-1]


def parse_scratch(phrase, default=1 / 2):
    """'chirp:1/4x2 flare2:1/2 -:1/4 orbit*1.3' -> [(name, k, beats, reach multiplier)]"""
    out = []; d = default
    for q in phrase.split():
        m = re.fullmatch(r"([a-z]+|-)(\d*)(?::([\d.]+(?:/[\d.]+)?))?(?:x(\d+))?(?:\*([\d.]+))?", q)
        if not m or (m[1] != "-" and m[1] not in GESTURES): raise ValueError(f"glitch: unknown scratch token {q!r}; gestures: {' '.join(GESTURES)}")
        if m[3]: a, _, b = m[3].partition("/"); d = float(a) / float(b or 1)
        out += [(m[1], int(m[2] or 0), d, float(m[5] or 1.0))] * int(m[4] or 1)
    return out


# gesture -> (strokes [(u0, u1, direction, size)], default clicks). direction 0 = whichever way the record can still go.
GESTURES = {"baby": ([(0, .5, 1, 1), (.5, 1, -1, 1)], 0), "scribble": (None, 4), "tear": (None, 2), "chirp": ([(0, .5, 1, 1), (.5, 1, -1, 1)], 0),
            "flare": ([(0, 1, 0, 1)], 1), "orbit": ([(0, .5, 1, 1), (.5, 1, -1, 1)], 1), "transformer": ([(0, .5, 1, 1), (.5, 1, -1, 1)], 4), "crab": ([(0, 1, 0, 1)], 4),
            "drag": ([(0, 1, 0, .5)], 0), "stab": ([(0, .6, 1, 1), (.6, 1, -1, 1)], 0), "back": ([(0, .35, 1, 1), (.35, 1, -1, 1)], 0), "play": (None, 0), "spin": (None, 0)}


def scratch_curves(phrase, grid=None, beat=0.0, slen=1.0, energy=1.0, seed=0):
    """the gesture language as data: (record position in s, crossfader 0..1), one value per sample."""
    clk = _Clk(grid); rng = np.random.default_rng(seed); toks = parse_scratch(phrase); t0 = clk.i(beat); P = []; F = []; q = 0.0; b = beat; fresh = True
    for name, k, d, mult in toks:
        m = clk.i(b + d) - clk.i(b); b += d; pos = np.full(m, q); fd = np.ones(m); T = m / SR; at = lambda u: int(round(u * m))
        if name == "-": r = _push(m); pos = q * (1 - r); fd[:] = 0; q = 0.0; P.append(pos); F.append(fd); fresh = True; continue
        st, k0 = GESTURES[name]; k = k or k0; hum = rng.uniform(0.94, 1.06); cap = 0.88 * slen; cut = min(0.018, 0.33 * T / (k + 1))
        if name == "play":
            pos = q + np.arange(m) / SR * mult; q = pos[-1]; z = min(m, n_(0.012)); fd[-z:] = 0; pos[-(z // 2):] = 0; q = 0.0; P.append(pos); F.append(fd); continue
        if name == "spin":
            u = np.arange(m) / m; v = -6.5 * mult * (1 - u) ** 1.6; z = max(cap, 0.05); pos = z - np.abs((q + np.cumsum(v) / SR) % (2 * z) - z); fd[at(.97):] = 0; q = 0.0; tn = np.nonzero(np.diff(np.sign(np.gradient(pos))))[0]
            for j in tn: fd[max(0, j - n_(0.005)):j + n_(0.005)] = 0
            P.append(pos); F.append(fd); continue
        if name == "scribble": st = [(j / (2 * k), (j + 1) / (2 * k), 1 if j % 2 == 0 else -1, 0.9) for j in range(2 * k)]
        if name == "tear": st = [(0, .5, 1, 1)] + [(.5 + .5 * j / k, .5 + .5 * (j + .8) / k, -1, 1 / k) for j in range(k)]
        top = 0.0
        for u0, u1, s, size in st:
            a, e = at(u0), at(u1); s = s or (-1 if q > 0.02 else 1); dist = min(cap, max(0.035, (u1 - u0) * T * 1.15 * energy * mult * hum) * size)
            if name == "drag": dist = min(cap, T * 0.42 * mult)
            if name == "tear" and s < 0: dist = top * size
            elif s < 0: dist = q
            dist = min(dist, cap - q) if s > 0 else min(dist, q); pos[a:e] = q + s * dist * _push(e - a); q += s * dist; pos[e:] = q; top = max(top, q)
        if name in ("flare", "orbit"):
            for u0, u1, *_ in st:
                for j in range(1, k + 1): h = at(u0 + (u1 - u0) * j / (k + 1)); fd[max(0, h - n_(cut)):h] = 0
        if name == "chirp": fd[at(.36):at(.64)] = 0
        if name == "stab": fd[at(.5):] = 0
        if name == "back": fd[:at(.35)] = 0
        if name == "transformer":
            for j in range(k): fd[at((j + .55) / k):at((j + 1) / k)] = 0
        if name == "crab":
            for j in range(k): fd[at(.72 * (j + .58) / k):at(.72 * (j + 1) / k)] = 0
        P.append(pos); F.append(fd)
    pos = np.concatenate(P); fd = np.concatenate(F); h = np.hanning(n_(0.0024) + 2)[1:-1]; fd = np.convolve(np.concatenate([np.full(len(h), 0.0 if toks[0][0] in ("-", "back") else 1.0), fd, np.zeros(len(h))]), h / h.sum(), "same")[len(h) + len(h) // 2:][:len(pos)]
    h = np.hanning(n_(0.009))[1:-1]; pos = np.convolve(np.concatenate([np.full(len(h), pos[0]), pos, np.full(len(h), pos[-1])]), h / h.sum(), "same")[len(h):-len(h)]     # a hand has mass: no instant reversals
    v = np.abs(np.gradient(pos)) * SR; w = np.convolve(rng.normal(0, 1, len(pos)), np.hanning(1200) / 24.5, "same"); return pos + 0.00035 * w * v * v / (v * v + 0.4), np.clip(fd, 0, 1)


def _speaks(sample, cue):
    """seconds of `sample` after cue that are still loud enough to scratch on (up to 4 s)."""
    y = np.abs(sample[max(0, int(cue * SR)):int((cue + 4) * SR)]).max(1, initial=0); k = len(y) // 480
    if k < 8: return max(0.06, len(y) / SR)
    e = y[:k * 480].reshape(k, 480).max(1); e = np.convolve(e, np.ones(3) / 3, "same"); on = int(np.argmax(e > 0.25 * e.max())); low = np.nonzero(e[on:] < 0.18 * e.max())[0]; return max(0.09, (on + (low[0] if len(low) else k - on)) / 100)


def _perform(sample, cue, pos, fd, needle, rng):
    q = cue * SR + pos * SR; v = np.gradient(q); y = _read(sample, q) * _needle(v)[:, None]; y = sosfilt(butter(2, 28 / (SR / 2), "high", output="sos"), y, axis=0)
    if needle: ns = sosfilt(butter(1, [900 / (SR / 2), 6500 / (SR / 2)], "band", output="sos"), rng.normal(0, 1, (len(q), 2)), axis=0); y = y + ns * (needle * np.abs(sample).max() * np.minimum(np.abs(v), 4) ** 0.7)[:, None]
    k = min(len(y), 90); y = y * fd[:, None]; y[:k] *= _hann2(k); return y


def scratch(sample, phrase, grid=None, beat=0.0, cue=0.0, energy=1.0, needle=0.006, seed=0):
    """perform a scratch phrase on a sample; returns the audio, first sample = `beat`."""
    sample = to_stereo(sample); pos, fd = scratch_curves(phrase, grid, beat, _speaks(sample, cue), energy, seed)
    y = _perform(sample, cue, pos, fd, needle, np.random.default_rng([seed, 5])); pk = np.abs(y).max(); ref = np.abs(sample).max(); y *= min(1.0, 1.12 * ref / (pk + 1e-9)); z = min(len(y), 96); y[-z:] *= 1 - _hann2(z); return y.astype(np.float32)


@_op()
def scratch_(c, phrase="baby:1/2 chirp:1/2", sample=None, cue=None, energy=1.0, needle=0.005):
    smp = c.x if sample is None else to_stereo(sample); q = ((_grab(c, None) - 240 if cue is None else c.i(cue)) / SR) if sample is None else float(cue or 0.0)
    pos, fd = scratch_curves(phrase, c.clk.g, c.b0, _speaks(smp, q), energy, c.seed); y = np.zeros((c.n + c.xf, 2)); m = min(c.n, len(pos)); s = smp[max(0, int(q * SR)):int((q + 5) * SR)] if sample is None else smp
    c.heard(s[:int((_speaks(s, 0.0 if sample is None else q) + (0.0 if sample is None else q)) * SR) + 1]); y[c.xf:c.xf + m] = _perform(s, 0.0 if sample is None else q, pos[:m], fd[:m], needle, c.rng); return y


# ------------------------------------------------------------------------------------------------ frozen, thawed, blurred
def _pv(x, posf, n, N=4096, nzf=None, relaxf=None, width=0.0, seed=0, noise="auto"):
    """phase vocoder that follows any source path posf(output sample) -> source sample. Peaks keep their phase (identity locking),
    noisy regions get fresh random phase while frozen, so nothing rings; at speed 1 it returns the input itself."""
    hop = N // 4; w = np.sqrt(1.0) * np.hanning(N + 1)[:-1, None]; rng = np.random.default_rng(seed); ks = np.arange(-3, n // hop + 5); t = ks * hop; pos = np.round(np.asarray(posf(t.astype(float)))).astype(np.int64)
    nz = np.zeros(len(ks)) if nzf is None else np.clip(nzf(t.astype(float)), 0, 1); rx = np.zeros(len(ks)) if relaxf is None else np.clip(relaxf(t.astype(float)), 0, 1)
    out = np.zeros((n + 2 * N + 8 * hop, 2)); bins = np.arange(N // 2 + 1); Yr = None; stat = {}; side = np.convolve(rng.normal(0, 1, len(bins)), np.ones(5) / 5, "same") * 1.4
    fr = lambda q: np.fft.rfft(_get(x, q - N // 2, q + N // 2) * w, axis=0)
    for j in range(len(ks)):
        q = pos[j]; X2 = fr(q); r2 = X2[:, 0] + 1j * X2[:, 1]
        if Yr is None: th = np.zeros(len(bins)); Y = X2
        else:
            X1 = fr(q - hop); r1 = X1[:, 0] + 1j * X1[:, 1]; M = np.abs(r2); pk = np.nonzero((M[2:-2] > M[1:-3]) & (M[2:-2] >= M[3:-1]) & (M[2:-2] > M[:-4]) & (M[2:-2] >= M[4:]) & (M[2:-2] > 1e-5 * M.max() + 1e-12))[0] + 2
            if len(pk):
                reg = np.searchsorted((pk[:-1] + pk[1:]) / 2, bins); th = (np.angle(Yr[pk]) - np.angle(r1[pk]))[reg]
                if nz[j] > 0:
                    dv = np.angle(r2 * np.conj(r1) * np.exp(-2j * PI * bins * hop / N)); f = bins + dv * N / (2 * PI * hop); sp = np.maximum(np.maximum(f[pk - 1], f[pk]), f[pk + 1]) - np.minimum(np.minimum(f[pk - 1], f[pk]), f[pk + 1])
                    ton = np.clip((0.75 - sp) / 0.4, 0, 1) if noise == "auto" else np.full(len(pk), 0.0 if noise == "all" else 1.0); ns = (1 - ton)[reg] * nz[j]; th = th + ns * rng.uniform(-PI, PI, len(bins))
                    A = stat.get(q // (2 * hop)); 
                    if A is None: A = stat[q // (2 * hop)] = np.sqrt(np.mean([np.abs(fr(q + o * hop)) ** 2 for o in (-2, -1, 0, 1, 2)], axis=0))
                    mag = np.abs(X2) + 1e-12; X2 = X2 * (1 + ns[:, None] * (np.minimum(2.0 * A / mag, 40) - 1))
            else: th = np.zeros(len(bins))
            if rx[j]: th = (np.mod(th + PI, 2 * PI) - PI) * (1 - rx[j])
            Y = X2 * np.exp(1j * th)[:, None]
        Yr = Y[:, 0] + 1j * Y[:, 1]; Z = Y
        if width: a = width * side * min(1.0, max(0.0, t[j] / (0.4 * SR))) * (1 - rx[j]) * np.clip(bins * SR / N / 300, 0, 1); Z = np.stack([Y[:, 0] * np.exp(1j * a), Y[:, 1] * np.exp(-1j * a)], 1)
        o = t[j] + 3 * hop; out[o:o + N] += np.fft.irfft(Z, N, axis=0) * w
    return out[3 * hop + N // 2:][:n] / 1.5


def _wander(t, drift, seed):
    r = np.random.default_rng([seed, 77]); ph = r.uniform(0, 2 * PI, 4); s = t / SR; return drift * SR * sum(np.sin(2 * PI * f * s + q) - math.sin(q) for f, q in zip((0.13, 0.31, 0.53, 0.89), ph)) / 3


@_op()
def freeze(c, drift=0.02, size=4096, at=None, mode="auto", width=0.25, fade=0.0):
    """mode: auto = tones hold still, noise keeps hissing; tone = all phase-locked; wash = random phase (a pad)."""
    tf = size / 2 if at is None else at * SR / 1000; hop = size // 4; off = -c.xf
    y = _pv(c.x, lambda t: c.i0 + np.where(t + off < tf, t + off, tf + _wander(np.maximum(0, t + off - tf), drift, c.seed)), c.n + c.xf, size, lambda t: (t + off - tf) / (2 * hop), None, width, c.seed, {"auto": "auto", "tone": "none", "wash": "all"}[mode])
    return y * db(np.linspace(0, fade, len(y)))[:, None] if fade else y


def unfreeze(x, t, hold=4.0, melt=3.0, drift=0.02, size=4096, width=0.25, settle=0.4, seed=0):
    """x plays to `t`, freezes for `hold` s, melts back up to speed over `melt` s and plays on. Returns (audio, live_out_s, live_src_s):
    from live_out_s the output is the original recording again, sample for sample, from live_src_s."""
    x = to_stereo(x); N = size; hop = N // 4; i = n_(t); H, M, S = n_(hold), n_(melt), n_(settle); fz = N // 2; tot = fz + H + M + S; wm = lambda u: _wander(np.clip(u - fz, 0, H), drift, seed) * np.clip((H - (u - fz)) / (0.25 * H + 1), 0, 1)
    def posf(u):
        s = np.clip(u - fz - H, 0, M); z = s / max(M, 1); g = M * (z ** 3 - 0.5 * z ** 4); return i + np.minimum(u, fz) + wm(u) + g + np.maximum(0, u - fz - H - M)
    src = i + fz + M // 2 + S
    # make the end exact: the integral of the melt curve is M/2, rounded
    fix = src - (posf(np.array([float(tot)]))[0]); pf = lambda u: posf(u) + fix * np.clip((u - fz - H) / max(1, M), 0, 1)
    y = _pv(x, pf, tot, N, lambda u: np.minimum((u - fz) / (2 * hop), 1) * np.clip(1 - (u - fz - H) / (0.8 * M), 0, 1), lambda u: (u - fz - H - M) / (0.75 * S), width, seed)
    w = 480; a = _get(x, i - w, i); y0 = np.concatenate([_get(x, 0, i), y]); y0[i:i + w] = _join(_get(x, i, i + w), y[:w]); z = _get(x, src, len(x)); y0[-w:] = _join(y0[-w:], _get(x, src - w, src))
    return np.concatenate([y0, z]).astype(np.float32), (i + tot) / SR, src / SR


def thaw(frozen, original, t, melt=2.0, order="low", soft=0.35, size=2048, seed=0, grid=None):
    """two recordings on one timeline: `frozen` until t, `original` from t+melt; in between each frequency thaws at its own moment."""
    a, b = to_stereo(frozen), to_stereo(original); m = max(len(a), len(b)); a, b = _get(a, 0, m), _get(b, 0, m); clk = _Clk(grid); i0, i1 = clk.i(t), min(m, clk.i(t + melt)); hop = size // 4; w = np.hanning(size + 1)[:-1, None]; K = size // 2 + 1; r = np.random.default_rng(seed)
    f = np.log2(np.maximum(np.arange(K) * SR / size, 40) / 40) / 9; tk = {"low": f, "high": 1 - f, "random": np.repeat(r.random(K // 3 + 1), 3)[:K]}[order]; tk = np.clip(tk, 0, 1) * (1 - soft); out = np.zeros((i1 - i0 + 2 * size, 2)); ks = range(0, (i1 - i0) // hop + 5)
    for k in ks:
        s = i0 - size + k * hop; A = np.fft.rfft(_get(a, s, s + size) * w, axis=0); B = np.fft.rfft(_get(b, s, s + size) * w, axis=0); u = (s + size / 2 - i0) / max(1, i1 - i0); g = np.clip((u - tk) / soft, 0, 1); g = (g * g * (3 - 2 * g))[:, None]
        o = k * hop; e = min(size, len(out) - o); out[o:o + e] += (np.fft.irfft(A * np.cos(g * PI / 2) + B * np.sin(g * PI / 2), size, axis=0) * w)[:e]
    y = out[size:size + i1 - i0] / 1.5; z = min(480, len(y) // 3); y[:z] = _join(a[i0:i0 + z], y[:z]); y[-z:] = _join(y[-z:], b[i1 - z:i1]); return np.concatenate([a[:i0], y, b[i1:]]).astype(np.float32)


def grains(x, length, density=35.0, size=0.09, pitches=(0,), spray=0.03, path=None, pan=0.6, rev=0.15, sync=0.0, shape="hann", seed=0):
    """a cloud. path: None = the source from 0 at normal speed | (s0, s1) glide | [(out s, source s), ...]. pitches in semitones (list = chosen per grain)."""
    x = to_stereo(x); n = n_(length); r = np.random.default_rng(seed); out = np.zeros((n + n_(4 * size) + 8, 2)); dens = density if np.ndim(density) else (density, density); szs = size if np.ndim(size) else (size, size); t = 0.0; q = 0
    while t < length:
        u = t / length; d = dens[0] * (dens[-1] / dens[0]) ** u; sz = szs[0] * (szs[-1] / szs[0]) ** u * (1 + 0.3 * r.uniform(-1, 1) * (1 - sync)); sp = t if path is None else (path[0] + (path[1] - path[0]) * u if np.ndim(path) == 1 else float(np.interp(t, *np.array(path, float).T)))
        s = sp + r.uniform(-1, 1) * spray; v = 2 ** (float(pitches[int(r.integers(len(pitches)))]) / 12); m = n_(sz); bk = r.random() < rev; k = np.arange(m); f = t * SR; o = int(f); fr = o + 1 - f
        w = np.sin(PI * (k + 0.5) / m) ** 2 if shape == "hann" else np.minimum(1, k / 96) * np.exp(-4.5 * k / m) * np.minimum(1, (m - k) / 96)
        y = _read(x, s * SR + (v * (m - k) if bk else v * (k + fr))) * w[:, None]; out[o:o + m] += _pan(y, r.uniform(-pan, pan)); q += 1; t += (1 / d) * (1 if sync >= 1 else (sync + (1 - sync) * r.exponential()))
    ov = max(1.0, (dens[0] + dens[-1]) / 2 * (szs[0] + szs[-1]) / 2 * 0.4); return (out[:n] / math.sqrt(ov)).astype(np.float32)


@_op()
def granular(c, density=45.0, size=0.07, pitches=(0,), spray=0.02, path="follow", pan=0.6, rev=0.2, sync=0.0, shape="hann"):
    a = c.i0 / SR; T = (c.n + c.xf) / SR; pt = {"follow": (a, a + T), "hold": (a + 0.03, a + 0.03), "back": (a + T, a)}[path] if isinstance(path, str) else tuple(c.clk.t(c.b0 + q) for q in path)
    r = c.rng; y = np.asarray(grains(c.x[:min(len(c.x), c.i1 + 4 * SR)], T, density, size, pitches, spray, pt, pan, rev, sync, shape, int(r.integers(1 << 30))), float); lo, hi = sorted((n_(min(np.ravel(pt)) if np.ndim(pt) == 1 else a), n_(max(np.ravel(pt)) if np.ndim(pt) == 1 else a)))
    z = c.heard(_get(c.x, lo - n_(0.05), hi + n_(0.15))); k = max(_rms(c.dry()), _rms(z)) / (_rms(y) + 1e-9); return y * min(k, 4.0)


def _stft_op(x, a, b, N, fn):
    """frame-by-frame spectral edit of x[a:b], reading real audio on both sides so the edges carry no splash."""
    hop = N // 4; w = np.hanning(N + 1)[:-1, None]; z = _get(x, a - N, b + 2 * N); out = np.zeros_like(z)
    for k in range((len(z) - N) // hop): o = k * hop; out[o:o + N] += np.fft.irfft(fn(np.fft.rfft(z[o:o + N] * w, axis=0), k), N, axis=0) * w
    return out[N:N + b - a] / 1.5


@_op()
def smear(c, decay=1.4, blur=0.6, size=2048):
    """held reverb of magnitudes: every partial rings on for `decay` s, phases loosened by `blur`."""
    a = min(c.i0, size * 6); r = c.rng; g = 10 ** (-3 * (size / 4) / SR / decay); S = [None]
    def fn(X, k):
        M = np.abs(X); S[0] = M if S[0] is None else np.maximum(M, S[0] * g); ph = r.uniform(-PI, PI, (len(X), 1)) * blur * np.clip(S[0] / (M + 1e-9) - 1, 0, 1); return S[0] * np.exp(1j * (np.angle(X) + ph))
    z = _stft_op(c.x, c.i0 - a - c.xf, c.i1, size, fn)[a:]; return z * min(3.0, _rms(c.dry()) / (_rms(z) + 1e-9))


@_op()
def phase_scramble(c, amount=1.0, size=8192, width=0.3):
    """keeps the colour, forgets the time: transients dissolve into a haze the size of the window."""
    y = c.dry(); r = c.rng; am = _path(amount, len(y) // (size // 4) + 16) if np.ndim(amount) else None
    def fn(X, k):
        a = float(amount) if am is None else am[min(max(0, k - 4), len(am) - 1)]; ph = r.uniform(-PI, PI, (len(X), 1)); return X * np.exp(1j * a * (ph + width * r.uniform(-PI, PI, (len(X), 2)) * [[1, -1]]))
    z = _stft_op(c.x, c.i0 - c.xf, c.i1, size, fn); return z * min(3.0, _rms(y) / (_rms(z) + 1e-9))


# ------------------------------------------------------------------------------------------------ two decks
def _env(pts, clk, n):
    t = np.array([clk.i(q[0]) for q in pts], float); return np.stack([np.interp(np.arange(n), t, [float(q[k]) for q in pts]) for k in range(1, len(pts[0]))])


def freq_swap(a, b, grid, path, f_lo=250.0, f_hi=2500.0):
    """DJ EQ swap. path rows (beat, lo, mid, hi): 0 = deck a, 1 = deck b, straight lines between rows (repeat a beat for a hard swap). Equal power per band."""
    a, b = to_stereo(a), to_stereo(b); n = max(len(a), len(b)); a, b = _get(a, 0, n), _get(b, 0, n); clk = _Clk(grid); pts = []
    for q in path: pts.append((q[0] + 1e-3 if pts and q[0] <= pts[-1][0] else q[0],) + tuple(q[1:]))
    e = np.clip(_env(pts, clk, n), 0, 1); A, B = split3(a, f_lo, f_hi), split3(b, f_lo, f_hi); out = np.zeros((n, 2)); k = np.hanning(98)[1:-1]; k /= k.sum()
    for j in range(3):
        g = np.convolve(np.concatenate([np.full(96, e[j, 0]), e[j], np.full(96, e[j, -1])]), k, "same")[96:96 + n] * PI / 2; out += A[j] * np.cos(g)[:, None] + B[j] * np.sin(g)[:, None]
    return out.astype(np.float32)


def crossfade(a, b, t0, t1, curve="equal", grid=None):
    """a until t0, b from t1. curve: equal | linear | s | cut (hard, at t0) | dip (through silence) | scoop (b arrives late)."""
    a, b = to_stereo(a), to_stereo(b); n = max(len(a), len(b)); a, b = _get(a, 0, n), _get(b, 0, n); clk = _Clk(grid); i0, i1 = clk.i(t0), clk.i(t1)
    if curve == "cut": i1 = i0; i0 = max(0, i0 - 144); curve = "equal"
    u = np.clip((np.arange(n) - i0) / max(1, i1 - i0), 0, 1)
    ga, gb = {"equal": (np.cos(u * PI / 2), np.sin(u * PI / 2)), "linear": (1 - u, u), "s": (np.cos((u * u * (3 - 2 * u)) * PI / 2), np.sin((u * u * (3 - 2 * u)) * PI / 2)), "dip": (np.cos(np.clip(2 * u, 0, 1) * PI / 2) ** 2, np.sin(np.clip(2 * u - 1, 0, 1) * PI / 2) ** 2), "scoop": (np.cos(u * PI / 2) ** 0.5, np.sin(u * PI / 2) ** 3)}[curve]
    return (a * ga[:, None] + b * gb[:, None]).astype(np.float32)


def cuts(a, b, grid, beat, beats, pattern="aabb", div=1 / 4):
    """slam the crossfader in rhythm between two decks: pattern of a, b, + (both) and - (neither), one letter per div, looping."""
    a, b = to_stereo(a), to_stereo(b); n = max(len(a), len(b)); a, b = _get(a, 0, n), _get(b, 0, n); clk = _Clk(grid); g = np.zeros((2, n)); g[0] = 1.0; w = 120
    for k in range(int(round(beats / div))): q = pattern[k % len(pattern)]; i, j = clk.i(beat + k * div), clk.i(beat + (k + 1) * div); g[0, i:j] = q in "a+"; g[1, i:j] = q in "b+"
    h = np.hanning(w + 2)[1:-1]; h /= h.sum(); g = np.stack([np.convolve(np.concatenate([np.full(w, q[0]), q, np.full(w, q[-1])]), h, "same")[w + w // 2:][:n] for q in g]); return (a * g[0][:, None] + b * g[1][:, None]).astype(np.float32)


# ------------------------------------------------------------------------------------------------ resampling and the edit table
def resample(x, chain, n=3, loss=0.25, grid=None):
    """print it, play it back, print it again: runs the chain n times over the whole clip, each pass a little darker and warmer.
    chain rows: (op, params) over everything | (beat, beats, op, params) | a function audio -> audio."""
    y = to_stereo(np.array(x, np.float32)); m = len(y); ref = _rms(y)
    for k in range(int(n)):
        for q in chain:
            if callable(q): y = to_stereo(q(y))
            elif isinstance(q[0], str): y = OPS[q[0]](y, 0.0, m / SR, **{**(q[1] if len(q) > 1 else {}), "seed": k})
            else: y = OPS[q[2]](y, grid, q[0], q[1], **(q[3] if len(q) > 3 else {}))
        y = np.asarray(y, np.float64)[:m]
        if loss: pk = np.abs(y).max() + 1e-9; y = _svf(np.ascontiguousarray(y), np.full(len(y), 16000 * (1 - loss) ** 0.8), 0.7, 0, SR); y = np.tanh(y / pk * (1 + loss)) / math.tanh(1 + loss) * pk
        y = (y * min(2.0, ref / (_rms(y) + 1e-9))).astype(np.float32)
    return y


@_op()
def reprint(c, chain=(("speed", {"pitch": -1}), ("crush", {"bits": 7})), n=3, loss=0.25):
    y = c.dry(); return resample(y, chain, n, loss)


def pick(stems, sel):
    """stem names for a selector: None/'*' = all; 'bass'; 'drums' also takes 'drums-kick', 'drums-hats'...; 'a,b'; '-name' removes."""
    names = list(stems); toks = [q.strip() for q in (sel.split(",") if isinstance(sel, str) else (sel or ["*"]))]; out = [] if any(not q.startswith("-") for q in toks) else list(names)
    for q in toks:
        neg = q.startswith("-") and len(q) > 1; q = q[1:] if neg else q; hit = names if q in ("*", "all") else ([q] if q in stems else [k for k in names if k.startswith(q)])
        if not hit: raise KeyError(f"glitch: no stem {q!r}; have {names}")
        out = [k for k in out if k not in hit] if neg else out + [k for k in hit if k not in out]
    return out


def apply(stems, grid, table):
    """write the edits: rows (beat, len_beats, op[, params[, stems]]), played in order, later rows hear earlier ones. Lengths never change."""
    if not isinstance(stems, dict): return apply({"x": stems}, grid, table)["x"]
    clk = _Clk(grid); out = {}; size = {k: len(v) for k, v in stems.items()}; end = max([clk.i(q[0] + q[1]) for q in table] + [0]); live = set()
    for q in table: live.update(pick(stems, q[4] if len(q) > 4 else None))
    for k, v in stems.items(): out[k] = v if k not in live else np.concatenate([to_stereo(np.array(v, np.float32)), np.zeros((max(0, end - len(v)) + 8, 2), np.float32)])
    for q in table:
        b, d, name = q[:3]; kw = dict(q[3]) if len(q) > 3 and q[3] else {}
        if name not in OPS: raise KeyError(f"glitch: no op {name!r}; have {' '.join(sorted(OPS))}")
        for k in pick(stems, q[4] if len(q) > 4 else None): out[k] = OPS[name](out[k], grid, b, d, _into=True, **kw)
    return {k: (out[k][:size[k]] if k in live else out[k]) for k in stems}


def edit(x, grid, beat, beats, op, **kw): return OPS[op](x, grid, beat, beats, **kw)


# ------------------------------------------------------------------------------------------------ wild
def role(name):
    s = name.lower()
    for r, keys in (("kick", ("kick",)), ("voice", ("vocal", "vox", "voice", "dialog")), ("bass", ("bass", "sub")), ("drums", ("drum", "snare", "hat", "perc", "clave", "clap", "break")), ("lead", ("melody", "sax", "lead", "brass", "horn"))):
        if any(k in s for k in keys): return r
    return "harmony"


def _wild_edit(r, who, ln, lands, seed):
    """one tasteful edit for a stem role: (op, params) as plain data."""
    ch = lambda *a: a[int(r.integers(len(a)))]; land = float(ch(*lands)); short = ln <= 0.5; d = ch(1 / 8, 1 / 8, 1 / 16) if short else ch(1 / 4, 1 / 8, 1 / 8)
    P = {
        "drums": [(3, "stutter", dict(div=d, gains=ch("up", "down", "accent"), bounce=0.5)), (0 if short else 2, "roll", dict(divisions=(1 / 8, 1 / 16, 1 / 32), land=land + 12, tone=0.4, bounce=0.3, level=-2.0, sweep=("lp", 16000, 6000))), (0 if short else 1.4, "tuplet", dict(n=ch(5, 7, 6), climb=ch(0.0, 1.0, -1.0), bounce=0.5)),
                  (1.4, "reorder", dict(order=ch("2 0 1r 0", "0 0 3 1", "2 2/2 0 1", "0 3r 0 2/3"), div=1 / 8 if short else 1 / 4)), (0 if short else 1.2, "displace", dict(by=ch(1, 3))), (1, "reverse", dict()), (1, "crush", dict(bits=3.5, rate=(ch(16000, 24000), 5000))), (0.8, "cd_skip", dict(div=1 / 16 if short else 1 / 8, seed=seed)), (0.8, "stutter", dict(div=1 / 16, climb=ch(1.0, -1.5), gains="down"))],
        "bass": [(3, "stutter", dict(div=ch(1 / 4, 1 / 8), pitch=ch([0, 12], [0, 0, 7], [0, 0, 12, 0]), gate=0.8)), (1.6, "speed", dict(pitch=0, to=ch(-7, -12, 5))), (1.6, "gate", dict(pattern=ch("x.xx", "xx.x", "x.x."), div=1 / 8)), (1, "tape_stop", dict(curve=0.8)), (1.4, "stutter", dict(div=ch(1 / 8, 1 / 16), band=(220, None), gains="up")), (1, "crush", dict(bits=3, band=(400, 6000)))],
        "harmony": [(2.4, "gate", dict(pattern=ch("x.x.xx.x", "x..x..x.", "xx.x"), div=1 / 8, shape=ch("square", "decay"))), (1.8, "stutter", dict(div=d, gains=ch("up", "down"), bounce=0.7)), (1.2, "granular", dict(pitches=ch([0, 12], [0, 7, 12], [0, -12]), density=60, seed=seed)), (0.4 if short else 1.6, "freeze", dict(seed=seed)), (1.3, "reverse", dict(pull=0.5)), (0.8, "tape_stop", dict()), (0.8, "displace", dict(by=1))],
        "voice": [(2.4, "stutter", dict(div=d, gains=ch("accent", "up"), pitch=ch(0, 0, [0, 0, 3, 7]), bounce=0.6)), (0.4 if short else 2.2, "scratch", dict(phrase=ch("baby chirp flare2 flare2", "chirp chirp transformer3 crab4", "orbit1 baby chirp", "flare1 flare1 scribble3 tear2"), seed=seed)), (1.4, "censor", dict()), (1, "granular", dict(pitches=[0, 12], density=70, seed=seed)), (0.5 if short else 1.4, "freeze", dict(seed=seed)), (1, "speed", dict(pitch=0, to=ch(12, 7, -12))), (1, "cd_skip", dict(div=1 / 8, seed=seed))]}
    P["lead"] = P["voice"][:1] + P["voice"][2:] + P["harmony"][:1]; P["kick"] = [q for q in P["drums"] if q[1] in ("stutter", "displace")]
    L = P[who]; w = np.array([q[0] for q in L], float); q = L[int(r.choice(len(L), p=w / w.sum()))]; kw = dict(q[2])
    if q[1] == "scratch": k = len(kw["phrase"].split()); kw["phrase"] = " ".join(f"{t}:{ln / k:g}" for t in kw["phrase"].split())
    return q[1], kw


def wild(stems, grid, beat, len_beats, density=0.6, seed=0, keep=("drums-kick",), lands=("G3", "D3", "F3"), fills=True, bar=4):
    """a dense edit passage, phrased A A' B fill, that always gives the bar line back. Returns (stems, table); apply(stems, grid, table) replays it exactly."""
    r = np.random.default_rng([seed, 4242]); held = set(q for k in keep for q in (pick(stems, k) if any(n == k or n.startswith(k) for n in stems) else [])); act = [k for k in stems if k not in held and _rms(stems[k][::7]) > 1e-5]; dr = [k for k in act if role(k) == "drums"]; act = ([",".join(dr)] if dr else []) + [k for k in act if k not in dr]     # the kit is edited as one player
    if not act or len_beats <= 0: return dict(stems), []
    snd = {k: (stems[k] if k in stems else sum(to_stereo(stems[q]).astype(np.float32) for q in k.split(","))) for k in act}; lands = [_p(q) for q in lands]; table = []; nb = int(math.ceil(len_beats / bar - 1e-9)); S = int(bar * 4); motifs = {}
    base = np.array([(0.12 if k == 0 else 0.45 if k % 8 == 4 else 0.6 if k % 4 == 0 else 1.0 if k % 2 == 0 else 0.7) for k in range(S)])
    clk = _Clk(grid); lev = {k: np.array([_rms(_get(snd[k], clk.i(beat + q / 4), clk.i(beat + q / 4 + 0.125))) for q in range(int(math.ceil(len_beats * 4)))]) for k in act}; loud = {k: v > (0.06 if role(k) == "drums" else 0.25) * (v.max(initial=0) + 1e-9) for k, v in lev.items()}
    def cue(k):                                                                      # where this stem speaks loudest: what the hand grabs
        ts = onsets(snd[k], clk.t(beat), clk.t(beat + min(len_beats, 16))); return None if not len(ts) else max(ts, key=lambda t: _rms(_get(snd[k], n_(t), n_(t + 0.25))) * (1 + 0.1 * r.random()))
    def b_of(t): lo, hi = beat - 8.0, beat + len_beats + 8.0; return round(float(np.interp(t, [clk.t(q) for q in np.arange(lo, hi, 1 / 8)], np.arange(lo, hi, 1 / 8))), 4)
    cues = {k: cue(k) for k in act if role(k) in ("voice", "lead")}; cues = {k: b_of(v) for k, v in cues.items() if v is not None}
    def one(k, s, ln):
        op, kw = _wild_edit(r, role(k), ln, lands, int(r.integers(1000)))
        if not held and role(k) == "drums" and "band" not in kw: kw["band"] = (180, None)           # no kick stem to lean on: the drum lows keep time
        if op == "scratch" and k in cues: kw["cue"] = cues[k]
        return (s / 4, ln, op, kw, k)
    def speaks(k, s): return bool(np.mean([loud[k][q] for q in range(s, len(loud[k]), S)] or [0]) >= 0.5)
    def motif(lim):
        rows = []; busy = {k: np.zeros(S, bool) for k in act}; load = np.zeros(S, int); want = int(round(3 + 11 * density)); tries = 0; pw = np.array([{"drums": 1.5, "bass": 0.7}.get(role(k), 1.0) * r.uniform(0.7, 1.3) for k in act])
        while len(rows) < want and tries < 400:
            tries += 1; k = act[int(r.choice(len(act), p=pw / pw.sum()))]; s = int(r.choice(S, p=base / base.sum())); ln = float(r.choice([0.25, 0.5, 0.75, 1.0, 1.5], p=[0.1, 0.34, 0.2, 0.26, 0.1])); e = s + int(round(ln * 4))
            if e > lim or busy[k][max(0, s - 1):e].any() or (load[s:e] >= 2).any(): continue
            if not speaks(k, s) and not (role(k) in ("voice", "lead") and r.random() < 0.3): continue
            busy[k][s:e] = True; load[s:e] += 1; q = one(k, s, ln)
            if not speaks(k, s) and q[2] != "scratch":
                if k not in cues: continue
                q = (s / 4, max(ln, 0.5), "scratch", dict(phrase=f"baby:{max(ln, 0.5) / 2:g} chirp", cue=cues[k]), k)
            rows.append(q)
        return sorted(rows, key=lambda q: q[0])
    for j in range(nb):
        b = beat + j * bar; room = min(bar, len_beats - j * bar); last = j == nb - 1; kind = "F" if fills and (j % 4 == 3 or last) and room >= bar - 1e-9 and (nb > 1 or density > 0.3) else "AaB"[min(j % 4, 2)]; name = "B" if kind == "B" else "A"
        if name not in motifs: motifs[name] = motif(S)
        rows = list(motifs[name])
        if kind == "a": rows = [one(q[4], int(round(q[0] * 4)), q[1]) if r.random() < 0.35 else q for q in rows]
        fl = 0 if kind != "F" else (2.0 if density > 0.45 else 1.0)
        for q in rows:
            if q[0] + q[1] <= room - fl + 1e-9: table.append((b + q[0],) + tuple(q[1:]))
        if fl:
            s = b + bar - fl; f = int(r.integers(4)); ln = float(r.choice(lands)); by = {k: role(k) for k in act}
            for k in act:
                w = by[k]
                lows = {} if held else {"band": (180, None)}
                if w in ("drums", "kick"): table.append((s, fl, "roll", dict(divisions=(1 / 4, 1 / 8, 1 / 16, 1 / 32), land=ln + 12, bounce=0.4, level=-2.0, sweep=("lp", 15000, 4500), **lows), k) if f != 2 else (s, fl, "tuplet", dict(n=[5, 7], climb=0.7, gains="up", bounce=0.4, **lows), k))
                elif w == "bass": table.append((s + fl / 2, fl / 2, "tape_stop" if f in (0, 2) else "mute", {}, k))
                elif w == "harmony": table.append((s, fl, "freeze", dict(sweep=("hp", 60, 1800), seed=seed), k) if f in (0, 1) else (s, fl, "dub_out", dict(div=3 / 4), k) if f == 3 else (s + fl / 2, fl / 2, "spinback", {}, k))
                else: table.append((s, fl, "scratch", dict(phrase=" ".join(f"{t}:{fl / 4:g}" for t in ("chirp", "flare2", "flare2", "crab4")), seed=seed, **({"cue": cues[k]} if k in cues else {})), k) if f in (1, 2) or not loud[k][int((s - beat) * 4)] else (s, fl, "stutter", dict(div=1 / 8, gains="up", climb=0.5, sweep=("hp", 80, 2500), bounce=0.6), k))
    return apply(stems, grid, table), table


# ------------------------------------------------------------------------------------------------ self-test material
def _saw(f, n, ph=0.0):
    dt = np.broadcast_to(np.asarray(f, float) / SR, (n,)); p = (ph + np.cumsum(dt)) % 1.0; y = 2 * p - 1; a = p < dt; b = p > 1 - dt; t = p[a] / dt[a]; y[a] -= t + t - t * t - 1; t = (p[b] - 1) / dt[b]; y[b] -= t * t + t + t + 1; return y


def _loop(g, bars=6, seed=3):
    """a small G-mixolydian funk-house loop as six stems, so the edits have something real to bite on."""
    from .core import RIFF, CLAVE
    r = np.random.default_rng(seed); N = n_(g.sec(bars * 4) + 2.2); T = {k: np.zeros((N, 2), np.float32) for k in ("drums-kick", "drums-snare", "drums-hats", "bass", "harmony", "vocals")}
    def put(k, y, b, a=1.0, pan=0.0): T[k] = place(T[k], (y if y.ndim == 2 else y[:, None].repeat(2, 1)).astype(np.float32), g.sec(b), a, pan)[:N]
    def kick():
        n = n_(0.34); t = np.arange(n) / SR; f = 50 + 118 * np.exp(-t * 42) + 420 * np.exp(-t * 330); y = np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-t * 8.5); y += _band(r.normal(0, 1, (n, 1)), 1800, 9000)[:, 0] * np.exp(-t * 420) * 0.5; y = np.tanh(y * 1.9) * 0.8; y[-600:] *= np.linspace(1, 0, 600); return y
    def snare(v):
        n = n_(0.3); t = np.arange(n) / SR; b = np.sin(2 * PI * (187 * t + 6 * (1 - np.exp(-t * 60)))) * np.exp(-t * 24) + 0.6 * np.sin(2 * PI * 331 * t) * np.exp(-t * 32); s = _band(r.normal(0, 1, (n, 2)), 900 + 500 * v, 11500) * (np.exp(-t * (26 - 10 * v)) + 0.3 * np.exp(-t * 11))[:, None]; y = np.tanh((b[:, None] * 0.7 + s * 0.62) * (0.7 + v)) * 0.62; y[:20] *= np.linspace(0, 1, 20)[:, None]; y[-900:] *= np.linspace(1, 0, 900)[:, None]; return y * v
    mets = [r.uniform(0.96, 1.04, 6) * np.array([2.0, 3.0, 4.16, 5.43, 6.79, 8.21]) * 610 for _ in range(4)]
    def hat(v, op, j):
        n = n_(0.24 if op else 0.05 + 0.03 * v); t = np.arange(n) / SR; y = sum(np.sign(np.sin(2 * PI * f * t + k)) for k, f in enumerate(mets[j % 4])) / 6 * 0.5 + r.normal(0, 1, n) * 0.55; y = _band(y[:, None], 6500 + 900 * (1 - v), 15500)[:, 0] * np.exp(-t * (13 if op else 62 - 20 * v)); y[:14] *= np.linspace(0, 1, 14); y[-200:] *= np.linspace(1, 0, 200); return y * v
    def bass(m, d, v, art):
        n = n_(d + 0.03); t = np.arange(n) / SR; gl = art.get("slide_from", 0) * np.exp(-t * 28); vb = art.get("vib", 0) * np.sin(2 * PI * 5.6 * t) * np.clip((t - 0.09) * 9, 0, 1); f = hz(m + gl + vb); s = 0.62 * _saw(f, n) + 0.38 * _saw(f * 1.004, n, 0.3); sub = np.sin(2 * PI * np.cumsum(f) / SR); gr = art.get("growl", 0)
        fc = 160 + v * 2600 * np.exp(-t * (9 if gr == 0 else 2.2)) * (1 + gr * 0.7 * np.sin(2 * PI * 5.6 * t)) + f * 2; y = _svf(np.stack([s, s], 1), fc, 1.7 + gr, 0, SR)[:, 0] * 0.55 + sub * 0.5
        if art.get("tech") == "pop": y += _band(r.normal(0, 1, (n, 1)), 2000, 8000)[:, 0] * np.exp(-t * 260) * 0.4
        if art.get("tech") == "ghost": y = y * np.exp(-t * 60) * 0.7
        y = np.tanh(y * 1.5) * 0.62 * v; k = min(n // 2, 1400); y[:60] *= np.linspace(0, 1, 60); y[-k:] *= np.linspace(1, 0, k) ** 1.5; return y
    def stab(ms, d, v):
        n = n_(d + 0.22); t = np.arange(n) / SR; o = np.zeros((n, 2))
        for k, m in enumerate(ms):
            f = float(hz(m)); a = np.exp(-t * 3.4) * (0.9 if k else 0.7); md = np.sin(2 * PI * f * 1.0005 * t) * (1.5 * v * np.exp(-t * 8)) + np.sin(2 * PI * f * 14 * t) * 0.10 * v * np.exp(-t * 38); y = np.sin(2 * PI * f * t + md) * a + 0.22 * (_saw(f * 1.003, n, 0.1 * k) + _saw(f * 0.997, n, 0.37 * k)) * np.exp(-t * 7); pn = (k / (len(ms) - 1) - 0.5) * 0.9; o += y[:, None] * [[1 - pn, 1 + pn]]
        o = _svf(o, 900 + 6200 * v * np.exp(-t * 6), 0.8, 0, SR); rel = np.clip((d + 0.2 - t) / 0.2, 0, 1) ** 1.6; o *= rel[:, None]; o[:50] *= np.linspace(0, 1, 50)[:, None]; return np.tanh(o * 0.42) * 0.7 * v
    def shout(m, d, vows, v):
        n = n_(d); t = np.arange(n) / SR; f = hz(m + 0.9 * np.exp(-t * 22) * -1 - 1.6 * np.clip(t / d - 0.72, 0, 1) * 3 + 0.18 * np.sin(2 * PI * 5.3 * t) * np.clip(t * 5 - 0.6, 0, 1)); s = _saw(f, n) + 0.12 * r.normal(0, 1, n); s = np.stack([s, _saw(f * 1.006, n, 0.4) + 0.12 * r.normal(0, 1, n)], 1); o = np.zeros((n, 2)); u = np.linspace(0, 1, n)
        for j, (bw, am) in enumerate(((8, 1.0), (11, 0.75), (14, 0.42), (15, 0.25))): o += _svf(s, np.interp(u, np.linspace(0, 1, len(vows)), [q[j] for q in vows]), bw, 2, SR) * am * 1.5
        o = o + _band(r.normal(0, 1, (n, 2)), 2500, 9000) * np.exp(-t * 70)[:, None] * 0.5; e = np.clip(t / 0.012, 0, 1) * np.clip((d - t) / 0.09, 0, 1); return np.tanh(o * e[:, None] * 0.9) * 0.6 * v
    AH, EH, OH, OO = (760, 1240, 2600, 3500), (560, 1850, 2600, 3600), (480, 860, 2500, 3400), (330, 760, 2350, 3300)
    kv = [1, .93, .97, .94]
    for b in range(bars * 4 + 1): put("drums-kick", kick(), b, 0.86 * kv[b % 4])
    put("harmony", stab([_p(z) for z in "G3 B3 E4 F4 A4".split()], 0.3, 0.95), 4 * bars, 0.7); put("bass", bass(31, 0.5, 1.0, {}), 4 * bars, 0.72); put("drums-hats", hat(0.8, True, 1), 4 * bars, 0.42, 0.28)
    for b in range(bars):
        for q, v in ((1, .95), (3, 1.0), (1.75, .22), (2.25, .3), (3.75, .26 if b % 2 else .4)): put("drums-snare", snare(v), 4 * b + q, 0.8, 0.05)
        for s in range(16): op = s % 4 == 2 and s != 14; put("drums-hats", hat((.72 if s % 4 == 2 else .5 if s % 4 == 0 else .33) * r.uniform(.88, 1.06), op, int(r.integers(4))), 4 * b + s / 4, 0.42, 0.28)
        for q in ((0.5, 1.5, 2.75) if b % 2 == 0 else (0.5, 1.75, 2.5, 3.5)): put("harmony", stab([_p(z) for z in ("F3 A3 B3 E4 G4" if b % 2 == 0 else "Bb3 D4 E4 G4 A4" if q < 2.5 else "F3 A3 C4 E4 G4").split()], 0.16 if q != 2.75 else 0.3, r.uniform(.74, .95)), 4 * b + q, 0.62)
    for k in range(bars // 2):
        for b, d, pp, v, art in RIFF: put("bass", bass(_p(pp), g.sec(8 * k + b + d) - g.sec(8 * k + b), v, art), 8 * k + b, 0.72)
        for b, m, d, vw, v in ((3.5, "G3", .3, (EH, AH, AH), .9), (4, "Bb3", .42, (OH, AH, EH), 1.0), (7, "D4", .2, (AH, AH), .85), (7.5, "C4", .24, (OO, OH), .8)): put("vocals", shout(_p(m), d, vw, v), 8 * k + b, 0.62, -0.08)
    return T


for _a, _b in {"beat_juggle": "juggle", "displacement": "displace", "transformer": "gate", "transform": "gate", "freeze_frame": "catch_up", "buffer_underrun": "underrun", "record_skip": "skip", "bitcrush": "crush", "echo_out": "dub_out", "spectral_smear": "smear", "sample_rate": "decimate", "transient_shuffle": "transients"}.items(): OPS[_a] = OPS[_b]
beat_juggle, displacement, transformer, freeze_frame, buffer_underrun, spectral_smear = juggle, displace, gate, catch_up, underrun, smear
scratch_in = scratch_                    # the in-place op; table name "scratch"
slice = slices                           # the builtin is never used in this module; __all__ leaves this name out


def band_stutter(x, grid, beat, beats, lo=5000, hi=None, **kw):
    """only one band stutters, the rest keeps time."""
    return stutter(x, grid, beat, beats, band=(lo, hi), **kw)


__all__ = [k for k, v in list(globals().items()) if not k.startswith("_") and k != "slice" and getattr(v, "__module__", None) == __name__ and callable(v)] + ["OPS", "GESTURES", "SHOWPIECE"]

SHOWPIECE = [   # six bars at 120, swing .54, over _loop(); the kick is never touched
    # bar 1: say hello, politely
    (0.5, 0.5, "stutter", {"div": 1 / 8, "gains": "down", "bounce": 0.7}, "harmony"),
    (1.75, 0.25, "stutter", {"div": 1 / 16, "gains": "up"}, "drums-snare"),
    (2, 0.5, "stutter", {"div": 1 / 8, "band": (7000, None), "bounce": 0.8}, "drums-hats"),
    (2.75, 0.25, "reverse", {"pull": 0.5}, "harmony"),
    (3, 1, "gate", {"pattern": "xx.xx.xx", "div": 1 / 8, "duty": 0.8}, "bass"),
    (3.5, 0.5, "stutter", {"div": 1 / 8, "pitch": [0, 0, 3, 7], "bounce": 0.4}, "vocals"),
    # bar 2: the hand arrives
    (4, 2, "scratch", {"phrase": "baby:1/2 chirp:1/4x2 flare2:1/4x2 crab4:1/4 -:1/4", "cue": 4}, "vocals"),
    (4.5, 0.5, "stutter", {"div": 1 / 8, "gains": "accent", "climb": 1}, "harmony"),
    (5, 0.5, "reorder", {"order": "0 0 1r 0", "div": 1 / 8}, "drums-snare"),
    (5.75, 0.5, "stutter", {"div": 1 / 8, "pitch": [0, 12], "gate": 0.8}, "bass"),
    (6, 1, "displace", {"by": 1}, "drums-hats"),
    (6.5, 0.5, "tape_stop", {}, "harmony"),
    (7, 1, "roll", {"divisions": (1 / 8, 1 / 16, 1 / 32), "land": "G4", "tone": 0.45, "bounce": 0.3}, "drums-snare"),
    (7, 0.75, "stutter", {"div": 1 / 4, "rev": "alt"}, "vocals"),
    (7.5, 0.5, "mute", {}, "bass,harmony"),
    # bar 3: only parts of things break
    (8.5, 0.75, "stutter", {"div": 1 / 8, "band": (2500, None), "gains": "up", "bounce": 1}, "harmony"),
    (9, 0.5, "cd_skip", {"div": 1 / 16, "seed": 4}, "drums-snare"),
    (9.5, 1, "gate", {"pattern": "x..x..x.", "div": 1 / 8, "shape": "decay"}, "harmony"),
    (9.75, 0.25, "stutter", {"div": 1 / 16, "gains": "down"}, "drums-hats"),
    (10.5, 0.5, "crush", {"bits": 3, "rate": (16000, 3000), "band": (300, 9000)}, "bass"),
    (10.75, 1.25, "freeze", {"sweep": ("hp", 60, 900)}, "harmony"),
    (11, 1, "tuplet", {"n": 5, "climb": 1.5, "bounce": 0.6}, "drums-snare"),
    (11, 0.75, "speed", {"pitch": 0, "to": -5}, "bass"),
    (11.5, 0.5, "stutter", {"div": 1 / 16, "gains": "up", "sweep": ("hp", 100, 1500)}, "vocals"),
    # bar 4: two decks and a hole
    (12, 0.5, "skip", {"groove": 3 / 16, "tick": 0.2}, "bass"),
    (12, 1, "scratch", {"phrase": "orbit1:1/2 transformer3:1/4 flare1:1/4", "cue": 12}, "vocals"),
    (12.5, 1, "juggle", {"order": "a0 b0 a1 b0", "div": 1 / 4, "offset": 0.5}, "drums-hats,harmony"),
    (13.75, 0.25, "stutter", {"div": 1 / 16, "gains": "accent"}, "drums-snare"),
    (14, 2, "dub_out", {"div": 3 / 8, "feedback": 0.72, "send": 0.5}, "harmony"),
    (14, 1.5, "slip_roll", {"divs": (1 / 2, 1 / 4, 1 / 8), "bounce": 0.5}, "drums-snare,drums-hats"),
    (14.5, 1, "tape_stop", {"curve": 0.7}, "bass"),
    (15, 0.75, "scratch", {"phrase": "chirp:1/4 flare2:1/4 crab4:1/4", "cue": 12}, "vocals"),
    (15.5, 0.5, "mute", {}, "drums-snare,drums-hats,bass"),
    # bar 5: everybody at once, taking turns
    (16.5, 0.25, "stutter", {"div": 1 / 16, "gains": "up"}, "harmony"),
    (16.75, 0.25, "stutter", {"div": 1 / 8, "rev": "alt"}, "drums-hats"),
    (17, 0.5, "beat_repeat", {"every": 1 / 4, "divs": (1 / 8, 1 / 16), "prob": 0.9, "seed": 2}, "drums-snare"),
    (17.25, 0.25, "speed", {"pitch": 12, "to": 0}, "harmony"),
    (17.5, 0.5, "stutter", {"div": 1 / 8, "pitch": [0, 12, 0, 7]}, "bass"),
    (17.75, 0.5, "granular", {"pitches": [0, 12], "density": 90, "size": 0.045}, "harmony"),
    (18, 0.5, "reorder", {"order": "1 0 0 1r", "div": 1 / 8}, "drums-hats"),
    (18.5, 0.5, "underrun", {"seed": 5}, "harmony"),
    (18.75, 0.25, "crush", {"bits": 2.5, "rate": 6000, "band": (500, None)}, "bass"),
    (19, 1, "tuplet", {"n": 7, "climb": 0.8, "gains": "up", "bounce": 0.5}, "drums-snare"),
    (19, 1, "gate", {"pattern": (5, 8), "div": 1 / 8}, "bass"),
    (19.5, 0.5, "scratch", {"phrase": "flare2:1/8x2 crab4:1/4", "cue": 20}, "vocals"),
    # bar 6: thank you, good night
    (20, 0.75, "scratch", {"phrase": "tear2:1/2 stab:1/4", "cue": 20}, "vocals"),
    (20.5, 0.5, "catch_up", {"hold": 0.5}, "harmony"),
    (21.5, 0.5, "backspin", {"back": 1}, "bass"),
    (21.75, 0.75, "reverse", {"pull": 0.7}, "harmony"),
    (21, 0.5, "transients", {"order": "shuffle", "seed": 3}, "drums-hats"),
    (22, 2, "roll", {"divisions": (1 / 4, 1 / 8, 1 / 16, 1 / 32, 1 / 64), "land": "G4", "tone": 0.35, "bounce": 0.4}, "drums-snare"),
    (22.5, 1.5, "freeze", {"sweep": ("hp", 60, 2400), "gain": -2}, "harmony"),
    (23, 1, "spinback", {}, "bass"),
    (23, 0.5, "stutter", {"div": 1 / 8, "gains": "up", "climb": 2}, "vocals"),
    (23.5, 0.5, "mute", {}, "drums-hats"),
    (24, 4, "freeze", {"fade": -40, "sweep": ("lp", 12000, 500)}, "harmony"),
]


# ------------------------------------------------------------------------------------------------ self-test
def _selftest(part="all"):
    """part 1 = the ops one by one, part 2 = pitch, freeze, decks, scratches, showpiece (writes the demos); all = both."""
    import os, time, parselmouth
    from .core import midi
    t00 = time.time(); out = os.path.join(WORK, "out", "demo", "glitch"); os.makedirs(out, exist_ok=True); say = lambda *a: print(f"[{time.time() - t00:5.1f}s]", *a, flush=True)
    doc = __doc__.split("\n"); assert len(doc) <= 120, len(doc); miss = [k for k in OPS if k not in __doc__]; assert not miss, miss
    hp = butter(6, 5000 / (SR / 2), "high", output="sos"); t = np.arange(6 * SR) / SR; ramp = np.minimum(1, t * 20)
    def hiss(y, ref): e = np.convolve((sosfilt(hp, y.astype(float), axis=0) ** 2).mean(1), np.ones(96) / 96, "same")[n_(0.6):]; return 10 * math.log10(e.max() + 1e-20) - 20 * math.log10(_rms(ref))
    g = Grid(120, swing=0.54); sine = to_stereo((0.6 * np.sin(2 * PI * 50 * t) * ramp).astype(np.float32)); pad = to_stereo((sum(np.sin(2 * PI * f * t + k) for k, f in enumerate((98, 196, 246.9, 293.7, 392))) * 0.13 * ramp).astype(np.float32))
    if part in ("1", "all"):
        # 1. every op: window, NaN, level, clicks (loudest 2 ms above 5 kHz, re signal; a hard splice reads about -20 dB, a 1 % step -63)
        opt = {"roll": {"land": "G3"}, "speed": {"to": -3}, "scratch": {"needle": 0, "cue": 4.25}}; noisy = {"crush", "decimate", "skip", "reprint", "pull"}; own = {"spinback": -35, "scratch": -40}; worst = -200; told = {}
        for op in dict.fromkeys(OPS.values()):
            k = op.__name__.rstrip("_"); r = []
            for x in (sine, pad):
                y = op(x, g, 4.25, 2.5, **opt.get(k, {})); a, b = n_(g.sec(4.25)) - 480, n_(g.sec(6.75)); assert np.isfinite(y).all() and len(y) == len(x) and np.array_equal(y[:a], x[:a]) and np.array_equal(y[b:], x[b:]), k
                assert np.abs(y).max() <= 1.13 * np.abs(x).max(), k; r.append(hiss(y, x))
            if k in noisy or k in own: told[k] = round(max(r)); assert k in noisy or max(r) < own[k], (k, r)
            else: worst = max(worst, *r); assert max(r) < -50, (k, r)
            for b, d in ((0, 1.5), (11.5, 3)): z = op(pad, g, b, d, **opt.get(k, {})); assert np.isfinite(z).all() and len(z) == max(len(pad), n_(g.sec(b + d))), k
        say(f"{len(dict.fromkeys(OPS.values()))} ops: windows bit-exact, levels held, worst splice {worst:.0f} dB; read apart (noise or fast rewinds are their job): {told}")
        q = np.zeros((20 * SR, 2), np.float32); q[2 * SR:n_(2.4)] = pad[2 * SR:n_(2.4)]; slow = Grid(74); w0 = slow.sec(2.5); q2 = np.zeros_like(q); q2[n_(w0):n_(w0 + 0.3)] = pad[2 * SR:n_(2.3)]
        for y, a, b in ((scratch_(q, g, 24, 1, cue=4), 12, 12.5), (scratch_(q, g, 24, 1, sample=pad[SR:2 * SR]), 12, 12.5), (stutter(q2, slow, 5.5, 1, div=1 / 4), slow.sec(5.5), slow.sec(6.5)), (granular(q, g, 24, 2, path=(-20, -19.4)), 12, 13), (reorder(q, g, 24, 1, source=4), 12, 12.5)): lv = _rms(y[n_(a):n_(b)]) / _rms(pad); assert 0.15 < lv < 2, lv
        say("edits in a silent stretch are heard")
        z = pad[:3 * SR]; ex = [stutter(z, 1.5, div=.06, n=8), stutter(z, g, 2, 1, div=1 / 8, pitch=[0, 0, 3, 7], gate=.7, rev="alt", bounce=.5, vary=1, src=1), tuplet(z, g, 3, 1, n=7, climb=1, hits="x.xx"), freeze(z, 1.0, 4.0, drift=.03, mode="tone"), freeze(z, g, 2, 2, mode="wash", fade=-20, at=80), roll(z, g, 1, 3), edit(z, g, 1, 1, "speed", pitch=12, to=0, sync=False), band_stutter(z, g, 1, 1), mute(z, g, 1, .5, mix=.5, pan=-.5, xf=5), reverse(z, 1, .5, sweep=("bp", 200, 4000, 2)), gate(z, g, 0, 4, pattern=(5, 8), shape="ramp", depth=.7), crush(z, g, 1, 2, bits=(8, 2), rate=(20000, 4000), mu=50), phase_scramble(z, g, 1, 2, amount=(.01, 1)), dub_out(z, g, 1, 1, spill=2, dry=True), scratch_(z, g, 1, 2, phrase="play:1/2 tear3:1*1.4 spin:1/2"), tape_stop(z, g, 1, 1, curve=.5, stop=.6), censor(z, g, 1, .5, tone="D6"), granular(z, g, 1, 1, path="back"), granular(z, g, 1, 1, path="hold", shape="perc", sync=1)]
        ex += [transients(q2, slow, 2, 3, order=o) for o in ("shuffle", "reverse", "loud", [0, 0])] + [crossfade(z, z[::-1], 1, 2, cv) for cv in ("equal", "linear", "s", "cut", "dip", "scoop")] + [thaw(z, z[::-1], .5, 1, o) for o in ("low", "high", "random")] + [vari(z, [(0, 1), (1, 1), (2, 0)]), vari(z, -1.0), apply(z, g, [(1, 1, "echo_out"), (2, .5, "bitcrush", {}, None)])]
        for y in ex: assert np.isfinite(y).all() and len(y) >= SR and 0 < np.abs(y).max() < 1.3
        say(f"{len(ex)} documented variants run")
        # 2. rhythm: clicks on a straight, a swung and a ramping grid
        big = 0.0
        for g2 in (Grid(120), Grid(108, swing=0.6), Grid([(0, 100, "ramp"), (12, 160)])):
            s = g2.sec; T = np.zeros((n_(s(16)) + 4800, 2), np.float32); q = np.arange(900) / SR
            for k in range(64): i = n_(s(k / 4)); T[i:i + 900] += (np.cos(2 * PI * (1500 + 77 * (k % 16)) * q) * np.exp(-q * 300) * (0.8 if k % 4 == 0 else 0.6))[:, None]
            a, b = s(4), s(6); sw = g2.swing != 0.5; ev = lambda u, v, m: [s(u) + (s(v) - s(u)) * k / m for k in range(m)] if sw else [s(u + (v - u) * k / m) for k in range(m)]
            for y, want in ((stutter(T, g2, 4, 2, div=1 / 8, thin=0), ev(4, 6, 16)), (roll(T, g2, 4, 2, divisions=(1 / 4, 1 / 8, 1 / 16), thin=0), [s(4 + k / 4) for k in range(4)] + ev(5, 5.5, 4) + ev(5.5, 6, 8)), (tuplet(T, g2, 4, 2, n=[5, 7, 11], gains=None, thin=0), [a + (b - a) * (j + k / m) / 3 for j, m in enumerate((5, 7, 11)) for k in range(m)]),
                            (reorder(T, g2, 4, 2, order="3 1 0 2/2 6 - 5 0"), [s(4 + z) for z in (0, .25, .5, .75, .875, 1, 1.5, 1.75)]), (displace(T, g2, 4, 2, by=3), [s(4 + k / 4) for k in range(8)]), (gate(T, g2, 4, 2, pattern="x.xx"), [s(4 + k / 4) for k in (0, 2, 3, 4, 6, 7)])):
                on = onsets(y, a - 0.004, b - 0.004, gap=0.004); want = np.array(want); assert len(on) == len(want), (len(on), len(want)); big = max(big, 1e3 * np.abs(on - want).max())
            assert np.array_equal(T[n_(b):], stutter(T, g2, 4, 2)[n_(b):])
        assert big < 0.1; say(f"rhythm: worst onset error {big:.3f} ms over 3 grids x 6 ops")
    if part == "1": return
    # 3. pitch
    L = _loop(g); say("loop"); worst = 0
    for land, stem, b in (("G3", "drums-snare", 5), ("D4", "harmony", 4.5), ("G4", "drums-snare", 5), ("F3", "bass", 4)):
        y = roll(L[stem], g, b, 2, land=land, tone=0.4); e = n_(g.sec(b + 2)); f = parselmouth.Sound(y[e - n_(0.2):e].mean(1).astype(float), SR).to_pitch_ac(time_step=0.005, pitch_floor=70, pitch_ceiling=900).selected_array["frequency"]; worst = max(worst, abs(100 * (float(midi(np.median(f[f > 0]))) - _p(land))))
    assert worst < 3; say(f"rolls land within {worst:.2f} cents")
    r = np.random.default_rng(0); v = hz(62 + 0.25 * np.sin(2 * PI * 5 * t[:4 * SR])); sax = to_stereo((0.3 * (sum(np.sin(2 * PI * np.cumsum(v) / SR * k) / k ** 1.2 for k in range(1, 14)) + 0.05 * r.normal(0, 1, 4 * SR))).astype(np.float32))
    y, lo, ls = unfreeze(sax, 1.5, hold=3, melt=2); assert np.array_equal(y[n_(lo):], sax[n_(ls):]) and np.array_equal(y[:n_(1.49)], sax[:n_(1.49)]); f = parselmouth.Sound(y[n_(2):n_(4)].mean(1).astype(float), SR).to_pitch_ac(pitch_floor=150).selected_array["frequency"]
    c = 100 * (float(midi(np.median(f[f > 0]))) - 62); assert abs(c) < 30; say(f"unfreeze: back to the exact original at {lo:.3f} s; frozen pitch {c:+.0f} cents of the note (vibrato is +-25)"); save(os.path.join(out, "unfreeze.wav"), y)
    # 4. decks, prints, scratches
    A, B = L["harmony"] + L["bass"], L["drums-snare"] + L["vocals"]; assert np.abs(freq_swap(A, B, g, [(0, 0, 0, 0), (24, 0, 0, 0)]) - A).max() < 1e-4 and np.abs(freq_swap(A, B, g, [(0, 1, 1, 1), (24, 1, 1, 1)]) - B).max() < 1e-4
    w = thaw(A, B, 2.0, 2.0); assert np.array_equal(w[:n_(2)], A[:n_(2)]) and np.array_equal(w[n_(4):], B[n_(4):])
    for z in (crossfade(A, B, 1, 3, "s"), cuts(A, B, g, 4, 4, "abab"), resample(A[:SR], [("speed", {"pitch": -2}), ("crush", {"bits": 6})], 3), grains(A, 2, pitches=(0, 7, 12))): assert np.isfinite(z).all() and np.abs(z).max() < 1.3
    smp = L["vocals"][n_(onsets(L["vocals"])[1] - 0.006):][:n_(0.45)]; sm = to_stereo((0.5 * np.sin(2 * PI * 220 * t[:n_(0.6)]) * np.minimum(1, t[:n_(0.6)] * 100)).astype(np.float32)); ph = "baby:1/2x2 chirp:1/2x2 flare1:1/2x2 flare2:1/2x2 orbit1:1 orbit2:1 transformer4:1 crab4:1/2x2 scribble6:1 tear2:1 tear3:1 drag:1 stab:1/2 back:1/2 spin:1 -:1"
    k = hiss(np.concatenate([np.zeros((SR, 2)), scratch(sm, ph, Grid(100), needle=0)]), sm); assert k < -40, k; say(f"scratch gestures on a pure tone: worst edge {k:.0f} dB"); save(os.path.join(out, "scratch_gestures.wav"), scratch(smp, ph, Grid(100), seed=1) * 2)
    # 5. the showpiece and a wild passage
    Y = apply(L, g, SHOWPIECE); W, rows = wild(L, g, 0, 24, density=0.8, seed=7); R2 = apply(L, g, rows); assert all(np.array_equal(R2[k], W[k]) for k in L) and all(np.array_equal(q["drums-kick"], L["drums-kick"]) for q in (Y, W))
    for q in (Y, W): assert max(np.abs(v).max() / np.abs(L[k]).max() for k, v in q.items()) < 1.3      # overlapping repeats add up a little; how much depends on the tuning
    for b, d in ((8, 6), (9, 1)): Z, rw = wild(L, g, b, d, density=0.9, seed=2); assert all(np.array_equal(Z[k][:n_(g.sec(b)) - 480], L[k][:n_(g.sec(b)) - 480]) and np.array_equal(Z[k][n_(g.sec(b + d)):], L[k][n_(g.sec(b + d)):]) for k in L), (b, d)
    assert wild({"drums-kick": L["drums-kick"]}, g, 0, 4)[1] == []
    floor = {id(v): 0.02 * _rms(v) + 1e-9 for q in (L, Y) for v in q.values()}
    def jump(x, i): return float(np.abs(np.diff(x[max(0, i - 160):i + 16], axis=0)).max()) / (_rms(x[max(0, i - 240):i + 240]) + floor[id(x)])       # biggest step around a splice, re the level right there
    wet, dry = [], []
    for row in SHOWPIECE:
        if row[2] in ("crush", "skip", "scratch", "decimate"): continue
        for k in pick(L, row[4]): wet += [jump(Y[k], n_(g.sec(e))) for e in (row[0], row[0] + row[1])]
    for k in L: dry += [jump(L[k], n_(g.sec(e / 4))) for e in range(96)]
    assert max(wet) < 1.35 * max(dry); say(f"sample-to-sample jump re local rms at {len(wet)} showpiece splices: worst {max(wet):.2f}, median {np.median(wet):.2f}; dry loop on the same grid: worst {max(dry):.2f}, median {np.median(dry):.2f}")
    on = onsets(Y["drums-kick"]); e = 1e3 * max(abs(on - np.array([g.sec(k) for k in range(25)]))) if len(on) == 25 else 99; assert e < 1.0, e
    mix = lambda q: sum(q.values()); gain = 0.92 / max(np.abs(mix(q)).max() for q in (L, Y, W)); [save(os.path.join(out, nm), mix(q) * gain) for nm, q in (("loop_dry.wav", L), ("showpiece.wav", Y), ("wild.wav", W))]
    say(f"showpiece {len(SHOWPIECE)} rows = {sum(len(pick(L, r[4])) for r in SHOWPIECE)} stem edits; wild {len(rows)} rows, replay identical; kick within {e:.2f} ms of the grid; rms dry/show/wild {_rms(mix(L) * gain):.3f} {_rms(mix(Y) * gain):.3f} {_rms(mix(W) * gain):.3f}")
    return L, Y, W, rows


if __name__ == "__main__":
    import sys
    _selftest(*sys.argv[1:2])
