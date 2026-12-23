"""kw.drums: real kits, synth kits, chopped breaks and the percussion of one kitchen. This docstring is the API.

QUICK START
  from kw.core import *; from kw import drums as D
  g = Grid(108, swing=.54)
  ev = D.groove(g, {"kick": "X..x......xx....", "snare": "....X..o.o..X..o", "hat": "x.8.x.8.x.8.x.6."}, bars=8)
  ev += D.steps(g, "X", "crash", at_beat=0) + D.steps(g, "ttX.", "tom1", at_beat=31)
  x = D.render(ev, g.sec(32) + 1, "funk", seed=1)            # (n,2) float32, peak about 1.0, already glued

FUNCTIONS
  render(pattern, length_s, kit="funk", seed=0, glue=1., room=1., human=1., gain=0., only=None, mute=None, **per_piece) -> (n,2)
      pattern   list of (t_seconds, piece, vel[, art]) or core.Note with art["piece"]. Order does not matter.
      glue 0..1.3  the kit's bus: EQ, parallel compression, soft clip. 0 = raw hits (use 0 for stems you will bus yourself, and for kitchen)
      room 0..3 ambience. human 0..2 scales micro timing, pitch and level drift (kits have their own feel; chip has none). gain in dB.
      only / mute  sets of pieces: render stems with the SAME seed and they line up hit for hit: only={"kick"}, mute={"kick"}
      per_piece  dict per piece for every hit of it:  render(ev, 20, "dub", snare=dict(tune=2, gain=-3), kick=dict(p=33))
  steps(grid, s, piece, at_beat=0., unit=.25, vel=.8, **art) -> events
      X accent, x normal, o ghost (.4), O medium (.6), 1..9 exact level, f flam, d t q = 2 3 4 hits inside the step, . or - rest.
      Spaces and | are ignored. unit in beats (.25 = 16ths). Swing comes from the Grid.  steps(g, "....X..o|.o..X..o", "snare", 16)
  groove(grid, {"kick": "x...", ...}, at_beat=0., bars=1, unit=.25, vel=.8) -> events; every string loops for `bars` 4/4 bars
  kit(name).hit(piece, vel=.8, seed=0, **art) -> (n,2) one dry hit starting at 0, no bus. kit(name).pieces lists the names.
  brk(grid, at=0., beats=16, name="soul", order=None, chop=0., unit=.5, ratio=1.32, tune=0., seed=0, dirt=1., gain=0., gate=1., hp=None, bpm=None)
      The break (`break` is a Python word). A pattern performed on the funk kit at bpm/ratio, bussed, played back faster, sliced.
      Returns audio from t=0 with the break placed at beat `at`; add it with mixdown(). Follows tempo ramps slice by slice.
      Its tempo is grid.bpm(at): on a grid with a tempo map place it with at=, do not render at=0 and shift it (or pass bpm= and a flat Grid).
      name "soul" (4 bars, amen-like), "stairs", "rush" (2 bars). ratio 1..1.5 = how sped-up it sounds. dirt 0..1. gate <1 = choppier.
      chop 0..1 random edits, busier toward each 2-bar end. Or write them: order = slice numbers of `unit` beats, looped:
      "0 1 2 3 4 5 2x4 r3 | 0 1 6+3 - 8 9 10 11" ; nxk = stutter k times, rn = reversed, n+3 / n-5 = semitones, - = rest
      brk(g, 32, 16, "soul", chop=.5, seed=3, hp=120)         # hp keeps it off a sub line
  duck(times, length_s, depth=.8, hold=.03, release=.16) -> (n,1) sidechain gain: bass *= D.duck([e[0] for e in ev if e[1]=="kick"], L)
  clip(x, th=.7, ceil=1.) soft clipper, 2x oversampled.
  drip(p=79, vel=.8, seed=0, wet=0., rise=9., length=.5, plink=.5, sat=1.) -> (n,2)   ONE water drop on note p, attack 4 ms in.
      The bubble starts on p and zips up `rise` semitones as it dies; the ring stays on p. A melody: sat=.3, plink=.3. Useful p 60..98.
      Identical samples for identical (p, vel, seed): cache a few and place() thousands.
  kettle_whistle(length=3., p_from=96, p_to=103, vel=.8, seed=0, breath=.6) -> (n,2) lasts length + .3 s (`from` is a Python word)

ART KEYS (4th item of an event, **art in steps/hit, or per-piece dicts; an unknown key prints one warning)
  gain dB, pan -1..1, tune semitones, decay (seconds to -60 dB, tightens), len (hard cut, s), hp / lp Hz, drive (1..6), rev=1 (reversed, ends on
  the beat), send 0..1 (ambience), choke "name" or None. Synth kits also take the voice's own parameters:
  p (tuned pitch, midi or "G1") for kick / sub / tom / snare body, tau (decay), click, drive, sweep, hold, glide; snare tail, noise, crack.
      steps(g, "X...", "sub", p=31, tau=.6)    default kicks sit on G1, about 50 Hz; dub and house snares have their body at G3 = 200 Hz

KITS  every kit but chip has: crash ride bell tom1 tom2 tom3 hat ohat phat (they choke each other), and percussion:
      shaker shaker_up tamb cabasa guiro guiro_short claves cowbell conga conga_mute tumba bongo_hi bongo_lo agogo_hi agogo_lo
      triangle triangle_mute vibraslap sleigh wood snap handclap stomp
  funk    real 24" kick, 14" snare; dry, compressed 70s. + kick snare rim (rimshot) side buzz clap hat_loose ohat_full.
          Ghosts at vel .2-.4 are really quiet strokes. Best 95-115 bpm, swing .53-.56, glue 1. hat strings like "x.7.x.8." breathe
  house   909-type kick + real beater, 3-layer clap, disco hats. + kick snare clap rim. Best with swing .53, shaker/shaker_up alternating
  garage  short 2-step kick, wooden rimshot snare, closed bright hats. + kick snare rim clap wood. Best 130-134, swing .58-.62
  chip    NES noise channel and triangle drops only, mono, 60 Hz volume steps. kick snare rim clap hat ohat phat ride crash shaker tamb
          cowbell zap tom1-3. Noise pieces cut each other as on the chip, so do kick/toms (triangle). Leave the triangle bass a gap there
  jungle  the funk kit +4.5 semitones and shorter, plus sub clap kick808 cow808 (Memphis). For the break itself use brk()
  dub     modern bass music: 50 Hz kick, 200 Hz snare with noise tail. + kick snare clap rim sub. Halftime: snare on beat 3
  brush   soft bossa: kick (cajon-soft) rim rim2 (cross-stick) snare tap slap (brushes) swirl(length=beat seconds) hat ohat phat.
          About 10 dB quieter than funk on purpose. swirl on quarters + tap ghosts + rim clave
  anthem  real + synthetic layers in a hall. + kick snare clap (26-person crowd) stomp crash2 side hat_loose ohat_full

KITCHEN  render(ev, L, "kitchen", glue=0) or kit("kitchen").hit(piece, vel, seed, **params). CC0 recordings + tuned synthesis.
  fridge_open(rattle, alt 1..4)  fridge_close(rattle, alt 1..3)  door_alarm(p=86, n=3, on, gap, soft)  button_press(p=91, beep)
  toaster_pop(p=75, ring)  microwave_ding(p=96, ring)  microwave_hum(len=4, p=31, clunk)  kettle_whistle(len=3, p_from=96, p_to=103, breath)
  drip(p=79, wet=.35, rise, plink, sat, variant)  tap_water(len=3)  bowl_clink(p=91, ring)  chopsticks(p)  fork  cutlery(len)  drawer(close=0/1)
  knock(p=43, through=.75)  broom_hit_loud(p=40)  lid_tap(p=74)  lid_rattle(len, p, rate, steam)  ice_cube(p=91, ring)  ice_avalanche(len, n)
  rice_shake(len=.19, up=0/1, water)  rice_pour(len)  washer_run(len=4, spin=0/1, hum)  washer_thump(p=31, rattle)  washer_buzzer(p=77, n)
  gain, pan, tune, decay, hp, lp, drive and rev work here too; len and the names above belong to the piece. p takes midi or a name ("Eb5").
      steps(g, "x..x..x...x.x...", "knock", p=40)             # the neighbour's clave on E
      steps(g, "x.x.x.x.", "rice_shake", unit=.25) + steps(g, ".x.x.x.x", "rice_shake", unit=.25, up=1)

TIMING  render() puts the loud part on the beat: shakers, claps, crowd, fridge, drawer, toaster and rice start early by their own lead-in.
  hit() does not: with place() the thunk of fridge_close comes 0.05-0.4 s after its start.

LIMITS  tune beyond +-7 on real drums sounds like a sampler (often good). Real cymbals ring up to 7 s: use len or decay in dense writing.
  First use of a piece builds its bank (1-3 s each on a busy machine), then reads out/cache/drums (about 120 MB, warm now, same samples cold or
  warm; not written when the disk has under 400 MB free). Do not wipe that folder: a cold funk kit takes over a minute under load.
  funk rim and buzz are another drum than snare; no pedal splash; brush swirls are cut from longer strokes: keep them under other parts.
  KITCHEN, what a blind machine listener made of it (one small model, few passes, so a hint and not proof):
    named unprompted: drip, knock, microwave_ding, door_alarm, button_press, bowl_clink, tap_water, microwave_hum, kettle_whistle, drawer.
    picked from a list: toaster_pop, cutlery, lid_rattle, washer_run, broom_hit_loud, fork, lid_tap, washer_buzzer; fridge_close and rice_shake
    in one of two tries. fridge_open and fridge_close alone are heard as a car or cupboard door: put microwave_hum, door_alarm or a line beside them.
    MISSED: ice_avalanche (heard as cutlery), rice_pour (heard as ice). Set them up with ice_cube, tap_water or dialogue.
  brush reads as hand percussion, chip as an electro drum machine. funk: default room = loose and live, room=.3 = tighter and more produced.
Samples are in instruments/drums (not in git). Self-test and demos: python -m kw.drums [pitch pieces render demos] -> out/demo/drums/*.wav"""
from __future__ import annotations
import glob, hashlib, math, os, re, shutil, sys, zlib
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import numpy as np, soundfile as sf
from numba import njit
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfilt, resample_poly, oaconvolve
from kw.core import SR, HOME, WORK, A4, missing, THEME, hz, db, n_, Note, Grid, fade, fit, place, save, silence, mixdown
from kw.core import p as core_p
DIR = os.path.join(HOME, "instruments", "drums")
F32 = np.float32

# =====================================================================================================  dsp helpers
def _st(x): x = np.asarray(x, F32); return np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x
def _rng(*k): return np.random.default_rng([(zlib.crc32(s.encode()) if isinstance(s, str) else int(s)) & 0xffffffff for s in k])
def _t(s): return np.arange(n_(s)) / SR
def _hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), "highpass", output="sos"), x, axis=0).astype(F32)
def _lp(x, f, o=2): return x if f >= SR * .48 else sosfilt(butter(o, f / (SR / 2), output="sos"), x, axis=0).astype(F32)
def _bp(x, a, b, o=2): return sosfilt(butter(o, [a / (SR / 2), min(b, SR * .47) / (SR / 2)], "bandpass", output="sos"), x, axis=0).astype(F32)
def _rbj(kind, f, g=0.0, q=.8):
    A = 10 ** (g / 40); w = 2 * math.pi * f / SR; c, s = math.cos(w), math.sin(w); al = s / (2 * q)
    if kind == "pk": b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    else:
        r = 2 * math.sqrt(A) * al; k = 1 if kind == "ls" else -1
        b = [A * ((A + 1) - k * (A - 1) * c + r), k * 2 * A * ((A - 1) - k * (A + 1) * c), A * ((A + 1) - k * (A - 1) * c - r)]
        a = [(A + 1) + k * (A - 1) * c + r, -k * 2 * ((A - 1) + k * (A + 1) * c), (A + 1) + k * (A - 1) * c - r]
    return np.array([[*(np.array(b) / a[0]), 1, a[1] / a[0], a[2] / a[0]]])
def _eq(x, chain):
    """chain: ('hp',f[,order]) ('lp',f[,order]) ('pk',f,dB,q) ('ls',f,dB) ('hs',f,dB)"""
    for c in chain or ():
        if c[0] == "hp": x = _hp(x, c[1], c[2] if len(c) > 2 else 2)
        elif c[0] == "lp": x = _lp(x, c[1], c[2] if len(c) > 2 else 2)
        else: x = sosfilt(_rbj(c[0], *c[1:]), x, axis=0).astype(F32)
    return x
def _sat(x, drive, os_=4):
    """tanh, oversampled, unity gain for small signals divided back so peaks stay near 1"""
    if drive <= 0: return x
    y = resample_poly(x, os_, 1, axis=0); y = np.tanh(y * drive) / math.tanh(max(drive, .2)) if drive > 1 else np.tanh(y * drive) / drive
    return resample_poly(y, 1, os_, axis=0).astype(F32)[:len(x)]
@njit(cache=True)
def _rs(x, r, n):
    """cubic resample, r = read speed"""
    o = np.zeros((n, x.shape[1]), np.float32); L = len(x)
    for i in range(n):
        p = i * r; k = int(p); f = p - k
        if k + 2 >= L: break
        for c in range(x.shape[1]):
            a = x[k - 1, c] if k > 0 else 0.0; b = x[k, c]; d = x[k + 1, c]; e = x[k + 2, c]
            o[i, c] = b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - e + f * (3 * (b - d) + e - a)))
    return o
def _speed(x, semis):
    r = 2 ** (semis / 12); return _rs(np.concatenate([x, np.zeros((4, x.shape[1]), F32)]), r, int(len(x) / r)) if abs(semis) > 1e-4 else x
@njit(cache=True)
def _modes(n, f, t60, a, ph):
    """sum of damped sines (recursive oscillators)"""
    o = np.zeros(n)
    for m in range(len(f)):
        w = 2 * np.pi * f[m] / 48000.0
        if w >= 3.0: continue
        g = 10.0 ** (-3.0 / (max(t60[m], 1e-3) * 48000.0)); c = 2 * g * np.cos(w); g2 = g * g
        y1 = a[m] * np.sin(ph[m] - w) / g; y2 = a[m] * np.sin(ph[m] - 2 * w) / g2
        for i in range(n):
            y = c * y1 - g2 * y2; o[i] += y; y2 = y1; y1 = y
            if (i & 1023) == 0 and abs(y1) + abs(y2) < 1e-7: break
    return o
def modes(length, f, t60, a, rng=None, ph=None):
    f = np.atleast_1d(np.asarray(f, float)); k = len(f)
    t60 = np.broadcast_to(np.asarray(t60, float), (k,)).copy(); a = np.broadcast_to(np.asarray(a, float), (k,)).copy()
    ph = np.zeros(k) if ph is None and rng is None else (rng.uniform(0, 2 * np.pi, k) if ph is None else np.broadcast_to(np.asarray(ph, float), (k,)).copy())
    return _modes(n_(length), f, t60, a, ph)
def _exp(t, tau, att=0.0):
    e = np.exp(-t / tau); return e * (1 - np.exp(-t / att)) if att > 0 else e
def _osc(f):  # f: array of Hz -> sine
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def _add(o, x, t, g=1.0):
    i = n_(t); x = np.asarray(x); k = min(len(x), len(o) - i)
    if k > 0 and i >= 0: o[i:i + k] += x[:k] * g
    return o
def _pan(x, p):
    x = _st(x)
    if not p: return x
    a = (p + 1) * math.pi / 4; return x * np.array([math.cos(a), math.sin(a)], F32) * F32(math.sqrt(2))
def _lev(x):
    """loudness of a hit: highest 25 ms RMS (max of channels), linear"""
    m = (x.astype(np.float64) ** 2).mean(1); c = np.concatenate([[0], np.cumsum(m)]); w = min(1200, len(m))
    return math.sqrt(max((c[w:] - c[:-w]).max() / w, 1e-16))
def _renv(x, w): return np.sqrt(np.maximum(uniform_filter1d((x.astype(np.float64) ** 2).mean(1), w), 0))
@lru_cache(8)
def _ir(kind):
    """small synthetic rooms: (length, T60 lows, T60 highs, predelay, early count)"""
    L, lo, hi, pre, ne, lpf = dict(dry=(.22, .16, .09, .004, 14, 7000), room=(.6, .42, .22, .009, 22, 8500), wood=(.45, .32, .16, .006, 18, 5500),
                             hall=(2.6, 2.3, 1.1, .024, 30, 7000), plate=(1.6, 1.3, .8, .003, 40, 10500), tile=(1.5, 1.4, .7, .005, 34, 9000))[kind]
    r = _rng(77, kind); t = _t(L); o = np.zeros((len(t), 2))
    for c in range(2):
        w = r.standard_normal(len(t)); a = _lp(w, 900) * 2.2 * 10 ** (-3 * t / lo); b = _hp(w, 900) * 10 ** (-3 * t / hi)
        d = _lp(a + b, lpf) * np.clip(t / .012, 0, 1); d[:n_(pre)] = 0; o[:, c] = d
        for k in range(ne): o[n_(pre + r.uniform(0, .035) * (1 + k / ne)), c] += r.choice([-1, 1]) * 9 * (1 - k / ne) * 10 ** (-3 * (k / ne) * .05 / lo)
    o = _hp(o, 90); return (o / np.sqrt((o ** 2).sum(0)).mean()).astype(F32)
def _verb(x, kind, tail=True):
    return oaconvolve(x, _ir(kind), axes=0).astype(F32)[: None if tail else len(x)]

# =====================================================================================================  sample banks
def _read(path, secs=None):
    with sf.SoundFile(path) as f: r = f.samplerate; x = f.read(-1 if secs is None else int((secs + .3) * r), dtype="float32", always_2d=True)
    if r != SR: g = math.gcd(r, SR); x = resample_poly(x, SR // g, r // g, axis=0).astype(F32)
    return _st(x[:, 0]) if x.shape[1] == 1 else x
class S:
    """sampled piece: first-mic glob + mics [(old, new, dB)] sharing the hit; files are aligned and trimmed together"""
    def __init__(s, pat, mics=(("", "", 0.0),), maxlen=3.0, keep=None, gate=-62): s.pat, s.mics, s.maxlen, s.keep, s.gate = pat, mics, maxlen, keep, gate
    def hits(s): return _raw(s.pat, tuple(s.mics), s.maxlen, s.keep, s.gate)
    def load(s):
        fs = sorted(glob.glob(os.path.join(DIR, s.pat)))
        if s.keep: fs = [f for f in fs if re.search(s.keep, os.path.basename(f))]
        if not fs: raise missing("drums/" + s.pat)
        d = len(DIR) + 1
        def one(f):
            f = f.replace("\\", "/"); xs = [_read(f[:d] + (f[d:].replace(a, b) if a else f[d:]), s.maxlen)[:n_(s.maxlen + .05)] for a, b, _ in s.mics]
            n = max(map(len, xs)); return [np.pad(x, ((0, n - len(x)), (0, 0))) for x in xs]
        with ThreadPoolExecutor(3) as ex: raw = list(ex.map(one, fs))
        # polarity: per extra mic keep the sign that adds in the 60-400 Hz body on most hits
        sg = [1.0] * len(s.mics)
        for m in range(1, len(s.mics)):
            v = 0
            for r in raw:
                a, b = (_bp(q[:n_(.2)].mean(1), 60, 400) for q in (r[0], r[m])); v += np.sign((a * b).sum())
            sg[m] = 1.0 if v >= 0 else -1.0
        out = []
        for r in raw:
            x = sum(q * F32(g * db(mm[2])) for q, g, mm in zip(r, sg, s.mics))
            a = np.abs(x).max(1); on = int(np.argmax(a > .06 * a.max())); on = max(0, on - 48); x = x[on:]
            e = _renv(x, 960); k = np.where(e > e.max() * db(s.gate))[0]
            x = fade(x[: min(k[-1] + 960, n_(s.maxlen)) if len(k) else None], .0004, .03); out.append(x)
        return out
@lru_cache(5)
def _raw(*k): return S(*k).load()
class Y:
    """synthesised piece: fn(vel, rng, **p) rendered at 5 velocities x rr variants"""
    def __init__(s, fn, rr=5, vels=(.25, .45, .65, .85, 1.0), **p): s.fn, s.rr, s.vels, s.p = fn, rr, vels, p
    def hits(s, **over):
        p = {**s.p, **over}; return [fade(_st(s.fn(v, _rng(11, s.fn.__name__, i, j), **p)), .0003, .008) for i, v in enumerate(s.vels) for j in range(s.rr)]
class L:
    """layers: [(source, dB, delay_ms, chain dict)] combined at matching velocity"""
    def __init__(s, *parts, n=24): s.parts, s.n = parts, n
    def hits(s):
        bs = [_Bank(q[0], **(q[3] if len(q) > 3 else {})) for q in s.parts]; out = []
        for k in range(s.n):
            v = (k // 4 + 1) / (s.n // 4); r = _rng(5, k); xs = []
            for b, q in zip(bs, s.parts): xs.append((b.pick(v, r, avoid=(k % 4 - 1,)) * F32(db(q[1]) * v ** b.curve), n_((q[2] if len(q) > 2 else 0) / 1000)))
            n = max(len(x) + d for x, d in xs); o = np.zeros((n, 2), F32)
            for x, d in xs: o[d:d + len(x)] += x
            out.append(o)
        return out
def _desc(s):
    if isinstance(s, S): return repr(("S", s.pat, tuple(s.mics), s.maxlen, s.keep, s.gate))
    if isinstance(s, Y): return repr(("Y", s.fn.__name__, s.fn.__code__.co_code, s.fn.__defaults__, s.rr, s.vels, sorted(s.p.items())))
    return repr(("L", s.n, [(_desc(q[0]), *q[1:]) for q in s.parts]))
CACHE = os.path.join(WORK, "out", "cache", "drums")
_VER = "76d23fc1d9ad9975f0bd9224c3fd0617"                              # key of the bank cache: change it when the dsp, bank or synth code above changes the sound
class _Bank:
    """hits normalised to unit 25 ms RMS, sorted by their natural level; pick() finds the ones that were really played that hard"""
    def __init__(s, src, tune=0.0, eq=(), env=None, snap=0.0, drive=0.0, width=1.0, curve=1.5, room=None, over=None, **_):
        hs = src.hits(**over) if over else src.hits(); s.curve = curve; s.x, s.l = [], []
        for x in hs:
            if tune: x = _speed(x, tune)
            l0 = _lev(x); x = _eq(x, eq); t = np.arange(len(x)) / SR
            if snap: x = x * (1 + (db(snap) - 1) * np.exp(-t / .006))[:, None].astype(F32)
            if env: h, tau = env; x = x * np.exp(-np.maximum(t - h, 0) / tau)[:, None].astype(F32); x = x[:n_(h + tau * 7.5)]
            if width != 1: m = x.mean(1, keepdims=True); x = m + (x - m) * F32(width)
            if drive: pk = np.abs(x).max() + 1e-9; x = _sat(x / pk, drive * (l0 ** .3 if l0 < 1 else 1)) * F32(pk)
            if room: x = np.concatenate([x, np.zeros((n_(room[2]), 2), F32)]); x = x + _verb(x, room[0], False) * F32(room[1])
            s.x.append(fade(x / F32(_lev(x) + 1e-9), .0003, .01)); s.l.append(20 * math.log10(l0 + 1e-9))
        o = np.argsort(s.l); s.x = [s.x[i] for i in o]; s.l = np.array([s.l[i] for i in o]); s.l -= s.l[-3:].mean(); s.last = -1
    @classmethod
    def cached(c, src, o):
        """processed banks live in out/cache/drums as 16-bit flac; the key covers the module's sound code, so an edit rebuilds them"""
        o = {k: v for k, v in o.items() if k in ("tune", "eq", "env", "snap", "drive", "width", "room")}; f = os.path.join(CACHE, hashlib.md5((_VER + str(A4) + _desc(src) + repr(sorted(o.items()))).encode()).hexdigest()[:20])
        try:
            with np.load(f + ".npz") as z: b = c.__new__(c); ix, b.l, pk = z["ix"], z["l"], z["pk"]
            d = sf.read(f + ".flac", dtype="int16", always_2d=True)[0]; assert len(d) == ix[-1]
            b.x = [q.astype(F32) * F32(k / 32768) for q, k in zip(np.split(d, ix[:-1]), pk)]; b.last = -1; return b
        except Exception: pass
        b = c(src, **o); m = int(np.clip(45 * SR / np.mean([len(x) for x in b.x]), 10, 28)); pk = np.array([np.abs(x).max() + 1e-9 for x in b.x])
        if len(b.x) > m: k = np.unique(np.linspace(0, len(b.x) - 1, m).round().astype(int)); b.x = [b.x[i] for i in k]; b.l = b.l[k]; pk = pk[k]
        pk = pk / .999; i16 = [np.round(x / F32(k) * F32(32767)).astype(np.int16) for x, k in zip(b.x, pk)]; b.x = [q.astype(F32) * F32(k / 32768) for q, k in zip(i16, pk)]      # same samples cold and warm
        try:                                                                                        # a full disk only costs speed, never a render
            os.makedirs(CACHE, exist_ok=True); g = f"{f}.{os.getpid()}"
            if shutil.disk_usage(CACHE).free > 4e8:
                sf.write(g + ".flac", np.concatenate(i16), SR, subtype="PCM_16"); np.savez(g + ".npz", ix=np.cumsum([len(x) for x in b.x]), l=b.l, pk=pk); os.replace(g + ".flac", f + ".flac"); os.replace(g + ".npz", f + ".npz")
        except Exception:
            for e in (".flac", ".npz"):
                if os.path.exists(g + e): os.remove(g + e)
        return b
    def pick(s, vel, rng, avoid=()):
        want = max(s.curve * 20 * math.log10(max(vel, .02)), s.l[0]); d = np.abs(s.l - want); k = min(6, max(2, len(d) // 4))
        c = [i for i in np.argsort(d)[:k + len(avoid)] if i not in avoid][:k] or [int(d.argmin())]
        s.last = int(c[int(rng.integers(len(c)))]); return s.x[s.last]

# =====================================================================================================  synthesised drums
def _kick(v, r, f=50.0, sweep=3.6, tp=.018, sweep2=26.0, tp2=.0022, hold=.05, tau=.12, click=.35, drive=1.6, length=.6, p=None, glide=0.0, harm=0.0):
    f = float(hz(p)) if p is not None else f
    t = _t(length); k = .55 + .45 * v; f0 = f * (1 + sweep * k * np.exp(-t / tp) + sweep2 * k * np.exp(-t / tp2)) * 2 ** (glide / 12 * np.clip(t / length, 0, 1))
    ph = 2 * np.pi * np.cumsum(f0) / SR; a = np.where(t < hold, 1.0, np.exp(-np.maximum(t - hold, 0) / tau)) * (1 - np.exp(-t / .0004))
    x = (np.sin(ph) + harm * np.sin(2 * ph) * np.exp(-t / .05)) * a; x = _sat(x.astype(F32) * F32(.5 + .5 * v), drive)
    m = n_(.012); c = _bp(r.standard_normal(m), 1800, 8000) * np.exp(-_t(.012)[:m] / .0016) * click * v; x[:m] += c.astype(F32)
    x *= np.minimum(1, (length - t) / .02).astype(F32); return x * F32(v ** 1.3)
def _noiseburst(r, n, lo, hi, tau, att=.0003): t = np.arange(n) / SR; return _bp(r.standard_normal(n), lo, hi) * _exp(t, tau, att)
def _snare(v, r, f=200.0, f2=1.62, drop=.9, tp=.007, tau=.085, body=1.0, noise=.8, lo=1100, hi=11000, ntau=.07, tail=.0, ttau=.2, tlo=2200, drive=1.4, crack=.4, length=.5, p=None):
    f = float(hz(p)) if p is not None else f
    t = _t(length); n = len(t); d = 1 + drop * (.5 + .5 * v) * np.exp(-t / tp)
    b = _osc(f * d) * np.exp(-t / tau) + .5 * _osc(f * f2 * d) * np.exp(-t / (tau * .6))
    x = body * b * (1 - np.exp(-t / .0003)) + noise * (.5 + .5 * v) * _noiseburst(r, n, lo, hi, ntau) + crack * v * _noiseburst(r, n, 2500, 7000, .006)
    if tail: x += tail * _noiseburst(r, n, tlo, 14000, ttau, .012)
    return _sat(x.astype(F32) * F32(.4 + .6 * v), drive) * F32(v ** 1.2)
def _clap(v, r, f=1150.0, bw=1.6, n=4, gap=.0105, tau=.0055, tail=.075, tailg=.55, length=.4, spread=1.0):
    o = np.zeros((n_(length), 2))
    for c in range(2):
        w = r.standard_normal(len(o)); w = _bp(w, f / bw, f * bw) * 1.3 + .28 * _hp(w, 3500); t = np.arange(len(o)) / SR; e = np.zeros(len(o)); T = .001
        for i in range(n): e += (t >= T) * np.exp(-np.maximum(t - T, 0) / tau) * (.7 + .3 * r.random()); T += gap * r.uniform(.8, 1.2)
        T -= gap; e += (t >= T) * np.exp(-np.maximum(t - T, 0) / tail) * tailg; o[:, c] = w * e
    return o * v ** 1.2
def _metal(v, r, base=540.0, tau=.03, lo=7000, length=.35, noise=.5):
    """six band-limited square partials, the drum-machine cymbal"""
    t = _t(length); x = np.zeros(len(t))
    for q in (1, 1.342, 1.2312, 1.6532, 1.9523, 2.1523):
        f = base * q
        for k in range(1, int(20000 / f) + 1, 2):
            if k * f > lo * .5: x += np.sin(2 * np.pi * k * f * t + r.uniform(0, 6.28)) / k
    x = _hp(x * .7 + noise * r.standard_normal(len(t)), lo, 3); return x * _exp(t, tau * (.7 + .3 * v), .0003) * v ** 1.3
def _rimsyn(v, r, f=1700.0, tau=.009, length=.09):
    x = modes(length, [f * .28, f * .47, f, f * 1.49, f * 2.35], np.array([.05, .05, .045, .03, .02]) * tau / .009, [.5, .45, 1, .5, .25], ph=0.5)
    x[:240] += _bp(r.standard_normal(240), 1500, 6000) * np.exp(-np.arange(240) / 40) * .4; return x * v ** 1.3
def _tomsyn(v, r, f=100.0, tau=.16, length=.7, click=.15, drive=1.3, p=None): return _kick(v, r, f=f, p=p, sweep=.55, tp=.05, sweep2=3, tp2=.004, hold=.02, tau=tau, click=click, drive=drive, length=length)

# ---- NES (2A03) noise and triangle: real LFSR and 4-bit DAC, box-integrated at 192 kHz, then decimated
_NP = (4, 8, 16, 32, 64, 96, 128, 160, 202, 254, 380, 508, 762, 1016, 2034, 4068)
@njit(cache=True)
def _lfsr(n, period, vol, short, seed):
    """n samples at 192 kHz. vol: 4-bit volume per sample"""
    o = np.zeros(n); reg = seed | 1; cyc = 1789773.0 / 192000.0; left = float(period); tap = 6 if short else 1; out = 1.0 if (reg & 1) == 0 else -1.0
    for i in range(n):
        need = cyc; acc = 0.0
        while need > left:
            acc += out * left; need -= left; fb = (reg ^ (reg >> tap)) & 1; reg = (reg >> 1) | (fb << 14); out = 1.0 if (reg & 1) == 0 else -1.0; left = float(period)
        acc += out * need; left -= need; o[i] = acc / cyc * vol[i] / 15.0
    return o
def _nes(v, r, noise=None, tri=None, short=0, frame=1 / 60, length=None, tvol=1.0):
    """noise: [(period index, volume 0..15), ...] per video frame; tri: [Hz, ...] per frame. The two channels are summed like the chip's mixer."""
    fr = int(round(192000 * frame)); N = max(len(noise or ()), len(tri or ())) * fr + 960; o = np.zeros(N)
    if noise:
        reg = int(r.integers(1, 32767)); pos = 0
        for pi, vol in noise:
            q = int(np.clip(round(vol * v ** .8), 0, 15)); o[pos:pos + fr] += _lfsr(fr, _NP[pi], np.full(fr, float(q)), short, reg) * .62; pos += fr; reg = (reg * 5 + 17) & 32767
    if tri:
        f = np.repeat(np.asarray(tri, float), fr); ph = np.cumsum(f) / 192000 + .25; s = 2 * np.abs(2 * (ph % 1) - 1) - 1; o[: len(s)] += np.round(s * 7.5) / 7.5 * tvol * (.6 + .4 * v)
    x = resample_poly(o, 1, 4); return _lp(_hp(x, 35, 1), 14000, 1)
def _tdrop(a, b, n, curve=.62): return list(b + (a - b) * curve ** np.arange(n))

# =====================================================================================================  crowd claps and stomps from solo recordings
@lru_cache(2)
def _solo(kind):
    pats = {"clap": ("body/Samples/body/handclap*.wav", "vcsl/Idiophones/Struck Idiophones/Claps/SoloClap*.wav"), "stomp": ("body/Samples/body/stomp_*.wav",)}[kind]
    out = []
    for q in pats:
        for x in S(q, maxlen=.5).hits(): k = int(np.abs(x).max(1).argmax()); x = x[max(0, k - n_(.012 if kind == "clap" else .03)):]; out.append(fade(x / np.abs(x).max(), .001, .02))
    return out
def _crowd(v, r, kind="clap", people=26, sig=.013, length=.75, air=.35, lead=.035):
    """many different people hitting one beat: near ones loud and bright, far ones late and dull"""
    o = np.zeros((n_(length), 2), F32); src = _solo(kind)
    for i in range(int(people * (.6 + .4 * v))):
        d = r.random() ** 1.5; x = src[int(r.integers(len(src)))]; x = _speed(x, r.uniform(-4, 4)); x = _lp(x, 13000 - 9000 * d, 1)
        _add(o, _pan(x, r.uniform(-1, 1)), max(0, lead + r.normal(0, sig) + d * .012), (1 - .75 * d) * r.uniform(.6, 1))
    return (o + _verb(o, "hall", False) * F32(air * .12)) * F32(v ** 1.2 / 3)

# =====================================================================================================  kit tables
_R, _V, _P, _W = "rusty/Samples/", "virt/Samples/", "virt/Samples/perc/close/", "swirly/Samples/"
def _rk(oh=4, sub="kick_24"): b = {"kick_24": "k", "kick_24_nodamp": "k_nodamp"}[sub]; return S(f"{_R}{sub}/kick/kick/*.flac", [("", "", 0), (f"/kick/kick/{b}", f"/kick/oh/{b}", oh)], 1.2)
def _rs_(art="center", top=0, btm=-5, oh=3, ml=1.5): return S(f"{_R}snare_14/{art}/top/*.flac", [("", "", top), ("/top/", "/btm/", btm), ("/top/", "/oh/", oh)], ml)
def _rh(art, cl=0, oh=3, ml=1.2): return S(f"{_R}hihat_14/{art}/cl/*.flac", [("", "", cl), (f"/{art}/cl/", f"/{art}/oh/", oh)], ml)
def _rt(n, oh=5): return S(f"{_R}tom_{n}/center/cl/*.flac", [("", "", 0), ("/center/cl/", "/center/oh/", oh)], 2.0)
def _vs(art, oh=2, ml=1.5): return S(f"{_V}snaremic/snare/snaremic_snare_{art}_*.flac", [("", "", 0), ("snaremic", "oh", oh)], ml)
_CR = S(_R + "crash_17/cr/oh/*.flac", maxlen=7.0, gate=-50)
_RD, _RB = S(_R + "ride_22/rd/oh/*.flac", maxlen=4.0, gate=-46), S(_R + "ride_22/bl/oh/*.flac", maxlen=3.5, gate=-46)
_CLAPS = S("vcsl/Idiophones/Struck Idiophones/Claps/Clap_rr*.wav", maxlen=.6)
_PERC = {  # shared by every acoustic and electronic kit
    "shaker": (S(_P + "shaker/LShaker_Shake1D*.wav", maxlen=.5), dict(db=-27, pan=.35, curve=1.2, lead=1, env=(.16, .05), eq=[("hp", 2200)], send=.2, spread=3)),
    "shaker_up": (S(_P + "shaker/LShaker_Shake1U*.wav", maxlen=.5), dict(db=-30, pan=.35, curve=1.2, lead=1, env=(.17, .05), eq=[("hp", 2200)], send=.2, spread=3)),
    "tamb": (S(_P + "tambourine/*.wav", maxlen=.6), dict(db=-26, pan=-.35, curve=1.2, lead=1, env=(.12, .07), eq=[("hp", 1500)], send=.25, spread=3)),
    "cabasa": (S(_P + "cabasa/*.wav", maxlen=.5), dict(db=-27, pan=.3, lead=1, env=(.1, .06), eq=[("hp", 1500)], send=.2)),
    "guiro": (S(_P + "guiro/Guiro_Med*.wav", maxlen=.8), dict(db=-24, pan=-.4, lead=0, send=.3)), "guiro_short": (S(_P + "guiro/Guiro_Fast*.wav", maxlen=.5), dict(db=-24, pan=-.4, send=.3)),
    "claves": (S(_P + "claves/*.wav", maxlen=.4), dict(db=-24, pan=-.2, send=.5)), "cowbell": (S(_P + "cowbell/*.wav", maxlen=.7), dict(db=-23, pan=.2, send=.3)),
    "conga": (S(_P + "conga/Conga_22*.wav", maxlen=.8), dict(db=-18, pan=-.25, send=.35)), "conga_mute": (S(_P + "conga/Conga_17*.wav", maxlen=.4), dict(db=-20, pan=-.25, send=.35)),
    "tumba": (S(_P + "tumba/*.wav", maxlen=.9), dict(db=-17, pan=-.15, send=.35)), "bongo_hi": (S(_P + "bongoh/*.wav", maxlen=.5), dict(db=-20, pan=.3, send=.35)),
    "bongo_lo": (S(_P + "bongol/*.wav", maxlen=.6), dict(db=-19, pan=.4, send=.35)), "agogo_hi": (S(_P + "agogo/Agogo_High*.wav", maxlen=.9), dict(db=-25, pan=.4, send=.3)),
    "agogo_lo": (S(_P + "agogo/Agogo_Low*.wav", maxlen=.9), dict(db=-25, pan=.4, send=.3)), "triangle": (S(_P + "triangle/Triangle1_Hit_*.wav", maxlen=2.5, gate=-40), dict(db=-31, pan=-.45, send=.3, choke="tri")),
    "triangle_mute": (S(_P + "triangle/Triangle1_HitM*.wav", maxlen=.4), dict(db=-30, pan=-.45, send=.3, choke="tri")), "vibraslap": (S(_P + "vibraslap/*.wav", maxlen=1.6), dict(db=-24, pan=.4, send=.4)),
    "sleigh": (S(_P + "sleighbells/*.wav", maxlen=.8), dict(db=-28, pan=-.3, send=.3)), "wood": (S("vcsl/Idiophones/Struck Idiophones/Woodblock/wood_click_f*.wav", maxlen=.4), dict(db=-22, pan=.15, send=.4)),
    "snap": (S("body/Samples/body/pinkysnap*.wav", maxlen=.35), dict(db=-23, pan=.1, eq=[("hp", 400)], send=.45)), "handclap": (S("body/Samples/body/handclap*.wav", maxlen=.5), dict(db=-20, send=.5, eq=[("hp", 250)])),
    "stomp": (S("body/Samples/body/stomp_*.wav", maxlen=.6), dict(db=-15, send=.4, lead=1)),
}
_TOMS = {f"tom{i}": (_rt(n), dict(db=d, pan=pn, tune=tn, send=.35, env=(.12, .16), eq=[("pk", 380, -5, 1.0), ("pk", 3500, 3, .8)], snap=4)) for i, n, d, pn, tn in ((1, 14, -13, .35, 3), (2, 15, -12.5, 0, 0), (3, 18, -11.5, -.4, -1))}
_CYM = {"crash": (_CR, dict(db=-24.5, send=.25, curve=1.2, eq=[("hp", 250)])), "ride": (_RD, dict(db=-27, pan=-.1, send=.15, eq=[("hp", 300)])), "bell": (_RB, dict(db=-26, pan=-.1, send=.15, eq=[("hp", 300)]))}
def _swirl(v, r, length=.8, peak=.45):
    """one brush circle on the snare head, `length` seconds, loudest at `peak` of the way round"""
    fs = sorted(glob.glob(os.path.join(DIR, _W + "snare_stir/*.wav")))
    if not fs: raise missing("drums/" + _W + "snare_stir")
    x = _read(fs[int(r.integers(8))]); n = n_(length); k = int(r.integers(n_(.2), max(n_(.2) + 1, len(x) - n - n_(.3)))); u = np.linspace(0, 1, n); e = np.where(u < peak, np.sin(np.pi / 2 * np.minimum(u / peak, 1)) ** 1.3, np.maximum(np.cos(np.pi / 2 * (u - peak) / (1 - peak)), 0) ** .9)
    return _hp(x[k:k + n], 200)[:n] * (.12 + .88 * e)[:len(x[k:k + n]), None].astype(F32)
def _hats(db0, pan=.22, tune=0.0, eq=(("hp", 380),), send=.12, o_env=(.22, .12), c_env=(.05, .05), **k):
    eq = (*eq, ("pk", 1309 * 2 ** (tune / 12), -15, 12)); b = dict(pan=pan, tune=tune, eq=eq, send=send, choke="hat", curve=1.25, **k)
    return {"hat": (_rh("tc"), dict(b, db=db0, env=c_env)), "ohat": (_rh("ho"), dict(b, db=db0 + 1.5, env=o_env)), "phat": (_rh("chik"), dict(b, db=db0 - 2, env=(.06, .05))),
            "hat_loose": (_rh("lc"), dict(b, db=db0 + .5, env=(.09, .08))), "ohat_full": (_rh("open", ml=2.5), dict(b, db=db0 + 1))}
_FSN = dict(tune=2.5, env=(.10, .10), snap=3, eq=[("hp", 135), ("pk", 215, 4, 1.3), ("pk", 370, -8, .9), ("pk", 1900, 3, .9), ("pk", 5000, 3, .8)])
_JKC = dict(send=.3)
KITS = {
 "funk": dict(human=2.6, cents=9, wet=("wood", .42), chain="funk", feel={"snare": .004, "ghost": .005, "hat": -.001}, pieces={
    "kick": (_rk(4), dict(db=-11, env=(.09, .06), snap=5, send=.12, eq=[("pk", 62, 2, 1.2), ("pk", 320, -8, .8), ("pk", 3200, 9, .8)])),
    "snare": (_rs_(btm=-2), dict(_FSN, db=-11.5, send=.5)), "rim": (_vs("rimshot"), dict(db=-13, tune=0, env=(.08, .09), send=.5, eq=[("hp", 120), ("pk", 700, -2, 1)])),
    "side": (_rs_("sidestick"), dict(db=-19, env=(.05, .06), send=.5, eq=[("hp", 160)])), "buzz": (_vs("buzz"), dict(db=-15, send=.45, eq=[("hp", 120)])),
    "clap": (_CLAPS, dict(db=-17, send=.5, eq=[("hp", 350)])), **_hats(-26), **_CYM, **_TOMS, **_PERC}),
 "house": dict(human=.9, cents=3, wet=("plate", .16), chain="house", feel={}, pieces={
    "kick": (L((Y(_kick, f=50, tau=.115, click=.3, drive=1.9), 0, 0), (_rk(4), -13, 0, dict(eq=[("hp", 900)], env=(.004, .012), snap=4))), dict(db=-9, send=0, curve=1.3, choke="kick")),
    "snare": (L((Y(_snare, f=196, tau=.06, body=.8, noise=1.0, ntau=.075, lo=1500), 0), (_rs_("rimshot"), -6, 0, dict(tune=3, env=(.05, .05), eq=[("hp", 200)]))), dict(db=-14, send=.5)),
    "clap": (L((Y(_clap), 0), (_CLAPS, -2, 0, dict(tune=1, eq=[("hp", 500)], env=(.05, .06))), (Y(_clap, f=1500, gap=.008, n=3), -6, 3)), dict(db=-14.5, send=.75, curve=1.2, spread=2)),
    "rim": (Y(_rimsyn), dict(db=-20, pan=-.15, send=.5)), "snap": _PERC["snap"], **_CYM,
    "hat": (L((_rh("tc"), 0, 0, dict(eq=[("hp", 5000)])), (Y(_metal, tau=.022), -7)), dict(db=-26, pan=.12, choke="hat", env=(.018, .022), curve=1.2, send=.08)),
    "ohat": (L((_rh("ho"), 0, 0, dict(eq=[("hp", 4200)])), (Y(_metal, tau=.16, length=.6), -7)), dict(db=-21.5, pan=.12, choke="hat", env=(.13, .07), curve=1.2, send=.12, drive=.8)),
    "phat": (_rh("chik"), dict(db=-28, pan=.12, choke="hat", env=(.04, .04), eq=[("hp", 3000)], send=.08)),
    **{f"tom{i}": (Y(_tomsyn, f=f), dict(db=-13, pan=pn, send=.3, curve=1.3)) for i, f, pn in ((1, 200, .3), (2, 150, 0), (3, 100, -.3))}, **{k: v for k, v in _PERC.items() if k != "snap"}}),
 "garage": dict(human=1.2, cents=5, wet=("room", .22), chain="garage", feel={"snare": .002}, pieces={
    "kick": (L((Y(_kick, f=56, sweep=4.6, tp=.011, hold=.035, tau=.06, click=.5, drive=2.1, length=.35), 0), (_rk(0), -9, 0, dict(tune=4, eq=[("hp", 250)], env=(.012, .02), snap=6))), dict(db=-9.5, send=.05, choke="kick", curve=1.3)),
    "snare": (L((_vs("rimshot"), 0, 0, dict(tune=3.5, env=(.035, .04), eq=[("hp", 170), ("pk", 1100, 3, 1)])), (Y(_snare, f=235, tau=.045, noise=.9, ntau=.05, lo=1800, crack=.7), -3), (_CLAPS, -9, 4, dict(tune=3, eq=[("hp", 900)], env=(.03, .04)))), dict(db=-12.5, send=.6, eq=[("pk", 235, 2.5, 1.0)])),
    "rim": (L((_vs("crossstick"), 0, 0, dict(tune=2)), (Y(_rimsyn, f=1500), -5)), dict(db=-18, env=(.03, .04), send=.6, pan=-.1, eq=[("hp", 250)])),
    "clap": (L((Y(_clap, f=1300, gap=.007), 0), (_CLAPS, 0, 0, dict(tune=2, eq=[("hp", 700)]))), dict(db=-16, env=(.05, .05), send=.7)), "wood": (_PERC["wood"][0], dict(db=-20, pan=.25, tune=2, send=.6)),
    "hat": (L((_rh("tc"), 0, 0, dict(tune=3, eq=[("hp", 4500)])), (Y(_metal, tau=.014, base=620), -9)), dict(db=-31, pan=.18, choke="hat", env=(.014, .022), curve=1.3, send=.15, eq=[("hs", 9000, -4)])),
    "ohat": (_rh("ho"), dict(db=-26.5, pan=.18, tune=1, choke="hat", env=(.08, .05), eq=[("hp", 3400), ("hs", 9000, -4)], send=.2)), "phat": (_rh("chik"), dict(db=-27, pan=.18, choke="hat", env=(.04, .04), eq=[("hp", 2000)], send=.2)),
    **_CYM, **_TOMS, **{k: ((v[0], dict(v[1], db=v[1]["db"] - 3)) if k.startswith("shaker") else v) for k, v in _PERC.items() if k != "wood"}}),
 "chip": dict(human=0, cents=0, wet=None, chain=None, feel={}, pure=1, pieces={k: (Y(_nes, rr=3, vels=(.3, .5, .7, .85, 1.0), **kw), dict(db=d, curve=1.0, choke=c, pan=0, send=0, level=0)) for k, d, c, kw in (
    ("kick", -8, "tri", dict(tri=[392, 196, 131, 98, 73, 60, 54, 50, 50, 50, 50], noise=[(9, 12), (11, 5)])), ("snare", -15.5, "noise", dict(noise=[(5, 15), (4, 12), (5, 10), (5, 8), (6, 6), (6, 5), (6, 4), (6, 3), (6, 2), (6, 1)], tri=_tdrop(260, 120, 4, .6), tvol=.9)),
    ("rim", -18, "noise", dict(noise=[(4, 14), (3, 5)], short=1, frame=1 / 120)), ("clap", -17, "noise", dict(noise=[(4, 14), (4, 3), (4, 13), (4, 3), (4, 14), (4, 9), (4, 6), (4, 4), (4, 3), (4, 2), (4, 1)], frame=1 / 100)),
    ("hat", -28, "noise", dict(noise=[(1, 9), (0, 4), (0, 2)], frame=1 / 90)), ("ohat", -26.5, "noise", dict(noise=[(1, 9), (1, 8), (1, 7), (1, 6), (1, 5), (1, 4), (1, 3), (1, 2), (1, 2), (1, 1)])),
    ("phat", -26, "noise", dict(noise=[(2, 6), (2, 2)], frame=1 / 90)), ("ride", -25, "noise", dict(noise=[(2, 8), (1, 6), (1, 4), (1, 3), (1, 2), (1, 1)], short=1)),
    ("crash", -17, "noise", dict(noise=[(3 if i > 2 else 5, max(1, round(15 * .93 ** i))) for i in range(46)])), ("shaker", -27, "noise", dict(noise=[(1, 3), (1, 7), (1, 3)], frame=1 / 80)),
    ("tamb", -26, "noise", dict(noise=[(1, 9), (0, 6), (1, 5), (0, 3), (1, 2)], short=1, frame=1 / 90)), ("cowbell", -21, "noise", dict(noise=[(8, 11), (8, 7), (8, 4), (8, 2)], short=1)),
    ("zap", -14, "tri", dict(tri=_tdrop(2400, 60, 14, .78))), ("tom1", -12, "tri", dict(tri=_tdrop(420, 170, 11, .72), noise=[(7, 7)])), ("tom2", -12, "tri", dict(tri=_tdrop(320, 118, 12, .72), noise=[(8, 7)])), ("tom3", -11.5, "tri", dict(tri=_tdrop(240, 78, 13, .72), noise=[(9, 7)])))}),
 "dub": dict(human=.6, cents=2, wet=("plate", .2), chain="dub", feel={}, pieces={
    "kick": (L((Y(_kick, f=50, sweep=5.2, tp=.014, sweep2=40, tp2=.0025, hold=.07, tau=.1, click=.5, drive=3.0, length=.55), 0), (_rk(2), -9, 0, dict(tune=2, eq=[("hp", 1200)], env=(.006, .015), snap=6)), (Y(_kick, f=100, sweep=2, tp=.02, hold=.02, tau=.045, drive=2.5, length=.3), -6)), dict(db=-7.5, send=.06, choke="kick", curve=1.3)),
    "snare": (L((Y(_snare, f=200, tau=.095, drop=1.3, body=1.25, noise=.9, ntau=.06, tail=.55, ttau=.17, drive=2.2, crack=.8, length=.9), 0), (_rs_("rimshot"), -5, 0, dict(tune=4, env=(.05, .07), snap=6, eq=[("hp", 240)])), (_CLAPS, -8, 2, dict(eq=[("hp", 900)], env=(.05, .07)))), dict(db=-8.5, send=.8, curve=1.3)),
    "clap": (L((Y(_clap, tail=.14, tailg=.8, length=.8), 0), (_CLAPS, 0, 0, dict(eq=[("hp", 500)]))), dict(db=-13, send=.9)), "rim": (Y(_rimsyn, f=1900), dict(db=-19, send=.8)),
    "sub": (Y(_kick, rr=1, vels=(.5, 1.0), sweep=1.8, tp=.03, sweep2=8, hold=.25, tau=.38, click=.12, drive=1.5, length=1.8), dict(db=-9, choke="kick", curve=1.2, send=0)),
    "hat": (L((_rh("tc"), 0, 0, dict(tune=2, eq=[("hp", 6000)])), (Y(_metal, tau=.016, base=600), -3)), dict(db=-28.5, pan=.1, choke="hat", env=(.016, .02), curve=1.3, send=.12, eq=[("hs", 8500, -6)])),
    "ohat": (L((_rh("ho"), 0, 0, dict(tune=1, eq=[("hp", 5000)])), (Y(_metal, tau=.2, length=.7), -4)), dict(db=-27, pan=.1, choke="hat", env=(.16, .09), curve=1.3, send=.25, eq=[("hs", 8500, -6)])),
    "phat": (_rh("chik"), dict(db=-28, choke="hat", env=(.04, .04), eq=[("hp", 3000)], send=.1)), **_CYM, **{f"tom{i}": (Y(_tomsyn, f=f, tau=.2, drive=2.2), dict(db=-10, pan=pn, send=.5, curve=1.3)) for i, f, pn in ((1, 150, .4), (2, 112, 0), (3, 75, -.4))}, **_PERC}),
 "brush": dict(human=5.0, cents=10, wet=("wood", .3), chain="brush", feel={"rim": .003}, pieces={
    "kick": (S(_W + "cajon_kick/*_front.wav", [("", "", 0), ("_front", "_rear", 0)], .8), dict(db=-20.5, send=.2, env=(.08, .07), eq=[("hp", 48), ("lp", 3200), ("pk", 72, 2, 1), ("pk", 190, -4, .9)], curve=1.2)),
    "snare": (S(_W + "snare_main/*_top.wav", [("", "", 0), ("_top", "_btm", -3)], .9), dict(db=-14, send=.35, curve=1.1, eq=[("hp", 150), ("pk", 420, -3, .9), ("pk", 3500, 2.5, .8)])), "slap": (S(_W + "snare_dig/*_top.wav", [("", "", 0), ("_top", "_btm", -3)], .9), dict(db=-13, send=.35, curve=1.1, eq=[("hp", 150), ("pk", 420, -3, .9), ("pk", 3500, 2.5, .8)])),
    "tap": (S(_R + "snare_14/brush/top/*.flac", [("", "", 0), ("/top/", "/oh/", 4)], .9), dict(db=-15, send=.35, curve=1.1, eq=[("hp", 170), ("pk", 420, -3, .9), ("pk", 3500, 3, .8)])),
    "swirl": (Y(_swirl, rr=6, vels=(.8,)), dict(db=-31.5, send=.3, curve=1.0, pan=.1, eq=[("pk", 1200, -3, .8), ("lp", 7500)])),
    "rim": (_rs_("sidestick", 0, -8, 3), dict(db=-17, env=(.045, .05), send=.7, pan=-.15, curve=1.2, eq=[("hp", 220), ("pk", 1700, 2, 1)])), "rim2": (_vs("crossstick"), dict(db=-17, env=(.05, .05), send=.7, pan=-.15, curve=1.2, eq=[("hp", 200)])),
    "hat": (_rh("tc_brush"), dict(db=-23, pan=.25, choke="hat", curve=1.1, env=(.07, .06), eq=[("hp", 500)], send=.2)), "ohat": (_rh("cl_brush"), dict(db=-22, pan=.25, choke="hat", curve=1.1, env=(.15, .1), eq=[("hp", 500)], send=.2)),
    "phat": (S(_W + "hat_foot/*.wav", maxlen=.5), dict(db=-25, pan=.25, choke="hat", curve=1.1, eq=[("hp", 350)], send=.25)),
    **{k: (s, dict(d, db=d["db"] - 2)) for k, (s, d) in {**_CYM, **_TOMS}.items()}, **{k: (s, dict(d, db=d["db"] + (-2.5 if k.startswith("shaker") else -2))) for k, (s, d) in _PERC.items()}}),
 "anthem": dict(human=1.5, cents=5, wet=("hall", .2), chain="anthem", feel={}, pieces={
    "kick": (L((_rk(5), 0, 0, dict(env=(.08, .07), snap=6, eq=[("pk", 300, -6, .9), ("pk", 3500, 8, .8)])), (Y(_kick, f=50, tau=.1, click=.4, drive=2.2), -1)), dict(db=-9, send=.12, choke="kick", curve=1.3)),
    "snare": (L((_rs_(), 0, 0, dict(_FSN, tune=1)), (_vs("rimshot"), -4, 0, dict(tune=1, eq=[("hp", 200)])), (Y(_snare, f=200, tau=.08, tail=.5, ttau=.16, drive=2, length=.8), -4), (_CLAPS, -9, 3, dict(eq=[("hp", 700)]))), dict(db=-10, send=.6, curve=1.3)),
    "clap": (Y(_crowd, rr=4, vels=(.5, .75, 1.0)), dict(eq=[("pk", 3200, -2.5, .8)], db=-15, send=.5, curve=1.2, lead=1)), "stomp": (L((Y(_crowd, rr=4, vels=(.5, 1.0), kind="stomp", people=18, sig=.012, lead=.06), 0), (Y(_kick, f=50, sweep=1.5, tau=.12, drive=2), -3, 58), n=12), dict(db=-11, send=.5, lead=1, curve=1.2)),
    "crash2": (_CR, dict(db=-22, tune=-2.5, pan=-.5, send=.3, curve=1.2, eq=[("hp", 220)])), "side": (_rs_("sidestick"), dict(db=-18, env=(.05, .06), send=.6, eq=[("hp", 160)])),
    **_hats(-24, eq=(("hp", 500), ("hs", 8000, 2))), **{**_CYM, "crash": (_CR, dict(db=-21, pan=.4, send=.3, curve=1.2, eq=[("hp", 220)]))}, **{k: (s, dict(d, db=d["db"] + 2.5, env=(.18, .2), send=.6)) for k, (s, d) in _TOMS.items()}, **{k: v for k, v in _PERC.items() if k != "stomp"}}),
}
KITS["jungle"] = dict(KITS["funk"], human=1.0, wet=("room", .3), chain="jungle", feel={}, pieces={**{k: (s, dict(d, tune=d.get("tune", 0) + 4.5, env=tuple(e * .72 for e in d["env"]) if d.get("env") else None)) for k, (s, d) in KITS["funk"]["pieces"].items() if k not in _PERC}, **_PERC,
    "sub": KITS["dub"]["pieces"]["sub"], "clap": KITS["garage"]["pieces"]["clap"], "kick808": (Y(_kick, sweep=2.4, tp=.022, hold=.06, tau=.2, click=.3, drive=2.4, length=.8), dict(db=-9, choke="kick", curve=1.2, send=0)),
    "cow808": (Y(lambda v, r, f=540.0: modes(.4, np.outer([f, f * 1.48], [1, 3, 5, 7]).ravel(), .32, np.tile([1, .33, .2, .14], 2), rng=r) * v), dict(db=-24, pan=.2, send=.3))})
_CHAINS = {  # (hp, eq, threshold dB, ratio, attack ms, release ms, parallel mix, drive, top lp)
    "funk": (30, [("pk", 85, 1, .9), ("pk", 360, -3, .8), ("pk", 1700, 1.5, .8), ("pk", 4200, .5, .7), ("hs", 9500, -1.5)], -30, 8, 9, 70, .62, 1.7), "house": (28, [("pk", 300, -1.5, .8), ("hs", 9000, 1)], -22, 4, 12, 110, .45, 1.3),
    "garage": (30, [("pk", 380, -1.5, .9), ("hs", 10000, -1)], -24, 5, 9, 80, .5, 1.4), "dub": (24, [("pk", 320, -2, .8), ("hs", 9000, -1.5)], -24, 5, 10, 120, .5, 1.5), "brush": (40, [("pk", 300, -2, .8), ("hs", 6500, -2)], -30, 2, 15, 200, .3, 0),
    "anthem": (28, [("pk", 350, -2, .8), ("pk", 90, 1, 1), ("hs", 8000, 1.5)], -26, 6, 9, 110, .55, 1.5), "jungle": (55, [("pk", 180, 2, .9), ("pk", 500, -2, .9), ("pk", 3000, .5, .7), ("hs", 7000, -5)], -24, 6, 6, 55, .5, 1.6)}

# =====================================================================================================  engine
_TOLD = set()
_GEN = {"gain", "pan", "tune", "decay", "len", "hp", "lp", "drive", "rev", "send", "choke"}
def _voice(s):
    if isinstance(s, Y): return set(s.fn.__code__.co_varnames[2:s.fn.__code__.co_argcount])
    return set().union(*(_voice(q[0]) for q in s.parts)) if isinstance(s, L) else set()
def _over(s, o):
    if isinstance(s, L): return L(*((_over(q[0], o), *q[1:]) if isinstance(q[0], Y) else q for q in s.parts), n=12)
    mine = {k: v for k, v in o.items() if k in _voice(s)}; return Y(s.fn, rr=s.rr if s.fn is _swirl else 2, vels=(.3, .65, 1.0) if s.fn is not _swirl else s.vels, **{**s.p, **mine})
@lru_cache(512)
def _bank(kit_, piece, over=()):
    src, o = KITS[kit_]["pieces"][piece]
    if over: src = _over(src, dict(over))
    b = _Bank.cached(src, o); b.o = o; b.curve = o.get("curve", 1.5); b.leads = [0.0] * len(b.x)
    if o.get("lead"):
        for i, x in enumerate(b.x): e = _renv(x, 240) ** 2; b.leads[i] = float(np.argmax(e > .55 * e.max())) / SR
    return b
@njit(cache=True)
def _tilt(x, k):
    a = 1 - np.exp(-2 * np.pi * 2500 / 48000.0); l = np.zeros(x.shape[1], np.float32)
    for i in range(len(x)):
        for c in range(x.shape[1]): l[c] += a * (x[i, c] - l[c]); x[i, c] += k * (x[i, c] - l[c])
    return x
class Kit:
    """kit('funk').hit('snare', .8, seed) -> (n,2). .pieces lists the names."""
    def __init__(s, name):
        if name not in KITS and name != "kitchen": raise KeyError(f"unknown kit {name!r}; have {sorted(KITS) + ['kitchen']}")
        s.name = name; s.pieces = sorted(KITCHEN if name == "kitchen" else KITS[name]["pieces"])
    def hit(s, piece, vel=.8, seed=0, **p): return s._make(piece, vel, _rng(seed, piece), **p)[0]
    def _make(s, piece, vel, r, avoid=(), micro=1.0, **p):
        """-> audio, lead seconds, info"""
        vel = float(np.clip(vel, .02, 1.25)); gain = p.pop("gain", 0.0); p.update({k: core_p(p[k]) for k in ("p", "p_from", "p_to") if isinstance(p.get(k), str)})
        if s.name == "kitchen": x, lead, o = _kit_piece(piece, vel, r, p); pan = p.get("pan", o.get("pan", 0)); return _pan(x * F32(db(gain)), pan), lead, dict(o, last=-1)
        if piece not in KITS[s.name]["pieces"]: raise KeyError(f"kit {s.name!r} has no {piece!r}; pieces: {s.pieces}")
        K = KITS[s.name]; src = K["pieces"][piece][0]; ov = ()
        ov = tuple(sorted((k, p.pop(k)) for k in list(p) if k in _voice(src) and not (k == "drive" and isinstance(src, L)))); no = [k for k in p if k not in _GEN]
        if no and (s.name, piece, *no) not in _TOLD: _TOLD.add((s.name, piece, *no)); print(f"drums: {s.name}/{piece} ignores art key {no}; it takes {sorted(_GEN)} {sorted(_voice(src))}", file=sys.stderr)
        if not K.get("pure"): vel = float(np.clip(vel * (1 + r.normal(0, .035) * micro), .02, 1.25))
        b = _bank(s.name, piece, ov); o = b.o; x = b.pick(vel, r, avoid); lead = b.leads[b.last]; last = b.last
        cents = K["cents"] * micro * r.normal(); tune = p.get("tune", 0) + cents / 100 * 1.0
        if abs(tune) > .003: x = _speed(x, tune); lead /= 2 ** (tune / 12)
        g = db(o["db"] + gain + (0 if K.get("pure") else r.normal(0, .45) * micro)) * vel ** b.curve; x = x * F32(g)
        if not K.get("pure"): x = _tilt(x.copy(), r.normal(0, .06) * micro + .0)
        if "decay" in p: t = np.arange(len(x)) / SR; x = x * (10 ** (-t / p["decay"]))[:, None].astype(F32); x = fade(x[: n_(p["decay"] * 3.2)], 0, .01)
        if "hp" in p: x = _hp(x, p["hp"])
        if "lp" in p: x = _lp(x, p["lp"])
        if p.get("drive"): k = np.abs(x).max() + 1e-9; x = _sat(x / k, p["drive"]) * F32(k)
        if "len" in p: x = fade(x[: n_(p["len"])], 0, min(.01, p["len"] / 3))
        if p.get("rev"): x = fade(x[::-1].copy(), .005, .003); lead = len(x) / SR - .004
        pan = p.get("pan", o.get("pan", 0)); sp = o.get("spread", 0)
        return _pan(x, float(np.clip(pan + (r.normal(0, .02 * sp) if sp else 0), -1, 1))), lead, dict(o, last=last)
@lru_cache(None)
def kit(name): return Kit(name)
def _events(pattern):
    out = []
    for e in pattern:
        if isinstance(e, Note): a = dict(e.art); out.append((e.t, a.pop("piece"), e.v, a))
        else: out.append((float(e[0]), e[1], float(e[2]) if len(e) > 2 else .8, dict(e[3]) if len(e) > 3 and e[3] else {}))
    return sorted(out, key=lambda q: q[0])
def _bus(x, name, glue=1.0):
    if not name or glue <= 0: return x
    import pedalboard as pb
    hp, eq, th, ra, at, re_, mix, dr = _CHAINS[name]; x = _eq(x, [("hp", hp), *eq]); mid = x.mean(1, keepdims=True); x = mid + _hp(x - mid, 150, 1) * F32(.85)                       # low end in the middle, like a cut record
    c = pb.Pedalboard([pb.Compressor(threshold_db=th, ratio=ra, attack_ms=at, release_ms=re_)])(x.T.copy(), SR, reset=True).T
    act = np.abs(x) > .02; g = (np.sqrt((x[act] ** 2).mean()) / np.sqrt((c[act] ** 2).mean() + 1e-12)) if act.any() else 1.0
    m = min(1.0, mix * glue); x = x * F32(1 - m) + c.astype(F32) * F32(min(g, 6.0) * m)
    d = dr * glue
    if d > 0: x = clip(x * F32(1 + (dr - 1) * glue), .5, .97)
    return x
def clip(x, th=.7, ceil=1.0):
    """soft clipper: untouched below th, rounds off to ceil; 2x oversampled"""
    y = resample_poly(np.asarray(x, F32), 2, 1, axis=0); a = np.abs(y); k = ceil - th; y = np.where(a > th, np.sign(y) * (th + k * np.tanh((a - th) / k)), y)
    return resample_poly(y, 1, 2, axis=0).astype(F32)[:len(x)]
def render(pattern, length_s, kit="funk", seed=0, glue=1.0, room=1.0, human=1.0, gain=0.0, only=None, mute=None, **p):
    """see module docstring"""
    K = KITS.get(kit, KITS_KITCHEN); k = globals()["kit"](kit); N = n_(length_s); buf = np.zeros((N + n_(9), 2), F32); wet = K["wet"]; snd = np.zeros_like(buf) if wet and room > 0 else None
    ring, last = {}, {}
    def put(i, x, send):
        m = min(len(x), len(buf) - i)
        if m <= 0: return
        buf[i:i + m] += x[:m]
        if snd is not None and send: snd[i:i + m] += x[:m] * F32(send)
    for idx, (t, piece, vel, art) in enumerate(_events(pattern)):
        if t >= length_s or (only and piece not in only) or (mute and piece in mute): continue
        a = {**(p.get(piece) or {}), **art}; r = _rng(seed, idx, piece); send = a.pop("send", None); ck = a.pop("choke", None)
        x, lead, o = k._make(piece, vel, r, avoid=last.get(piece, ()), micro=human, **a)
        last[piece] = (o["last"],) + last.get(piece, ())[:1]
        feel = K["feel"].get("ghost" if piece == "snare" and vel < .45 else piece, 0) * human
        t0 = t + feel + float(np.clip(r.normal(0, K["human"] / 1000), -.012, .012)) * human - lead; i = int(round(t0 * SR))
        if i < 0: x = fade(x[-i:], .001, 0); i = 0
        g = ck or o.get("choke"); sd = o.get("send", 0) if send is None else send
        if g:
            if g in ring:
                j, y, ys, f = ring.pop(g); m = i - j + n_(.002)
                if m < len(y): y = fade(y[:max(m, 48)], 0, f)
                put(j, y, ys)
            ring[g] = (i, x, sd, .03 if g == "hat" else .006)
        else: put(i, x, sd)
    for j, y, ys, _ in ring.values(): put(j, y, ys)
    if snd is not None: w = _verb(_hp(snd, 130), wet[0], False) * F32(wet[1] * room * .5); buf += w
    x = _bus(buf[: N + n_(.5)], K["chain"], glue)[:N] * F32(db(gain)); return fade(x, 0, .006)
def steps(grid, s, piece, at_beat=0.0, unit=.25, vel=.8, **art):
    """see module docstring"""
    out, i = [], 0; A = lambda **k: {**art, **k}
    for ch_ in s:
        if ch_ in " |\n\t": continue
        b = at_beat + i * unit; i += 1
        if ch_ in "-.": continue
        if ch_ in "123456789": out.append((grid.sec(b), piece, int(ch_) / 9 * min(1, vel * 1.25), A())); continue
        v = {"X": min(1.0, vel * 1.25), "x": vel, "o": vel * .4, "O": vel * .6}.get(ch_)
        if v is not None: out.append((grid.sec(b), piece, v, A()))
        elif ch_ == "f": t = grid.sec(b); out += [(max(0, t - .028), piece, vel * .45, A()), (t, piece, min(1, vel * 1.1), A())]
        elif ch_ in "dtq": m = {"d": 2, "t": 3, "q": 4}[ch_]; a, c = grid.sec(b), grid.sec(b + unit); out += [(a + (c - a) * j / m, piece, vel * (1, .55, .7, .6)[j], A()) for j in range(m)]
        else: raise ValueError(f"steps: unknown character {ch_!r}")
    return out
def groove(grid, rows, at_beat=0.0, bars=1, unit=.25, vel=.8):
    """rows {'kick':'x...', 'snare':'....X...'} looped for `bars` 4/4 bars; strings may be longer than a bar. -> events"""
    out = []
    for piece, s in rows.items():
        q = [c for c in s if c not in " |\n\t"]; n = int(round(bars * 4 / unit)); out += steps(grid, "".join((q * (n // len(q) + 1))[:n]), piece, at_beat, unit, vel)
    return sorted(out, key=lambda e: e[0])
def duck(times, length_s, depth=.8, hold=.03, release=.16):
    """sidechain gain curve (n,1): multiply a bass or pad by it. times = kick times in seconds"""
    g = np.ones(n_(length_s), F32); w = n_(hold + release * 1.6); t = np.arange(w) / SR; sh = np.where(t < hold, 0, np.minimum(1, (t - hold) / release)); sh = 1 - depth * (.5 + .5 * np.cos(np.pi * sh)); a = n_(.003)
    for q in times:
        i = n_(q); m = min(w, len(g) - i)
        if m > 0: g[i:i + m] = np.minimum(g[i:i + m], sh[:m]); j = max(0, i - a); g[j:i] = np.minimum(g[j:i], np.linspace(1, 1 - depth, a)[a - (i - j):] if i - j else g[j:i])
    return g[:, None]

# =====================================================================================================  the break: performed, recorded, chopped
BREAKS = {  # two-bar or four-bar performances on the real kit, 16ths. ghosts matter more than hits.
 "soul": dict(swing=.54, rows={"kick": "X.x.......xx.... X.x.......x..... X.x.......xx.... ..x.......x..x..", "snare": "....X.do.o..X..o ....X..o.o..X.o. ....X.do.o.oX..o ....X..o.oX....X",
              "ride": "x.7.x.7.x.7.x.7. x.7.x.7.x.7.x.7. x.7.x.7.x.7.x.7. x.7.x.7.x.......", "crash": "................ ................ ................ ..........x.....", "phat": "....5.......5... ....5.......5... ....5.......5... ....5.......5..."}),
 "stairs": dict(swing=.56, rows={"kick": "X..x..x...x..x.. X.x...x..x....x.", "snare": "....X..o.o.oX..o .o..X..o.oo.X.od", "hat": "x5x5x5x5x5x5x5x. x5x5x5x5x5x5x5x5", "ohat": "...............x ................"}),
 "rush": dict(swing=.51, rows={"kick": "X.....x...x..... X..x..x...x.....", "snare": "....X..o.o..X.o. .o..X..o..o.X.do", "ride": "x.x.x.x.x.x.x.x. x.x.x.x.x.x.x.x.", "phat": "....4.......4... ....4.......4..."})}
@lru_cache(24)
def _source(name, bpm, ratio, seed, dirt):
    """perform the break at bpm/ratio, 'record' it, and play the record ratio x faster. -> audio, slices per beat grid (seconds per beat at target)"""
    B = BREAKS[name]; bars = max(len([c for c in s if c not in " |"]) for s in B["rows"].values()) // 16; g = Grid(bpm / ratio, swing=B["swing"])
    ev = groove(g, B["rows"], bars=bars, vel=.8); L_ = bars * 240 / bpm * ratio
    x = render(ev, L_ + 1.2, "funk", seed=seed, glue=1.0, room=2.0, human=1.0, ride=dict(gain=-2.5), phat=dict(gain=2), kick=dict(gain=1.5), crash=dict(gain=1), snare=dict(gain=1.5))
    x = _speed(x, 12 * math.log2(ratio)); m = x.mean(1, keepdims=True); x = m + (x - m) * F32(.7)
    if dirt: x = _bus(x, "jungle", dirt); x = _lp(np.round(x * 2048) / 2048, 15000, 2)
    return x / F32(np.abs(x).max()) * F32(.72), bars
def brk(grid, at=0.0, beats=16, name="soul", order=None, chop=0.0, unit=.5, ratio=1.32, tune=0.0, seed=0, dirt=1.0, gain=0.0, gate=1.0, hp=None, bpm=None):
    """see module docstring"""
    bp = float(bpm or grid.bpm(at)); src, bars = _source(name, round(bp, 3), ratio, seed, dirt); r = _rng(seed, "brk"); per = 60 / bp * unit; ns = int(round(bars * 4 / unit)); cnt = int(round(beats / unit))
    if order is not None: tok = [q for q in str(order).replace("|", " ").split()]; seq = [tok[i % len(tok)] for i in range(cnt)]
    else:
        seq = [str(i % ns) for i in range(cnt)]; bar = int(round(4 / unit))
        for i in range(cnt):
            late = .35 + .65 * (i % (2 * bar)) / (2 * bar - 1)
            if r.random() < chop * late:
                b = i % bar; same = [j for j in range(ns) if (j - i) % max(1, bar // 2) == 0]
                seq[i] = r.choice([str(int(r.choice(same))), str(int(r.integers(ns))), f"{i % ns}x{r.choice([2, 3, 4])}", f"r{i % ns}", f"{(i - 1) % ns}"], p=[.4, .22, .2, .08, .1])
    out = np.zeros((n_(grid.sec(at + beats, swing=False)) + n_(.35), 2), F32); i = 0; swung = Grid(bp, swing=BREAKS[name]["swing"])
    pos = lambda b: swung.sec(b) if unit <= .25 else swung.sec(b, swing=False)
    while i < cnt:
        tk = seq[i]; run = 1
        if re.fullmatch(r"\d+", tk):  # consecutive source slices play through uncut
            while i + run < cnt and seq[i + run] == str(int(tk) + run) and int(tk) + run < ns: run += 1
        t0, t1 = grid.sec(at + i * unit, swing=False), grid.sec(at + (i + run) * unit, swing=False); i += run
        m = re.fullmatch(r"(r?)(\d+)(?:x(\d))?([+-]\d+)?", tk)
        if tk in "-." or not m: continue
        rev, k, st, sh = bool(m[1]), int(m[2]) % ns, int(m[3] or 1), float(m[4] or 0) + tune; a = n_(pos(k * unit)); b_ = n_(pos((k + run) * unit)); D = t1 - t0
        for j in range(st):
            d = D / st; seg = src[max(0, a - 48): min(b_ + n_(.03 if sh >= 0 else .2), a + n_(d * 2 ** (sh / 12) + .01) + 96)]
            if rev: seg = seg[::-1].copy()
            if sh: seg = _speed(seg, sh)
            seg = fade(fit(seg, min(d * gate + .004, len(seg) / SR)), .001, .006 if gate >= 1 else .02); _add(out, seg, max(0, t0 + j * d - .001), 1 - .12 * (st - 1 - j) if st > 1 else 1)
    if hp: out = _hp(out, hp)
    return out * F32(db(gain))

# =====================================================================================================  the kitchen
@njit(cache=True)
def _pings(n, t, f, t60, a, pan, rise, trise):
    """many short damped sines (grains, bubbles, chinks), each with an optional upward chirp. stereo"""
    o = np.zeros((n, 2))
    for k in range(len(t)):
        i0 = int(t[k] * 48000); g = 10.0 ** (-3.0 / (t60[k] * 48000)); m = min(n - i0, int(t60[k] * 48000 * 1.25)); e = a[k]; ph = 0.0; w = 2 * np.pi * f[k] / 48000; d = 1.0; dd = np.exp(-1 / (max(trise[k], 1e-4) * 48000))
        gl = np.cos((pan[k] + 1) * np.pi / 4); gr = np.sin((pan[k] + 1) * np.pi / 4)
        if i0 < 0: continue
        for i in range(m):
            ph += w * (1 - rise[k] * d); d *= dd; s = np.sin(ph) * e * min(1.0, i / 12.0); e *= g; o[i0 + i, 0] += s * gl; o[i0 + i, 1] += s * gr
    return o
def pings(length, t, f, t60, a, pan=0.0, rise=0.0, trise=.01):
    t = np.atleast_1d(np.asarray(t, float)); q = [np.broadcast_to(np.asarray(z, float), t.shape).copy() for z in (f, t60, a, pan, rise, trise)]; return _pings(n_(length), t, *q)
def _thump(r, length, f, tau, noise_hz=500, noise=.5, ntau=.012, bend=.35):
    t = _t(length); x = np.zeros(len(t))
    for ff, tt, g in zip(np.atleast_1d(f), np.broadcast_to(tau, np.shape(np.atleast_1d(f))), (1, .7, .5, .4, .3, .25, .2)): x += g * np.sin(2 * np.pi * np.cumsum(ff * (1 + bend * np.exp(-t / .012))) / SR) * np.exp(-t / tt)
    return (x * (1 - np.exp(-t / .0006)) + noise * _lp(r.standard_normal(len(t)) * np.exp(-t / ntau), noise_hz) * 6)
_GLASS = np.array([1, 1.083, 2.31, 2.42, 3.86, 5.67, 7.4]); _BOTTLE = np.array([1, 1.04, 1.62, 2.44, 2.51, 3.7, 4.9]); _PORC = np.array([1, 1.012, 2.76, 2.80, 5.1, 7.9]); _FORK = np.array([1, 2.72, 4.05, 5.9, 8.3, 11.2, 13.9]); _LID = np.array([1, 1.02, 1.93, 2.75, 3.3, 4.32, 5.6, 6.9, 8.7, 10.9])
def _clinks(length, r, t, f0, ratios, t60, a, pan, bright=1.0, tick=.25):
    """impacts of a resonant object: every impact excites all modes with random strikes-point weights"""
    t = np.atleast_1d(t); K = len(ratios); T = np.repeat(t, K); f = (np.broadcast_to(np.asarray(f0, float), t.shape)[:, None] * ratios[None, :]).ravel(); dv = np.broadcast_to(np.asarray(t60, float), t.shape)
    A = (np.broadcast_to(np.asarray(a, float), t.shape)[:, None] * r.uniform(.25, 1, (len(t), K)) * ratios[None, :] ** (-1.1 + .5 * bright)).ravel(); D = (dv[:, None] / ratios[None, :] ** .55).ravel(); P = np.repeat(np.broadcast_to(np.asarray(pan, float), t.shape), K)
    ok = f < 19000; o = pings(length, T[ok], f[ok], np.maximum(D[ok], .004), A[ok], P[ok])
    if tick:
        k = 3; o += pings(length, np.repeat(t, k), r.uniform(3500, 9500, len(t) * k), .006, np.repeat(np.broadcast_to(a, t.shape), k) * tick, np.repeat(np.broadcast_to(np.asarray(pan, float), t.shape), k))
    return o
def _bounce(r, t0, gap, n, e=.72, jit=.12):
    t, out = t0, []
    for i in range(n): out.append(t); t += gap * e ** i * r.uniform(1 - jit, 1 + jit)
    return np.array(out)
def _kroom(x, amt, kind="tile"): x = _st(x); return x if not amt else x + _verb(_hp(x, 140), kind, False) * F32(amt * .12)
def _pad(x, s): return np.concatenate([_st(x), np.zeros((n_(s), 2), F32)])
def drip(p=79, vel=.8, seed=0, wet=0.0, rise=9.0, length=.5, plink=.5, sat=1.0):
    """ONE water drop at p. The bubble starts on p, then its pitch accelerates up by `rise` semitones as it dies while the water rings on at p; `sat` = the tiny late second drop, `plink` = splash click, wet 0..1 = tiled room. Same (p, vel, seed) = same samples."""
    r = _rng(seed, "drip"); L_ = length + (1.1 * wet if wet else 0); t = _t(length); f = float(hz(p)); d0 = .004; k = float(np.clip((950 / f) ** .4, .6, 1.8)); T = .075 * k
    ph = 2 * np.pi * np.cumsum(f * 2 ** (rise / 12 * np.minimum(t / T, 1.15) ** 1.8)) / SR; att = 1 - np.exp(-t / .0007)
    x = np.sin(ph) * att * np.exp(-t / (.024 * k)) + np.sin(2 * np.pi * f * t) * (1 - np.exp(-t / .006)) * np.exp(-t / (.075 * k)) * .30 + np.sin(2 * np.pi * f * 1.004 * t) * (1 - np.exp(-t / .02)) * np.exp(-t / (.13 * k)) * .07
    x += .22 * np.sin(2 * ph + .4) * np.exp(-t / .007) + .16 * np.sin(3.02 * ph + 1) * np.exp(-t / .004) + .10 * np.sin(4.9 * ph) * np.exp(-t / .0025)
    y = np.zeros(n_(L_)); _add(y, x, d0); m = _t(.03); q = r.standard_normal(len(m)); _add(y, _bp(q, 900, 11000) * np.exp(-m / .0011) * .55 + _bp(q[::-1], 700, 5000) * np.exp(-m / .006) * .08, .0008, plink * (.5 + vel))
    for i in range(1 + (vel > .55)):                                                         # late satellites: fast upward zips two octaves above
        a = r.uniform(.080, .100) * k + .036 * i; u = _t(.03); fs = f * float(r.uniform(1.9, 2.3)) * (1 + .35 * i); w = np.sin(2 * np.pi * np.cumsum(fs * 2 ** (1.0 * (u / .02) ** 1.3)) / SR) * (1 - np.exp(-u / .001)) * np.exp(-u / .0065); _add(y, w, a, (.26, .13)[i] * sat * (.4 + .6 * vel))
    y = _st(y * vel ** 1.2 * .8); y = y + _verb(_hp(y, 300), "tile", False) * F32(.15 * wet) if wet else y
    return fade(y, .0002, .03)
def kettle_whistle(length=3.0, p_from=96, p_to=103, vel=.8, seed=0, breath=.6):
    """rumble and steam first, then the whistle catches at p_from, climbs to p_to and holds until `length`; lifted off at the end"""
    r = _rng(seed, "kettle"); L_ = length + .3; t = _t(L_); N = len(t); f0, f1 = float(hz(p_from)), float(hz(p_to)); rel = np.clip((L_ - t) / .3, 0, 1) ** 1.3
    on = np.clip((t - .10 * length) / (.22 * length), 0, 1) ** 1.6; m = np.clip((t - .10 * length) / (.5 * length), 0, 1); m = 1 - (1 - m) ** 2.2
    slow = _lp(r.standard_normal(N), 7) * 10; fast = _lp(r.standard_normal(N), 45) * 5; f = f0 * (f1 / f0) ** m * (1 + .0020 * slow + .0016 * fast) * np.interp(rel, [0, 1], [.80, 1]); ph = 2 * np.pi * np.cumsum(f) / SR
    am = np.clip(1 + .22 * fast + .10 * slow, .25, 2); car = np.sin(ph); nz = _lp(r.standard_normal(N), 260) * 4.2                                    # noise that rides on the tone = air in the whistle
    tone = (car * (.75 + .5 * nz * breath) + .30 * np.sin(2 * ph + .7) * am + .10 * np.sin(3 * ph) + .30 * np.sin(ph * .7492 + 2) * np.clip(m * 1.6 - .5, 0, 1) * (.6 + .6 * nz * breath)) * on * am
    st = np.minimum(1, t / (.12 * length + .02)) * (1 - .35 * on); steam = (_hp(_lp(r.standard_normal((N, 2)), 13000, 1), 1800, 1) * .085 * breath) * st[:, None]
    k = int(L_ * 34); bub = pings(L_, np.sort(r.uniform(0, L_, k)), r.uniform(140, 480, k), r.uniform(.02, .06, k), r.exponential(.10, k) + .03, r.uniform(-.4, .4, k), .4, .015)[:N] * (1 - .55 * on)[:, None]
    return fade(_kroom((_st(tone * .22) + steam + bub * .5) * rel[:, None].astype(F32) * F32(vel), .5), .02, .05)
@lru_cache(64)
def _rec(name):
    f = os.path.join(DIR, "kitchen", name + ".flac")
    if not os.path.exists(f): raise missing("drums/kitchen/" + name)
    return _read(f)
def _take(name, r=None, wob=.25, tune=0.0):
    """a CC0 kitchen recording, played at a very slightly different speed each time"""
    s = tune + (float(np.clip(r.normal(0, wob), -2 * wob, 2 * wob)) if r is not None else 0); return _speed(_rec(name), s)
def _loop(name, length, r, x=.12):
    s = _rec(name); n = n_(length); o = np.zeros((n, 2), F32); w = n_(x); i = 0; k = int(r.integers(0, len(s) // 2))
    while i < n:
        seg = s[k:].copy(); m = min(len(seg), n - i + w); seg = seg[:m]; q = min(w, m); a = np.sin(np.linspace(0, np.pi / 2, q))[:, None].astype(F32)
        if i: seg[:q] *= a
        if m == len(s[k:]): seg[-q:] *= a[::-1]
        _add(o, seg, i / SR); i += m - w; k = int(r.integers(0, len(s) // 4))
        if m <= w: break
    return o
@lru_cache(32)
def _peakhz(name, lo=300, hi=4000):
    x = _rec(name)[n_(.02):n_(.6)].mean(1); X = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 17)); f = np.fft.rfftfreq(1 << 17, 1 / SR); b = (f > lo) & (f < hi); return float(f[b][X[b].argmax()])
def _k_fork(v, r):
    """one fork on the counter. a hi-hat, if you ask it nicely"""
    x = _take(f"fork_{int(r.integers(1, 7))}", r, .8); k = int(np.argmax(np.abs(x).max(1) > .3)); x = _hp(fade(x[max(0, k - 40):], .0005, .05), 500); return _kroom(x * F32(v ** 1.3), .15)
_LIDS = ("lid_1", "lid_2", "lid_3", "lid_4")
def _lidat(p, r, i=None):
    n = _LIDS[int(r.integers(4)) if i is None else i]; f = _peakhz(n); s = 12 * math.log2(float(hz(p)) / f); s -= 12 * round(s / 12) if abs(s) > 9 else 0; return _speed(_rec(n), s)
def _k_rice_pour(v, r, len=1.2):
    """dry rice into the pot"""
    g = _rec("grain_1")[:n_(.42)]; n = n_(len); o = np.zeros((n + n_(.2), 2)); i = 0
    while i < n: x = _speed(g if r.random() < .5 else g[::-1].copy(), float(r.uniform(-3, 1))); _add(o, fade(x, .05, .12), i / SR, .8); i += n_(.2)
    t = np.arange(o.shape[0]) / SR; return _kroom(o * np.interp(t, [0, .08, len * .8, len + .15], [0, 1, .8, 0])[:, None] * v, .15)
def _k_washer_run(v, r, len=4.0, spin=0, hum=1.0):
    """the machine turning over, no thumps (add those on the grid with washer_thump). spin=1: fast spin"""
    x = _loop("washer_1" if spin else "washer_2", len, r).astype(float); t = np.arange(x.shape[0]) / SR; f = float(hz(31)); m = sum(a * np.sin(2 * np.pi * f * k * t + k) for k, a in ((2, .5), (4, .3), (6, .16), (8, .08))) * .10 * hum; return fade(x * .8 + m[:, None], .15, .25) * v
def _k_fridge_open(v, r, rattle=1.0, alt=1):
    """the seal lets go with a kiss, cold air, bottles shift in the door. alt 1..4 = other fridges"""
    pre = .13; x = np.concatenate([np.zeros((n_(pre), 2), F32), _pad(_take(f"fridge_open_{alt}", r, .15), .35)]).astype(float); pk = int(np.abs(x).max(1).argmax()) / SR; t = np.arange(len(x)) / SR; L_ = len(x) / SR
    q = r.standard_normal((len(x), 2)); a = pk - .15; e = np.interp(t, [a, a + .10, a + .148, a + .165], [0, .35, 1, 0]); x += _bp(q, 500, 3800) * (e ** 1.6)[:, None] * .30                         # rubber peels off the steel
    _add(x, _st(_thump(r, .3, [84, 150, 262], [.04, .028, .02], 700, .8, .010)), max(0, pk - .008), .20)
    x += _bp(q[::-1], 160, 1100) * np.interp(t - pk, [0, .12, .3, .8], [0, .7, .6, 0])[:, None] * .15                                                                                        # cold air rolls out
    k = 6; tt = pk + .13 + np.sort(r.uniform(0, .42, k)); x += _clinks(L_ + .01, r, tt, r.uniform(1700, 3300, k), _BOTTLE, r.uniform(.05, .12, k), np.linspace(.09, .04, k) * rattle, r.uniform(-.2, .7, k), .9)[: len(x)]
    return _kroom(x * v, .25)
def _k_fridge_close(v, r, rattle=.7, alt=1):
    """heavy padded thunk, then the bottles in the door settle. alt 1..3 = other fridges"""
    x = _pad(_take(f"fridge_close_{alt}", r, .15), .5).astype(float); pk = max(0, int(np.abs(x).max(1).argmax()) / SR - .004); L_ = len(x) / SR
    x = _eq(x.astype(F32), [("ls", 220, 5), ("hs", 4500, -4)]).astype(float); _add(x, _st(_thump(r, .5, [62, 101, 163], [.10, .06, .04], 420, .8, .014, .4)), pk, .85); _add(x, _bp(_noise2(r, .16), 200, 1400) * np.exp(-_t(.16) / .03)[:, None], pk, .30)
    for b in range(3):
        tt = _bounce(r, pk + .045 + r.uniform(0, .05), r.uniform(.060, .095), 5, .84); tt = tt[tt < L_ - .1]; x += _clinks(L_ + .01, r, tt, r.uniform(1700, 3200), _BOTTLE, r.uniform(.06, .13), r.uniform(.05, .10) * .70 ** np.arange(len(tt)) * rattle, r.uniform(-.3, .7), .95, .4)[: len(x)]
    return _kroom(x * v ** 1.1, .22)
def _piezo(f, t, h=(1, .06, .42, .03, .20, 0, .09)): return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(h) if a and f * (k + 1) < 20000)
def _k_door_alarm(v, r, p=86, n=3, on=.095, gap=.075, soft=0.0):
    """piezo buzzer: PI-PI-PI"""
    L_ = n * (on + gap) + .1; o = np.zeros(n_(L_)); t = _t(on); b = _piezo(float(hz(p)), t) * np.minimum(1, np.minimum(t / .0015, (on - t) / .003))
    for i in range(int(n)): _add(o, b, .002 + i * (on + gap))
    return _kroom(o * .34 * v, .25)
def _k_button_press(v, r, p=91, beep=.075):
    o = np.zeros(n_(.45)); t = _t(.05)
    for t0, g, f in ((0, 1, 2300), (.052, .55, 2900)): _add(o, modes(.06, np.array([.21, .43, 1, 1.7, 2.6]) * f, [.03, .02, .012, .009, .006], [.6, .5, 1, .6, .4], r) * .30 + _st(_bp(r.standard_normal(n_(.06)), 900, 7000) * np.exp(-_t(.06) / .0018))[:, 0] * .5, t0, g)
    if p: t = _t(beep); _add(o, _piezo(float(hz(p)), t) * np.minimum(1, np.minimum(t / .002, (beep - t) / .004)) * .34, .070)
    return _kroom(o * v, .22)
def _k_toaster_pop(v, r, p=75, ring=.55):
    """lever latch, spring, carriage slams the stop, toast lands; the wire frame rings at p"""
    L_ = 1.5; f = float(hz(p)); t = _t(L_); o = np.zeros((n_(L_), 2)); _add(o, _st(_rec("clunk_4")[: n_(.035)] * np.linspace(1, 0, n_(.035))[:, None]), 0, .26)
    sp = np.zeros(len(t))                                                                                       # the spring: dispersive echoes, fast downward chirps
    for k in range(16): d = .008 + .0145 * k; tt = np.maximum(t - d, 0); T1 = .007 * (1 + k * .5); sp += np.where(t >= d, np.sin(2 * np.pi * (780 * tt + 3600 * T1 * (1 - np.exp(-tt / T1)))) * np.exp(-tt / (.018 + .006 * k)), 0) * .84 ** k
    o += (sp * .50 * np.stack([1 + .25 * np.sin(2 * np.pi * 9 * t), 1 - .25 * np.sin(2 * np.pi * 9 * t)], 0))[:, :].T; T = .062
    c = _hp(_speed(_rec("clunk_1")[n_(.085):], 4.0 + float(r.normal(0, .3))), 170); c2 = _speed(_rec("clunk_2")[n_(.15):], 6.0 + float(r.normal(0, .3)))
    for t0, g in ((T, 1), (T + .064, .50), (T + .112, .27), (T + .147, .14), (T + .172, .08)): _add(o, fade(c, .0004, .01), t0, .60 * g); _add(o, fade(c2, .0004, .01), t0 + .003, .45 * g); _add(o, _st(modes(.4, np.array([391, 512, 718, 960, 1310, 1720, 2240, 3050, 4100, 5200]), np.linspace(.16, .06, 10), np.linspace(.7, .6, 10) * r.uniform(.5, 1, 10), r)), t0, .15 * g)
    bell = modes(1.35, np.array([1, 1.006, 2.41, 3.9, 5.3]) * f, [.8, .6, .35, .2, .12], [1, .5, .38, .22, .12]); _add(o, _st(bell), T, .30 * ring / .55)
    for t0, g in ((.23, .5), (.275, .28)): m = n_(.05); _add(o, _st(_bp(r.standard_normal(m), 260, 2400) * np.exp(-_t(.05)[:m] / .009)), T + t0, g)     # two slices drop back
    return _kroom(o * v ** 1.1, .22)
def _k_drip(v, r, p=79, wet=.35, rise=9.0, plink=.5, sat=1.0, variant=None): return drip(p, v, int(r.integers(6)) if variant is None else variant, wet, rise, plink=plink, sat=sat)
def _k_microwave_ding(v, r, p=96, ring=1.9):
    """the little dome bell with its hammer. real ones sit around 3 kHz (p 96..103); 84 is a hotel desk"""
    f = float(hz(p)); q = np.array([1, 1.0025, 2.02, 2.41, 2.418, 3.93, 5.6, 7.6]); a = np.array([1, .55, .10, .55, .3, .26, .15, .07]) * (.6 + .4 * v) ** np.arange(8)
    x = modes(ring + .4, f * q, ring * np.array([1, .9, .5, .42, .4, .22, .12, .08]), a, ph=np.linspace(0, 2, 8)) * .30; m = n_(.02); x[:m] += _bp(r.standard_normal(m), 2500, 12000) * np.exp(-_t(.02) / .0016) * .4
    x[: n_(.12)] += _thump(r, .12, [310, 520], [.015, .01], 2500, .3, .004) * .14; return _kroom(fade(x, .0002, .3) * v, .4)
def _k_microwave_hum(v, r, len=4.0, p=31, clunk=1):
    """p = the 50 Hz mains by default"""
    t = _t(len); f = float(hz(p)); d = 1 + .0006 * np.cumsum(r.standard_normal(t.size // 4800 + 2))[np.minimum((t * 10).astype(int), t.size // 4800)] * .3; ph = 2 * np.pi * f * t; x = np.zeros(t.size); sp = np.minimum(1, t / .35)
    for k, a in ((1, .10), (2, 1), (3, .10), (4, .55), (5, .06), (6, .42), (8, .30), (10, .18), (12, .16), (14, .09), (16, .08), (20, .05), (24, .04)): x += a * np.sin(k * ph + r.uniform(0, 6.28)) * (1 + .12 * np.sin(2 * np.pi * .21 * t + k))
    w = r.standard_normal((t.size, 2)); fan = _bp(w, 140, 900) * .55 + _bp(w, 900, 4200) * .16; bl = 1 + .18 * np.sin(2 * np.pi * 47.3 * t); tt = (1 + .10 * np.sin(2 * np.pi * t / 5.2 * 2)); gl = _bp(r.standard_normal(t.size), 500, 900) * np.maximum(0, np.sin(2 * np.pi * t / 2.6)) ** 14 * .10
    o = _st((np.tanh(x * .9) * .34 + gl) * sp * tt) + (fan * (bl * sp)[:, None] * .30).astype(F32); rel = np.clip((len - t) / .12, 0, 1); o *= rel[:, None].astype(F32); o = o * F32(.55)
    if clunk:
        for t0, g in ((.0, 1), (len - .125, .8)): _add(o, _st(_thump(r, .11, [140, 420], [.02, .01], 2600, .8, .004) * .35 + modes(.11, [1300, 2150, 3700], .03, [.2, .15, .1], r)), max(0, t0), .6 * g)
    return _kroom(fade(o, .002, .02) * F32(v), .2)
def _k_knock(v, r, p=43, through=.75):
    """a broom handle on the ceiling below, heard through the floor. the note is p; through=0 is the same room, 1 is two floors away"""
    L_ = .75; f = float(hz(p)); q = np.array([1, 1.51, 2.33, 3.42, 4.6]); a = np.array([1, .52, .34, .22, .14]) * (1 - .55 * through) ** (np.arange(5) * .7); t = _t(L_)
    x = modes(L_, f * q, np.array([.23, .15, .11, .08, .06]) * (100 / f) ** .3, a, ph=[0, .4, .9, .2, 1.3]) * .62
    x += np.sin(2 * np.pi * np.cumsum(f * .5 * (1 + .6 * np.exp(-t / .012))) / SR) * np.exp(-t / .05) * .30 * v                                                          # the floor moves
    tk = modes(.12, np.array([560, 910, 1480, 2250]) * r.uniform(.97, 1.03, 4), [.045, .035, .02, .012], [1, .8, .5, .3], r) * .34 * (1 - .72 * through) * (.4 + .6 * v); _add(x, tk, 0)      # the tok of the stick
    m = n_(.05); x[:m] += _lp(r.standard_normal(m) * np.exp(-_t(.05) / .005), 900 - 450 * through) * 1.4 * v
    x = _lp(x, 6500 * (1 - through) + 1250 * through, 2); x *= 1 - np.exp(-t / .0007); o = _kroom(x * v ** 1.25, .55, "wood"); return fade(o, .0003, .06)
def _k_broom_hit_loud(v, r, p=40):
    """the floor jumps and everything on the shelf with it"""
    L_ = 1.7; o = np.zeros((n_(L_), 2)); _add(o, _speed(_rec("floor_1"), -3 + float(r.normal(0, .4))), 0, .75); _add(o, _k_knock(min(1, v), r, p, .15), 0, 1.3)
    _add(o, _st(_thump(r, .5, [50, 76, 131], [.07, .06, .05], 480, 1.2, .02)), 0, .5); d = _speed(_rec("porc_6")[n_(.12):], float(r.normal(-3, .6))); _add(o, fade(d, .002, .05), .040, .36 * v); _add(o, _k_cutlery(.8, r, .5), .055, .16 * v)
    for b in range(5): tt = _bounce(r, .03 + r.uniform(0, .05), r.uniform(.055, .11), 9, .86); o += _clinks(L_, r, tt, r.uniform(900, 2300), _PORC, r.uniform(.10, .25), r.uniform(.05, .10) * .78 ** np.arange(9) * v, r.uniform(-.8, .8), .8)
    return _kroom(o * v ** 1.1, .35, "wood")
def _k_cutlery(v, r, len=.95):
    """a handful of forks and spoons, scooped and dropped"""
    s = _rec("cutlery_1" if r.random() < .7 else "cutlery_2"); n = n_(len); k = int(r.integers(0, max(1, s.shape[0] - n))); w = s[k:k + n]; k += int(np.argmax(np.abs(w).max(1) > .35 * np.abs(w).max())); w = _speed(s[max(0, k - 200):k + n], float(r.normal(0, .5))); o = _pad(fade(w, .002, len * .45), .5).astype(float) * .6
    q = int(9 * max(1, len)); tt = np.sort(r.beta(1.2, 1.8, q)) * len * .95
    for i in range(q): x = _take(f"fork_{int(r.integers(1, 7))}", r, 2.5); j = int(np.argmax(np.abs(x).max(1) > .3)); _add(o, _pan(x[max(0, j - 40):], float(r.uniform(-.5, .5))), float(tt[i]), float(r.uniform(.25, .8)))
    return _kroom(_hp(o, 240) * v, .2)
def _k_drawer(v, r, close=0):
    """the cutlery drawer: slide, stop, jangle. close=1 shuts it"""
    x = _pad(_take("drawer_close_1" if close else "drawer_open_1", r, .2), .5).astype(float); pk = int(np.abs(x).max(1).argmax()) / SR; c = _k_cutlery(.75, r, .5).astype(float); _add(x, c, pk + .004, .34 if close else .55)
    _add(x, _st(_thump(r, .35, [96, 172, 305], [.045, .035, .025], 900, .6, .008)), pk, .22); return _kroom(x * v, .15)
def _k_lid_tap(v, r, p=74):
    """a spoon on the pan lid; its loudest partial is tuned to p (in the nearest octave)"""
    x = _lidat(p, r); return _kroom(fade(x, .0003, .3) * F32(v ** 1.2), .15)
def _k_lid_rattle(v, r, len=1.2, p=81, rate=7.5, steam=.5):
    """a pan lid dancing on the boil: rim lands left, rim lands right, the lid rings, the water rolls underneath"""
    T, t = [], .01
    while t < len - .05: T.append(t); t += (1 / rate) * float(np.clip(r.gamma(3.2, .31), .35, 2.2))
    o = np.zeros((n_(len + .5), 2)); A_ = _lidat(p, r, 0); B_ = _lidat(p + 3, r, 2); C_ = _speed(_rec("lid_5"), 3); env = lambda k, a: np.exp(-np.arange(k) / SR / a)[:, None]; k = n_(.40); kc = n_(.22)
    for t in T:
        e = r.uniform(.3, 1) * min(1, t / .15 + .4); g = r.uniform(.045, .065)
        for x, dt, q, pn in ((A_, 0, 1, .35), (B_, g, .62, -.35), (A_, g * 1.75, .34, .35), (B_, g * 2.35, .18, -.35))[:int(r.integers(1, 5))]:
            if t + dt < len: _add(o, _pan(fade(x[:k] * env(k, .085), .0004, .05), pn), t + dt, .46 * e * q); _add(o, _pan(fade(C_[:kc] * env(kc, .045), .0004, .03), pn * .6), t + dt, .16 * e * q)
    n = o.shape[0]; e = np.clip(np.minimum(np.arange(n) / 4000, (n - np.arange(n)) / 18000), 0, 1); k = int(len * 42); tb = np.sort(r.uniform(0, len, k)); o += pings(len + .5, tb, r.uniform(150, 520, k), r.uniform(.025, .06, k), r.uniform(.06, .26, k) * steam * 2, r.uniform(-.4, .4, k), .45, .014)[:n]
    o += _hp(r.standard_normal((n, 2)), 3500, 1) * .008 * steam * e[:, None]; return _kroom(o * v * .8, .2)
def _k_ice_cube(v, r, p=91, ring=1.0):
    """one cube into a glass; the glass rings at p (ring=0: just the rattle)"""
    n, a, b = (("icecube_2", .07, .45), ("icecube_3", .07, .30), ("icecube_1", .10, .60))[int(r.integers(3))]; x = fade(_speed(_rec(n)[n_(a):n_(b)], float(r.normal(0, .5))), .0005, .06); o = _pad(x, .8).astype(float); N = o.shape[0]
    if ring:
        for d, g in ((0, 1), (.052, .4), (.085, .22), (.106, .12)): _add(o, _st(modes(.75, float(hz(p)) * _GLASS, .50 / _GLASS ** .5, [1, .6, .5, .3, .2, .12, .06], ph=.3)), d, .34 * ring * g)
    return _kroom(o * v, .15)
def _k_ice_avalanche(v, r, len=1.7, n=30):
    """the whole tray goes"""
    o = np.zeros((n_(len + .7), 2)); S_ = [("icecube_1", .1, .6), ("icecube_2", .07, .45), ("icecube_3", .07, .6), ("icecube_1", .1, .6), ("icedump_2", .15, 1.5), ("icedump_3", .05, .7), ("icechunk_1", 0, .5)]
    _add(o, fade(_speed(_rec("icedump_2")[n_(.10):n_(1.6)], -1), .001, .2), .02, .8)
    for i in range(int(n)): q, a, b = S_[int(r.integers(7))]; u = r.beta(1.3, 2.2); x = _speed(_rec(q)[n_(a + r.uniform(0, .4) * (b - a) * q.startswith("icedump")):n_(b)], float(r.uniform(-4, 1))); x = x[: n_(r.uniform(.12, .5))]; _add(o, _pan(fade(x, .001, .06), float(r.uniform(-.7, .7))), u * len, r.uniform(.3, .85) * (1 - .6 * u))
    t = np.arange(o.shape[0]) / SR; o += (_bp(r.standard_normal((t.size, 2)), 70, 320) * np.interp(t, [0, .1, len * .45, len, len + .3], [0, .5, 1, .2, 0])[:, None]) * .6; return _kroom(o * v, .2)
def _k_chopsticks(v, r, p=None):
    f = float(hz(p)) if p else 1980 * r.uniform(.985, 1.015); x = modes(.16, f * np.array([1, 1.34, 2.61, 3.9, .47]), np.array([.055, .04, .025, .014, .05]), [1, .55, .5, .3, .35], ph=.6) * .42; m = n_(.006); x[:m] += _bp(r.standard_normal(m), 2500, 9000) * np.exp(-_t(.006) / .0009) * .4; return _kroom(x * v ** 1.2, .2)
def _k_rice_shake(v, r, len=.19, up=0, water=.25):
    """washing rice: grains thrown round a steel bowl, a little water. up=1 is the return stroke"""
    n = n_(len + .12); t = np.arange(n) / SR; u = np.clip(t / (len + .02), 0, 1); a, b = (2.6, 1.5) if not up else (1.9, 2.4); e = u ** a * (1 - u) ** b; e /= e.max(); g = _rec("grain_1")[:n_(.42)]; k = int(r.integers(0, max(1, g.shape[0] - n // 2))); w = np.concatenate([g[k:], g[::-1], g])[:n]
    o = w * (.25 + .75 * e)[:, None] * e[:, None] * 1.6; m = int((260 + 520 * v) * len / .19); T = r.beta(a + 1, b + 1, m) * len; o += pings(len + .12, T, r.lognormal(math.log(4700), .36, m), r.uniform(.002, .009, m), r.exponential(.5, m) ** 1.3 * .22, np.clip(np.interp(T, [0, len], [-.4, .4]) * (1 - 2 * up) + r.normal(0, .15, m), -1, 1))[:n]
    q = max(3, int(60 * water)); T = r.beta(2.5, 2, q) * (len + .05); o += pings(len + .12, T, r.uniform(420, 1500, q), r.uniform(.012, .035, q), r.exponential(.07, q) * water, r.uniform(-.4, .4, q), .3, .008)[:n]
    return _kroom(fade(o, .004, .02) * F32(v ** .7), .12)
def _k_washer_thump(v, r, p=31, rattle=.6):
    """an unbalanced drum swings into the cabinet: low steel boom at p (31 = 50 Hz), wet washing flops, the side panel shakes"""
    L_ = .85; f = float(hz(p)); t = _t(L_); n = len(t); sw = 1 - np.exp(-t / .007); x = _thump(r, L_, [f, f * 1.72, f * 2.9], [.14, .09, .05], 260, .5, .03, .25)[:n] * sw; o = _st(np.tanh(x * 1.3) * .66).astype(float)
    pl = modes(L_, np.array([148, 231, 317, 468, 640, 905, 1270]) * r.uniform(.99, 1.01, 7), [.36, .32, .28, .22, .17, .12, .08], [.5, .5, .45, .36, .25, .15, .08], r)[:n] * sw; o += _st(pl * v * .26)
    fl = _bp(r.standard_normal((n, 2)), 140, 1700) * (np.interp(t, [0, .03, .09, .17, .30, .50], [0, .5, 1, .45, .2, 0]))[:, None]; o += fl * .34; q = 40; T = .04 + r.beta(1.5, 2.5, q) * .42; o += pings(L_, T, r.uniform(240, 900, q), r.uniform(.02, .05, q), r.exponential(.07, q), r.uniform(-.5, .5, q), .35, .012)[:n]     # wet cloth and water
    k = 14; tt = .02 + np.sort(r.exponential(.06, k)); o += _clinks(L_, r, tt, r.uniform(300, 700, k), _LID, .05, r.uniform(.02, .07, k) * rattle, r.uniform(-.5, .5, k), .5, .1)[:n]; return _kroom(o * v ** 1.2, .25, "wood")
def _k_washer_buzzer(v, r, p=77, n=3, on=.38, gap=.2):
    """end of cycle"""
    f = float(hz(p)); L_ = n * (on + gap) + .2; o = np.zeros(n_(L_)); t = _t(on); b = np.tanh(_piezo(f, t, (1, .25, .6, .15, .35, .08, .2, 0, .12)) * 1.3) * (1 + .25 * np.sign(np.sin(2 * np.pi * 50 * t))) * np.minimum(1, np.minimum(t / .003, (on - t) / .006))
    for i in range(int(n)): _add(o, b, i * (on + gap) + .002)
    return _kroom(_bp(o, 300, 9000) * .24 * v, .35)
def _k_bowl_clink(v, r, p=91, ring=.42):
    """chopstick on a rice bowl"""
    f = float(hz(p)); x = modes(ring + .15, f * _PORC, ring * np.array([1, .8, .40, .36, .2, .12]), np.array([1, .6, .62, .36, .34, .2]) * (.55 + .45 * v) ** np.arange(6), ph=.3) * .30; o = _st(fade(x, .0002, .05)).astype(float)
    n = "porc_1" if r.random() < .5 else "porc_3"; a = _rec(n); k = int(np.argmax(np.abs(a).max(1) > .3)); _add(o, fade(a[max(0, k - 20):k + n_(.07)], .0004, .05), 0, .55); return _kroom(o * v ** 1.2, .25)
def _k_tap_water(v, r, len=3.0, sink=1.0):
    """kitchen tap into the sink; opens and closes at the ends"""
    x = _loop("tap_1", len, r).astype(float); t = np.arange(x.shape[0]) / SR; e = np.clip(np.minimum(t / .09, (len - t) / .16), 0, 1) ** .7; w = r.standard_normal((x.shape[0], 2)); x += _bp(w, 1200, 6000) * .045; tail = _pad(x * e[:, None], .7)
    for q in range(3): _add(tail, _k_drip(.35, r, float(r.choice([74, 77, 81])), 0.1), len + .10 + .17 * q + float(r.uniform(0, .05)), .30 * .6 ** q)
    return _kroom(tail * F32(v), .15)
def _k_kettle_whistle(v, r, len=3.0, p_from=96, p_to=103, breath=.6): return kettle_whistle(len, p_from, p_to, v, int(r.integers(4)), breath)
KITCHEN = {k[3:]: f for k, f in list(globals().items()) if k.startswith("_k_")}
KITS_KITCHEN = dict(human=1.0, cents=0, wet=None, chain=None, feel={}, pieces={})
_KPAN = dict(fridge_open=-.25, fridge_close=-.25, door_alarm=-.25, microwave_ding=-.45, microwave_hum=-.45, toaster_pop=.4, kettle_whistle=.3, tap_water=.5, drip=0, cutlery=.2, drawer=.2, washer_thump=0)
_KPEAK = dict(bowl_clink=.5, broom_hit_loud=.95, button_press=.4, chopsticks=.5, cutlery=.5, door_alarm=.32, drawer=.7, drip=.6, fridge_close=.9, fridge_open=.6, ice_avalanche=.65, ice_cube=.5, kettle_whistle=.4, knock=.75, lid_rattle=.45, lid_tap=.45, microwave_ding=.5, microwave_hum=.3, rice_shake=.3, tap_water=.25, toaster_pop=.75, washer_buzzer=.35, washer_run=.35, fork=.35, rice_pour=.35, washer_thump=.85)
@lru_cache(None)
def _kn(piece): return _KPEAK[piece] / float(np.mean([np.abs(KITCHEN[piece](1.0, _rng(23, piece, i))).max() for i in range(2)]))
@lru_cache(384)
def _kc(piece, vq, var, over): return fade(_st(KITCHEN[piece](vq, _rng(23, piece, var), **dict(over))), .00025, .006) * F32(_kn(piece))
_KLEAD = {"fridge_close", "fridge_open", "drawer", "toaster_pop", "rice_shake"}
@lru_cache(384)
def _klead(*k): e = _renv(_kc(*k), 240); return float(np.argmax(e > .6 * e.max())) / SR
def _kit_piece(piece, vel, r, p):
    if piece not in KITCHEN: raise KeyError(f"no kitchen piece {piece!r}; have {sorted(KITCHEN)}")
    names = KITCHEN[piece].__code__.co_varnames[2:KITCHEN[piece].__code__.co_argcount]; over = {k: p[k] for k in p if k in names}; bad = [k for k in p if k not in names and k not in ("tune", "pan", "decay", "hp", "lp", "drive", "rev", "level", "send", "choke")]
    if bad and (piece, *bad) not in _TOLD: _TOLD.add((piece, *bad)); print(f"drums: kitchen/{piece} ignores {bad}; it takes {names} and gain pan tune decay hp lp drive", file=sys.stderr)
    vq = max(.05, round(min(vel, 1) * 20) / 20); var = int(r.integers(6)); key = tuple(sorted(over.items())); x = _kc(piece, vq, var, key) * F32(vel / vq)
    if p.get("tune"): x = _speed(x, p["tune"])
    if "decay" in p: t = np.arange(len(x)) / SR; x = x * (10 ** (-t / p["decay"]))[:, None].astype(F32)
    if "hp" in p: x = _hp(x, p["hp"])
    if "lp" in p: x = _lp(x, p["lp"])
    lead = _klead(piece, vq, var, key) if piece in _KLEAD else (.0045 if piece == "drip" else 0)
    if p.get("drive"): k = np.abs(x).max() + 1e-9; x = _sat(x / k, p["drive"]) * F32(k)
    if p.get("rev"): x = fade(x[: int(np.nonzero(np.abs(x).max(1) > .003 * np.abs(x).max())[0][-1]) + 1][::-1].copy(), .005, .003); lead = len(x) / SR - .004
    return x, lead if p.get("level", 1) else 0, dict(pan=_KPAN.get(piece, 0), choke=None, send=0)
def _noise2(r, s): return r.standard_normal((n_(s), 2))

# =====================================================================================================  self-test and demos
def _demo(name):
    if name == "funk":
        g = Grid(108, swing=.54); e = groove(g, {"kick": "X..x......xx.... X..x..x...xx....", "snare": "....X..o.o..X..o ....X..o.o.oX.do", "hat": "x.8.x.8.x.8.x.6. x.8.x.8.x.8.x...", "ohat": "................ ..............x."}, bars=8)
        e = [q for q in e if q[0] < g.sec(28)] + steps(g, "X", "crash", 0) + steps(g, "X.xoX.xo xXo.", "snare", 28) + steps(g, "........tt", "tom1", 28) + steps(g, "..........tt", "tom2", 28) + steps(g, "............X.X.", "tom3", 28) + steps(g, "X...X...X...X...", "kick", 28) + steps(g, "X", "crash", 32) + steps(g, "X", "kick", 32); return render(e, g.sec(32) + 3, "funk", seed=1)
    if name == "house":
        g = Grid(122, swing=.53); return render(groove(g, {"kick": "X...X...X...X...", "clap": "....x.......x...", "ohat": "..x...x...x...x.", "hat": "8.479.368.479.35", "shaker": "x.x.x.x.x.x.x.x.", "shaker_up": ".x.x.x.x.x.x.x.x", "tamb": "....7.......7..."}, bars=8), g.sec(32) + .5, "house", seed=2)
    if name == "garage":
        g = Grid(132, swing=.60); return render(groove(g, {"kick": "X.........x..... X......x..x.....", "snare": "....X.......X... ....X.......X..o", "hat": "..9...59..8...9. ..9..58...9..47.", "ohat": "..............x. ................", "rim": ".......x.x....x. .......x.x......", "shaker": "x.x.x.x.x.x.x.x.", "shaker_up": ".x.x.x.x.x.x.x.x"}, bars=8), g.sec(32) + .5, "garage", seed=3)
    if name == "chip":
        g = Grid(148); return render(groove(g, {"kick": "x..x....x.x.....", "snare": "....x.......x..o", "hat": "x.x.x.x.x.x.x...", "ohat": "..............x."}, bars=7) + steps(g, "xxxx", "tom1", 28) + steps(g, "xxxx", "tom2", 29) + steps(g, "xxxx", "tom3", 30) + steps(g, "x", "crash", 31), g.sec(32) + .8, "chip", seed=4)
    if name == "jungle":
        g = Grid([(0, 148), (16, 148, "ramp"), (32, 177.6)]); s = render(groove(g, {"sub": "X.........x....."}, bars=12), g.sec(48), "jungle", glue=0, gain=-5); return clip(mixdown(brk(g, 0, 16, "soul", seed=1, hp=70), brk(g, 16, 16, "soul", chop=.6, seed=5, hp=70), brk(g, 32, 16, "stairs", order="0 1 2 3 4 5 2x4 r3 0 1 6+3 7 8 9 12x3 15", seed=2, hp=70), s), .8)
    if name == "dub":
        g = Grid(142); return render(groove(g, {"kick": "X............... ......X.........", "snare": "........X.......", "hat": "9..7..8.9..6..tt", "ohat": "..............x. ................"}, bars=8), g.sec(32) + .8, "dub", seed=6)
    if name == "brush":
        g = Grid(74); return render(groove(g, {"kick": "x..xx..xx..xx..x", "rim": "x..x..x...x..x.. ..x..x..x..x..x.", "shaker": "x.x.x.x.x.x.x.x.", "shaker_up": ".x.x.x.x.x.x.x.x", "phat": "....x.......x..."}, bars=6) + groove(g, {"swirl": "x...x...x...x...", "tap": "..o...oo..o...o.", "slap": "....5.......5..."}, 8, 4), g.sec(24) + .8, "brush", seed=7)
    if name == "anthem":
        g = Grid(88); return render(groove(g, {"stomp": "x.x.....x.x.....", "clap": "....X.......X..."}, bars=2) + groove(g, {"kick": "X..x..x...x.....", "snare": "....X.......X..o", "clap": "....X.......X...", "ohat": "9.5.8.5.9.5.8.6."}, 8, 4) + steps(g, "X", "crash", 8) + steps(g, "X", "crash2", 16), g.sec(24) + 2, "anthem", seed=8)
    if name == "drip_tune":
        g = Grid(88); o = silence(g.sec(34)); [o.__setitem__(slice(0, len(o)), place(o, drip(core_p(q) + 12, .75, i % 4, .25, sat=.3, plink=.3), g.sec(b) - .004)[:len(o)]) for i, (b, d, q, *_) in enumerate(THEME)]; return o
    if name == "kitchen_beat":                                                                     # one bar of evening
        g = Grid(100, swing=.56); e = groove(g, {"knock": "x..x..x...x.x...", "fork": "..5.7.5...5.7.55", "chopsticks": "....x.......x..o", "rice_shake": "x.5.x.5.x.5.x.5."}, bars=8) + steps(g, "x", "fridge_close", 0) + steps(g, "x", "fridge_open", 14.5) + steps(g, "x", "fridge_close", 16) + steps(g, "x", "toaster_pop", 24) + steps(g, "x", "microwave_ding", 31) + steps(g, "x.....x.....x...x.....x.....x...", "drip", 8, vel=.6) + steps(g, "x", "door_alarm", 12, vel=.6); return render(e, g.sec(34), "kitchen", glue=0, seed=3)
def _hzpeak(x, target, a=.0, b=None, cents=250):
    y = x[n_(a): n_(b) if b else None].mean(1).astype(float); m = 1 << 19; X = np.abs(np.fft.rfft(y * np.hanning(len(y)), m)); f = np.fft.rfftfreq(m, 1 / SR); w = (f > target * 2 ** (-cents / 1200)) & (f < target * 2 ** (cents / 1200)); return 1200 * math.log2(float(f[w][X[w].argmax()]) / target)
def _selftest(only=()):
    """parts: pitch pieces render demos (none given = all)"""
    import time; t0 = time.time(); K = kit("kitchen"); bad = []; do = lambda q: not only or q in only
    if do("pitch"):
        for name, x, note, a, b, tol in (("door_alarm", K.hit("door_alarm"), 86, 0, None, 6), ("drip", drip(79), 79, .03, .3, 8), ("drip low", drip(62), 62, .03, .4, 8), ("drip high", drip(96), 96, .02, .2, 8), ("knock", K.hit("knock"), 43, .02, .5, 15), ("knock E", K.hit("knock", p=40), 40, .02, .5, 15), ("bowl_clink", K.hit("bowl_clink"), 91, 0, None, 8),
            ("microwave_ding", K.hit("microwave_ding"), 96, .1, None, 10), ("toaster ring Eb", K.hit("toaster_pop", p="Eb5"), 75, .45, 1.3, 10), ("washer_buzzer", K.hit("washer_buzzer"), 77, 0, None, 10), ("kettle end", kettle_whistle(3.0), 103, 2.0, 2.9, 25), ("ice ring", K.hit("ice_cube"), 91, .15, None, 12), ("lid_tap", K.hit("lid_tap"), 74, .05, None, 25), ("washer_thump", K.hit("washer_thump"), 31, .02, None, 30),
            ("house kick", kit("house").hit("kick"), 31, .07, .4, 40), ("dub kick", kit("dub").hit("kick"), 31, .08, .4, 40), ("dub sub D", kit("dub").hit("sub", p=38), 38, .15, 1.2, 15), ("dub snare", kit("dub").hit("snare"), 55, .03, .25, 60)):
            c = _hzpeak(x, float(hz(note)), a, b); print(f"  pitch {name:16s} {c:+6.1f} cents"); bad += [name] if abs(c) > tol else []
        assert not bad, f"out of tune: {bad}"
    for k in (*KITS, "kitchen") if do("pieces") else ():
        q = kit(k); w = []
        for p_ in q.pieces:
            x = q.hit(p_, .9, 1); pk = float(np.abs(x).max()); assert np.isfinite(x).all() and x.dtype == F32 and x.shape[1] == 2, (k, p_); assert .02 < pk < 1.8, (k, p_, pk); assert np.abs(x[0]).max() < .02 * pk + .01 and np.abs(x[-1]).max() < .01, (k, p_, "click")
            w.append(pk)
        assert np.array_equal(q.hit(q.pieces[0], .5, 3), q.hit(q.pieces[0], .5, 3)); print(f"  kit {k:8s} {len(q.pieces)} pieces, peaks {min(w):.2f}..{max(w):.2f}, {time.time() - t0:.0f} s", flush=True)
    if do("render"):
        g = Grid(108); a = groove(g, {"kick": "X..x", "snare": "..oX", "hat": "xxxx", "ohat": "..x."}, bars=2); assert np.array_equal(render(a, 5, seed=2), render(a, 5, seed=2)); r = render(a, 5, seed=2, glue=0, only={"kick"}) + render(a, 5, seed=2, glue=0, mute={"kick"}) - render(a, 5, seed=2, glue=0); assert np.abs(r).max() < 1e-4, "stems do not add up"
        g = Grid(174); b = brk(g, 4, 8, seed=1); i = n_(g.sec(4)); assert np.abs(b[: i - 480]).max() < 1e-6 and np.abs(b[i:i + 2400]).max() > .1
        t = time.time(); g = Grid(120, swing=.55); x = render(groove(g, {"kick": "X..x..x.x..x....", "snare": "....X..o.o..X..o", "hat": "x5x5x5x5x5x5x5x5"}, bars=60), 121, "funk"); print(f"  2-minute funk part: {time.time() - t:.1f} s, peak {np.abs(x).max():.2f}")
    if do("demos"):
        for n in ("funk", "house", "garage", "chip", "jungle", "dub", "brush", "anthem", "drip_tune", "kitchen_beat"):
            x = _demo(n); pk = float(np.abs(x).max()); assert np.isfinite(x).all() and .1 < pk < 1.6, (n, pk); save(f"out/demo/drums/{n}.wav", x); print(f"  demo {n:13s} {len(x) / SR:5.1f} s  peak {pk:.2f}  rms {20 * math.log10(float(np.sqrt((x ** 2).mean()))):.1f} dB", flush=True)
        o = []
        for p_ in kit("kitchen").pieces: o += [kit("kitchen").hit(p_, .9, 1), silence(.7)]
        save("out/demo/drums/kitchen_all.wav", np.concatenate(o)); print("  order of kitchen_all:", " ".join(kit("kitchen").pieces))
    print(f"drums OK in {time.time() - t0:.0f} s")
if __name__ == "__main__": _selftest(sys.argv[1:])
