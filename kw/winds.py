"""kw.winds: sax, horns, strings, flute, choir, whistle. Real recordings resynthesised pulse by pulse (TD-PSOLA) along one continuous
pitch curve, so legato is one unbroken breath, and slides, falls, bends and vibrato are real pitch movement, not crossfaded samples.

Every function:  fn(notes, length_s, seed=0, **p) -> float32 (n, 2) at 48 kHz, exactly length_s long. Same seed, same sound.
length_s cuts whatever still rings (3 ms fade, no click): add 1-2 s for tails, or cut on purpose.
notes = core.Note list (seconds) from Grid.seq. One line = legato where notes touch (gap under .05 s); leave a gap or set tongue=1 to re-attack.
Velocity changes TONE as well as level: .3 veiled, .6 easy, .85 singing, 1.0 hard. Write contrast; same velocities sound like a machine.

    from kw.core import Grid; from kw import winds as W
    G = Grid(108, swing=.54); x = W.sax(G.seq([(0, .5, 'D4', .6), (.5, 1.5, 'F4', .9, {"scoop": 1})]), G.sec(4))

NOTE ART KEYS (5th item of a row; all instruments unless noted)
    scoop st        start this many semitones below and slide in (scoop_t seconds); also forces a new attack
    slide_from st   start offset, as in core: -1 = from a semitone below, 2 = from above
    bend [(rel, st), ...]   smooth pitch path inside the note, rel 0..1
    fall st         drop off the end by st semitones (12..14 = a big one), fall_time s; negative = doit, upward
    glide s         portamento time from the previous legato note
    vib st, vib_rate Hz, vib_delay s        0 = straight tone. Default comes in late on long notes only
    trill (st, rate)     trill_delay s
    dyn [(rel, 0..1), ...]  loudness and tone inside the note (overrides velocity): swells, sforzando
    tongue 1        new attack inside a line.   tech 'ghost' (half swallowed) | 'stac' (short) | 'growl'
    growl 0..1      sing-through-the-horn rasp (sax, brass).     acc 0..1 accent.     air 0..1 extra breath
    squeal 0..1     sax only: the reed splits, altissimo rides on top, +4 dB. Use once.
    vowel 'ah' or [(rel, vowel), ...]; syl 'keep' (choir only)

sax(notes, length_s, seed=0, which='alto', style='funk', **p)
    which 'alto' (Db3..Ab5 recorded, fine to D6) | 'tenor' (Ab2..E6). style 'funk' | 'soul' | 'ballad' | 'scream' | 'section'.
    p: expr 0..2 (scales contour, vibrato, scoops), grit 0..1 (alto), body/edge/top dB, drive 0..1, breath 0..4, keys 0..2 (key clicks),
    inhale 0..2 (breath before a phrase that follows .28 s of silence), comp 0..1, room 0..1 (.08), level, any PERF key.
    KEEP room LOW and add reverb in the mix: a wet close room is what makes it read as a synth (measured).
    SAX_STORY: the 8-bar G mixolydian solo, rows in beats, made for 108. It stops at beat SAX_STORY_CUT (31.55), mid-bend, before its G.
        G = Grid(108, swing=.54); x = W.sax(G.seq(W.SAX_STORY), G.sec(W.SAX_STORY_CUT))        # hard cut = the fridge door
    SAX_STORY_FINISH: the rest of that breath for the last movement; beat 0 = the cut.
        x = W.sax(Grid(66).seq(W.SAX_STORY_FINISH), 12.5, which='tenor', style='ballad')

trumpet(notes, length_s, seed=0, mute=None, **p)      mute None | 'harmon' (Miles) | 'plunger'.  E3..D6
trombone(notes, length_s, seed=0, **p)                Bb1..Bb4; loves glide=.12 and slide_from
flute(notes, length_s, seed=0, **p)                   C4..C7, breathy, warm low register
violin(notes, length_s, seed=0, **p)                  G3..C7. One player: exposed it is the weakest voice here. Prefer strings()
    p for these: comp 0..1, room (.24), level, any PERF key.    x = W.trumpet(G.seq(rows), 8, mute='harmon')

brass(notes, length_s, style='stab', seed=0, players=None, spread=1., tight=1., **p)
    style 'stab' (notes under .5 s cut to .3) | 'swell' (fp then crescendo) | 'fall' (all fall off) | 'shake' | 'marching' (8 loose players, tuba)
    Notes that start together are a chord, voiced top down over 2 trumpets, alto, tenor, trombone. ONE note at a time = unison and octaves.
    players: list from tpt1 tpt2 tpt3 alto ten tbn tbn2 bari tuba. tight: 0 machine, 1 good section, 3 drunk. spread: stereo width 0..1.
    Best: 4-note voicings F4..F5, velocity .85..1, one long fall at the end of a phrase.
        x = W.brass(G.seq([(1, .2, q, .95) for q in ('F4', 'B4', 'D5', 'F5')]), 4)

strings(notes, length_s, style='disco', seed=0, octaves='auto', players=None, **p)
    style 'disco' | 'legato' | 'swell' | 'spicc' (short) | 'trem'. Two recorded orchestral sections plus 10-12 modelled players on top.
    Single line in 'disco' = violins in octaves (octaves=False for unison). Chords are divided; cellos below F3, violas to C4.
    Best: line Bb4..G6, runs of 16ths at 122 are fine, long notes with dyn, falls of 12..14 st with fall_time .6.
    p: _glue (recorded section, .5), _solo (modelled players, .4), room (.20 disco, .32 others), space 'hall'|'studio'|'room', level.
        x = W.strings(Grid(122).seq(W.DISCO_DEMO), 16.2)

choir(notes, length_s, vowel='ah', seed=0, size=16, parts=None, **p)
    20 real singers, up to 24 at once, divided S A T B. vowel: 'oo' 'oh' 'ah' 'eh' 'ee' 'mm', or a path in SECONDS that morphs:
        x = W.choir(notes, 15, [(0, 'oo'), (4, 'oh'), (6, 'ah')])          # the finale: 6-8 note chords, velocity .5 -> .98
    A chord of 4 or more is spread over the four parts; one line = women at pitch, men an octave below. parts='SA' or 'TB' to choose.
    Notes with art syl sing that syllable's VOWEL (no consonants, no words); sing=False to ignore syl.
    p: size, breath 0..3, room (.42), hall_layer 0..1 (a recorded chorus behind, 'ah' only), ring=1 (more soloistic), any PERF key.

whistle(notes, length_s, seed=0, **p)       human lip whistle, folded into C5..G7. p: breath 0..3, room (.30), any PERF key.
        x = W.whistle(G.seq(THEME, transpose=12), G.sec(30))        # sweet spot G5..A6; higher gets piercing

PERF KEYS (override per call): vib vib_rate vib_delay scoop glide dip (dB between legato notes) range (dB from soft to loud) contour lvl_sd
    (dB of note to note unevenness) human (s of timing drift) lay (s behind the beat) tail (s of dying breath) drift tune stair (falls: 1 chromatic,
    0 smooth) dynbias (-.3 darker .. .3 brighter).

HONEST LIMITS
    Two minutes render in 15-40 s; the first call in a process adds about 5 s of compiling. Up to 3 threads, up to 1.3 GB while a choir runs.
    Sax below Db3 (alto) or Ab2 (tenor) and brass outside its range are stretched. No half-valve, flutter or slap tongue. The choir has no words.
    Peaks reach about 1.0 on tutti: leave headroom, or pass level (default .8).
CREDITS NEEDED (CC BY 4.0): MTG.SoloSax (breaths, keys), VocalSet (choir). Sonatina Symphonic Orchestra (strings, hall_layer): CC Sampling Plus 1.0
    (sampling into new music is fine, adverts are not), credit Mattias Westlund. All else CC0: Weresax by Karoryfer, VCSL, VSCO 2 CE.   Self-test and demos: python -m kw.winds [name ...]
"""
from __future__ import annotations
import os, re, glob, json, math, pickle, functools
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf
from numba import njit
from scipy.signal import sosfilt, sosfiltfilt, butter, fftconvolve
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, uniform_filter1d
from .core import SR, HOME, WORK, A4, missing, Note, Grid, hz, midi, db, n_, p as pn, place, save, to_stereo, RIFF

DIR = os.path.join(HOME, "instruments", "winds")
CR = 1000                      # control rate of the performance curves (Hz)
CS = SR // CR
_NT = 256; _TP = 16            # polyphase sinc: phases, taps
def _sinc_table():
    k = np.arange(_TP) - _TP // 2 + 1; f = np.arange(_NT + 1)[:, None] / _NT; x = k[None] - f
    t = np.sinc(x * .96) * .96 * (np.cos(np.pi * x / (_TP + 1)) ** 2); return (t / t.sum(1, keepdims=True)).astype(np.float32)
_TAB = _sinc_table(); _HANN = (.5 + .5 * np.cos(np.pi * np.arange(2050) / 2048)).astype(np.float32)

# ------------------------------------------------------------------ pulse-synchronous engine
@njit(cache=True, fastmath=True, nogil=True)
def _grains(out, tau, w, pos, src, mk, delta, fs, tab, han):
    """Overlap-add one source recording onto the pulse train tau (samples). w = weight per pulse, pos = where in the recording to read.
    mk = the recording's own pulse times. The grain nearest pos[k] is centred on pulse k, windows are a partition of unity."""
    N = len(out); M = len(src); nm = len(mk); half = tab.shape[1] // 2 - 1; nt = tab.shape[0] - 1; tp = tab.shape[1]
    for k in range(1, len(tau) - 1):
        a = w[k]
        if a < 1e-6 and a > -1e-6: continue
        j = np.searchsorted(mk, pos[k])
        if j > 0 and (j >= nm or pos[k] - mk[j - 1] < mk[min(j, nm - 1)] - pos[k]): j -= 1
        j = min(max(j, 0), nm - 2); T = mk[j + 1] - mk[j]
        hl = tau[k] - tau[k - 1]; hr = tau[k + 1] - tau[k]; lim = 1.3 * T / fs
        c = mk[j] + delta * T; tc = tau[k] + delta * hr
        hl = min(hl, lim); hr = min(hr, lim)
        n0 = max(int(math.ceil(tc - hl)), 0); n1 = min(int(math.floor(tc + hr)), N - 1)
        for n in range(n0, n1 + 1):
            d = n - tc; u = -d / hl if d < 0 else d / hr
            y = c + d * fs; i = int(math.floor(y)); r = int((y - i) * nt + .5)
            b = i - half
            if b < 0 or b + tp >= M: continue
            s = 0.0
            for q in range(tp): s += src[b + q] * tab[r, q]
            out[n] += a * han[int(u * 2048)] * s

@njit(cache=True, fastmath=True, nogil=True)
def _shelf(x, g, fc, sr):
    """time-varying first-order high shelf: x + (g-1)*highpass(x), g per sample."""
    a = math.exp(-2 * math.pi * fc / sr); lp = 0.0; y = np.empty_like(x)
    for i in range(len(x)):
        lp = (1 - a) * x[i] + a * lp; y[i] = lp + g[i] * (x[i] - lp)
    return y

@njit(cache=True, fastmath=True, nogil=True)
def _comp(x, thr, ratio, att, rel, sr):
    """feed-forward compressor on a mono signal, returns gain."""
    e = 0.0; aa = math.exp(-1 / (att * sr)); ar = math.exp(-1 / (rel * sr)); g = np.empty_like(x)
    for i in range(len(x)):
        v = abs(x[i]); c = aa if v > e else ar; e = c * e + (1 - c) * v
        g[i] = 1.0 if e < thr else (thr / e) ** (1 - 1 / ratio)
    return g

@functools.lru_cache(maxsize=700)
def _read(f):
    x, _ = sf.read(f, dtype="float32", always_2d=True); return np.ascontiguousarray(x.mean(1))
def _pc(s):
    m = re.match(r"([A-Ga-g])([#sb]?)(-?\d)$", s); v = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}[m[1].lower()]
    return v + {"#": 1, "s": 1, "b": -1, "": 0}[m[2]], int(m[3])

def _track(x, f0):
    """pitch track as a per-sample array, forced to stay near the note we know it is."""
    import parselmouth
    st = max(1, int(SR // 48000)); q = parselmouth.Sound(x.astype(np.float64), SR).to_pitch_ac(time_step=.004, pitch_floor=max(.66 * f0, 35), pitch_ceiling=min(1.5 * f0, 5000), octave_cost=.001, voicing_threshold=.25, silence_threshold=.003)
    v = q.selected_array["frequency"]; t = q.xs(); ok = (v > .8 * f0) & (v < 1.25 * f0)
    if ok.sum() < 8: return np.full(len(x), float(f0))
    from scipy.ndimage import median_filter
    w = median_filter(np.interp(t, t[ok], v[ok]), 5); w = gaussian_filter1d(w, 1.2); return np.interp(np.arange(len(x)) / SR, t, w)
def _analyse(x, f0, bw=None):
    """pitch-synchronous marks of a recording whose pitch is about f0 (scalar or per-sample array): the phase of the fundamental
    is followed by heterodyning, marks are its zero-phase instants, so all recordings line up when they are morphed."""
    n = len(x); f = np.full(n, float(f0)) if np.isscalar(f0) else np.asarray(f0, float); fm = float(np.median(f))
    ph = 2 * np.pi * _sum(f) / SR; sos = butter(2, (bw or min(.33 * fm, 60)) / (SR / 2), output="sos")
    c = x * np.exp(-1j * ph); c = sosfiltfilt(sos, c.real) + 1j * sosfiltfilt(sos, c.imag)
    e = np.sqrt(sosfiltfilt(butter(1, 14 / (SR / 2), output="sos"), x.astype(float) ** 2).clip(1e-14))
    pk = np.percentile(e, 98); th = np.unwrap(np.angle(c)); good = e > .06 * pk
    i0 = int(np.argmax(good)); i1 = n - int(np.argmax(good[::-1])); g0 = min(i0 + int(.02 * SR), n - 1); g1 = max(i1 - int(.03 * SR), g0 + 1)
    th[:g0] = th[g0]; th[g1:] = th[g1 - 1]                     # before the reed speaks and after it stops: keep the pulse going
    tot = (ph + th) / (2 * np.pi); st = 8; g = np.arange(0, n, st); tt = np.maximum.accumulate(tot[g] + g * 1e-12)
    ks = np.arange(math.ceil(tt[0]), math.floor(tt[-1])); mk = np.interp(ks, tt, g)
    a, b = np.searchsorted(mk, [i0 + .3 * (i1 - i0), i0 + .6 * (i1 - i0)]); m = mk[a:b][:400]; T = np.diff(mk[a:b + 1])[:len(m)]; m = m[:len(T)]
    u = np.arange(64) / 64; idx = m[:, None] + T[:, None] * u[None]; cyc = np.interp(idx.ravel(), np.arange(n), x).reshape(idx.shape).mean(0)
    de = np.abs(np.fft.ifft(np.fft.fft(np.gradient(np.r_[cyc]) ** 2) * np.exp(-.5 * (np.fft.fftfreq(64) * 64 / 2.2) ** 2)).real); dl = float(np.argmax(de) / 64)
    es = uniform_filter1d(e, int(.12 * SR), mode="nearest"); med = float(np.median(es[int(i0 + .15 * (i1 - i0)):int(i0 + .8 * (i1 - i0))]))
    att = i0 + int(np.argmax(e[i0:] > .8 * med)); per = np.diff(mk); fr = SR / np.maximum(per, 1)
    ef = uniform_filter1d(e, int(.03 * SR), mode="nearest"); ds = np.std((12 * np.log2(np.clip(fr / np.median(fr[a:b]), .8, 1.25)))[a:b]) if b > a + 4 else .01
    return dict(cyc=(cyc / (np.sqrt((cyc ** 2).mean()) + 1e-12)).astype(np.float32), ef=ef[::480].astype(np.float32), dsd=float(ds), mk=mk.astype(np.float64), delta=dl if dl <= .5 else dl - 1, on=i0, att=att, off=i1, med=med,
                es=es[::480].astype(np.float32), f0=float(np.median(fr[a:b])), dev=(12 * np.log2(np.clip(fr / np.median(fr[a:b]), .8, 1.25))).astype(np.float32))

class _S:
    """one analysed recording (or a stable segment of one)"""
    __slots__ = ("f", "m", "lay", "kind", "a", "who")
    def __init__(s, f, m, lay, kind="sus", who=""): s.f, s.m, s.lay, s.kind, s.who, s.a = f, float(m), lay, kind, who, None
def _defs(name):
    G = lambda pat: sorted(glob.glob(os.path.join(DIR, pat))); B = lambda f: os.path.basename(f)[:-5]; out = []
    if name == "alto":
        for f in G("alto/*.flac"): n, d, r, mic = B(f).split("_"); c, o = _pc(n); out.append(_S(f, 12 * (o + 2) + c, .25 if d == "p" else .8, "sus" if mic == "cnd" else "grit"))
        for f in G("tenor/*NV*.flac"):                      # real altissimo for the notes the alto set does not have
            q = B(f).split("_"); c, o = _pc(q[3]); m = 12 * (o + 2) + c
            if m > 81: out.append(_S(f, m, .25 if q[4] == "vl2" else .8))
    elif name == "tenor":
        for f in G("tenor/*NV*.flac"): q = B(f).split("_"); c, o = _pc(q[3]); out.append(_S(f, 12 * (o + 2) + c, .3 if q[4] == "vl2" else .85))
    elif name in ("trumpet", "trombone", "tuba"):
        for f in G(name + "/sus__*.flac"):
            q = B(f); m = re.search(r"_([A-G]s?-?\d)_v(\d)", q); c, o = _pc(m[1]); v = int(m[2])
            if name == "trombone" and v == 1: continue
            out.append(_S(f, 12 * (o + 2) + c, {"trumpet": {1: .2, 2: .55, 3: .85}, "trombone": {2: .35, 3: .85}, "tuba": {1: .2, 2: .55, 3: .85}}[name][v]))
        for f in G(name + "/stac__*.flac"):
            q = B(f); m = re.search(r"_([A-G]s?-?\d)_v(\d)", q); c, o = _pc(m[1]); out.append(_S(f, 12 * (o + 2) + c, {1: .35, 2: .65, 3: .95}[int(m[2])], "stac"))
    elif name == "flute":
        for f in G("flute/susvib__*.flac") + G("flute/expvib__*.flac") + G("flute/susNV__*.flac") + G("flute/susnv__*.flac"):
            m = re.search(r"_([A-G]s?-?\d)_v(\d)", B(f)); c, o = _pc(m[1]); out.append(_S(f, 12 * (o + 2) + c, .5, "sus" if "susvib" in f else "nv" if "susnv" in f.lower() else "exp"))
    elif name == "violin":
        for f in G("violin/arcovib__*.flac"): q = B(f).split("_"); c, o = _pc(q[-2]); out.append(_S(f, 12 * (o + 1) + c, .3 if q[-1] == "p" else .85))
        for f in G("violin/spic__*.flac"):
            m = re.search(r"_([A-G]s?\d)_", B(f)); c, o = _pc(m[1]); out.append(_S(f, 12 * (o + 1) + c, .7, "stac"))
    elif name == "singers":
        for f in G("singseg/*.flac"): w, v, m, k = B(f).split("_"); out.append(_S(f, int(m) / 100, .5, v, w))
    return out

_BANKS = {}
def _align(L):
    """rotate every recording's pulse phase so neighbours in pitch and in loudness add instead of cancelling when they are morphed."""
    zs = sorted({s.m for s in L}); mid = min(range(len(zs)), key=lambda i: abs(zs[i] - zs[len(zs) // 2])); F = lambda c: np.fft.rfft(c, 512 if False else 64)
    def rot(c, ph): X = np.fft.rfft(c); return np.fft.irfft(X * np.exp(2j * np.pi * np.arange(len(X)) * ph), 64)
    def best(ref, c):
        X = np.fft.rfft(ref) * np.conj(np.fft.rfft(c)); r = np.fft.irfft(X, 1024); return -(int(np.argmax(r)) / 1024.)
    def zone(z, ref):
        S = sorted([s for s in L if s.m == z], key=lambda s: -s.lay); acc = np.zeros(64)
        for s in S:
            c = s.a["cyc"]; ph = 0. if ref is None and not acc.any() else best(acc if acc.any() and ref is None else (ref if not acc.any() else ref * .5 + acc / (np.sqrt((acc ** 2).mean()) + 1e-9)), c)
            ph = (ph + .5) % 1 - .5; acc += rot(c, ph); a = s.a; T = np.diff(a["mk"], append=2 * a["mk"][-1] - a["mk"][-2]); a["mk"] = a["mk"] + ph * T; a["delta"] = (a["delta"] - ph + .5) % 1 - .5
        return acc / (np.sqrt((acc ** 2).mean()) + 1e-9)
    r0 = zone(zs[mid], None); r = r0
    for z in zs[mid + 1:]: r = zone(z, r)
    r = r0
    for z in zs[:mid][::-1]: r = zone(z, r)

def _bank(name):
    """analysed multisample set, cached in instruments/winds/_marks_<name>.pkl"""
    if name in _BANKS: return _BANKS[name]
    cf = os.path.join(DIR, f"_marks_{name}.pkl"); D = _defs(name)
    if not D: raise missing("winds/" + name)
    C = {}
    try:
        with open(cf, "rb") as h: C = pickle.load(h)
    except Exception: pass                                            # missing or half written: analyse again
    key = _VER + str(len(D) if D else "")
    if C.get("ver") != key:
        def go(s): z = _read(s.f); f_ = 440 * 2 ** ((s.m - 69) / 12); s.a = _analyse(z, _track(z, f_), 22.); return s
        with ThreadPoolExecutor(3) as ex: S = list(ex.map(go, D))
        C = {"ver": key, "S": [(os.path.relpath(s.f, DIR), s.m, s.lay, s.kind, s.who, s.a) for s in S]}; tmp = f"{cf}.{os.getpid()}"
        try:
            with open(tmp, "wb") as h: pickle.dump(C, h)
            os.replace(tmp, cf)                                       # whole or not at all: several parts may render at once
        except OSError:
            if os.path.exists(tmp): os.remove(tmp)
    L = []
    for f, m, lay, kind, who, a in C["S"]: s = _S(os.path.join(DIR, f.replace("\\", "/")), m, lay, kind, who); s.a = a; L.append(s)
    if name != "singers": _align(L)
    else:
        for w in {s.who for s in L}: _align([s for s in L if s.who == w])
    _BANKS[name] = L; return L
_VER = "10"

# ------------------------------------------------------------------ from notes to performance curves
def _sum(x): return np.cumsum(np.asarray(x, np.float64))      # phase MUST be summed in 64 bit: in 32 bit a long part drifts off pitch
_ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def _ou(rng, n, tau, sd):
    """slow smooth random drift with unit-ish spread sd, made on a coarse grid (fast on long parts)"""
    if n <= 0: return np.zeros(0)
    st = max(1, int(tau * CR / 3)); m = n // st + 3; w = gaussian_filter1d(rng.normal(size=m + 24), 3. if st > 1 else max(.5, tau * CR), mode="wrap")[12:12 + m] * 3.26
    return np.interp(np.arange(n) / st, np.arange(m), w) * sd

PERF = dict(   # defaults; each instrument overrides
    glide=.024, leg_gap=.05, scoop=.12, scoop_t=.085, vib=.22, vib_rate=5.2, vib_delay=.28, vib_ramp=.35, vib_am=.12, vib_low=.6, drift=.045, tune=.035,
    range=20., rel=.05, dip=3.5, att=.004, contour=1., fall_t=.045, stair=.6, micro=.8, xf=.022, dynbias=0., stacc=False, level=.8, jit=.0, fall_db=16.,
    lvl_sd=.5, trem=.4, trem_rate=4.7, tail=.0, human=.0, lay=.0, sag=.1, src_vib=0., flat=0.)

def _human(notes, rng, P):
    """breathing time: a slow push and pull shared by the phrase plus a little per finger. lay > 0 sits behind the beat."""
    if not P["human"] and not P["lay"]: return notes
    N = sorted(notes, key=lambda q: q.t); w = 0.; o = []
    for q in N: w = .75 * w + rng.normal(0, P["human"] * .66); o.append(P["lay"] + w + rng.normal(0, P["human"] * .55))
    return [Note(max(0., q.t + e), q.d, float(q.p), q.v, q.art) for q, e in zip(N, o)]

def _perform(notes, length, P, rng):
    """-> dict of control-rate curves: M (midi pitch), A (gain), D (timbre dynamic 0..1), gr (growl), sq (squeal), and per-note info."""
    n = int(length * CR) + 1; t = np.arange(n) / CR; notes = [Note(float(q.t), float(q.d), float(q.p), float(q.v), q.art or {}) for q in _human(notes, rng, P)]; trem_ph = 2 * np.pi * _sum(P["trem_rate"] * (1 + _ou(rng, n, .3, .09))) / CR; N = sorted(notes, key=lambda q: q.t); N = [q for q in N if q.t < length]
    M = np.full(n, N[0].p if N else 69.); A = np.zeros(n); D = np.full(n, .5); gr = np.zeros(n); sq = np.zeros(n); air = np.zeros(n); V = np.zeros(n); Q = np.full(n, N[0].p if N else 69.)
    info = []; prev_end = -9.; prev_p = None; pfall = 0; A_last = D_last = 0.
    for i, q in enumerate(N):
        a = q.art or {}; ts = q.t; nx = N[i + 1].t if i + 1 < len(N) else 1e9; te = min(q.t + q.d, nx); d = max(te - ts, .02); tech = a.get("tech", "")
        ghost = tech == "ghost"; stac = tech == "stac"
        if stac: d = min(d, .13 if d < .3 else .16); te = ts + d
        leg = prev_p is not None and ts - prev_end < P["leg_gap"] and not a.get("tongue") and not stac and not P["stacc"] and not pfall and abs(q.p - prev_p) > .3 and not a.get("scoop")
        i0 = max(0, int(ts * CR)); v = float(np.clip(q.v + a.get("acc", 0) * .15, .02, 1.1))
        # ---- pitch
        glide = a.get("glide", P["glide"] * (1 + .03 * abs(q.p - (prev_p if prev_p is not None else q.p)))); fall = a.get("fall", 0)
        ft = a.get("fall_time", .1 + P["fall_t"] * abs(fall)) if fall else 0.; fs = te - min(.45 * d, .12) if fall else te; tail = max(te, min(fs + ft, nx - .01)) if fall else te
        i1 = min(n, int(max(tail, te) * CR) + 1); j1 = min(n, i1 + 600); x = t[i0:j1] - ts; m = np.full(len(x), q.p) + (rng.normal(0, P["tune"]))
        if leg:
            g0 = int(max(0, (ts - .35 * glide) * CR)); w = _ss((t[g0:j1] - (ts - .35 * glide)) / glide); base = M[g0:j1].copy(); base[max(0, i0 - g0):] = prev_p; cur = np.full(j1 - g0, q.p); M[g0:j1] = base + (cur - base) * w
            m = M[i0:j1] + rng.normal(0, P["tune"] * .7) * _ss(x / .05)
        else:
            sc = a.get("scoop"); st = a.get("scoop_t", P["scoop_t"] * (1 if sc is None else 1 + .12 * abs(sc)))
            if sc is None: sc = P["scoop"] * (.4 + 1.2 * rng.random()) * (1 if d > .12 else .4)
            if a.get("slide_from"): sc = -a["slide_from"]; st = min(.16, .5 * d)
            m = m - sc * (1 - _ss(x / st)) ** 1.15 - .1 * np.exp(-x / .012)
        if a.get("bend"):
            b = sorted((float(u), float(s)) for u, s in a["bend"]); bx = np.array([u for u, _ in b]); by = np.array([s for _, s in b])
            if bx[0] > 0: bx, by = np.r_[0, bx], np.r_[by[0] if len(by) == 1 else 0, by]
            m = m + (PchipInterpolator(bx, by)(np.clip(x / d, bx[0], bx[-1])) if len(bx) > 1 else by[0])
        q0 = m.copy()
        dep = a.get("vib", P["vib"] * (.35 if d < .35 else 1)); dl = a.get("vib_delay", P["vib_delay"] if d > .5 else P["vib_delay"] * .5); rate = a.get("vib_rate", P["vib_rate"]) * (1 + rng.normal(0, .035))
        vb = np.zeros(len(x))
        if dep > 0 and d > .16:
            env = _ss((x - dl) / P["vib_ramp"]) * (1 + .15 * _ou(rng, len(x), .25, 1.)); r = rate * (1 + .05 * np.clip(x / max(d, .5), 0, 1)) * (1 + _ou(rng, len(x), .2, .03)); ph = _sum(r) / CR
            vb = np.sin(2 * np.pi * ph + .1) * env; m = m + dep * (vb - P["vib_low"] * env * .5)
        if a.get("trill"):
            s_, r_ = a["trill"]; ph = _sum(np.full(len(x), r_) * (1 + _ou(rng, len(x), .15, .05))) / CR; k_ = np.tanh(2.2 * np.sin(2 * np.pi * ph - np.pi / 2)) * .5 + .5; m = m + s_ * k_ * _ss((x - a.get("trill_delay", .04)) / .05)
        if fall:
            u = np.clip((t[i0:j1] - fs) / max(tail - fs, .03), 0, 1.6); f_ = fall * u ** 1.35
            if P["stair"] > 0: fl = np.floor(f_); fr = f_ - fl; f_ = (1 - P["stair"]) * f_ + P["stair"] * (fl + _ss((fr - .5) / .35 + .5))
            m = m - f_
        M[i0:j1] = m; Q[i0:j1] = m - (dep * (vb - 0) if dep and d > .16 else 0); V[i0:j1] = vb * min(1, dep / max(P["vib"], .1))
        M[j1:] = q.p if not fall else m[-1]; Q[j1:] = M[j1:]
        # ---- loudness and timbre
        lev = np.full(len(x), v)
        if a.get("dyn"):
            b = sorted((float(u), float(s)) for u, s in a["dyn"]); lev = np.interp(x / d, [u for u, _ in b], [s for _, s in b])
        shp = 0.
        if d > .2 and P["contour"] and not a.get("dyn"):         # a held note is never flat: it blooms, or it is hit and backs off, or it leans at the end
            k_ = P["contour"] * min(1, d / .6); u = np.clip(x / d, 0, 1); c_ = rng.random() if v < .9 else .3 + .3 * rng.random()
            if c_ < .35: shp = 2.2 * np.exp(-x / .07) - 3.2 * _ss(x / .16) + 4.0 * _ss((u - .3) / .55)
            elif c_ < .62: shp = 1.2 * np.exp(-x / .1) - 1.0 * _ss(x / .12) - 2.4 * _ss((u - .35) / .6)
            else: shp = -3.4 * (1 - _ss(x / max(.12, .45 * d))) + .8 - 1.6 * _ss((u - .7) / .3)
            shp = shp * k_; lev = lev + shp * .028
        L = P["range"] * (v if not a.get("dyn") else lev - 0) - P["range"] + shp + (0 if not ghost else -5) + rng.normal(0, P["lvl_sd"]); L = L + P["vib_am"] * 6 * vb * (dep > 0) + _ou(rng, len(x), .10, .3)
        L = L + P["trem"] * np.sin(trem_ph[i0:j1]) * _ss((x - .12) / .25) * (1 + .4 * _ou(rng, len(x), .2, 1.))
        gA = 10 ** (L / 20); Dd = lev + P["dynbias"] + .10 * vb * P["vib_am"] / .12 - (.25 if ghost else 0)
        re = P["rel"] if not stac else min(P["rel"], .03); gap = nx - te
        if P["tail"] and gap > .22 and not stac and not fall and d > .25: re = min(P["tail"] * (.7 + .6 * rng.random()) * (1.6 - v), gap - .1)      # end of a sentence: the breath runs out
        if fall: rl = 10 ** (-P["fall_db"] * np.clip((t[i0:j1] - fs) / max(tail - fs, .03), 0, 2) ** 1.5 / 20) * (1 - _ss((t[i0:j1] - tail + .03) / .04)); Dd = Dd - .35 * np.clip((t[i0:j1] - fs) / max(tail - fs, .03), 0, 1)
        else: k0 = te - .45 * re; z_ = np.clip((t[i0:j1] - k0) / re, 0, 1); rl = (1 - _ss(z_)) if re < .09 else (1 - z_) ** 1.7 * (1 - _ss((z_ - .8) / .2))
        if not fall and re >= .09: M[i0:j1] -= P["sag"] * z_ ** 2
        Dd = Dd - .35 * (1 - rl)
        if leg:
            g0 = max(0, i0 - 12); w = _ss((t[i0:j1] - ts) / .02); gA = A_last + (gA - A_last) * w; Dd = D_last + (Dd - D_last) * w
            dipdb = P["dip"] * (1 + .06 * abs(q.p - prev_p)) * (.7 + .6 * rng.random()) * a.get("dip", 1); gA = gA * 10 ** (-dipdb * np.exp(-.5 * ((x - .002) / .007) ** 2) / 20)
        else:
            gA = gA * _ss(x / P["att"] + .02)
            if i0 > 0: k_ = min(8, i0); A[i0 - k_:i0] *= 1 - _ss(np.arange(k_) / k_)
        A[i0:j1] = gA * rl; A[j1:] = 0; D[i0:j1] = Dd; D[j1:] = Dd[-1]
        A_last = None
        if nx < 1e8:
            k_ = min(max(int(nx * CR) - i0, 0), len(x) - 1); A_last, D_last = float(gA[k_]), float(np.clip(Dd[k_] + .35 * (1 - rl[k_]), 0, 1.1))
        gg = a.get("growl", 1. if tech == "growl" else P.get("growl", 0)); gr[i0:j1] = float(gg) * (_ss(x / .03) if gg else 0); gr[j1:] = 0
        ss = a.get("squeal", 0); sq[i0:j1] = float(ss) * (_ss(x / .05) if ss else 0); sq[j1:] = 0; air[i0:j1] = a.get("air", 0); air[j1:] = 0
        info.append(dict(t=ts, te=te, tail=tail, p=q.p, leg=leg, v=v, d=d, stac=stac, fall=fall, scoop=not leg, syl=a.get("syl"), first=(ts - prev_end) > .28 or prev_p is None, ghost=ghost))
        prev_end = te if not fall else tail; prev_p = q.p + (a["bend"][-1][1] if a.get("bend") else 0); pfall = fall
    M += _ou(rng, n, .35, P["drift"]) + _ou(rng, n, .03, P["drift"] * .35)
    return dict(M=M, Q=Q, A=A, D=np.clip(D, 0, 1.1), gr=gr, sq=sq, air=air, V=V, info=info, n=n)

def _zones(C, zs):
    """which recorded pitch supplies the timbre at every moment: constant on a note, walking through neighbours on falls, scoops and big bends."""
    zs = np.array(zs); segs = []
    for k, q in enumerate(C["info"]):
        i0 = int(q["t"] * CR); nx = C["info"][k + 1]["t"] if k + 1 < len(C["info"]) else 1e9; i1 = min(int((min(q["tail"], nx) + .1) * CR), C["n"]); c = C["Q"][i0:i1]
        if len(c) == 0: continue
        cur = int(np.argmin(np.abs(zs - q["p"]) + (zs > q["p"]) * .05)); st = i0; lst = []
        s8 = c[::8]
        for h, m in enumerate(s8):                                # 8 ms steps, hysteresis .7 of the zone gap
            z = int(np.argmin(np.abs(zs - m)))
            if z != cur and abs(zs[z] - m) + .45 < abs(zs[cur] - m) and abs(m - q["p"]) > .9:
                if h * 8 + i0 - st >= 16: lst.append((st, cur)); st = i0 + h * 8; cur = z
                elif h == 0: cur = z
        lst.append((st, cur)); segs += [(s, z, k, j == 0) for j, (s, z) in enumerate(lst)]
    return segs

def _voice(bank, C, length, P, rng, pick=None, morph=None):
    """render the performance C through a bank. pick(zone_samples, layer, rng) may choose recordings. morph: optional list of
    (samples list, weight curve) replacing the dynamic layers (vowels). -> mono float32"""
    N = n_(length); out = np.zeros(N + SR // 4, np.float32); n = C["n"]
    fc = np.interp(np.arange(0, N + SR // 4, 16) / SR, np.arange(n) / CR, 1.0 * C["M"]);
    layers = morph if morph is not None else _layers(bank, C["D"], P)
    # --- streams: first decide sources so that a recording's own micro-intonation can colour the pitch curve
    allz = sorted({s.m for s in bank}); segs = _zones(C, allz); dev = np.zeros(len(fc)); jobs = []; L = len(segs); tc = np.arange(0, N + SR // 4, 16) / SR
    jumps = {}
    for h, (i0, z, k, first) in enumerate(segs):
        q = C["info"][k]; t0 = i0 / CR; t1 = segs[h + 1][0] / CR if h + 1 < L else q["tail"] + .3; last_of_note = h + 1 >= L or segs[h + 1][2] != k
        if last_of_note and (h + 1 >= L or not C["info"][segs[h + 1][2]]["leg"]): t1 = min(t1, q["tail"] + .3)
        if t1 <= t0 + .004: continue
        att = first and not q["leg"]; xf = P["xf"] if not att else .006; xo = P["xf"] if h + 1 < L and not (segs[h + 1][3] and not C["info"][segs[h + 1][2]]["leg"]) else .008
        for li, (S, wc, lab) in enumerate(layers):
            if wc is not None and wc[max(0, i0 - 30):int(t1 * CR) + 40].max() < 1e-3: continue
            cand = sorted(S, key=lambda s: abs(s.m - allz[z])); best = abs(cand[0].m - allz[z]); cand = [s for s in cand if abs(s.m - allz[z]) <= best + .01]
            if lab == "grit" and best > 2: continue
            rr = jumps.get((li, z), int(rng.integers(0, 8))); s = cand[rr % len(cand)]; jumps[(li, z)] = rr + 1; an = s.a; lo = an["att"] + .06 * SR; hi = max(an["off"] - .12 * SR, lo + .1 * SR)
            if att: p0 = an["on"] - .002 * SR; lead = 0.
            else: p0 = lo + rng.random() * min(.35 * (hi - lo), .9 * SR); lead = xf * .5
            jobs.append((s, wc, t0 - lead, t1 + xo * .5, xf, xo, p0, lo, hi, att, q))
            if li == len(layers) - 1 or wc is None or wc[min(i0 + 30, n - 1)] > .5:
                a_, b_ = np.searchsorted(tc, [t0, t1]); ps = _tri(p0 + (tc[a_:b_] - t0) * SR, lo, hi, att); mk = an["mk"]; dv = np.interp(ps, mk[:-1], an["dev"]) * np.clip((ps - an["att"]) / (.05 * SR), 0, 1); dev[a_:b_] = dv * (P["micro"] if not P["src_vib"] else min(P["src_vib"] / max(an["dsd"], .004), 7.) * min(1., q["d"] / .3))
    dev = gaussian_filter1d(dev, 3) if len(dev) > 10 else dev
    f = A4 * 2 ** ((fc + dev - 69) / 12); ph = np.concatenate([[0], _sum(f[:-1] * 16 / SR)]); ks = np.arange(1, int(ph[-1])); tau = np.interp(ks, ph, np.arange(len(fc)) * 16.)
    if len(tau) < 4: return out[:N]
    if P["jit"]: tau = tau + rng.normal(0, P["jit"], len(tau)) * np.gradient(tau)
    tk = tau / SR; Ak = np.interp(tk, np.arange(n) / CR, C["A"]); shim = 1 + rng.normal(0, .012, len(tk)); sqk = np.interp(tk, np.arange(n) / CR, C["sq"]); alt = 1 + .33 * sqk * np.where(ks % 2 == 0, 1, -1) + rng.normal(0, .10, len(ks)) * sqk
    for s, wc, a0, a1, xi, xo, p0, lo, hi, att, q in jobs:
        a_, b_ = np.searchsorted(tk, [a0 - .001, a1]);
        if b_ - a_ < 2: continue
        a_ = max(a_ - 1, 0); u = tk[a_:b_]; w = (_ss((u - a0) / xi) if not att else _ss((u - a0 + .002) / xi)) * (1 - _ss((u - (a1 - xo)) / xo)); ps = _tri(p0 + (u - a0) * SR, lo, hi, att); an = s.a
        es = np.interp(ps / 480, np.arange(len(an["es"])), an["es"]); g = np.where(ps < an["att"] + .05 * SR, 1., np.clip(es / an["med"], .05, 4) ** -.85) / an["med"] * .16
        if P["flat"]: g = g * np.where(ps < an["att"] + .03 * SR, 1., np.clip(np.interp(ps / 480, np.arange(len(an["ef"])), an["ef"]) / np.maximum(es, 1e-9), .1, 6) ** -P["flat"])
        if wc is not None: w = w * np.interp(u, np.arange(n) / CR, wc)
        wk = np.zeros(len(tau)); wk[a_:b_] = w * g * Ak[a_:b_] * shim[a_:b_] * alt[a_:b_]; pk = np.zeros(len(tau)); pk[a_:b_] = ps
        _grains(out, tau, wk, pk, _read(s.f), an["mk"], an["delta"], P.get("fs", 1.0), _TAB, _HANN)
    return out[:N]
def _tri(x, lo, hi, att):
    """read position: forward, then ping-pong inside the sustain so any length can be held without a loop click."""
    r = hi - lo; y = (x - lo) % (2 * r); y = np.where(y > r, 2 * r - y, y) + lo; return np.where(x < hi, np.maximum(x, 0), y)
def _layers(bank, D, P):
    kinds = P.get("kinds", ("sus",)); sus = [s for s in bank if s.kind in kinds]; lv = sorted({s.lay for s in sus}); out = []
    for i, l in enumerate(lv):
        if len(lv) == 1: w = np.ones_like(D)
        else:
            lo = lv[i - 1] if i else -9; hi = lv[i + 1] if i + 1 < len(lv) else 9
            w = np.where(D < l, np.clip((D - lo) / (l - lo), 0, 1) if i else 1., np.clip((hi - D) / (hi - l), 0, 1) if i + 1 < len(lv) else 1.)
        w = w ** .87 if len(lv) > 1 else w
        out.append(([s for s in sus if s.lay == l], w, l))
    gx = P.get("grit", 0)
    if gx:
        G = [s for s in bank if s.kind == "grit"]
        if G: wf = out[-1][1]; out[-1] = (out[-1][0], wf * (1 - .6 * gx), out[-1][2]); out.append((G, wf * gx * .8, "grit"))
    return out

# ------------------------------------------------------------------ colour and room
def _eq(x, *bands):
    """bands: ('hp',f) ('lp',f) ('pk',f,db,q) ('hs',f,db) ('ls',f,db)"""
    from pedalboard import Pedalboard, HighpassFilter, LowpassFilter, PeakFilter, HighShelfFilter, LowShelfFilter
    F = {"hp": lambda f: HighpassFilter(f), "lp": lambda f: LowpassFilter(f), "pk": lambda f, g, q: PeakFilter(f, g, q), "hs": lambda f, g, q=.7: HighShelfFilter(f, g, q), "ls": lambda f, g, q=.7: LowShelfFilter(f, g, q)}
    B = Pedalboard([F[b[0]](*b[1:]) for b in bands]); y = np.asarray(x, np.float32); return B(y if y.ndim == 1 else y.T, SR).T if y.ndim > 1 else B(y, SR)
@functools.lru_cache(maxsize=8)
def _ir(kind="room", seed=5):
    """small honest room: sparse early reflections into a short dense tail, darker with time"""
    dur, dec, pre = {"room": (.45, .16, .004), "studio": (.28, .075, .003), "hall": (2.4, .75, .018)}[kind]; rng = np.random.default_rng(seed); n = n_(dur); t = np.arange(n) / SR; o = []
    for c in range(2):
        x = rng.normal(size=n) * np.exp(-t / dec) * np.clip((t - pre) / (.012 if kind != "hall" else .05), 0, 1); hi = x - sosfilt(butter(1, 2600 / (SR / 2), output="sos"), x); x = sosfilt(butter(1, 5200 / (SR / 2), output="sos"), x - hi * (1 - np.exp(-t / (dec * .45))))
        for k in range(9): i = n_(pre + rng.random() ** 1.4 * (.035 if kind != "hall" else .07)); x[i] += rng.choice([-1, 1]) * (4.5 if kind != "hall" else 3) * np.exp(-i / SR / .03)
        o.append(sosfilt(butter(1, 160 / (SR / 2), "high", output="sos"), x))
    h = np.stack(o, 1); return (h / np.sqrt((h ** 2).sum(0).mean())).astype(np.float32)
def _ends(y):
    """3 ms fade where the buffer stops, 1 ms where it starts: a part may be cut mid-note without a click"""
    y = np.array(y, np.float32); k = min(144, len(y)); j = min(48, len(y))
    if k: y[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]; y[:j] *= np.linspace(0, 1, j, dtype=np.float32)[:, None]
    return y
def _room(x, wet, kind="room", keep=None):
    if wet <= 0: return _ends(to_stereo(x))
    s = to_stereo(x); h = _ir(kind); n = len(s); w = np.stack([fftconvolve(s[:, c], h[:, c])[:n] for c in (0, 1)], 1); return _ends(s + wet * w)
def _pan(x, pan, haas=0.0):
    a = (pan + 1) * math.pi / 4; L, R = x * math.cos(a) * 1.414, x * math.sin(a) * 1.414; k = int(abs(haas) * SR)
    if k:
        if haas > 0: L = np.concatenate([np.zeros(k, np.float32), L[:-k]])
        else: R = np.concatenate([np.zeros(k, np.float32), R[:-k]])
    return np.stack([L, R], 1).astype(np.float32)
def _curve(c, N): return np.interp(np.arange(N) / SR, np.arange(len(c)) / CR, c).astype(np.float32)
def _growl(x, g, M, rng, hum=None):
    """the player sings into the horn: the reed is choked by a second, unsteady low voice, then saturates."""
    if g.max() <= 0: return x
    N = len(x); G = _curve(g, N); n = len(M); h = (hum if hum else 82.) * 2 ** ((_ou(rng, n, .12, .8) + .18 * (M - M.mean())) / 12); ph = 2 * np.pi * _sum(_curve(h, N)) / SR
    m = .62 * np.sin(ph) + .33 * np.sin(2 * ph + .7) + .2 * np.sin(3 * ph + 1.9) + _curve(_ou(rng, n, .008, .22), N); y = x * (1 + G * .72 * m); e = 1 + 2.2 * G
    return ((1 - .75 * G) * y + .75 * G * np.tanh(y * e * 2.4 + .12 * G) / (2.4 * e) * 1.25).astype(np.float32)
@functools.lru_cache(maxsize=2)
def _noises(kind):
    F = sorted(glob.glob(os.path.join(DIR, "saxnoise", kind + "_*.flac"))); return [_read(f) for f in F]

# ------------------------------------------------------------------ saxophone
SAX_STYLES = {   # performance + colour. body/edge/top in dB, drive 0..1
    "funk":   dict(vib=.28, vib_rate=5.5, vib_delay=.22, scoop=.24, dip=3.7, range=35., contour=1.2, lvl_sd=2.4, trem=.8, tail=.16, human=.0055, lay=.004, grit=.55, body=1.0, edge=3.0, top=.5, drive=.42, breath=1.6, comp=.15, dynbias=.10),
    "soul":   dict(vib=.34, vib_rate=4.9, vib_delay=.34, scoop=.32, dip=3.5, range=27., contour=1.2, lvl_sd=1.6, trem=1.1, tail=.30, human=.009, lay=.012, grit=.25, body=2.0, edge=1.0, top=0., drive=.22, breath=2., comp=.2, dynbias=.02, glide=.032),
    "ballad": dict(level=1.25, vib=.30, vib_rate=4.5, vib_delay=.42, scoop=.36, dip=2.8, range=28., contour=1.4, lvl_sd=1.5, trem=1.3, tail=.55, human=.014, lay=.018, grit=0., body=2.5, edge=-1.5, top=-1.5, drive=.08, breath=3.2, comp=.1, dynbias=-.10, glide=.042, sag=.2),
    "scream": dict(vib=.38, vib_rate=6.1, vib_delay=.15, scoop=.38, dip=4.5, range=17., contour=.9, lvl_sd=1.3, trem=.8, tail=.14, human=.006, lay=.0, grit=.9, body=.5, edge=4.5, top=1.5, drive=.75, breath=1.6, comp=.55, dynbias=.22, growl=.35),
    "section":dict(vib=.12, vib_rate=5.2, vib_delay=.4, scoop=.10, dip=4., range=19., contour=.8, lvl_sd=.8, trem=.4, tail=.08, human=.004, lay=.0, grit=.35, body=.5, edge=2.5, top=.5, drive=.3, breath=.4, comp=.35, dynbias=.05)}

def _ceil(x, a=.62, b=.30):
    """round the last few dB so a squeal never jumps past about .92"""
    y = np.abs(x); return np.where(y > a, np.sign(x) * (a + b * np.tanh((y - a) / b)), x).astype(np.float32)

def _airnoise(C, N, rng, lo=1100., hi=7500.):
    """breath that leaks round the mouthpiece: follows the air, not the note, and swells where the tone is soft."""
    x = rng.normal(size=N).astype(np.float32); x = sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x)
    a = np.sqrt(np.clip(C["A"], 0, 2)) * (.35 + .9 * (1 - np.clip(C["D"], 0, 1)) + 2 * C["air"]) ; return (x * _curve(gaussian_filter1d(a, 6), N)).astype(np.float32)

def sax(notes, length_s, seed=0, which="alto", style="funk", **p):
    rng = np.random.default_rng(seed + 101); P = {**PERF, **SAX_STYLES[style], **p}; P["contour"] *= P.get("expr", 1.); P["vib"] *= P.get("expr", 1.); P["scoop"] *= P.get("expr", 1.)
    lo, hi = (49, 80) if which == "alto" else (44, 88); bank = _bank(which); N = n_(length_s)
    if which == "tenor": P["grit"] = 0
    C = _perform(notes, length_s, P, rng); x = _voice(bank, C, length_s, P, rng)[:N]; D = _curve(C["D"], N); A = _curve(C["A"], N)
    # timbre follows the air: brighter than the loud recording when pushed, veiled when whispered; vibrato breathes in the tone too
    g = 10 ** ((np.clip((D - .62) * 15, -7, 6.5) + 1.6 * _curve(C["V"], N)) / 20); x = _shelf(x, g.astype(np.float32), 1500., SR)
    x = _growl(x, np.maximum(C["gr"], C["sq"] * .8), C["M"], rng, P.get("hum", 84. if which == "alto" else 71.))
    if C["sq"].max() > 0:                                             # squeal: the reed splits, a second pitch and torn noise ride on top
        q = _curve(C["sq"], N); f2 = A4 * 2 ** ((_curve(C["M"], N) + 7.06 + _curve(_ou(rng, C["n"], .03, .12), N) - 69) / 12); ph = 2 * np.pi * _sum(f2) / SR
        nz = sosfilt(butter(2, [2200 / (SR / 2), 7800 / (SR / 2)], "band", output="sos"), rng.normal(size=N)); ring = 1 + .11 * np.sin(ph) * q
        x = (x * ring + q * A * .024 * nz * (1 + .8 * np.sign(x) * np.minimum(np.abs(x) * 8, 1))).astype(np.float32)
    x = x + .011 * P["breath"] * _airnoise(C, N, rng)
    # reed drive: asymmetric, level dependent, so loud notes bark
    dr = P["drive"]
    if dr > 0: k = 1 + 5 * dr; y = x * k * 1.6; y = np.tanh(y + .18 * dr) - math.tanh(.18 * dr); x = ((1 - .7 * dr) * x + .7 * dr * y / (k * 1.25)).astype(np.float32)
    x = _eq(x, ("hp", 105. if which == "alto" else 80.), ("pk", 420., P["body"], .8), ("pk", 2600., P["edge"] * .7, .7), ("pk", 5200., P["top"], .9), ("hs", 9500., -2.5))
    if P["comp"] > 0: gc = _comp(np.abs(x), .11, 1 + 3 * P["comp"], .006, .11, SR); x = x * sosfilt(butter(1, 60 / (SR / 2), output="sos"), gc - 1).astype(np.float32) + x
    if C["sq"].max() > 0: x = x * (10 ** (4.5 * _curve(np.clip(C["sq"], 0, 1), N) / 20)).astype(np.float32)      # the top of the climb must also be the loudest thing
    # keys and lungs
    out = np.zeros(N, np.float32); K = _noises("alt_k" if which == "alto" else "ten_k"); BR = _noises("alt_b" if which == "alto" else "ten_b")
    def add(z, t, a):
        i = int(t * SR); z = z * a
        if i < 0: z = z[-i:]; i = 0
        z = z[:max(0, N - i)]; out[i:i + len(z)] += z
    for j, q in enumerate(C["info"]):
        if P.get("keys", 1) and (q["leg"] or rng.random() < .3):
            z = K[int(rng.integers(len(K)))]; z = z[:int(.12 * SR)] * np.exp(-np.arange(min(len(z), int(.12 * SR))) / (.03 * SR)); add(z, q["t"] - .012, .010 * P.get("keys", 1) * (.5 + rng.random()))
        if q["first"] and P.get("inhale", 1) and q["t"] > .3:
            z = BR[int(rng.integers(len(BR)))]; z = z[:int(.42 * SR)]; e = np.sin(np.pi * np.linspace(0, 1, len(z)) ** 1.6) ** 1.2; add(z * e, q["t"] - len(z) / SR - .02, .015 * P["breath"] * P.get("inhale", 1))
    x = x + _eq(out, ("hp", 420.), ("pk", 2600., 3., .8))
    x = x * P["level"] * (1.25 if which == "alto" else 1.35); return _ceil(_room(x, P.get("room", .08 if style != "ballad" else .14), "studio") if P.get("stereo", 1) else to_stereo(x))

# ---- the solo that gets shut in the fridge. beats at 108, G mixolydian. question / silence / climb / squeal / fall / and a sentence it never finishes
SAX_STORY = [
    (.5, .25, 'D4', .62, {"scoop": .6}), (.75, .25, 'F4', .7), (1, .8, 'G4', .9, {"scoop": 1.0, "vib": .15}), (2, .25, 'A4', .68), (2.25, .5, 'B4', .8, {"bend": [(0, -1), (.35, -.9), (.75, 0)]}), (2.75, .25, 'D5', .8),
    (3, .3, 'E5', .82), (3.3, 2.0, 'F5', .92, {"bend": [(0, -.6), (.10, 0), (.78, 0), (1, .55)], "vib": .4, "vib_delay": .45, "dyn": [(0, .92), (.3, .74), (.75, .95), (1, .7)]}),
    # silence. bar 3 asks again, shorter and ruder
    (8.5, .25, 'D4', .74, {"scoop": .5}), (8.75, .25, 'F4', .8), (9, .45, 'G4', 1.0, {"scoop": 1.2, "growl": .5}), (9.5, .22, 'G4', .55, {"tech": "ghost", "tongue": 1}), (9.75, .25, 'Bb4', .82), (10, .25, 'B4', .85), (10.25, .25, 'D5', .85),
    (10.5, .95, 'F5', 1.0, {"scoop": 1.0, "vib": .3, "growl": .35, "fall": 3}),
    # climb: each rung is reached, slipped from, reached again
    (15.5, .25, 'D4', .6), (15.75, .25, 'F4', .62), (16, .25, 'G4', .72), (16.25, .25, 'A4', .62), (16.5, .25, 'Bb4', .7), (16.75, .25, 'B4', .72), (17, .5, 'D5', .88, {"scoop": .8}), (17.5, .25, 'B4', .68), (17.75, .25, 'D5', .74),
    (18, .5, 'E5', .9, {"scoop": .8}), (18.5, .25, 'D5', .7), (18.75, .25, 'E5', .78), (19, .5, 'F5', .94, {"bend": [(0, -1), (.4, 0)], "tongue": 1}), (19.5, .25, 'E5', .74), (19.75, .25, 'F5', .82),
    (20, .5, 'G5', 1.0, {"scoop": 1.2, "growl": .4}), (20.5, .16, 'F5', .76), (20.66, .17, 'G5', .84), (20.83, .17, 'F5', .8), (21, .22, 'G5', .92, {"tongue": 1}), (21.25, .22, 'G5', .84, {"tongue": 1}), (21.5, .25, 'Ab5', .92), (21.75, .25, 'G5', .84),
    (22, .25, 'A5', .95, {"growl": .3}), (22.25, .25, 'G5', .86), (22.5, .25, 'A5', .95, {"growl": .3}), (22.75, .25, 'Bb5', 1.0, {"growl": .4}), (23, .5, 'B5', 1.0, {"growl": .5, "scoop": .8}), (23.5, .5, 'C6', 1.0, {"growl": .6}),
    (24, 2.5, 'D6', 1.05, {"scoop": 2.0, "scoop_t": .16, "squeal": .7, "vib": .32, "vib_rate": 5.6, "vib_delay": .8, "bend": [(0, 0), (.36, 0), (.5, 1), (.62, 1), (.74, 0), (1, 0)], "fall": 14, "fall_time": .62}),
    # quiet again, as if nothing had happened: the question comes back and leans on its last note ...
    (28.5, .25, 'D4', .5, {"scoop": .5}), (28.75, .25, 'F4', .55), (29, .7, 'G4', .7, {"scoop": .9}), (29.75, .25, 'A4', .6), (30, .4, 'B4', .74, {"bend": [(0, -1), (.4, -.8), (.9, 0)]}), (30.5, .25, 'D5', .8),
    (30.75, 1.25, 'F5', .95, {"bend": [(0, -1), (.12, 0), (.35, 0), (1, 1.6)], "dyn": [(0, .85), (1, 1.05)]})]
SAX_STORY_CUT = 31.55            # the fridge door shuts here, mid-bend, on the way from F up to the G it never reaches
SAX_STORY_FINISH = [             # the same breath, finished. beat 0 = the cut
    (0, .55, 'F5', .7, {"bend": [(0, 1.2), (.4, .9), (1, 2)], "vib": 0, "scoop": 0}), (.55, 2.6, 'G5', .74, {"vib": .4, "vib_delay": .6, "dyn": [(0, .7), (.35, .5), (.7, .72), (1, .2)]}),
    (4, .5, 'E5', .55), (4.5, .5, 'Eb5', .6), (5, 1.4, 'D5', .62, {"vib": .3}), (6.5, .5, 'B4', .5), (7, 1, 'A4', .55), (8, .75, 'F4', .45), (8.75, 3.2, 'G4', .5, {"scoop": .8, "vib": .35, "vib_delay": .8, "dyn": [(0, .45), (.5, .5), (1, .05)]})]

# ------------------------------------------------------------------ other solo voices
SOLO = {
    "trumpet":  dict(rng=(52, 86), perf=dict(glide=.016, scoop=.14, vib=.22, vib_rate=5.4, vib_delay=.35, vib_low=.1, dip=5., range=25., stair=.35, drift=.035, contour=1., lvl_sd=1.2, trem=.4, tail=.12, human=.006, dynbias=.08, fall_t=.04, att=.004),
                     eq=[("hp", 150.), ("pk", 1200., 1.5, .8), ("hs", 7000., -1.5)], bright=17., pivot=1500., air=.5, gain=1.),
    "trombone": dict(rng=(34, 70), perf=dict(glide=.065, scoop=.35, scoop_t=.11, vib=.24, vib_rate=4.9, vib_delay=.4, vib_low=.1, dip=3., range=25., stair=0., drift=.05, contour=1.1, lvl_sd=1.2, trem=.5, tail=.14, human=.008, dynbias=.06, fall_t=.045, att=.006),
                     eq=[("hp", 70.), ("pk", 700., 1.5, .8), ("hs", 6000., -1.)], bright=17., pivot=900., air=.4, gain=1.),
    "tuba":     dict(rng=(22, 56), perf=dict(glide=.03, scoop=.12, vib=.06, dip=4., range=20., stair=0., drift=.05, contour=.8, lvl_sd=.9, trem=.3, tail=.08, human=.007, dynbias=.1, att=.006),
                     eq=[("hp", 32.), ("pk", 160., 1.5, .8), ("pk", 900., 2., .9)], bright=14., pivot=500., air=.3, gain=1.1),
    "flute":    dict(rng=(58, 98), perf=dict(glide=.02, scoop=.08, vib=.20, vib_rate=5.3, vib_delay=.22, vib_low=0., vib_am=.38, dip=3., range=21., stair=.7, drift=.04, contour=1., lvl_sd=1., trem=.4, tail=.22, human=.007, kinds=("sus",), att=.012, micro=.5),
                     eq=[("hp", 200.), ("pk", 3000., -1., .8)], bright=9., pivot=2000., air=2.2, gain=.95),
    "violin":   dict(rng=(55, 103), perf=dict(glide=.045, scoop=.10, scoop_t=.05, vib=.05, vib_rate=5.9, vib_delay=.10, vib_ramp=.18, vib_low=0., vib_am=.05, src_vib=.15, flat=.55, dip=1.5, range=20., stair=0., drift=.04, contour=.8, lvl_sd=.8, trem=.2, tail=.18, rel=.09, human=.006, att=.012, fall_t=.03, xf=.03),
                     eq=[("hp", 180.), ("pk", 420., 1.5, .9), ("pk", 2600., -2., .8), ("hs", 6500., -4.)], bright=8., pivot=2000., air=0., gain=1.)}

def _mono_solo(name, notes, length_s, seed, p):
    """one player, dry mono. Notes outside the instrument are folded by octaves."""
    S = SOLO[name]; rng = np.random.default_rng(seed * 7919 + len(name)); P = {**PERF, **S["perf"], **p}; e = P.get("expr", 1.); P["vib"] *= e; P["contour"] *= e; P["scoop"] *= e; lo, hi = S["rng"]
    def fold(q):
        while q < lo: q += 12
        while q > hi: q -= 12
        return q
    notes = [Note(q.t, q.d, fold(q.p), q.v, q.art) for q in notes]; bank = _bank(name); N = n_(length_s)
    C = _perform(notes, length_s, P, rng); x = _voice(bank, C, length_s, P, rng)[:N]; D = _curve(C["D"], N)
    g = 10 ** ((np.clip((D - .6) * S["bright"], -8, 7) + 1.2 * _curve(C["V"], N)) / 20); x = _shelf(x, g.astype(np.float32), S["pivot"], SR)
    x = _growl(x, np.maximum(C["gr"], .6 * C["sq"]), C["M"], rng, P.get("hum", 70.))
    if S["air"]: x = x + .009 * S["air"] * P.get("breath", 1.) * _airnoise(C, N, rng, *((1800., 9000.) if name == "flute" else (900., 6000.)))
    dr = P.get("drive", 0.)
    if dr: k = 1 + 5 * dr; x = ((1 - .7 * dr) * x + .7 * dr * (np.tanh(x * k * 1.6 + .15 * dr) - math.tanh(.15 * dr)) / (k * 1.25)).astype(np.float32)
    return _eq(x, *S["eq"]) * S["gain"], C

def _solo(name, notes, length_s, seed, p):
    x, _ = _mono_solo(name, notes, length_s, seed, p); c = p.get("comp", .25)
    if c: x = x * _comp(np.abs(x), .13, 1 + 3 * c, .008, .12, SR)
    return _room(x * p.get("level", .8) * 1.3, p.get("room", .24), p.get("space", "studio"))
def trumpet(notes, length_s, seed=0, mute=None, **p):
    x = _solo("trumpet", notes, length_s, seed, p)
    if mute == "harmon": x = _eq(x, ("hp", 500.), ("pk", 1700., 9., 2.2), ("pk", 3300., 5., 3.), ("lp", 7500.)) * .7
    elif mute == "plunger": x = _eq(x, ("hp", 280.), ("pk", 950., 7., 1.6), ("hs", 2600., -9.))
    return x
def trombone(notes, length_s, seed=0, **p): return _solo("trombone", notes, length_s, seed, p)
def flute(notes, length_s, seed=0, **p): return _solo("flute", notes, length_s, seed, p)
def violin(notes, length_s, seed=0, **p): return _solo("violin", notes, length_s, seed, p)

# ------------------------------------------------------------------ horn section
_CHAIR = {  # instrument, low, high, pan, gain
    "tpt1": ("trumpet", 57, 86, .30, 1.0), "tpt2": ("trumpet", 55, 82, .48, .8), "tpt3": ("trumpet", 55, 80, .15, .75), "alto": ("alto", 52, 80, -.05, .55), "ten": ("tenor", 47, 74, -.28, .75), "tbn": ("trombone", 41, 68, -.48, .95),
    "tbn2": ("trombone", 39, 65, -.6, .8), "bari": ("tenor", 37, 58, -.15, .7), "tuba": ("tuba", 26, 50, 0., 1.0)}
def _chords(notes, tol=.02):
    G = []
    for q in sorted(notes, key=lambda q: (q.t, -q.p)):
        if G and abs(q.t - G[-1][0].t) < tol: G[-1].append(q)
        else: G.append([q])
    return G
def _fold(q, lo, hi):
    while q < lo: q += 12
    while q > hi: q -= 12
    return q
def _par(jobs, nw=3):
    with ThreadPoolExecutor(nw) as ex: return list(ex.map(lambda f: f(), jobs))

def brass(notes, length_s, style="stab", seed=0, players=None, spread=1., tight=1., **p):
    big = style == "marching"; chairs = players or (["tpt1", "tpt2", "tpt3", "alto", "ten", "tbn", "tbn2", "tuba"] if big else ["tpt1", "tpt2", "alto", "ten", "tbn"]); rng = np.random.default_rng(seed + 55); G = _chords(notes); N = n_(length_s); parts = {c: [] for c in chairs}
    for g in G:
        ps = [q.p for q in g]; nb = len(ps)
        for i, c in enumerate(chairs):
            ins, lo, hi, _, _ = _CHAIR[c]
            if nb == 1: tgt = ps[0] - {"tpt1": 0, "tpt2": 0, "tpt3": 0, "alto": 0, "ten": 12, "tbn": 12, "tbn2": 12, "bari": 24, "tuba": 24}[c]; src = g[0]
            elif c in ("bari", "tuba"): tgt = ps[-1] - 12; src = g[-1]
            elif i < nb: tgt = ps[i]; src = g[i]
            else: k = i % nb; tgt = ps[k] - 12; src = g[k]
            m = _fold(tgt, lo, hi); a = dict(src.art or {}); d = src.d; v = src.v
            if style in ("stab", "fall") or (style == "marching" and "tongue" not in a): a.setdefault("tongue", 1)
            if style == "stab": d = min(d, .30) if not a.get("fall") and not a.get("dyn") and d < .5 else d; a.setdefault("vib", 0.); v = min(1.05, v + .06); a.setdefault("scoop", .25 + .3 * rng.random())
            if style == "fall": a.setdefault("fall", 5 + 4 * rng.random()); a.setdefault("fall_time", .28 + .14 * rng.random()); a.setdefault("vib", 0.); v = min(1.05, v + .08)
            if style == "shake": a.setdefault("trill", (3 if ins == "trumpet" else 2, 6.2 + .8 * rng.random())); a.setdefault("trill_delay", .12); a.setdefault("growl", .22); a.setdefault("vib", 0.)
            if style == "swell": f = min(.16 / max(d, .2), .3); a.setdefault("dyn", [(0, min(1, v)), (f, v * .42), (.55, v * .60), (.94, min(1.08, v + .18)), (1, min(1.08, v + .18))]); a.setdefault("vib", .12)
            parts[c].append(Note(src.t, d, m, v, a))
    base = dict(human=.0045 * tight, tune=.05, vib=.10, contour=.5 if style != "marching" else .8, lvl_sd=.8, tail=.07, scoop=.12, drive=.18, room=0.)
    if big: base.update(human=.013 * tight, tune=.10, lvl_sd=1.4, drive=.28, drift=.08)
    base.update({k: v for k, v in p.items() if k in PERF or k in ("drive", "expr")}); off = {c: rng.normal(0, (.005 if not big else .014) * tight) for c in chairs}; tun = {c: rng.normal(0, .035 if not big else .07) for c in chairs}
    def mk(c, k):
        ins, lo, hi, pan, gn = _CHAIR[c]
        def f():
            L = [Note(max(0, q.t + off[c]), q.d, q.p + tun[c], q.v, q.art) for q in parts[c]]
            if ins in ("alto", "tenor"): x = sax(L, length_s, seed * 31 + k, ins, "section", stereo=0, room=0, inhale=0, **{k_: v for k_, v in base.items() if k_ not in ("drive", "room")})[:, 0] * .8
            else: x, _ = _mono_solo(ins, L, length_s, seed * 31 + k, base)
            return _pan(x * gn, pan * spread, haas=.006 * pan)
        return f
    y = sum(_par([mk(c, k) for k, c in enumerate(chairs)])); y = y * (2.0 / math.sqrt(len(chairs))) * p.get("level", .8)
    m = np.abs(y).max(1); g = _comp(m.astype(np.float32), .30, 2.6, .010, .09, SR); y = y * g[:, None]
    y = _eq(y, ("hp", 90. if not big else 32.), ("pk", 2600., 1.5, .8), ("hs", 5000., 5.0)); y = np.tanh(y * 1.15) / 1.15
    return _room(y, p.get("room", .30 if not big else .34), p.get("space", "room"))

# ------------------------------------------------------------------ strings
@njit(cache=True, fastmath=True, nogil=True)
def _resamp(x, r, n, tab):
    """stereo windowed-sinc playback at speed r"""
    out = np.zeros((n, 2), np.float32); half = tab.shape[1] // 2 - 1; nt = tab.shape[0] - 1; M = len(x)
    for i in range(n):
        y = i * r; b = int(y); q = int((y - b) * nt + .5); b -= half
        if b < 0: continue
        if b + tab.shape[1] >= M: break
        for c in range(2):
            s = 0.0
            for k in range(tab.shape[1]): s += x[b + k, c] * tab[q, k]
            out[i, c] = s
    return out
@functools.lru_cache(maxsize=48)
def _readst(f, sec=0):                                             # sec: read only the first few seconds, in steps of 3 (0 = all)
    x, _ = sf.read(f, frames=int(sec * SR) if sec else -1, dtype="float32", always_2d=True); return np.ascontiguousarray(x if x.shape[1] == 2 else np.repeat(x, 2, 1))
@functools.lru_cache(maxsize=16)
def _ens(kind):
    out = []
    for sec, lo, hi in (("vcsec", 36, 62), ("vlasec", 55, 69), ("vlnsec", 62, 88)):
        for f in sorted(glob.glob(os.path.join(DIR, sec, kind + "__*.flac"))):
            m = re.search(r"_([A-G]s?\d)_v(\d)", os.path.basename(f)); c, o = _pc(m[1]); out.append((12 * (o + 2) + c, int(m[2]), sec, f))
    if kind == "spic":
        for f in sorted(glob.glob(os.path.join(DIR, "ssovln", "1st-violins-stc-*.flac"))): c, o = _pc(re.search(r"-([a-g]s?\d)\.", f)[1]); out.append((12 * (o + 1) + c, 1, "sso", f))
    if kind == "susvib":
        for f in sorted(glob.glob(os.path.join(DIR, "ssovln", "1st-violins-sus-*.flac"))): c, o = _pc(re.search(r"-([a-g]s?\d)\.", f)[1]); out.append((12 * (o + 1) + c, 2, "sso", f))
    if not out: raise missing("winds (string sections)")
    return out
@njit(cache=True, fastmath=True, nogil=True)
def _resampv(x, rc, cs, n, tab):
    """stereo playback along a speed curve rc (one value every cs samples): a whole recorded section can slide, run and fall"""
    out = np.zeros((n, 2), np.float32); W = tab.shape[1]; half = W // 2 - 1; nt = tab.shape[0] - 1; M = len(x); y = float(half + 1); R = len(rc)
    for i in range(n):
        u = i / cs; j = int(u); r = rc[R - 1] if j >= R - 1 else rc[j] + (rc[j + 1] - rc[j]) * (u - j); b = int(y); q = int((y - b) * nt + .5); b -= half
        if b + W >= M: break
        for c in range(2):
            s = 0.0
            for k in range(W): s += x[b + k, c] * tab[q, k]
            out[i, c] = s
        y += r
    return out
def _ens_play(notes, length_s, kind, rng, att=.03, rel=.22, off=.0, only=None, glide=.0, jit=.004):
    """real recorded sections, polyphonic, each note with its own pitch curve (scoop, slide_from, bend, fall)."""
    N = n_(length_s); buf = np.zeros((N + 2 * SR, 2), np.float32); E = _ens(kind); prev = None
    if only: E = [e for e in E if e[2] in only] or E
    for q in sorted(notes, key=lambda q: q.t):
        a = q.art or {}; want = "vcsec" if q.p < 53 else "vlasec" if q.p < 61 else "vlnsec" if q.p < 87 or kind == "trem" else "sso"; C = [e for e in E if e[2] == want] or E; best = min(abs(e[0] - q.p) for e in C); C = [e for e in C if abs(e[0] - q.p) <= best + .1]; top = max(e[1] for e in C)
        C = [e for e in C if (e[1] == top) == (q.v > .5)] or C; m, v, sec, f = C[int(rng.integers(len(C)))]; spic = kind == "spic"; fall = a.get("fall", 0) or 0; ft = a.get("fall_time", .22 + .022 * abs(fall)) if fall else 0.
        rl = rel if q.d > .15 else min(rel, .035); gl_ = min(glide, .22 * q.d); d = 1.0 if spic else max(q.d, .05) + (ft if fall else rl); n = n_(d); tt = np.arange(int(d * CR) + 2) / CR; pc = np.full(len(tt), q.p + rng.normal(0, .03))
        leg = prev is not None and q.t - (prev.t + prev.d) < .04 and abs(q.p - prev.p) <= 7 and not (prev.art or {}).get("fall")
        fr = a.get("slide_from"); fr = float(fr) if fr is not None else (np.clip(prev.p - q.p, -2, 2) * .8 if leg and glide else -a.get("scoop", 0.))
        if fr: pc += fr * np.exp(-(tt / max(.004, a.get("scoop_t", gl_ or .04))) ** 1.4)
        if a.get("bend"): B = sorted(a["bend"]); pc += np.interp(tt / max(q.d, .01), [u for u, _ in B], [w for _, w in B])
        if fall: u = np.clip((tt - q.d) / ft, 0, 1); pc -= fall * u ** 1.35
        x = _readst(f, 3 * math.ceil((d * 1.35 * 2 ** (max(0., float(pc.max()) - m) / 12) + off * 1.5 + .4) / 3)); rc = np.asarray(hz(pc) / (440 * 2 ** ((m - 69) / 12)), np.float64); s0 = int(off * SR * (.6 + .8 * rng.random())) if not spic else int(np.argmax(np.abs(x[:, 0]) > .12) * .8); y = _resampv(x[s0:], rc, float(CS), n, _TAB)
        e = np.ones(len(y)); k = n_(.001 if spic else min(att, .2 * q.d)); e[:k] *= np.linspace(0, 1, k) ** .7; k = min(n_(.25 if spic else (ft + .02 if fall else rl)), len(e)); e[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** (2.4 if fall else 2)
        if a.get("dyn"): b = sorted(a["dyn"]); e = e * np.interp(np.arange(len(e)) / SR / max(q.d, .01), [u for u, _ in b], [db(18 * (z - 1)) for _, z in b])
        else: e = e * db(18 * (q.v - 1))
        i = n_(max(0, q.t + rng.normal(0, jit))); prev = q
        if i < N: y = (y * e[:, None]).astype(np.float32)[:len(buf) - i]; buf[i:i + len(y)] += y
    return buf[:N]

STR_STYLES = {
    "disco":  dict(glide=.030, scoop=.05, vib=.36, src_vib=.14, dip=3., range=17., contour=.6, lvl_sd=.8, tail=.14, rel=.07, att=.008, human=.007, tune=.06, dynbias=.12, _glue=.50, _solo=.42, _spread=.012, _hall=.20, _n=12),
    "legato": dict(glide=.080, scoop=.06, vib=.22, src_vib=.13, dip=1.2, range=22., contour=1.2, lvl_sd=.7, tail=.45, rel=.16, att=.06, human=.012, tune=.05, dynbias=-.05, _glue=.50, _solo=.40, _spread=.018, _hall=.32, _n=10),
    "swell":  dict(glide=.060, scoop=.05, vib=.24, src_vib=.14, dip=1.5, range=24., contour=.3, lvl_sd=.6, tail=.20, rel=.12, att=.05, human=.012, tune=.05, dynbias=.05, _glue=.50, _solo=.40, _spread=.016, _hall=.32, _n=10),
    "spicc":  dict(glide=.012, scoop=.03, vib=0., dip=6., range=18., contour=0., lvl_sd=1.2, tail=0., rel=.05, att=.004, human=.008, tune=.05, dynbias=.1, stacc=True, _glue=.62, _solo=.5, _spread=.010, _hall=.24, _n=6),
    "trem":   dict(glide=.05, scoop=.05, vib=.05, dip=2., range=22., contour=.5, lvl_sd=.6, tail=.25, rel=.12, att=.03, human=.01, tune=.06, dynbias=0., _glue=.8, _solo=.4, _spread=.014, _hall=.32, _n=3)}

def strings(notes, length_s, style="disco", seed=0, octaves="auto", players=None, **p):
    S = {**STR_STYLES[style], **{k: v for k, v in p.items()}}; rng = np.random.default_rng(seed + 303); n = players or S["_n"]; G = _chords(notes); line = max((len(g) for g in G), default=1) == 1; N = n_(length_s); jobs = []; low = []
    if octaves == "auto": octaves = style == "disco" and line
    for k in range(n):
        L = []
        for g in G:
            i = (k * len(g)) // n if len(g) <= n else k; q = g[min(i, len(g) - 1)]; m = q.p
            if line and octaves and k >= math.ceil(n * .55) and m - 12 >= 55: m -= 12
            elif line and not octaves and k >= math.ceil(n * .7) and m - 12 >= 55 and style != "spicc": m -= 12
            a = dict(q.art or {}); d = q.d
            if style == "spicc": d = min(d, .11); a["tech"] = "stac"
            if style == "swell": a.setdefault("dyn", [(0, .30 * q.v), (.85, q.v), (1, q.v * .95)])
            if a.get("fall"): a["fall"] = a["fall"] * (1 + rng.normal(0, .10)); a.setdefault("fall_time", .22 + .022 * abs(a["fall"]) + .05 * rng.random())
            if a.get("scoop"): a["scoop"] = a["scoop"] * (1 + rng.normal(0, .15))
            if m < 55: low.append(Note(q.t, d, m, q.v, a)) if k == 0 or len(g) > 1 else None; continue
            L.append(Note(q.t, d, m, q.v * (1 + rng.normal(0, .02)), a))
        if L:
            pan = (-.75 + 1.5 * k / max(1, n - 1)) * (.9 if not line else 1) + rng.normal(0, .05); o = rng.normal(0, S["_spread"]) ; tu = rng.normal(0, .09); kw = {**{a: b for a, b in S.items() if a in PERF}, "fs": float(1 + rng.normal(0, .04)), "vib_rate": 5.8 + rng.normal(0, .55), "vib_delay": .03 + .15 * rng.random(), "dynbias": S["dynbias"] - (.38 if k % 3 == 2 else 0.)}; kw["vib"] = kw["vib"] * (.7 + .6 * rng.random())
            def f(L=L, k=k, o=o, tu=tu, kw=kw, pan=pan):
                L = [Note(max(0, q.t + o), q.d, q.p + tu, q.v, q.art) for q in L]; x, _ = _mono_solo("violin", L, length_s, seed * 131 + k, kw); return _pan(x, float(np.clip(pan, -.9, .9)), haas=.004 * pan)
            jobs.append(f)
    y = sum(_par(jobs)) if jobs else np.zeros((N, 2), np.float32); y = y * (1.5 / math.sqrt(max(1, len(jobs))))
    kind = {"spicc": "spic", "trem": "trem"}.get(style, "susvib"); gl = S["_glue"]
    if gl > 0:
        H = [q for g in G for q in g]; lo_ = [Note(q.t, q.d, q.p - 12, q.v, q.art) for q in H if q.p - 12 >= 55] if line and octaves else []; dis = style == "disco"; kw = dict(att=S["att"] + (.004 if dis else .012), rel=S["rel"] + (.03 if dis else .08), off=.10 if dis else .03, glide=.028 if dis else .05)
        z = _ens_play(H, length_s, kind, rng, **kw) + (_ens_play(lo_, length_s, kind, rng, **kw) * .9 if lo_ else 0)
        if kind != "trem":                                            # a second, different orchestra, late and swapped left for right, makes it a big section
            hi = [q for q in H + lo_ if q.p >= 55]; kw["jit"] = .007
            if hi: z = z + .8 * _ens_play([Note(q.t + .009, q.d, q.p, q.v, q.art) for q in hi], length_s, kind, rng, only=("sso",), **kw)[:, ::-1]
        nv = float(np.median([len(g) for g in G])) if G else 1.; y = (y * S["_solo"] + z * gl) * min(1., math.sqrt(2.6 / nv)) * (.72 if kind == "spic" else 1.)      # a wide chord is not louder than a line
    y = _eq(y, ("hp", 170. if style == "disco" else 60.), ("pk", 330., 1.5 if style != "disco" else -1., .8), ("pk", 1800., 1.0 if style == "disco" else 0., .7), ("hs", 5500., -2.5 if style != "disco" else -1.5))
    c = _comp(np.abs(y).max(1).astype(np.float32), .22, 2.2 if style == "disco" else 1.4, .015, .16, SR); y = y * c[:, None] * p.get("level", .8) * 1.15
    return _ceil(_room(y, p.get("room", S["_hall"]), p.get("space", "hall")), .75, .24)

# ------------------------------------------------------------------ choir
_VOW = {"oo": "u", "ooh": "u", "u": "u", "oh": "o", "o": "o", "ah": "a", "aah": "a", "a": "a", "eh": "e", "e": "e", "ee": "i", "i": "i", "mm": "m", "m": "m", "hm": "m"}
_CH_RNG = {"S": (60, 83), "A": (55, 74), "T": (47, 69), "B": (38, 62)}
_WHO = {"S": ["female1", "female3", "female4", "female6", "female8", "female2"], "A": ["female5", "female7", "female9", "female2", "female3", "male9"], "T": ["male1", "male3", "male6", "male7", "male11", "male4"], "B": ["male8", "male4", "male2", "male10", "male5", "male7"]}
def _syl_vowel(s):
    s = [c for c in str(s).lower() if c in "aeiou"]; return s[-1] if s else "a"

def choir(notes, length_s, vowel="ah", seed=0, size=16, parts=None, **p):
    rng = np.random.default_rng(seed + 909); G = _chords(notes); N = n_(length_s); nc = int(length_s * CR) + 1; per = max(1, round(size / 4)); L = {k: [] for k in "SATB"}
    for g in G:
        ps = [q.p for q in g]
        for i, k in enumerate("SATB"):
            if parts and k not in parts: continue
            lo, hi = _CH_RNG[k]
            if len(ps) == 1: q = g[0]; m = q.p - (0 if k in "SA" else 12)
            elif len(ps) >= 4: q = g[round(i * (len(ps) - 1) / 3)]; m = q.p
            else: q = g[min(i, len(ps) - 1)] if i < len(ps) else g[-1]; m = q.p - (12 if i >= len(ps) else 0)
            L[k].append(Note(q.t, q.d, _fold(m, lo, hi), q.v, q.art or {}))
    bank = _bank("singers"); W0 = {v: np.zeros(nc) for v in "aeioum"}; tt = np.arange(nc) / CR             # vowel weights over time
    if isinstance(vowel, str): W0[_VOW[vowel]] += 1
    else:
        V = sorted((float(a), _VOW[b]) for a, b in vowel); ts = [a for a, _ in V]
        for v in W0: W0[v] = np.interp(tt, ts, [1. if b == v else 0. for _, b in V])
    seen = set()
    for q in sorted(notes, key=lambda q: q.t):
        a = q.art or {}; vv = a.get("vowel") or (_syl_vowel(a["syl"]) if a.get("syl") and p.get("sing", True) else None)
        if vv is None or round(q.t, 2) in seen: continue
        seen.add(round(q.t, 2)); path = [(0., vv)] if isinstance(vv, str) else sorted(vv); i0 = max(0, int((q.t - .03) * CR)); i1 = min(nc, int((q.t + q.d + .4) * CR)); u = np.clip((tt[i0:i1] - q.t) / max(q.d, .05), 0, 1); f = _ss((tt[i0:i1] - q.t + .03) / .07)
        for v in W0: W0[v][i0:i1] = W0[v][i0:i1] * (1 - f) + f * np.interp(u, [a_ for a_, _ in path], [1. if _VOW[b] == v else 0. for _, b in path])
    P = {**PERF, **dict(glide=.085, scoop=.22, scoop_t=.13, vib=.13, vib_rate=5.3, vib_delay=.35, vib_ramp=.5, vib_low=0., vib_am=.15, dip=1.0, range=24., rel=.16, att=.05, contour=1.1, lvl_sd=.9, trem=.4, tail=.42, tune=.05, drift=.06, stair=0., human=.016, src_vib=.16, flat=.3, xf=.045, dynbias=0., leg_gap=.08), **{k: v for k, v in p.items() if k in PERF}}
    jobs = []
    for pi, k in enumerate("SATB"):
        if not L[k]: continue
        for h in range(per):
            who = _WHO[k][h % 6]; sd = seed * 977 + pi * 50 + h; r2 = np.random.default_rng(sd); fs = 1 + r2.normal(0, .02) + (.02 if h >= 6 else 0); o = r2.normal(0, .020); tu = r2.normal(0, .05); pan = {"S": -.45, "A": .25, "T": -.15, "B": .45}[k] + (h - (per - 1) / 2) * .9 / per * (1 if h % 2 else .8)
            def f(k=k, who=who, sd=sd, fs=fs, o=o, tu=tu, pan=pan, r2=r2):
                B = [s for s in bank if s.who == who]; Q = {**P, "fs": fs, "vib_rate": P["vib_rate"] + r2.normal(0, .35)}
                C = _perform([Note(max(0, q.t + o), q.d, q.p + tu, q.v, q.art) for q in L[k]], length_s, Q, r2); wk = {v: W0[v] for v in "aeio"}; wk["u"] = W0["u"] + W0["m"]
                mor = [([s for s in B if s.kind == v], w if o >= 0 else w, v) for v, w in wk.items() if w.max() > 0]; x = _voice(B, C, length_s, Q, r2, morph=mor)[:N]; D = _curve(C["D"], N); mm = _curve(W0["m"], N)
                if mm.max() > 0: lp = sosfilt(butter(2, 520 / (SR / 2), output="sos"), x).astype(np.float32); x = x * (1 - mm) + lp * mm * 1.2
                uv = _curve(W0["u"] + W0["m"] + .35 * W0["o"], N)                       # the recordings are soloists singing out: tuck the ring of the voice back into a blend
                g = 10 ** (np.clip((D - .74) * 19 - 7.5 * uv, -17, 4) / 20); x = _shelf(x, g.astype(np.float32), 1250., SR)
                x = x + .010 * p.get("breath", 1.) * _airnoise(C, N, r2, 1500., 8500.)
                return _pan(x * {"S": .85, "A": .95, "T": .95, "B": 1.1}[k], float(np.clip(pan, -.95, .95)), haas=.007 * pan)
            jobs.append(f)
    y = sum(_par(jobs)) * (1.7 / math.sqrt(max(1, len(jobs)))) if jobs else np.zeros((N, 2), np.float32)
    hl = p.get("hall_layer", .0)
    if hl > 0:                                                       # a recorded chorus behind them, for size
        z = np.zeros((N + SR, 2), np.float32); F = [(12 * (o + 1) + c, f) for f in sorted(glob.glob(os.path.join(DIR, "chorus", "*.flac"))) for c, o in [_pc(os.path.basename(f)[:-5].split("-")[-1])]]
        for k in "SATB":
            C = [e for e in F if ("female" in e[1]) == (k in "SA")]
            for q in L[k]:
                m, f = min(C, key=lambda e: abs(e[0] - q.p)); x = _readst(f); r = float(hz(q.p) / (440 * 2 ** ((m - 69) / 12))); st = int(.15 * SR); y_ = _resamp(x[st:], r, min(n_(q.d + .5), int((len(x) - st) / r) - 20), _TAB); e = np.minimum(1, np.arange(len(y_)) / (.12 * SR)); kf = min(n_(.5), len(e)); e[-kf:] *= np.cos(np.linspace(0, np.pi / 2, kf)) ** 2
                i = n_(q.t); y_ = (y_ * (e * db(20 * (q.v - 1)))[:, None]).astype(np.float32)[:max(0, len(z) - i)]; z[i:i + len(y_)] += y_
        y = y + z[:N] * hl * .5
    y = _eq(y, ("hp", 85.), ("pk", 300., -1.5, .8), ("pk", 2700., -3.5 if not p.get("ring") else 0., .9), ("hs", 7000., 2.5)); c = _comp(np.abs(y).max(1).astype(np.float32), .28, 1.8, .02, .2, SR)
    return _room(y * c[:, None] * p.get("level", .8), p.get("room", .42), p.get("space", "hall"))

# ------------------------------------------------------------------ whistle
def whistle(notes, length_s, seed=0, **p):
    rng = np.random.default_rng(seed + 404); P = {**PERF, **dict(glide=.085, scoop=.8, scoop_t=.09, vib=.26, vib_rate=5.5, vib_delay=.28, vib_ramp=.45, vib_low=0., vib_am=.42, dip=3.5, range=24., rel=.06, att=.022, contour=1.5, lvl_sd=1.5, trem=.9, tail=.20, stair=0., drift=.05, tune=.04, human=.008, fall_t=.03), **{k: v for k, v in p.items() if k in PERF}}
    N = n_(length_s); C = _perform([Note(q.t, q.d, _fold(q.p, 72, 103), q.v, q.art) for q in notes], length_s, P, rng); f = A4 * 2 ** ((_curve(C["M"] + _ou(rng, C["n"], .006, .035), N) - 69) / 12); ph = 2 * np.pi * _sum(f) / SR; A = _curve(C["A"], N); D = _curve(C["D"], N)
    lp = lambda x, fc, o=2: sosfilt(butter(o, fc / (SR / 2), output="sos"), x)
    y = np.sin(ph) + 10 ** ((-38 + 14 * D) / 20) * np.sin(2 * ph + .6) + 10 ** ((-50 + 14 * D) / 20) * np.sin(3 * ph + 1.1); y = y * (1 + .05 * lp(rng.normal(size=N), 30.) * 20)
    nb = lp(rng.normal(size=N), 170.) * np.cos(ph) + lp(rng.normal(size=N), 170.) * np.sin(ph); nb /= nb.std(); wide = sosfilt(butter(2, [900 / (SR / 2), 5200 / (SR / 2)], "band", output="sos"), rng.normal(size=N)); wide /= wide.std(); br = p.get("breath", 1.)
    env = np.sqrt(np.clip(A, 0, 2)); x = A * y * .22 + .22 * A * nb * .040 * br + env * .0013 * br * wide * (1.4 - .7 * D)
    for q in C["info"]:                                              # the little chiff before the lips lock on
        if not q["leg"]: i = n_(max(0, q["t"] - .018)); z = rng.normal(size=n_(.05)) * np.hanning(n_(.05)); z = lp(z, 6500.) * .012 * br * q["v"]; z = z[:max(0, N - i)]; x[i:i + len(z)] += z
    return _room((x * 1.6 * p.get("level", .8)).astype(np.float32), p.get("room", .30), p.get("space", "room"))

# ------------------------------------------------------------------ demos and self-test:  python -m kw.winds [demo names]
def _backing(G, beats, bass=RIFF, kick=(0, 2.5), snare=(1, 3), hat=.5, seed=5):
    """a plain rhythm section, only so the demos have a floor to stand on."""
    rng = np.random.default_rng(seed); N = n_(G.sec(beats) + .5); y = np.zeros((N, 2), np.float32); t = np.arange(n_(.35)) / SR
    K = np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t / .022)))) * np.exp(-t / .10) * .75; w = rng.normal(size=len(t)); hp = lambda x, f: sosfilt(butter(2, f / (SR / 2), "high", output="sos"), x)
    S = (hp(w, 1500.) * np.exp(-t / .055) * .22 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05) * .3); H = hp(w, 7500.) * np.exp(-t / .018) * .07
    for m in (K, S, H): m[-200:] *= np.linspace(1, 0, 200); m[:24] *= np.linspace(0, 1, 24)
    for bar in range(int(beats // 4)):
        for b in kick: place(y, K.astype(np.float32), G.sec(bar * 4 + b))
        for b in snare: place(y, S.astype(np.float32), G.sec(bar * 4 + b))
        for i in range(int(4 / hat)): place(y, H.astype(np.float32), G.sec(bar * 4 + i * hat), 1. if i % 2 == 0 else .6, .25)
    for q in (G.seq([r for k in range(int(beats // 8)) for r in [(a[0] + 8 * k, *a[1:]) for a in bass]]) if bass else []):
        d = min(q.d, .5); u = np.arange(n_(d + .05)) / SR; f = float(hz(q.p)); z = sum(np.sin(2 * np.pi * f * k * u) / k * np.exp(-u * k / .22) for k in range(1, 13)); z *= np.minimum(1, u / .003) * np.clip((d + .05 - u) / .05, 0, 1); place(y, (z * .20 * q.v).astype(np.float32), q.t)
    return y[:n_(G.sec(beats))]

STAB_DEMO = [(b, d, q, v, a) for b, d, ch_, v, a in [
    (1.0, .22, 'F4 B4 D5 F5', .95, {}), (4.5, .2, 'E4 Bb4 C5 E5', .85, {}), (5.0, .2, 'E4 Bb4 C5 E5', 1., {}), (7.0, .8, 'F4 B4 D5 F5', .95, {"fall": 5}),
    (9.0, .22, 'F4 B4 D5 F5', .95, {}), (9.75, .2, 'F4 B4 D5 F5', .8, {}), (12.5, .2, 'E4 Bb4 C5 E5', .9, {}), (13.0, 1.6, 'E4 Bb4 C5 G5', .7, {"dyn": [(0, .75), (.12, .35), (1, 1.05)]}), (14.75, .2, 'F#4 C5 Eb5 F#5', 1., {}), (15.0, .9, 'G4 B4 D5 G5', 1., {"scoop": 1.0, "fall": 9})] for q in ch_.split()]
DISCO_DEMO = [(0, .5, 'Eb5', .9), (.75, .25, 'D5', .8), (1, .75, 'C5', .85), (2, 1.75, 'Bb4', .9), (4, .5, 'C5', .85), (4.75, .25, 'Bb4', .8), (5, .75, 'Ab4', .85), (6, 1.0, 'G4', .85),
    (7, .125, 'Bb4', .7), (7.125, .125, 'C5', .7), (7.25, .125, 'D5', .74), (7.375, .125, 'Eb5', .78), (7.5, .125, 'F5', .8), (7.625, .125, 'G5', .84), (7.75, .125, 'Ab5', .88), (7.875, .125, 'Bb5', .92),
    (8, 1.5, 'C6', 1.), (9.5, .5, 'Bb5', .85), (10, 1.0, 'G5', .9), (11, 1.0, 'Eb5', .85), (12, .5, 'F5', .85), (12.75, .25, 'G5', .8), (13, .75, 'Ab5', .9), (14, 2, 'F5', .85, {"dyn": [(0, .8), (.2, .6), (1, .95)]}),
    (16, .5, 'Eb5', .9), (16.75, .25, 'D5', .8), (17, .75, 'C5', .85), (18, 1.75, 'Bb4', .9), (20, .5, 'C5', .85), (20.75, .25, 'D5', .8), (21, .75, 'Eb5', .88), (22, 1., 'G5', .9),
    (23, .125, 'F5', .74), (23.125, .125, 'G5', .76), (23.25, .125, 'Ab5', .8), (23.375, .125, 'Bb5', .84), (23.5, .125, 'C6', .86), (23.625, .125, 'D6', .9), (23.75, .125, 'Eb6', .93), (23.875, .125, 'F6', .96),
    (24, 3., 'G6', 1., {"dyn": [(0, 1.), (.3, .85), (1, 1.05)]}), (27, .5, 'F6', .9), (27.5, .5, 'Eb6', .9), (28, 1.5, 'Bb5', .9), (29.5, .5, 'C6', .9), (30, 1.0, 'Eb6', 1., {"scoop": 1., "fall": 14, "fall_time": .6})]
_DB = [(b, .45, m, .9 if b % 1 == 0 else .7) for b, m in [(i * .5, r + (12 if i % 2 else 0)) for k, r in enumerate((27, 32)) for i in range(k * 8, k * 8 + 8)]]
_FIN = [(0, 3.9, q, .5) for q in ('G2', 'D3', 'B3', 'F#4', 'A4', 'D5')] + [(4, 3.9, q, .72) for q in ('C3', 'G3', 'C4', 'Eb4', 'A4', 'D5')] + [(8, 5, q, .98) for q in ('G2', 'D3', 'G3', 'B3', 'D4', 'G4', 'B4', 'G5')]

def _demos():
    from .core import THEME
    F = Grid(108, swing=.54); DI = Grid(122); L8 = F.sec(SAX_STORY_CUT); cut = lambda x: np.concatenate([x[:-96], x[-96:] * np.linspace(1, 0, 96, dtype=np.float32)[:, None], np.zeros((n_(1.), 2), np.float32)])
    TH = Grid(88); FN = Grid(72); X = {}
    X["sax_story_dry"] = (lambda: sax(F.seq(SAX_STORY), L8), F.seq(SAX_STORY))
    X["sax_story_funk"] = (lambda: cut(sax(F.seq(SAX_STORY), L8) * .85 + _backing(F, 32)[:n_(L8)] * .62), None)
    X["sax_finish_ballad"] = (lambda: sax(Grid(66).seq(SAX_STORY_FINISH), Grid(66).sec(12.5), style="ballad", which="tenor"), None)
    X["horns_answer_riff"] = (lambda: brass(F.seq(STAB_DEMO), F.sec(17)) * .62 + np.pad(_backing(F, 16) * .6, ((0, n_(F.sec(17)) - n_(F.sec(16))), (0, 0))), None)
    X["horns_march"] = (lambda: brass(Grid(96).seq(THEME[:9]), Grid(96).sec(17), style="marching"), None)
    X["strings_disco"] = (lambda: strings(DI.seq(DISCO_DEMO), DI.sec(35)) * .85 + np.pad(_backing(DI, 32, [(b, d, m, v) for b, d, m, v in _DB], (0, 1, 2, 3), (1, 3)) * .45, ((0, n_(DI.sec(35)) - n_(DI.sec(32))), (0, 0))), None)
    X["strings_disco_dry"] = (lambda: strings(DI.seq(DISCO_DEMO), DI.sec(35)), DI.seq(DISCO_DEMO))
    X["strings_swell"] = (lambda: strings(FN.seq(_FIN), FN.sec(18), style="swell"), None)
    X["choir_finale"] = (lambda: choir(FN.seq(_FIN), FN.sec(18), [(0, "oo"), (FN.sec(5), "oh"), (FN.sec(7.5), "ah")]), None)
    X["choir_theme"] = (lambda: choir(TH.seq(THEME), TH.sec(31)), None)
    for nm, fn, tr in (("whistle_theme", whistle, 12), ("flute_theme", flute, 12), ("trumpet_theme", trumpet, 0), ("trombone_theme", trombone, -12), ("tenor_theme", functools.partial(sax, which="tenor", style="soul"), -12)):
        X[nm] = (lambda fn=fn, tr=tr: fn(TH.seq(THEME, transpose=tr), TH.sec(30)), TH.seq(THEME, transpose=tr))
    return X

def _pitch_err(x, notes, lo=80, hi=2400, dmin=.09):  # sections are read against a tracker that wants one voice, so octaves are folded by the caller
    """|error| in semitones of the middle of every note, by an independent tracker (praat)."""
    import parselmouth
    pt = parselmouth.Sound(x.mean(1).astype(float), SR).to_pitch_ac(.005, lo, pitch_ceiling=hi); f = pt.selected_array["frequency"]; t = pt.xs(); o = []
    for q in notes:
        a = q.art or {}
        if a.get("tech") == "ghost" or a.get("squeal") or a.get("fall") or q.d < dmin: continue
        s = (t > q.t + .45 * q.d) & (t < q.t + .9 * q.d) & (f > 0)
        if s.sum() < 3: continue
        m = midi(f[s]) - q.p
        if a.get("bend"): b = sorted(a["bend"]); m = m - np.interp((t[s] - q.t) / q.d, [u for u, _ in b], [w for _, w in b])
        o.append(abs(float(np.median(m))))
    return np.array(o)

def _selftest(names=None, out="out/demo/winds"):
    import time
    bad = []
    for k, (f, ref) in _demos().items():
        if names and k not in names: continue
        t0 = time.time(); x = f(); dt = time.time() - t0; pk = float(np.abs(x).max()); edge = float(max(np.abs(x[0]).max(), np.abs(x[-1]).max())); ok = np.isfinite(x).all() and .15 < pk < 1.5 and edge < .02
        flat = int(max((len(list(g)) for v, g in __import__("itertools").groupby(np.abs(x[:, 0]) > pk * .9995) if v), default=0)); ok &= flat < 8; msg = ""
        if ref:
            e = _pitch_err(x, ref, dmin=.15 if k.startswith("str") else .09, lo=190 if k.startswith("str") else 80); octv = np.abs((e + 6) % 12 - 6); msg = f"pitch |err| median {np.median(octv):.3f} p90 {np.percentile(octv, 90):.2f} st, {len(e)} notes"; ok &= np.median(octv) < .12 and np.percentile(octv, 90) < .5
        save(os.path.join(WORK, out, k + ".wav"), x); print(f"{'ok  ' if ok else 'FAIL'} {k:20s} {len(x) / SR:5.1f}s in {dt:5.1f}s peak {pk:.2f} rms {20 * np.log10(x.std() + 1e-9):.1f} flat {flat} {msg}", flush=True)
        if not ok: bad.append(k)
    late = [Note(116., 1.5, 88, .8)]                                 # still in tune two minutes in
    for fn in (whistle, flute, sax): e = _pitch_err(fn([Note(q.t, q.d, q.p - (12 if fn is sax else 0), q.v) for q in late], 118.)[-n_(3.):], [Note(1., 1.5, 88 - (12 if fn is sax else 0), .8)]); assert len(e) and e[0] < .2, (fn.__name__, "drifts on long parts", e)
    a = [Note(.1, .4, 67, .8), Note(.5, .4, 70, .9)]
    for fn in (sax, trumpet, whistle, strings): assert np.array_equal(fn(a, 1.2, seed=3), fn(a, 1.2, seed=3)), fn.__name__ + " is not deterministic"
    for fn in (sax, trumpet, trombone, flute, violin, brass, strings, choir, whistle): z = fn([], .5); assert z.shape == (n_(.5), 2) and np.isfinite(z).all(), fn.__name__ + " fails on an empty part"
    assert not bad, bad; print("winds: all good")

if __name__ == "__main__":
    import sys
    _selftest(sys.argv[1:] or None)
