"""kw.machines: drum machines, breaks and style grooves made from nothing, in any meter. Needs no recordings. This docstring is the API.

kw.drums plays recorded kits (and one chip kit). This module is the other half: synthesised 909 / 808 / house / garage / techno / gabber / dub /
halftime voices, a break performed on a synthetic live kit and then chopped, eight style grooves, and a pattern writer for 5/4, 7/8, 11/8,
changing meters and polyrhythm. Events are the same tuples as in kw.drums, so a pattern written here also plays on a recorded kit and back.

QUICK START
  from kw.core import *; from kw import machines as X
  g = Grid(132)
  ev = X.bank("two_step", g, bars=16, energy=.8)                    # list of (t_seconds, piece, vel, art)
  x = X.render(ev, g.sec(64) + 1, "two_step")                       # (n,2) float32, peak at most .89
  in a Song:  ev = X.bank("techno", s.g, 32); s.play("drums", X.render, ev, kit="techno"); s.kicks(X.times(ev, "kick"))

METERS
  Meter(spec, bars=None)     "4/4"  "7/8:2+2+3"  "5/4*4"  "7/8:2+2+3, 7/8:2+2+3, 4/4"  (a list of bars, cycled to reach `bars`)
      .start(bar) absolute beat of a bar line (beats are always quarter notes, as in core.Grid: a 7/8 bar is 3.5 beats)   .at(bar, beat)
      .beats[bar]  .groups[bar] (2+2+3 -> 1, 1, 1.5)  .downs(bar) beats of the group starts  .total  len(m)
      The part after ':' is how the bar is counted. Left out: x/4 in ones, 3 6 9 12 eighths in threes, 8/8 is 3+3+2, else twos and a last three.
  write(grid, meter, rows, at=0, unit=.25, vel=.8, swing=None, swing_unit=None, human=0, seed=0, lock=("kick",), feel=None, through=False)
      rows  {"kick": "x..x..", ...} for every bar | [bar1, bar2, ...] cycled | {"7/8": {...}, "4/4": {...}} one set per kind of bar.
      A string starts again at every bar line; too short = repeated, too long = cut. '|' separates bars inside a string.
      through=True: strings run on over the bar lines (a 5-step string over 4/4 is a polymeter).   "12:x.xx.x..." spreads 12 steps over the bar.
      Instead of a string: "@" hits every group start (first one accented), "@odd" "@even" "@first" "@last" some of them. So this grooves in any meter:
          X.write(g, X.Meter("7/8:2+2+3, 5/4", 8), {"kick": "@odd", "snare": "@even", "hat": "x.o."})
      swing .5 straight .. .67 triplet (None = the grid's), or a dict per piece. Counted from the bar line (16ths) or the group (8ths), so it never
      flips over in odd bars; an odd last step stays straight. human 0..1 = drift and touch, pieces in `lock` stay on the grid. feel = ms late, per piece.
  poly(grid, beats, {"rim": 3, "hat": 4}, at=0, vel=.8)     3 against 4 over `beats` beats. A string is spread evenly: {"rim": "x.x"}
  click(grid, meter, at=0) -> events     a count-in / guide: rim on one, hat on the group starts
  times(ev, "kick", vmin=.3) -> [seconds]    for Song.kicks, duck(), sidechain
  A song that changes meter: Song keeps one number of beats per bar, so make it count in beats:
      m = X.Meter("7/8:2+2+3*3, 4/4", 32); s = Song(140, math.ceil(m.total), "odd", beats=1)
      s.play("bass", B.electric, s.seq(rows, m.start(5)))           # rows start at bar 5 of m; s.edit rows and s.t also take m.start(bar)
  Give such a Song swing=.5: core.Grid counts swing pairs from beat 0, so its 8th swing flips over after every odd bar (write() does not).

STEP CHARACTERS   X 1.0  x .8  m .6  O .48  s .45  o .32  g .27  , .15  1..9 ninths   . or - rest   (all times vel/.8)
  f F flam (hard)   r R ruff of 2 / 3 grace notes   d t q = 2 3 4 hits inside the step, a b c the same, soft   z buzz roll   ? a ghost, half the time
  X x O o f d t q and 1..9 mean the same in kw.drums.

RENDER
  render(events, length_s, kit="house", seed=0, glue=1, pump=None, gain=0, only=None, mute=None, **per_piece) -> (n,2)
      glue 0 = raw hits, 1 = the kit's bus (compression, a crushed parallel copy, soft clip at .89, mono under 120 Hz).
      pump = dB that hats and percussion dip on every kick (techno, gabber, halftime and french_house have their own; None = that, 0 = off).
      only / mute: sets of pieces, for stems; the same seed gives the same hits.
      per_piece: kick=dict(note="F1", decay=1.4, style="909", gain=-2, pan=0). An event's art dict takes the same keys plus cut (seconds).
  KITS   909 808 house garage techno gabber dub halftime live (a dry synthetic drummer), and one per style: french_house bigbeat two_step ...
  pieces kick sub snare ghost rim clap hat ohat phat ride crash shaker shaker_up tamb conga conga_mute cowbell claves tom1 tom2 tom3
  hats cut each other, so do kicks. Tune the kick to the song:  render(ev, L, "house", kick=dict(note="A1"))

ONE HIT   each -> (n,2), attack in the first ms, peak .89 at vel 1. vel changes level, brightness, bend and length. rr = another take of the same drum
  kick(style="house", note=None, vel=1, rr=0, decay=1, click=1, drive=1, bend=1, tone=.5)   909 808 house garage techno gabber dub halftime sub live
      note = pitch of the tail. gabber: drive .5..2, tone 0..1 = how bright the distortion is
  snare(style="909", note=None, vel=1, rr=0, decay=1, snap=1, crack=1, verb=None)    909 808 house garage techno dub halftime gabber live
  rim("garage|dub|808")  clap("house|909|tight|big")  hat("909|808|house|garage|live", decay=.055 s)  ohat(style, decay=.3)  ride()  crash()
  shaker(back=0|1)  tamb()  conga(note="A3", mute=0|1)  cowbell(note=None)  claves()  tom(note="A2")
  boom(notes, length_s, decay=1.6, drive=.5, click=.4, glide=.06, gain=1) -> (n,2)   a long 808 as a bass line. art slide_from=semitones or
      glide=seconds slides, bend works; one note at a time, a new note cuts the last

BREAKS
  make_break(name="amber", bpm=165, colour="sp12", pitch=2.5, seed=0, swing=.53, human=.7, pattern=None, meter="4/4", recorded=False) -> Break
      a drummer plays two bars slowly, it is printed through an old sampler and sped up by `pitch` semitones to bpm. BREAKS lists six patterns;
      pattern=[bar rows, ...] with meter="7/8" makes an odd one. recorded=True performs on kw.drums' funk kit (needs its recordings).
  break_from(audio, bpm, beats=8, start=0) -> Break     any loop: finds which 16ths hold a kick, a snare, a hat
  Break: .audio .bpm .beats .n (16ths) .kind[i] (K S g h .)  
         .slice(i, length=2) starts on the hit itself, however late the drummer was  .find("S")  .loop(times)  .pitched(semitones)
  chop(breaks, grid, meter="4/4", bars=None (8, or all of a Meter), at=0, seed=0, chaos=.35, fill_every=4, energy=1, weight=-9, snap=-9, note="A1", tops=True, crashes=True,
      words=None, give=False) -> (n,2) from t=0, placed at beat `at`
      re-orders the break bar by bar like a jungle producer: retriggers, triplets, reverses, pitched rolls, 3-3-2 stutters. No bar repeats.
      chaos .2 rolls, .5 busy, .9 breakcore. weight / snap: dB of a tuned kick and a crisp snare under the slices (None = off).
      words=["K=S=K=hS", ...]: one letter per 8th: K S h slices, = hold, r R t repeats, G climbing, Z stretched, v reversed, p pitched down, _ silence.
      give=True returns (audio, events) so the kicks can duck the bass.
  jungle(grid, bars=None, ...)      chop() over three breaks made for you at the grid's tempo
  cut(audio, times) -> [slices]    cut at onsets, e.g. kw.glitch.onsets(audio)
  rearrange(slices, order, grid, at=0, unit=.25, beats=None) -> (n,2)   order: (step, slice[, dict(pitch, gain, rev, len, roll)]), each slice cuts the last
  stretch(x, factor=2, grain=.038)  the metallic time stretch of an early sampler     colour(x, "sp12|tape|dusty|crushed|dub|clean")  print a drum loop

STYLES   bank(name, grid, bars=8, at=0, energy=1, seed=0, fill_every=None, meter=None, human=None, swing=None) -> events
  french_house 124  bigbeat 104  two_step 132  triphop_dub 99  techno 134  gabber 150  halftime 150      (tempo they were written for: STYLES[name]["bpm"])
  variations never repeat back to back, a fill closes each phrase, a bigger one every second phrase. energy 0..1 brings the pieces in one by one.
  meter="7/8" or a Meter: the same patterns cut (or continued) to the bar, straight away usable but not composed for it. bars may be left out then.
  triphop_dub wants its rim in an echo:  F.throws(X.render(ev, L, "triphop_dub", only={"rim"}), [(t, t + .1) for t in X.times(ev, "rim")], F.beat(99, "1/8."))

NOT HERE   risers, impacts, sub drops: kw.synth. Stutters, scratches, beat repeat on finished audio: kw.glitch. Acoustic kits: kw.drums.
LIMITS     the live kit is a sketch of a drummer: good behind colour(), thin when bare. Nothing here was judged by ear when it was ported, only measured.
Check:  python -m kw.machines"""
from __future__ import annotations
import math, os, re, sys, zlib
from fractions import Fraction
from functools import lru_cache
import numpy as np
from numba import njit
from scipy import signal as sg
from .core import SR, Grid, Note, db, hz, n_, p as _p
F32 = np.float32; TAU = 2 * np.pi

# =====================================================================================================================  meters and patterns
def _groups(n, d):
    if d <= 4: return [1] * n
    if n == 8: return [3, 3, 2]
    if n % 3 == 0 and n > 3 or n == 3: return [3] * (n // 3)
    return [2] * (n // 2) if n % 2 == 0 else [2] * ((n - 3) // 2) + [3]
class Meter:
    """a row of bars, each with its own signature. See the module docstring."""
    def __init__(s, spec="4/4", bars=None):
        if isinstance(spec, Meter): q = list(zip(spec.sig, spec.beats, spec.groups))
        else:
            q = []
            for w in re.split(r"[,;]\s*", spec) if isinstance(spec, str) else [w for x in spec for w in re.split(r"[,;]\s*", x)]:
                m = re.fullmatch(r"\s*(\d+)/(\d+)(?::([\d+]+))?(?:\s*\*\s*(\d+))?\s*", w)
                if not m: raise ValueError(f"meter: cannot read {w!r}, write 7/8 or 7/8:2+2+3 or 7/8*4")
                n, d = int(m[1]), int(m[2]); g = [int(k) for k in m[3].split("+")] if m[3] else _groups(n, d)
                if sum(g) != n or n < 1: raise ValueError(f"meter: {w!r}: the groups add up to {sum(g)}, not {n}")
                q += [(f"{n}/{d}", 4 * n / d, [4 * k / d for k in g])] * int(m[4] or 1)
        k = len(q) if bars is None else int(bars); q = [q[i % len(q)] for i in range(k)]
        s.sig, s.beats, s.groups = [a for a, _, _ in q], [b for _, b, _ in q], [c for _, _, c in q]; s._s = [0.0]
        for b in s.beats: s._s.append(s._s[-1] + b)
        s.total = s._s[-1]
    def __len__(s): return len(s.beats)
    def start(s, bar): return s._s[bar]
    def at(s, bar, beat=0.0): return s._s[bar] + beat
    def downs(s, bar): return [s._s[bar] + sum(s.groups[bar][:k]) for k in range(len(s.groups[bar]))]

VEL = {"X": 1.0, "x": .8, "m": .62, "O": .48, "s": .45, "o": .32, "g": .27, ",": .15, **{str(i): i / 9 for i in range(1, 10)}}
def _hits(c, step, r):
    """step character -> [(seconds from the step, level at vel .8)]; negative = grace notes"""
    if c in VEL: return [(0, VEL[c])]
    if c == "?": return [(0, .25)] if r.random() < .5 else []
    if c in "fF": return [(-r.uniform(.019, .027), .34), (0, .88 if c == "f" else 1.0)]
    if c in "rR": k = 2 if c == "r" else 3; u = min(.036, step * .42); return [(-(k - i) * u * r.uniform(.94, 1.06), .24 + .07 * i) for i in range(k)] + [(0, .88 if c == "r" else 1.0)]
    if c in "dtqabc": m = {"d": 2, "t": 3, "q": 4, "a": 2, "b": 3, "c": 4}[c]; v = .8 if c in "dtq" else .41; return [(step * j / m, v * (1, .8, .86, .82)[j]) for j in range(m)]
    if c == "z": m = max(3, int(step * 2 / .034)); return [(step * 2 * j / m, .5 * (1 - .55 * j / m)) for j in range(m)]
    raise ValueError(f"write: unknown step {c!r}")
def _swung(x, w, u, groups):
    """position in the bar (beats) -> swung position. Pairs count from the bar line (16ths and finer) or from the group (8ths)"""
    if w == .5: return x
    a, end = 0.0, sum(groups)
    if u >= .5 - 1e-9:
        for g in groups:
            if x < a + g - 1e-9: end = a + g; break
            a += g
    k = math.floor((x - a) / (2 * u) + 1e-9); f = (x - a) / (2 * u) - k
    if a + 2 * u * (k + 1) > end + 1e-9: return x
    return a + 2 * u * (k + (f / .5 * w if f < .5 else w + (f - .5) / .5 * (1 - w)))
def write(grid, meter, rows, at=0.0, unit=.25, vel=.8, swing=None, swing_unit=None, human=0.0, seed=0, lock=("kick",), feel=None, through=False):
    """text patterns in any meter -> events. See the module docstring."""
    M = Meter(meter); r = _rng("write", seed); ev = []; ran = {}; feel = feel or {}; u = swing_unit or grid.u; drift = 0.0; k = vel / .8
    keyed = isinstance(rows, dict) and rows and all("/" in q for q in rows)
    if keyed:
        lost = sorted(set(M.sig) - {q.split(":")[0] for q in rows})
        if lost: raise ValueError(f"write: no rows for {lost}")
    for b in range(len(M)):
        D = rows[M.sig[b]] if keyed else rows if isinstance(rows, dict) else rows[b % len(rows)]; B, G = M.beats[b], M.groups[b]; drift = .7 * drift + r.normal(0, 1)
        for piece, text in D.items():
            if not text: continue
            w = swing.get(piece, swing.get("*", .5)) if isinstance(swing, dict) else grid.swing if swing is None else swing; put = []
            if text[0] == "@":
                S = [sum(G[:j]) for j in range(len(G))]; pick = {"": S, "odd": S[::2], "even": S[1::2], "first": S[:1], "last": S[-1:]}.get(text[1:])
                if pick is None: raise ValueError(f"write: {text!r}: @, @odd, @even, @first or @last")
                put = [(q, "X" if q == 0 else "x", unit) for q in pick]
            else:
                m = re.match(r"\s*(\d+):", text); st = B / int(m[1]) if m else unit; T = text[m.end():] if m else text
                Q = [re.sub(r"\s", "", q) for q in T.split("|")]; Q = [q for q in Q if q] or ["."]
                if through: q = "".join(Q); o = ran.get(piece, 0)
                else: q = Q[b % len(Q)]; o = 0
                n = int(round(B / st, 6)) if abs(B / st - round(B / st)) < 1e-6 else math.ceil(B / st); ran[piece] = o + n
                put = [(i * st, q[(o + i) % len(q)], st) for i in range(n)]
            for x, c, st in put:
                if c in ".-": continue
                a = grid.sec(at + M.start(b) + _swung(x, w, u, G), False); step = grid.sec(at + M.start(b) + x + st, False) - grid.sec(at + M.start(b) + x, False)
                for off, v in _hits(c, step, r):
                    v = v * k * (1 + human * .24 * (1.25 - min(1, v * k)) * r.normal()); j = 0 if piece in lock else human * (.0016 * drift + r.normal(0, .003))
                    ev.append((max(0.0, float(a + off + j + feel.get(piece, feel.get("*", 0)) * 1e-3)), piece, float(np.clip(v, .03, 1)), {}))
    return sorted(ev, key=lambda e: e[0])
def poly(grid, beats, parts, at=0.0, vel=.8):
    """every part shares the same `beats`, cut into its own number of even steps: {"rim": 3, "hat": 4}"""
    ev = []; r = _rng("poly")
    for piece, q in parts.items():
        s = "X" + "x" * (q - 1) if isinstance(q, int) else re.sub(r"\s", "", q); st = beats / len(s)
        for i, c in enumerate(s):
            if c in ".-": continue
            a = grid.sec(at + i * st, False); L = grid.sec(at + (i + 1) * st, False) - a; ev += [(max(0.0, a + o), piece, min(1.0, v * vel / .8), {}) for o, v in _hits(c, L, r)]
    return sorted(ev, key=lambda e: e[0])
def click(grid, meter, at=0.0): return write(grid, meter, {"rim": "@first", "hat": "@"}, at, swing=.5)
def times(events, *pieces, vmin=0.0): return [e[0] for e in events if e[1] in pieces and e[2] >= vmin]

# =====================================================================================================================  helpers (channel first inside, (n,2) outside)
def _rng(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def _hz(q): return float(hz(_p(q)))
def _sos(kind, fc, o=2): return sg.butter(o, np.clip(np.asarray(fc, float), 8, SR * .49), kind, fs=SR, output="sos")
def flt(x, kind, fc, o=2): return sg.sosfilt(_sos(kind, fc, o), x, axis=-1).astype(F32)
def _shelf(x, fc, gain, kind="high", q=.707):
    A = 10 ** (gain / 40); w = TAU * min(fc, SR * .48) / SR; c, s = math.cos(w), math.sin(w); al = s / 2 / q; r = 2 * math.sqrt(A) * al
    if kind == "peak": b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == "high": b = [A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)]; a = [(A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r]
    else: b = [A * ((A + 1) - (A - 1) * c + r), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - r)]; a = [(A + 1) + (A - 1) * c + r, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - r]
    return sg.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1).astype(F32)
def _eq(x, *bands):
    for b in bands: x = flt(x, {"hp": "high", "lp": "low"}[b[0]], b[1], b[2] if len(b) > 2 else 2) if b[0] in ("hp", "lp") else _shelf(x, b[1], b[2], b[0], b[3] if len(b) > 3 else .707)
    return x
@lru_cache(None)
def _fir(k): return sg.firwin(48 * k + 1, .955 / k, window=("kaiser", 9)).astype(F32)
def _over(x, fn, k=4):
    """a memoryless bend at k times the rate, no latency"""
    x = np.atleast_2d(np.asarray(x, F32)); return np.stack([sg.resample_poly(fn(sg.resample_poly(c, k, 1, window=_fir(k))), 1, k, window=_fir(k))[:x.shape[1]] for c in x]).astype(F32)
def _drive(x, amt=1.0, bias=0.0, k=4): g = 1 + amt; b = math.tanh(bias); return _over(x, lambda v: ((np.tanh(v * g + bias) - b) / g ** .75).astype(F32), k)
def _edb(n, pts, sm=.0015):
    """envelope from (ms, dB) points, smoothed after the first"""
    t = np.arange(n) / SR * 1e3; a = np.array(pts, float); e = 10 ** (np.interp(t, a[:, 0], a[:, 1]) / 20); w = int(sm * SR)
    if w > 1: e = np.convolve(np.pad(e, (w, w), "edge"), np.ones(w) / w, "same")[w:-w]
    return (e * np.interp(t, [0, t[-1] * .92 + 1e-6, t[-1] + 1e-3], [1, 1, 0])).astype(F32)
def _phase(f): return TAU * (np.cumsum(f) - f[0]) / SR
def _norm(x, p=.89): return (x * (p / (np.abs(x).max() + 1e-9))).astype(F32)
@njit(cache=True, fastmath=True)
def _modes(n, f, a, d, ph, sr):
    o = np.zeros(n, np.float32)
    for m in range(len(f)):
        r = np.exp(-1 / (d[m] * sr)); w = 2 * np.pi * f[m] / sr; c = r * np.cos(w); s = r * np.sin(w); x = a[m] * np.cos(ph[m]); y = a[m] * np.sin(ph[m])
        for i in range(n):
            o[i] += y; x, y = x * c - y * s, x * s + y * c
            if (i & 1023) == 0 and x * x + y * y < 1e-12: break
    return o
def _noise(n, r, ch=2, corr=0.0):
    w = r.standard_normal((ch, n)).astype(F32) * F32(.33)
    if ch == 2 and corr > 0: w = w * F32(math.sqrt(1 - corr)) + w.mean(0) * F32(1.4142 * math.sqrt(corr))
    return w
def _tvnoise(n, r, gain, ch=2, nper=1024):
    """noise shaped by gain(t seconds, f Hz) -> dB"""
    w = _noise(n + 2 * nper, r, ch); f, t, Z = sg.stft(w, SR, nperseg=nper, noverlap=nper * 3 // 4); G = 10 ** (np.maximum(gain((t - nper / SR)[None, :], f[:, None]), -120) / 20)
    return sg.istft(Z * G, SR, nperseg=nper, noverlap=nper * 3 // 4)[1][:, nper:nper + n].astype(F32)
@lru_cache(32)
def _ir(rt, seed, bright, hp):
    n = int(rt * 1.25 * SR); r = _rng("ir", seed)
    x = _tvnoise(n, r, lambda t, f: -60 * np.maximum(t, 0) / (rt * np.interp(f, [0, 300, 2000, 8000, 16000], [1.1, 1, .85, .4 + .5 * bright, .2 + .35 * bright])) - np.interp(f, [2000, 14000], [0, 10 - 8 * bright]), nper=512)
    x *= np.minimum(np.arange(n) / (.006 * SR), 1).astype(F32)
    for c in range(2):
        for k in range(9): i = int((.0015 + .024 * rt / .35 * r.random() ** 1.3) * SR); x[c, min(i, n - 1)] += r.choice([-1, 1]) * (1.6 - .13 * k)
    x = np.pad(flt(x, "high", hp), ((0, 0), (n_(.004), 0))); return (x / np.sqrt((x ** 2).sum(1, keepdims=True) + 1e-9)).astype(F32)
def _room(x, mix=.2, rt=.35, bright=.5, seed=1, hp=200):
    """small stereo room without lows, so the sub stays dry"""
    ir = _ir(rt, seed, bright, hp); w = np.stack([sg.oaconvolve(x.mean(0), c) for c in ir]); return (np.pad(x, ((0, 0), (0, w.shape[1] - x.shape[1]))) + w * mix).astype(F32)
def _vel(x, vel, dark=9.0, fc=2500):
    vel = float(np.clip(vel, .02, 1)); return ((_shelf(x, fc, -dark * (1 - vel)) if vel < .98 else x) * F32(vel ** 1.35)).astype(F32)
def _vari(x, ratio):
    """play (c,n) audio faster (ratio > 1) or slower: pitch and length move together, band-limited"""
    q = Fraction(float(ratio)).limit_denominator(160); return np.asarray(x, F32) if q == 1 else sg.resample_poly(x, q.denominator, q.numerator, axis=-1).astype(F32)
def _fades(x, i, o):
    x = np.array(x, F32); a, b = min(n_(i), x.shape[-1]), min(n_(o), x.shape[-1])
    if a: x[..., :a] *= np.linspace(0, 1, a, dtype=F32)
    if b: x[..., -b:] *= np.linspace(1, 0, b, dtype=F32)
    return x
def _in(x): x = np.asarray(x, F32); return np.stack([x, x]) if x.ndim == 1 else x.T.copy()
def _pub(x): return np.ascontiguousarray(x.T, F32)
def _q(v): return int(np.clip(round(v * 24), 1, 24))

# =====================================================================================================================  one-shots
_KICK = dict(  # note, sweep (depth x f0, tau ms, power), slow sweep, envelope (ms, dB), beater, drive, 2nd harmonic
 house=dict(note="A1", sw=(2.9, 21, 1.55), sl=(.10, 60), env=[(0, 0), (48, -1.5), (75, -5), (125, -14), (170, -24), (230, -40), (290, -70)], click=.75, tick=.45, drv=1.15, h2=.18),
 garage=dict(note="Bb1", sw=(3.3, 12, 1.35), sl=(.05, 40), env=[(0, 0), (32, -1.5), (60, -7), (95, -17), (135, -30), (185, -60)], click=.8, tick=.5, drv=1.1, h2=.17),
 techno=dict(note="F1", sw=(3.6, 16, 1.3), sl=(.12, 55), env=[(0, 0), (60, -1), (110, -4), (180, -11), (260, -21), (350, -36), (430, -70)], click=.7, tick=.35, drv=2.4, h2=.10),
 dub=dict(note="F#1", sw=(1.6, 14, 1.2), sl=(.10, 70), env=[(0, 0), (60, -2), (120, -7), (210, -15), (330, -27), (470, -45), (560, -75)], click=.3, tick=.12, drv=.7, h2=.08),
 halftime=dict(note="E1", sw=(5.2, 13, 1.25), sl=(.35, 42), env=[(0, 0), (55, -1), (130, -5), (260, -13), (400, -24), (560, -42), (680, -75)], click=.9, tick=.6, drv=1.6, h2=.12),
 sub=dict(note="E1", sw=(.9, 10, 1.1), sl=(.0, 40), env=[(0, 0), (80, -1.5), (200, -8), (340, -18), (520, -34), (640, -75)], click=0, tick=0, drv=.25, h2=0),
 live=dict(note="D2", sw=(.8, 9, 1.2), sl=(.06, 50), env=[(0, 0), (22, -2), (55, -8), (100, -17), (160, -29), (230, -48), (280, -75)], click=1.0, tick=.9, drv=.6, h2=.22),
 **{"909": dict(note="G1", sw=(2.7, 15.5, 1.7), sl=(.06, 60), env=[(0, 0), (45, -2), (65, -6), (112, -12), (175, -21), (235, -31), (290, -45), (340, -70)], click=.8, tick=.5, drv=.55, h2=.06),
    "808": dict(note="G1", sw=(1.7, 6.5, 1.0), sl=(.16, 36), env=[(0, 0), (20, -1), (114, -6), (265, -13), (476, -22), (748, -34), (1050, -50), (1300, -75)], click=.28, tick=.05, drv=.35, h2=.03)})
@lru_cache(128)
def _kick(style, f0, vq, rr, decay, click, drv, bend):
    P = _KICK[style]; vel = vq / 24; r = _rng("kick", style, rr); env = [(a * decay * (.72 + .28 * vel), b) for a, b in P["env"]]; n = int((env[-1][0] + 15) * 1e-3 * SR); t = np.arange(n) / SR * 1e3
    d, tau, q = P["sw"]; f = f0 * (1 + d * bend * (.55 + .45 * vel) * np.exp(-(t / tau) ** q) + P["sl"][0] * np.exp(-t / P["sl"][1])); ph = _phase(f)
    s = np.sin(ph) + P["h2"] * np.sin(2 * ph + .4) * np.exp(-t / 45) + .05 * np.sin(3 * ph) * np.exp(-t / 25); s *= _edb(n, env) * np.minimum(t / .35, 1)
    D = P["drv"] * drv; s = flt(_drive(s, 2.2 * D, .12 * D)[0], "high", 18); s /= np.abs(s).max() + 1e-9
    # beater: a very short falling chirp, a noise tick and a knock of the shell
    m = min(n_(.03), n); tc = np.arange(m) / SR * 1e3; chirp = np.sin(_phase(420 + 3400 * np.exp(-tc / 1.1) + 900 * np.exp(-tc / 4))) * np.exp(-tc / 2.6) * np.minimum(tc / .12, 1)
    nz = flt(_noise(m, r, 2, .6), "band", [1800, 9500], 1) * np.exp(-tc / 2.2) * np.minimum(tc / .1, 1); nz /= np.abs(nz).max() + 1e-9
    s[:m] += np.sin(_phase(150 + 190 * np.exp(-tc / 9))) * np.exp(-tc / 11) * np.minimum(tc / .6, 1) * .16 * P["click"] * vel; y = np.stack([s, s])
    y[:, :m] += (P["click"] * .42 * chirp + P["tick"] * .30 * (nz if style not in ("sub", "808") else nz.mean(0))) * click * vel; return _norm(y)
@lru_cache(64)
def _gabber(f0, rr, decay, drv, bend, tone):
    """a kick through a mixer that is far too hot: long sweep, clipped flat, then the mids split off and clipped twice more"""
    n = n_(.36 * decay + .03); t = np.arange(n) / SR * 1e3; r = _rng("gab", rr); f = f0 * (1 + 7.5 * bend * np.exp(-(t / 7.5) ** .85) + 2 * bend * np.exp(-(t / 56) ** 1.35)); ph = _phase(f); tn = .3 + tone
    e = _edb(n, [(0, 0), (90, -1), (200 * decay, -6), (300 * decay, -13), (345 * decay, -24), (375 * decay, -60)]); x = (np.sin(ph) + .25 * np.sin(2 * ph + .8) + .30 * _noise(n, r, 1)[0] * np.exp(-t / 9) + .05 * _noise(n, r, 1)[0]) * e * np.minimum(t / .3, 1)
    a = _drive(x, 9 * drv, .25, 8); m = _eq(a, ("hp", f0 * 4.2), ("peak", 700, 5.6, .6), ("high", 1300, 14)); m = _drive(_norm(m, 1), 4.5 * drv, .15, 8); m = _eq(m, ("hp", 170), ("peak", 420, 2, .7), ("high", 1100, 7.5), ("peak", 3600, -3, .9), ("lp", 5600 + 3400 * tn))
    m = _drive(_norm(m, 1), 6 * drv, .1, 8); m = _eq(m, ("hp", 220, 1), ("peak", 1050, 3.5, .6), ("peak", 3600, -4, .8), ("lp", 5200 + 3000 * tn)); lo = _eq(a, ("lp", f0 * 6), ("peak", f0 * 2.1, 3, .9))
    g = _edb(n, [(0, 0), (120, -.5), (240 * decay, -2.5), (330 * decay, -9), (375 * decay, -60)]); y = flt(_drive((_norm(lo, 1) * .8 + _norm(m, 1) * 1.1) * g, 1.3, .05, 8)[0], "high", 24); y = _fades(y, 0, .0045); return _norm(np.stack([y, y]))
def _pick(table, style, what):
    if style not in table: raise ValueError(f"{what}: no style {style!r}, one of {', '.join(sorted(table))}")
    return table[style]
def _ckick(style="house", note=None, vel=1.0, rr=0, decay=1.0, click=1.0, drive=1.0, bend=1.0, tone=.5):
    if style != "gabber": _pick(_KICK, style, "kick")
    f0 = _hz(note if note is not None else "E1" if style == "gabber" else _KICK[style]["note"]); vq = _q(vel)
    x = _gabber(f0, rr % 6, decay, drive, bend, tone) if style == "gabber" else _kick(style, f0, vq, rr % 4, decay, click, drive, bend); return _vel(x, vel, 7, 1200)
_SN = dict(  # body Hz, balance, sweep, body envelope, noise envelope, noise dB, noise spectrum (Hz, dB), stick
 house=dict(f=(196, 340), bal=(1, .38), sw=(.8, 8), b=[(0, 0), (16, -3), (40, -12), (75, -28), (120, -60)], nz=[(0, 0), (10, -5), (45, -10), (95, -20), (150, -36), (200, -70)], ng=4, prof=[(200, -24), (900, -11), (2200, -6), (5000, 0), (9000, -1), (14000, -5), (20000, -13)], crack=.7, verb=.16),
 garage=dict(f=(238, 418), bal=(1, .5), sw=(.7, 6), b=[(0, 0), (10, -3), (28, -13), (55, -30), (90, -60)], nz=[(0, 0), (8, -6), (30, -12), (65, -24), (100, -42), (130, -70)], ng=4, prof=[(300, -22), (1200, -7), (2600, -3), (5200, 0), (10000, -2), (16000, -8), (20000, -14)], crack=1.0, verb=.10),
 techno=dict(f=(178, 322), bal=(1, .5), sw=(.6, 7), b=[(0, 0), (12, -4), (34, -14), (70, -32), (110, -60)], nz=[(0, 0), (9, -5), (40, -11), (90, -22), (150, -40), (190, -70)], ng=3.5, prof=[(300, -20), (1200, -5), (2800, 0), (6000, -1), (11000, -5), (20000, -16)], crack=.8, verb=.2),
 dub=dict(f=(158, 274), bal=(1, .5), sw=(.5, 12), b=[(0, 0), (24, -3), (60, -11), (120, -26), (190, -60)], nz=[(0, -1), (20, -6), (90, -12), (180, -24), (280, -42), (340, -70)], ng=2, prof=[(200, -18), (800, -7), (2200, -1), (4500, 0), (7500, -7), (12000, -16), (20000, -32)], crack=.4, verb=.30),
 halftime=dict(f=(182, 318), bal=(1, .55), sw=(1.4, 10), b=[(0, 0), (34, -1.5), (70, -8), (130, -21), (200, -60)], nz=[(0, 0), (26, -4), (110, -8), (230, -17), (340, -32), (430, -70)], ng=3.5, prof=[(200, -16), (700, -8), (2000, -3), (4500, 0), (9000, -1), (14000, -4), (20000, -12)], crack=1.0, verb=.34),
 gabber=dict(f=(205, 360), bal=(1, .6), sw=(1.6, 9), b=[(0, 0), (26, -2), (60, -10), (110, -26), (160, -60)], nz=[(0, 0), (20, -3), (90, -8), (170, -20), (240, -70)], ng=3, prof=[(300, -14), (1000, -5), (3000, 0), (7000, -1), (12000, -7), (20000, -18)], crack=1.0, verb=.12),
 live=dict(f=(198, 356), bal=(1, .55), sw=(.25, 8), b=[(0, 0), (10, -3), (35, -11), (80, -24), (150, -46), (190, -70)], nz=[(0, 0), (12, -5), (55, -11), (120, -21), (190, -36), (250, -70)], ng=3.5, prof=[(200, -20), (700, -9), (1800, -4), (4200, 0), (7500, -2), (12000, -9), (20000, -22)], crack=1.2, verb=.28),
 **{"909": dict(f=(186, 332), bal=(1, .42), sw=(.75, 9), b=[(0, 0), (18, -3), (45, -11), (90, -26), (150, -60)], nz=[(0, 0), (14, -6), (60, -11), (130, -21), (200, -36), (260, -70)], ng=4.0, prof=[(200, -26), (700, -15), (2000, -8), (4500, 0), (9000, -1), (14000, -6), (20000, -14)], crack=.5, verb=.05),
    "808": dict(f=(176, 336), bal=(1, .75), sw=(.12, 14), b=[(0, 0), (12, -4), (40, -13), (80, -26), (130, -60)], nz=[(0, 0), (30, -8), (70, -20), (110, -36), (150, -70)], ng=4, prof=[(300, -30), (1200, -14), (3000, -3), (6000, 0), (12000, -5), (20000, -14)], crack=.25, verb=.05)})
@lru_cache(256)
def _snare(style, ratio, vq, rr, decay, snap, crack):
    P = _SN[style]; vel = vq / 24; r = _rng("sn", style, rr); k = decay * (.75 + .25 * vel); n = int((max(P["b"][-1][0], P["nz"][-1][0]) * k + 12) * 1e-3 * SR); t = np.arange(n) / SR * 1e3; b = np.zeros(n); j = r.uniform(-.006, .006)
    for f, g, q in zip(P["f"], P["bal"], (1.0, .62)): b += g * np.sin(_phase(f * ratio * (1 + j) * (1 + P["sw"][0] * (.5 + .5 * vel) * np.exp(-t / P["sw"][1]))) + .25) * _edb(n, [(a * k * q, d) for a, d in P["b"]], .0006)
    if style == "live":  # the higher modes of a real drum head, short
        for q, g, d in ((1.35, .22, 26), (2.42, .20, 16), (2.95, .14, 11), (3.62, .10, 8)): b += g * np.sin(TAU * P["f"][0] * ratio * q * t / 1e3 + r.uniform(0, 6)) * np.exp(-t / d)
    b *= np.minimum(t / .25, 1); b = _drive(b * .8, 1.6, .1)[0]; b /= np.abs(b).max(); H, G = zip(*P["prof"])
    z = _tvnoise(n, r, lambda tt, f: np.interp(np.log(f + 1), np.log(np.array(H) + 1), G) - np.maximum(tt, 0) * 30 * np.interp(f, [4000, 16000], [0, 1]), 2, 512); z /= np.sqrt((z[:, :n_(.02)] ** 2).mean()) * 3.2
    z *= _edb(n, [(a * k, d) for a, d in P["nz"]], .0005) * (np.minimum(t / .2 + .05, 1) * float(db(P["ng"])) * snap * (.45 + .55 * vel) * (1 + .22 * np.sin(TAU * P["f"][0] * ratio * t / 1e3) * np.exp(-t / 40))).astype(F32)   # the wires answer the head
    m = n_(.012); tc = np.arange(m) / SR * 1e3; c = (np.sin(_phase(P["f"][1] * ratio * 2.3 + 2600 * np.exp(-tc / .9))) * np.exp(-tc / 1.8) + 1.4 * flt(_noise(m, r, 1)[0], "band", [1500, 7000], 1) * np.exp(-tc / 1.5)) * np.minimum(tc / .1, 1)
    y = np.stack([b, b]) * .72 + z; y[:, :m] += c * P["crack"] * crack * .25 * vel
    if style == "gabber": y = _eq(_drive(y * 1.2, 3.5, .1), ("peak", 1800, 3, .8), ("hp", 110))
    if style == "halftime": y = _drive(y, 1.2, .05)
    return _norm(y)
@lru_cache(256)
def _snare_wet(style, ratio, vq, rr, decay, snap, crack, v): return _norm(_room(_snare(style, ratio, vq, rr, decay, snap, crack), v, {"halftime": .55, "dub": .6}.get(style, .22), .55, 3))
def _csnare(style="909", note=None, vel=1.0, rr=0, decay=1.0, snap=1.0, crack=1.0, verb=None):
    P = _pick(_SN, style, "snare"); v = P["verb"] if verb is None else verb; a = (style, 1.0 if note is None else _hz(note) / P["f"][0], _q(vel), rr % 6, decay, snap, crack); return _vel(_snare_wet(*a, v) if v else _snare(*a), vel, 8, 2500)
_RIM = {"garage": ((455, 1667, 2480, 4100), (.0050, .0038, .002, .0012)), "dub": ((410, 1190, 1840, 3300), (.009, .006, .004, .0015)), "808": ((480, 1720, 2300, 5200), (.0045, .003, .002, .001))}
@lru_cache(64)
def _rim(style, rr, ratio, verb):
    r = _rng("rim", style, rr); n = n_(.09); j = 1 + r.uniform(-.008, .008); H, D = _RIM[style]; x = _modes(n, np.array(H) * ratio * j, np.array([.55, 1, .55, .35]), np.array(D), np.array([.2, .1, .4, .9]), float(SR))
    m = n_(.004); x[:m] += flt(_noise(m, r, 1)[0], "high", 2500, 1) * np.exp(-np.arange(m) / SR / .0007).astype(F32) * F32(.5); x = flt(_drive(x, 1.5, .1)[0], "high", 260); y = _norm(np.stack([x, x])); return _norm(_room(y, verb, .7 if style == "dub" else .3, .5, 5)) if verb else y
def _crim(style="garage", note=None, vel=1.0, rr=0, verb=.12): _pick(_RIM, style, "rim"); return _vel(_rim(style, rr % 4, 1.0 if note is None else _hz(note) / _RIM[style][0][0], verb), vel, 8, 2500)
_CLAP = {"house": (.30, .22, .28), "909": (.36, .06, .28), "tight": (.16, .06, .28), "big": (.48, .35, .6)}
@lru_cache(64)
def _clap(style, rr, decay, verb):
    r = _rng("clap", style, rr); T, v, rt = _CLAP[style]; v = v if verb is None else verb; T *= decay; n = n_(T + .06); t = np.arange(n) / SR * 1e3; w = _noise(n, r, 2, .25); y = np.zeros((2, n), F32)
    hands = 1 if style in ("909", "tight") else 3        # house and big: three people, so three slightly different sets of bursts
    for h in range(hands):
        for c in range(2):
            e = np.zeros(n); gaps = [0, 6.5, 14] if style == "tight" else [0, 8.5, 18.5, 29]
            for i, g in enumerate(gaps):
                q = t - (g + (r.uniform(-1.1, 1.1) * (1 + h) if i else h * r.uniform(0, 2.5))); last = i == len(gaps) - 1; k = np.where(q >= 0, np.exp(-np.maximum(q, 0) / (9.0 if last else 3.1)) * np.minimum(np.maximum(q, 0) / .15, 1), 0); e = np.maximum(e, k * (1 if last else .72 + .09 * i))
                if last: e = np.maximum(e, np.where(q >= 0, .26 * np.exp(-np.maximum(q, 0) / (T * 1e3 / 5.2)), 0))
            y[c] += np.roll(w[c], h * 977) * e.astype(F32) * F32(.62 ** h)
    f = 1080 * (1 + r.uniform(-.03, .03)); y = flt(y, "band", [f * .72, f * 1.45], 1) + .55 * flt(y, "band", [2100, 5200], 1) + .16 * flt(y, "high", 6500, 1); y = _norm(_drive(_norm(_eq(y, ("hp", 420), ("lp", 13500)), .9), 1.0)); return _norm(_room(y, v, rt, .6, 4, 350)) if v else y
def _cclap(style="house", vel=1.0, rr=0, decay=1.0, verb=None): _pick(_CLAP, style, "clap"); return _vel(_clap(style, rr % 6, decay, verb), vel, 6, 3000)
@lru_cache(32)
def _squares(rr, n, freqs):
    """detuned squares as odd partials up to 20 kHz, so nothing aliases"""
    r = _rng("sq", rr); f, a = [], []
    for q in np.array(freqs) * (1 + r.uniform(-.004, .004, len(freqs))): k = np.arange(1, int(20000 / q) + 1, 2); f += list(q * k); a += list(1 / k)
    return np.stack([_modes(n, np.array(f), np.array(a), np.full(len(f), 50.0), r.uniform(0, 6.28, len(f)), float(SR)) for _ in range(2)])
_HAT = {"909": (420, 19000, 5600, 380), "house": (500, 19500, 6400, 900), "garage": (700, 20000, 7600, 900), "live": (360, 17500, 4300, 420), "808": None}
@lru_cache(256)
def _hat(style, dq, rr, tone):
    """a plate of 420 inharmonic modes plus shaped noise; 808 = six squares"""
    d = dq / 1000; n = n_(min(d * 2.4 + .03, 3.2)); t = np.arange(n) / SR; r = _rng("hat", style, rr)
    if style == "808":
        x = _squares(rr, n, (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)); y = .9 * flt(x, "band", [2600, 4300], 1) * np.exp(-t / (d * .30)) + flt(x, "band", [6200, 9800]) * np.exp(-t / (d * .42)); y = flt(y, "high", 5200, 3) * np.minimum(t / .0002, 1); y += .12 * flt(_noise(n, r), "high", 8000) * np.exp(-t / (d * .35))
    else:
        lo, hi, top, hp = _HAT[style]; m = 420; f = lo * (hi / lo) ** (r.random(m) ** .62); L = np.log2(f / top); a = 10 ** ((np.where(L < 0, L * 7.0, -L * L * 6) - 6 * r.random(m)) / 20); dd = d * .55 * (1.25 - .45 * np.clip(np.log2(f / 3000) / 2.6, 0, 1)) * r.uniform(.6, 1.4, m)
        x = np.stack([_modes(n, f * (1 + r.uniform(-.0006, .0006, m) * c), a, dd, r.uniform(0, 6.28, m), float(SR)) for c in (0, 1)]); x /= np.sqrt((x[:, :n_(.045)] ** 2).mean()) * 4
        z = _tvnoise(n, r, lambda tt, q: np.where(q < top, 12 * np.log2(np.maximum(q, 20) / top), -3.5 * np.log2(np.maximum(q, 20) / top)), 2, 512); z /= np.sqrt((z ** 2).mean()) * 4
        y = _drive(_norm(flt((x * .85 + z * .75 * np.exp(-t / (d * .36))) * (1 + .55 * np.exp(-t / .003)), "high", hp, 1), .9), 1.8)
    return _norm(_shelf(y, 6500, 8 * (tone - .5)) * np.interp(t, [0, t[-1] * .8, t[-1]], [1, 1, 0]))
def _chat(style="909", vel=1.0, rr=0, decay=.055, tone=.5): _pick(_HAT, style, "hat"); return _vel(_hat(style, max(5, int(decay * (.6 + .4 * vel) * 1000 / 5 + .5) * 5), rr % 6, tone), vel, 10, 5000)
def _cohat(style="909", vel=1.0, rr=0, decay=.30, tone=.5): _pick(_HAT, style, "ohat"); return _vel(_hat(style, max(10, int(decay * 100 + .5) * 10), rr % 4, tone), vel, 8, 5000)
@lru_cache(24)
def _cym(kind, rr, size, dq):
    T = dq / 10; n = n_(T); t = np.arange(n) / SR; r = _rng("cym", kind, rr); big = kind == "crash"; m = 700 if big else 520; lo = (190 if big else 260) / size; f = lo * (17500 / lo) ** (r.random(m) ** (.58 if big else .72)); w = slice(n_(.045), n_(.272))
    bank = lambda a, d: np.stack([_modes(n, f * (1 + c * r.uniform(-.0008, .0008, m)), a, d, r.uniform(0, 6.28, m), float(SR)) for c in (0, 1)])
    if big:
        pk = 3600 / size ** .5; x = bank(10 ** ((np.where(f < pk, 7.5 * np.log2(f / pk), -5.5 * np.log2(f / pk)) + r.uniform(-7, 0, m)) / 20), T * .20 * np.clip((900 / f) ** .42, .28, 1.6) * r.uniform(.6, 1.4, m)); x /= np.sqrt((x[:, w] ** 2).mean()) * 4.2; x *= 1 - .65 * np.exp(-t / .035)
        z = _tvnoise(n, r, lambda q, v: np.where(v < 4200, 8 * np.log2(np.maximum(v, 30) / 4200), -2.2 * np.log2(np.maximum(v, 30) / 4200)) - np.maximum(q, 0) * np.interp(np.log2(np.maximum(v, 30)), [8, 11, 13, 14.3], [14, 17, 27, 44]) * 2.2 / T); z /= np.sqrt((z[:, :n_(.136)] ** 2).mean()) * 3.4; y = flt(x * .8 + z * (.6 + .9 * np.exp(-t / .05)), "high", 240)
    else:
        x = bank(10 ** ((np.where(f < 4800, 5 * np.log2(f / 4800), -4 * np.log2(f / 4800)) + r.uniform(-9, 0, m)) / 20), T * .16 * np.clip((1500 / f) ** .45, .3, 1.5) * r.uniform(.5, 1.5, m)); x /= np.sqrt((x[:, w] ** 2).mean()) * 5
        g = _modes(n, np.array([2380, 3170, 4260, 5480, 7130, 8820.]) / size * (1 + r.uniform(-.01, .01, 6)), np.array([.7, 1, .85, .7, .5, .35]), np.array([.16, .13, .10, .08, .06, .04]), r.uniform(0, 6.28, 6), float(SR)); k = _modes(n, np.array([890., 1730, 2950]), np.array([.5, .8, .6]), np.array([.012, .008, .005]), np.zeros(3), float(SR))
        y = flt(x * (.55 - .2 * np.exp(-t / .05)) + .17 * g + .24 * k + .42 * flt(_noise(n, r), "high", 6000, 1) * np.exp(-t / .05), "high", 340)
    y = _drive(_norm(y, .9), .4) * np.minimum(t / .0003, 1); return _norm(y * np.where(t < T * .6, 1, .5 + .5 * np.cos(np.pi * (t - T * .6) / (T * .4))))
def _cride(style="909", vel=1.0, rr=0, size=1.0, length=2.2): return _vel(_cym("ride", rr % 4, size, int(length * 10)), vel, 6, 5000)
def _ccrash(style="909", vel=1.0, rr=0, size=1.0, length=3.5): return _vel(_cym("crash", rr % 3, size, int(length * 10)), vel, 6, 5000)
@lru_cache(64)
def _shaker(rr, back, dq, metal):
    """beads: a hail of tiny collisions through two shell resonances, denser where the hand turns. metal = the jingles of a tambourine"""
    d = dq / 1000; r = _rng("shk", rr, back, metal); n = n_(d * 2 + .05); t = np.arange(n) / SR; a = .003 if metal else .024 if back else .014; e = np.where(t < a, (t / a) ** 2, np.exp(-(t - a) / (d * .33))); dens = .16 * 44100 / SR
    x = np.stack([(r.random(n) < e * dens) * r.standard_normal(n) * np.sqrt(e + 1e-6) for _ in range(2)]) + .10 * _noise(n, r) * e
    if metal:
        q = np.array([5230., 6480, 7350, 8920, 10350, 12200]); ring = np.stack([_modes(n, np.r_[q * r.uniform(.985, 1.015, 6), q * r.uniform(.985, 1.015, 6)], np.r_[np.full(6, .5), np.full(6, .35)], np.full(12, d * .5) * r.uniform(.5, 1.2, 12), r.uniform(0, 6.28, 12), float(SR)) for _ in range(2)])
        y = flt(x, "high", 5000, 1); y = y / np.abs(y).max() + .5 * ring / np.abs(ring).max() * np.minimum(t / .002, 1)
    else: y = flt(x, "band", [4300, 6900], 1) + .9 * flt(x, "band", [7800, 12500], 1)
    return _norm(_fades(flt(y, "high", 3000), 0, .01))
def _cshaker(style="synth", vel=1.0, rr=0, back=0, decay=.06): return _vel(_shaker(rr % 8, int(back), max(10, int(decay * 1000)), False), vel, 7, 7000)
def _ctamb(style="synth", vel=1.0, rr=0, decay=.16): return _vel(_shaker(rr % 8, 0, max(20, int(decay * 1000)), True), vel, 6, 7000)
@lru_cache(64)
def _tom(f0, rr, decay, style, verb):
    r = _rng("tom", rr, style); n = n_(.62 * decay); t = np.arange(n) / SR * 1e3; y = np.zeros(n); live = style == "live"
    for q, g, d in ((1, 1, 1), (1.59, .42, .45), (2.14, .26, .32), (2.30, .16, .25), (2.92, .10, .18)): y += g * np.sin(_phase(f0 * q * (1 + (.22 if live else .75) * np.exp(-t / (28 if live else 16))))) * np.exp(-t / (105 * decay * d)) * np.minimum(t / .3, 1)
    y = _drive(y * .7, 1.4, .08)[0]; z = flt(_noise(n, r, 2, .4), "band", [700, 6000], 1) * np.exp(-t / 9) * .55 * np.minimum(t / .15, 1); return _norm(_room(_norm(_fades(np.stack([y, y]) / np.abs(y).max() + z, 0, .08)), verb, .4, .45, 6))
def _ctom(style="909", note="A2", vel=1.0, rr=0, decay=1.0, verb=.12): return _vel(_tom(_hz(note), rr % 4, decay, style, verb), vel, 8, 2000)
@lru_cache(64)
def _conga(f0, rr, mute, verb):
    """skin over a wooden shell: open tone, or the hand stays down"""
    r = _rng("conga", rr, mute); n = n_(.12 if mute else .5); t = np.arange(n) / SR; T = .022 if mute else .13; y = np.zeros(n)
    for q, g, d in ((1, 1, 1), (1.51, .30, .45), (1.98, .20, .4), (2.44, .15, .3), (3.1, .1, .2)): y += g * np.sin(TAU * f0 * q * (np.arange(n) / SR + .05 * .012 * (1 - np.exp(-t / .012)))) * np.exp(-t / (T * d))
    y *= np.minimum(t / .0006, 1); m = n_(.02); z = flt(_noise(m, r, 1)[0], "band", [900, 4500 if mute else 3000], 1) * np.exp(-np.arange(m) / SR / .003); y[:m] += z / np.abs(z).max() * (.7 if mute else .3); y = _drive(y * .8, .8, .05)[0]; return _norm(_room(_norm(_fades(np.stack([y, y]), 0, .02)), verb, .3, .5, 7))
def _cconga(style="synth", note="A3", vel=1.0, rr=0, mute=0, verb=.10): return _vel(_conga(_hz(note), rr % 4, int(mute), verb), vel, 7, 1500)
@lru_cache(32)
def _bell(ratio, decay):
    n = n_(.62 * decay); t = np.arange(n) / SR; x = _squares(0, n, (540.0 * ratio, 800.0 * ratio)); y = flt(x, "band", [700 * ratio, 3600 * ratio], 1) * (.6 * np.exp(-t / .016) + .4 * np.exp(-t / (.13 * decay))) * np.minimum(t / .0004, 1); return _norm(_fades(_drive(_norm(y, .9), .8), 0, .03))
def _ccowbell(style="808", note=None, vel=1.0, rr=0, decay=1.0): return _vel(_bell(1.0 if note is None else _hz(note) / 540.0, decay), vel, 6, 2500)
@lru_cache(16)
def _clav(f, verb): n = n_(.09); x = _modes(n, np.array([f, f * 2.71]), np.array([1, .18]), np.array([.016, .005]), np.zeros(2), float(SR)); return _norm(_room(_norm(np.stack([x, x])), verb, .3, .6, 8))
def _cclaves(style="808", note="D#7", vel=1.0, rr=0, verb=.10): return _vel(_clav(_hz(note), verb), vel, 5, 3000)

def _wrap(fn, doc):
    def f(*a, **k): return _pub(fn(*a, **k))
    f.__doc__ = doc; f.__name__ = fn.__name__[2:]; return f
kick = _wrap(_ckick, "kick drum, tail tuned to note"); snare = _wrap(_csnare, "snare; note retunes the body"); rim = _wrap(_crim, "rim shot"); clap = _wrap(_cclap, "hand clap"); hat = _wrap(_chat, "closed hat"); ohat = _wrap(_cohat, "open hat"); ride = _wrap(_cride, "ride cymbal"); crash = _wrap(_ccrash, "crash cymbal")
shaker = _wrap(_cshaker, "shaker stroke; back=1 is the return"); tamb = _wrap(_ctamb, "tambourine"); tom = _wrap(_ctom, "tuned tom"); conga = _wrap(_cconga, "conga; mute=1 hand stays down"); cowbell = _wrap(_ccowbell, "two squares, as on the old box"); claves = _wrap(_cclaves, "claves")

def boom(notes, length_s, decay=1.6, drive=.5, click=.4, glide=.06, gain=1.0):
    """a long 808 kick as a bass line; one voice. art: slide_from (semitones), glide (s, from the last note), bend [(0..1, semitones)], acc"""
    N = n_(length_s); o = np.zeros(N); ns = sorted(notes, key=lambda q: q.t); last = None
    for k, q in enumerate(ns):
        i = n_(max(0, q.t)); e = min(N, n_(q.t + q.d + .03)); e = min(e, n_(ns[k + 1].t)) if k + 1 < len(ns) else e
        if e <= i + 32: continue
        n = e - i; t = np.arange(n) / SR; c = np.full(n, float(q.p)); fr = q.art.get("slide_from"); gt = q.art.get("glide", glide if fr else 0); a = fr if fr else (last - q.p) if gt and last is not None else 0
        if a: c += a * (.5 + .5 * np.cos(np.pi * np.clip(t / max(gt, .005), 0, 1)))
        if q.art.get("bend"): B = np.array(q.art["bend"], float); c += np.interp(t / max(q.d, .01), B[:, 0], B[:, 1])
        f = hz(c) * (1 + 1.7 * np.exp(-t / .0065) + .10 * np.exp(-t / .03)); v = q.v ** 1.3; s = np.sin(_phase(f)) * np.exp(-t / (decay * .30)) * np.minimum(t / .0004, 1) * np.minimum((n - np.arange(n)) / n_(.006), 1)
        s += click * .35 * np.sin(_phase(300 + 2600 * np.exp(-t / .0011))) * np.exp(-t / .0025) * q.v; o[i:e] += s * v; last = c[-1]
    y = _drive(o, 4.5 * drive, .06 * drive)[0]; y = y / max(1.0, np.abs(y).max() / .89); return np.stack([y, y], 1).astype(F32) * F32(gain)

# =====================================================================================================================  kits and rendering
_MAKE = dict(kick=_ckick, sub=_ckick, snare=_csnare, ghost=_csnare, rim=_crim, clap=_cclap, hat=_chat, phat=_chat, ohat=_cohat, ride=_cride, crash=_ccrash, shaker=_cshaker, shaker_up=_cshaker, tamb=_ctamb, conga=_cconga, conga_mute=_cconga, cowbell=_ccowbell, claves=_cclaves, tom1=_ctom, tom2=_ctom, tom3=_ctom)
_FIX = dict(phat=dict(decay=.03, tone=.35), shaker_up=dict(back=1), conga_mute=dict(mute=1), tom1=dict(note="D3"), tom2=dict(note="A2"), tom3=dict(note="E2"))
_CHOKE = dict(hat="hh", ohat="hh", phat="hh", kick="kick", sub="sub")
_ALL = dict(kick=("909", 0, 0), sub=("sub", -4, 0), snare=("909", -1, 0), ghost=("909", -1, 0), rim=("808", -5, .2), clap=("909", -1, 0), hat=("909", -13, .1), phat=("909", -14, .1), ohat=("909", -11, .08), ride=("909", -15, -.18), crash=("909", -9, .1), shaker=("synth", -14, -.3), shaker_up=("synth", -15, -.3),
            tamb=("synth", -14, .35), conga=("synth", -12, -.35), conga_mute=("synth", -10, -.35), cowbell=("808", -13, .4), claves=("808", -12, .45), tom1=("909", -7, .3), tom2=("909", -6, 0), tom3=("909", -6, -.3))
_BUS = dict(amount=.35, parallel=.25, drive=.3, attack=.020, release=.10, air=1.0)
def _kit(bus=None, pump=0, base=None, **p): k = dict(_ALL if base is None else base); k.update({a: (b if len(b) > 2 else (*b, k[a][2])) for a, b in p.items()}); k["_bus"] = {**(base or {}).get("_bus", _BUS), **(bus or {})}; k["_pump"] = pump; return k
KITS = {"909": _kit(), "808": _kit(kick=("808", 0), snare=("808", 0), ghost=("808", 0), hat=("808", -12), phat=("808", -13), ohat=("808", -11, -.1))}   # piece: (style, dB, pan[, dict])
KITS["house"] = _kit(kick=("house", 0), snare=("house", -3), ghost=("house", -3), clap=("house", -1), rim=("garage", -7), hat=("house", -13, .12))
KITS["garage"] = _kit(kick=("garage", 0), snare=("garage", 2), ghost=("garage", 0, -.1), clap=("tight", -3.5), rim=("garage", -3.5, .15), hat=("garage", -9.5, .15), ohat=("garage", -9.5, -.12), shaker=("synth", -11, -.35), shaker_up=("synth", -12, -.35))
KITS["techno"] = _kit(dict(amount=.45, drive=.55, attack=.012, release=.08), kick=("techno", 0), snare=("techno", -5), ghost=("techno", -5), rim=("808", -7, .25), clap=("909", -4), hat=("909", -14), ohat=("909", -11))
KITS["gabber"] = _kit(dict(parallel=.15, drive=.5, attack=.008, release=.07, air=.5), kick=("gabber", 0), snare=("gabber", -4), ghost=("gabber", -5), clap=("909", -2), hat=("909", -13.5), ohat=("909", -9.5, 0))
KITS["dub"] = _kit(dict(amount=.45, attack=.025, release=.16, air=.5), kick=("dub", -2), snare=("dub", 1), ghost=("dub", 0), rim=("dub", -2, .25), clap=("big", -6), hat=("live", -10, .1), ohat=("live", -11, .1), crash=("909", -10), shaker=("synth", -13, -.35))
KITS["halftime"] = _kit(dict(attack=.020, release=.11), kick=("halftime", 0), snare=("halftime", -1), ghost=("garage", -3), clap=("big", -5), rim=("garage", -4, .3), hat=("garage", -9.5, .12), ohat=("909", -10, -.1), shaker=("synth", -11, -.35))
KITS["live"] = _kit(dict(amount=.3, parallel=.3, drive=.2), kick=("live", -1), snare=("live", 0), ghost=("live", 0), rim=("garage", -5), hat=("live", -10, .1), phat=("live", -12, .1), ohat=("live", -10, .1), ride=("909", -12, -.2), crash=("909", -8), tom1=("live", -4, .3), tom2=("live", -3, 0), tom3=("live", -3, -.3))
KITS["french_house"] = _kit(pump=4.5, base=KITS["house"]); KITS["two_step"] = _kit(base=KITS["garage"]); KITS["triphop_dub"] = _kit(base=KITS["dub"])
for _n in ("gabber", "halftime", "techno"): KITS[_n]["_pump"] = 4 if _n == "gabber" else 3
KITS["bigbeat"] = _kit(dict(amount=.55, parallel=.45, drive=.5, attack=.010, release=.095, colour="sp12"), base=KITS["live"], sub=("dub", -8.5, 0, dict(note="D2", decay=.8)), snare=("live", 1), tamb=("synth", -13), cowbell=("808", -15), crash=("909", -13))

def _bus(x, amount=.35, parallel=.25, drive=.3, attack=.02, release=.10, air=1.0, colour=None, k=1.0):
    """the drum bus: gentle compression that ignores the sub, a crushed copy underneath, light drive, mono lows, soft ceiling at .89"""
    from . import fx as F
    from .mix import mono_below
    if np.abs(x).max() < 1e-6: return x
    if colour: x = globals()["colour"](x, colour)
    r0 = float(np.sqrt((x ** 2).mean())); y = F.comp(x, 0, 1 + (1 + 2 * amount) * k, attack, release, sc_hp=90, rel=True, max_gr=2 + 6 * amount)
    if parallel * k > 0: q = F.comp(F.eq(x, ("hp", 35, 12)), -12, 10, .0015, .07, sc_hp=60, rel=True); q = F.eq(F.saturate(q, "tube", 6), ("ls", 110, 2.5), ("hs", 7000, 2.5)); y = y + q * F32(parallel * k * .8 * float(np.sqrt((y ** 2).mean()) / (np.sqrt((q ** 2).mean()) + 1e-9)))
    if drive * k > 0: y = F.saturate(y, "tape", 1 + 8 * drive * k)
    if air: y = F.eq(y, ("hs", 9500, air * k))
    y = mono_below(y * F32(r0 / (np.sqrt((y ** 2).mean()) + 1e-9) * db((1.5 * amount + 2 * parallel) * k)), 120); return _ceil(y)
def _ceil(x, top=.89, knee=.6):
    """clean below knee * top, then a smooth bend; never above top"""
    a = knee * top; r = top - a
    if np.abs(x).max() > a: x = _over(x.T, lambda v: np.where(np.abs(v) <= a, v, np.sign(v) * (a + r * np.tanh((np.abs(v) - a) / r))).astype(F32)).T
    q = float(np.abs(x).max()); return (x * F32(top / q) if q > top else x).astype(F32)
def _voice(kit, piece, vel, rr, over):
    K = KITS[kit]; q = K.get(piece)
    if q is None or piece[0] == "_": raise KeyError(f"machines: kit {kit!r} has no piece {piece!r}; pieces: {' '.join(sorted(_MAKE))}")
    a = {"style": q[0], **_FIX.get(piece, {}), **(q[3] if len(q) > 3 else {}), **over}; g = q[1] + a.pop("gain", 0.0); pan = float(np.clip(a.pop("pan", q[2]), -1, 1)); a.pop("cut", None)
    x = _MAKE[piece](vel=vel, rr=rr, **a); th = (pan + 1) * math.pi / 4; return x * np.array([[math.cos(th)], [math.sin(th)]], F32) * F32(math.sqrt(2) * db(g))
def render(events, length_s, kit="house", seed=0, glue=1.0, pump=None, gain=0.0, only=None, mute=None, **per_piece):
    """events (or Notes with art["piece"]) -> (n,2). See the module docstring."""
    if kit not in KITS: raise ValueError(f"machines: no kit {kit!r}, one of {', '.join(KITS)}")
    ev = sorted([(e.t, e.art["piece"], e.v, {k: v for k, v in e.art.items() if k != "piece"}) if isinstance(e, Note) else (e[0], e[1], e[2] if len(e) > 2 else .8, dict(e[3]) if len(e) > 3 and e[3] else {}) for e in events], key=lambda e: e[0]); N = n_(length_s)
    dry, wet = np.zeros((2, N), F32), np.zeros((2, N), F32); nxt = {}; stop = [None] * len(ev); cnt = {}; pump = KITS[kit]["_pump"] if pump is None else pump; dip = {"hat", "ohat", "phat", "shaker", "shaker_up", "ride", "tamb", "conga", "conga_mute", "crash"} if pump else ()
    for i in range(len(ev) - 1, -1, -1):
        c = _CHOKE.get(ev[i][1])
        if c: stop[i] = nxt.get(c); nxt[c] = ev[i][0]
    for (t, piece, v, art), e in zip(ev, stop):
        k = cnt[piece] = cnt.get(piece, -1) + 1
        if t >= length_s or (only and piece not in only) or (mute and piece in mute): continue
        x = _voice(kit, piece, float(np.clip(v, .02, 1)), k * 7 + seed, {**(per_piece.get(piece) or {}), **art}); a = np.abs(x).max(0); on = int(np.argmax(a > a.max() * .16)); lim = art.get("cut"); lim = None if lim is None else n_(lim) + on
        if e is not None and e > t: q = n_(e - t) + on; lim = q if lim is None else min(lim, q)
        if lim is not None and lim < x.shape[1]: x = _fades(x[:, :max(lim, 8)], 0, .006 if piece != "ohat" else .012)
        i = n_(t) - on; j = max(0, -i); i = max(0, i); m = min(x.shape[1] - j, N - i)
        if m > 0: (wet if piece in dip else dry)[:, i:i + m] += x[:, j:j + m]
    if pump:
        from .drums import duck
        ks = [e[0] for e in ev if e[1] == "kick" and e[0] < length_s]; wet = wet * duck(ks, length_s, 1 - 10 ** (-pump / 20), .02, .15).T if ks else wet
    y = (dry + wet).T; y = _bus(y, k=glue, **KITS[kit]["_bus"]) if glue > 0 else y; y = y * F32(db(gain)); k = min(n_(.006), N); y[N - k:] *= np.linspace(1, 0, k, dtype=F32)[:, None]; return np.ascontiguousarray(y, F32)

# =====================================================================================================================  breaks
BREAKS = dict(  # two bars each, for the live kit; the ghosts carry the feel
 amber=[dict(kick="X.x.......xx....", snare="....X..g.g..X..g", hat="x.x.x.x.x.x.x.x."), dict(kick="X.x.......X.....", snare="....X..g.g....X.", hat="x.x.x.x.x...x.x.", ohat="..........m.....")],
 rusty=[dict(kick="X..x..x...x..x..", snare="....X.g..g.gX.g.", hat="xgxgxgxgxgxgxgxg"), dict(kick="X..x......x.x...", snare="....X.gg.g..X.ag", hat="xgxgxgxgxgxgx.xg", ohat=".............m..")],
 creole=[dict(kick="X.....x.X..x....", snare="..g.X..gg.g.X.g.", hat="x.xsx.x.x.xsx.x."), dict(kick="..x...x.X.......", snare="g...X..g.gg.X.gx", hat="x.x.x.x.x.x.x...", ohat="..............x.")],
 ride=[dict(kick="X......x..X..x..", snare="....X..g.g..X...", ride="x.m.x.mgx.m.x.mg", phat="....s.......s..."), dict(kick="X..x...x..X.....", snare="....X.g..g..X.gg", ride="x.m.x.mgx.m.x...", phat="....s.......s...")],
 stomp=[dict(kick="X.x...x.x.x...x.", snare="....F..g....X..g", hat="x.x.x.x.x.x.x.x.", tamb="....x.......x..."), dict(kick="X.x...x...x.....", snare="....X..g.g.gX.rX", hat="x.x.x.x.x.x.x...", ohat="......m.........")],
 linear=[dict(kick="X..x..X....x..x.", snare=".g..X..g.gX..g.g", hat="x.x..x..x...x..."), dict(kick="X....x.x..X..x..", snare="..g.X...g..gX.g.", hat=".x.x..x..x.x...x")])
class Break:
    """loopable audio with a map of what every 16th holds. .kind[i]: K kick, S snare, g ghost, h hat, . nothing"""
    def __init__(s, audio, hits, bpm, beats):
        s._x = audio; s.hits = hits; s.bpm, s.beats = float(bpm), float(beats); s.step = 15 / s.bpm; s.n = int(round(beats * 4)); s.kind, s.off, s.first = [], [], []
        for i in range(s.n):
            E = [(t - i * s.step, q, v) for t, q, v in hits if abs(t - i * s.step) < s.step * .35]; k = next((e for e in E if e[1] == "kick" and e[2] > .5), None); a = next((e for e in E if e[1] == "snare" and e[2] > .6), None); g = next((e for e in E if e[1] == "snare"), None); q = a or k or g
            s.kind.append("S" if a else "K" if k else "g" if g else "h" if E else "."); s.first.append(min([e[0] for e in E if e[2] > .2], default=None)); s.off.append(float(np.clip(q[0] if q else 0, -.012, .014)))
    @property
    def audio(s): return _pub(s._x)
    def _slice(s, i, length=2, tail=0.0):
        """from 1.5 ms before the hit on 16th i, wrapping round the loop, and never into the attack of the next stroke"""
        i = int(i) % s.n; a = int(round((i * s.step + min(s.off[i], 0) - .0015) * SR)); m = n_(length * s.step + tail); x = np.take(s._x, np.arange(a, a + m), axis=1, mode="wrap").copy(); x[:, :n_(.001)] *= np.linspace(0, 1, n_(.001), dtype=F32)
        if float(length).is_integer() and s.first[int(i + length) % s.n] is not None: k = min(n_(length * s.step + s.first[int(i + length) % s.n] - min(s.off[i], 0) - .001), m); x = _fades(x[:, :max(k, 8)], 0, .003)
        return x
    def slice(s, i, length=2, tail=0.0): return _pub(s._slice(i, length, tail))
    def loop(s, times=1): return _pub(np.tile(s._x, (1, times)))
    def find(s, kind): return [i for i in range(s.n) if s.kind[i] == kind]
    def pitched(s, semis): r = 2 ** (semis / 12); return Break(_vari(s._x, r), [(t / r, q, v) for t, q, v in s.hits], s.bpm * r, s.beats)
def break_from(audio, bpm, beats=8, start=0.0):
    """any drum loop -> Break: which 16ths hold a kick, a snare or a hat is read from four bands"""
    n = int(round(beats * 60 / bpm * SR)); x = _in(audio)[:, n_(start):n_(start) + n]; x = np.pad(x, ((0, 0), (0, n - x.shape[1]))); q = 15 / bpm; m = x.mean(0); B = [flt(m, "band", f) for f in ([40, 130], [180, 1200], [1500, 6000], [7000, 15000])]
    def en(b, i): a = max(int((i * q - .004) * SR), 0); w = n_(min(q * .8, .07)); k = max(a - n_(.012), 0); return max(np.sqrt((b[a:a + w] ** 2).mean()) - .5 * np.sqrt((b[k:a + 1] ** 2).mean()), 0)
    E = np.array([[en(b, i) for b in B] for i in range(int(round(beats * 4)))]); E /= E.max(0) + 1e-9; H = []
    for i, (k, sn, mid, h) in enumerate(E):
        z = (sn + mid) / 2; c = ("snare", float(np.clip(z, .61, 1))) if z > .5 and z > k * .8 else ("kick", max(float(k), .6)) if k > .42 else ("snare", float(min(z, .4))) if z > .16 else ("hat", float(max(h, .21))) if h > .12 else None
        if c: H.append((i * q, *c))
    return Break(x, H, bpm, beats)
def colour(x, style="sp12"):
    """print a drum loop: clean | sp12 (12 bit, 26 kHz) | tape | dusty | crushed | dub. Peak stays where it was"""
    from . import fx as F
    x = np.asarray(x, F32); x = np.stack([x, x], 1) if x.ndim == 1 else x; pk = float(np.abs(x).max()) + 1e-9; y = x / F32(pk) * F32(.9); comp = lambda y, gr, ra, at, re_: F.comp(y, -gr, ra, at, re_, rel=True, sc_hp=60)
    def grit(y, bits, rate, lp): y = F.eq(y, ("lp", rate * .46, 48)); y = F.saturate(y, "tube", 4, match=False); y = F.crush(y * F32(.95 / max(.95, np.abs(y).max())), bits, rate); return F.eq(y, ("lp", lp, 24))
    if style == "clean": y = comp(F.eq(y, ("hp", 32, 12), ("pk", 330, -2.5, .9), ("hs", 7500, 3)), 2, 3, .010, .09)
    elif style == "sp12": y = grit(comp(F.eq(y, ("hp", 48, 12), ("pk", 300, -3, .8), ("pk", 3600, 5, .5), ("hs", 6000, 4)), 4, 4, .009, .06), 12, 26040, 11500)
    elif style == "tape": y = F.eq(F.saturate(comp(F.eq(y, ("hp", 42, 12), ("pk", 330, -3, .8), ("pk", 3400, 5, .5), ("hs", 6500, 2)), 4, 4, .010, .07), "tape", 7), ("lp", 12500, 12))
    elif style == "dusty": y = grit(F.saturate(comp(F.eq(y, ("hp", 52, 12), ("pk", 300, -1.5, .8), ("pk", 3000, 6, .5), ("hs", 6000, 3)), 5, 5, .006, .07), "tape", 9), 11, 17640, 9000)
    elif style == "crushed": y = grit(F.saturate(comp(F.eq(y, ("hp", 40, 12), ("pk", 330, -4, .8), ("pk", 3200, 7, .5), ("hs", 6000, 3)), 10, 10, .0025, .05), "tube", 9), 9, 22050, 10000)
    elif style == "dub": y = F.eq(F.saturate(comp(F.eq(y, ("hp", 30, 12), ("ls", 90, 2.5), ("pk", 400, -3, .8), ("hs", 7000, -2)), 6, 4, .014, .14), "tape", 9), ("lp", 9000, 12))
    else: raise ValueError(f"colour: {style!r}: clean, sp12, tape, dusty, crushed or dub")
    return (y * F32(min(pk, .95) / (np.abs(y).max() + 1e-9))).astype(F32)
def make_break(name="amber", bpm=165.0, colour="sp12", pitch=2.5, seed=0, swing=.53, human=.7, pattern=None, meter="4/4", recorded=False):
    """see the module docstring"""
    P = pattern or _pick(BREAKS, name, "make_break"); r = 2 ** (pitch / 12); g = Grid(float(bpm) / r); M = Meter(meter, None if isinstance(meter, Meter) or "," in str(meter) else len(P)); pre = .1
    ev = [(t + pre, q, v, a) for t, q, v, a in write(g, M, P, swing=swing, human=human, seed=zlib.crc32(repr((name, seed)).encode()), lock=(), feel=dict(snare=4, hat=-1))]; T = g.sec(M.total); L = pre + T + 1.0
    if recorded: from .drums import render as rr; x = rr(ev, L, "funk", seed=seed).T
    else: x = render(ev, L, "live", seed=seed, glue=0, ride=dict(length=1.2)).T
    p, n = n_(pre), n_(T); y = x[:, p:p + n].copy(); q = x[:, p + n:]; q = q[:, :n]; y[:, :q.shape[1]] += q; y[:, -p:] += x[:, :p]      # tails and early hits wrap round, so it loops
    z = globals()["colour"](_pub(np.tile(y, (1, 3))), colour).T; m = int(round(M.total * 60 / bpm * SR)); w = np.arange(m) / m * n + n          # printed inside a loop, then read faster
    z = _vari(z, r); k = int(round(n / r)); z = z[:, k:k + m + n_(.006)]; f = n_(.006); u = np.linspace(0, 1, f, dtype=F32); o = z[:, :m].copy(); o[:, :f] = z[:, :f] * u + z[:, m:m + f] * (1 - u)
    return Break(o, [((t - pre) / r, q, v) for t, q, v, _ in ev], bpm, M.total)
def cut(audio, at, pre=.0015):
    """cut audio at onset times (seconds); each piece runs to the next one and starts `pre` before its hit"""
    x = np.pad(_in(audio), ((0, 0), (n_(pre), 0))); I = [n_(o) for o in at] + [x.shape[1]]; return [_pub(_fades(x[:, a:b], .001, .002)) for a, b in zip(I, I[1:]) if b > a + 8]
def stretch(x, factor=2.0, grain=.038):
    """cyclic grains with short crossfades: longer, same pitch, a metallic ripple at the grain rate"""
    x = _in(x); g = n_(grain); h = g // 2; n = int(x.shape[1] * factor); y = np.zeros((2, n + 2 * g), F32); W = np.zeros(n + 2 * g, F32); w = np.clip(np.minimum(np.arange(g), np.arange(g)[::-1]) / (g * .22), 0, 1).astype(F32)
    for k in range(n // h + 1): a = int(k * h / factor); s = x[:, a:a + g]; m = s.shape[1]; y[:, k * h:k * h + m] += s * w[:m]; W[k * h:k * h + g] += w
    return _pub((y / np.maximum(W, .5))[:, :n])
def _lay(items, N):
    """(t, (2,n) audio, dB, cut seconds): one voice, every piece silences the last. t is the hit, the audio starts 1.5 ms earlier"""
    o = np.zeros((2, N), F32); q = sorted(items, key=lambda e: e[0]); on = n_(.0015)
    for k, (t, x, g, L) in enumerate(q):
        i = n_(t) - on; e = n_(t + L) if L else N; e = min(e, n_(q[k + 1][0])) - on if k + 1 < len(q) else min(e - on, N); j = max(0, -i); m = min(x.shape[1], e - i)
        if m - j > 8 and max(i, 0) < N: x = _fades(x[:, :m], 0, .002)[:, j:]; i = max(i, 0); x = x[:, :N - i]; o[:, i:i + x.shape[1]] += x * F32(db(g))
    return o
def rearrange(slices, order, grid, at=0.0, unit=.25, beats=None):
    """order: (step, slice index[, dict(pitch semitones, gain dB, rev, len steps, roll n)]) -> (n,2) from t=0"""
    P = sorted(order, key=lambda q: q[0]); end = beats if beats is not None else (P[-1][0] + 4) * unit; S = lambda b: grid.sec(at + b, False); it = []
    for k, q in enumerate(P):
        o = q[2] if len(q) > 2 else {}; b = q[0] * unit; e = P[k + 1][0] * unit if k + 1 < len(P) else end; e = min(e, b + o["len"] * unit) if o.get("len") else e; L = S(e) - S(b); x = _in(slices[q[1] % len(slices)]); R = int(o.get("roll", 1))
        if o.get("rev"): x = x[:, :max(n_(L), 64)][:, ::-1]
        if o.get("pitch"): x = _vari(x, 2 ** (o["pitch"] / 12))
        it += [(S(b) + L * j / R, _fades(x, .0008, .002), o.get("gain", 0) - (R - 1 - j) * 1.6, L / R) for j in range(R)]
    return _pub(_lay(it, n_(S(end)) + n_(.05)))
_WORDS = dict(main=["K=S==KS=", "K=S=K=S=", "KKS=h=S=", "K=S=hKS=", "K=SKh=S=", "K=S=KhSh", "K=ShK=S=", "KhS=hKSK"], push=["K=S=K=hS", "KhS=SKhS", "K=hSK=S=", "KKhSh=SK", "S=KhS=KS", "K=SSh=KS", "hKS=KSh=", "KSh=K=SS"],
 small=["K=S=K=Sr", "K=S=hKSt", "K=S=KSrr", "KhS=v=SR", "K=S=K=S_", "KKS=pKSr"], core=["KrS=RhSt", "K=SRKrS=", "KKrRS=tS", "S=RRKhSr", "K=StKtRR", "KhSGK=SG", "S=KrSRZ=", "K=S=GGSR"], big=["K=S=ZZGR", "K=S=KGRG", "K=S=rrRR", "KSKSrtRR", "S=S=SStR", "K=v=S_RR", "332", "pppprrRR", "K=S=__tR", "332t"])
def chop(breaks, grid, meter="4/4", bars=None, at=0.0, seed=0, chaos=.35, fill_every=4, energy=1.0, weight=-9.0, snap=-9.0, note="A1", tops=True, crashes=True, words=None, gain=0.0, give=False):
    """see the module docstring"""
    B = breaks if isinstance(breaks, (list, tuple)) else [breaks]; M = Meter(meter, bars if bars is not None else None if isinstance(meter, Meter) or "*" in str(meter) or "," in str(meter) else 8); bars = len(M); r = _rng("chop", seed); it, lay, seen, last = [], [], [], {}; W = dict(_WORDS) if words is None else words
    C = [{k: [i for i in range(0, b.n, 2) if b.kind[i] == k or (k == "h" and b.kind[i] in "hg.")] or b.find(k) or [0] for k in "KSh"} for b in B]; S = lambda b, p: grid.sec(at + M.start(b) + p / 4, False)
    def pick(bi, k): c = [i for i in C[bi][k] if i != last.get((bi, k))] or C[bi][k]; i = int(r.choice(c)); last[bi, k] = i; return i
    def add(b, p, x, L, g=0.0, off=0.0, rev=False, pitch=0, roll=1, ramp=1.6):
        t = S(b, p); L = S(b, p + L) - t
        if pitch: x = _vari(x, 2 ** (pitch / 12))
        if rev: x = _fades(x[:, :max(n_(L), 64)][:, ::-1], .001, .001)
        it.extend((float(t + L * j / roll + off * (j == 0)), x, g - (roll - 1 - j) * ramp, L / roll) for j in range(roll))
    for b in range(bars):
        E = int(math.ceil(M.beats[b] * 2 - 1e-9)); ph = b % 8; bi = 0 if len(B) == 1 else int((b // 4 + (r.random() < chaos * .6)) % len(B)); br = B[bi]; kind = "big" if (b + 1) % (2 * fill_every) == 0 else "small" if (b + 1) % fill_every == 0 else "push" if r.random() < .18 + chaos * .6 and ph else "main"
        if isinstance(W, dict):
            for _ in range(40):
                w = str(r.choice(W["core"] if kind in ("main", "push") and r.random() < (chaos - .55) * 1.5 else W[kind]))
                if (w, bi) not in seen[-6:] and (E == 8 or w[0] != "3"): break
            else: w = "K=S=K=S="
        else: w = W[b % len(W)]
        seen.append((w, bi)); g0 = float(r.normal(0, .3))
        if w.startswith("332"):   # 3-3-2 sixteenths of one kick and one snare
            pat = [0, 3, 6, 8, 11, 14, 16]; i, j = pick(bi, "K"), pick(bi, "S")
            for q in range(6): u = [i, j, j, i, j, j][q]; e = pat[q + 1] - pat[q]; add(b, pat[q], br._slice(u, 3, .01), e, g0, pitch=[0, 0, 0, 0, -2, -4][q] if w == "332t" else 0, roll=3 if w == "332t" and q >= 4 else 1); lay.append((b, pat[q], "S" if u == j else "K"))
            continue
        w = (w * (E // len(w) + 1))[:E]; p = 0; run = None
        while p < E:
            c = w[p]; q = 1
            if c in "KSh":
                while p + q < E and w[p + q] == "=": q += 1
                i = pick(bi, c); g = g0
                if c in "Kh" and q == 1 and r.random() < chaos * .45: add(b, p * 2, br._slice(i, 1, .01), 2, g, br.off[i] * .5, roll=2)
                elif c == "S" and q >= 2 and r.random() < chaos * .35: add(b, p * 2, br._slice(i, 3, .01), 3, g, br.off[i] * .5); add(b, p * 2 + 3, br._slice(i if r.random() < .5 else pick(bi, "K"), q * 2 - 3, .01), q * 2 - 3, g - 3)
                else: add(b, p * 2, br._slice(i, q * 2, .01), q * 2, g, br.off[i] * .5)
                lay += [(b, p * 2 + z, br.kind[(i + z) % br.n]) for z in range(q * 2) if br.kind[(i + z) % br.n] in "KS" and not (z and c == "S" and q >= 2)]; run = i if c == "S" else run
            elif c in "rRt": k = {"r": 2, "R": 4, "t": 3}[c]; add(b, p * 2, br._slice(run if run is not None else pick(bi, "S"), 2, .01), 2, g0 - 1, roll=k, ramp=1.2, pitch=float(r.choice([0, 0, 0, 2, -2])) if c != "r" else 0); lay.append((b, p * 2, "s"))
            elif c == "G":
                x0 = br._slice(run if run is not None else pick(bi, "S"), 2, .01); up = int(r.choice([1, -1])); lay.append((b, p * 2, "s"))
                for z in range(4): add(b, p * 2 + z * .5, x0, .5, g0 - 1.5 + z * .5, pitch=up * [0, 2, 5, 9][z])
            elif c == "Z":
                while p + q < E and w[p + q] in "=Z": q += 1
                add(b, p * 2, stretch(_pub(br._slice(pick(bi, "S"), 2, .02)), q * 1.05, .026).T, q * 2, g0 - 1)
            elif c == "v": add(b, p * 2, br._slice(pick(bi, "S"), 2, .06), 2, g0 - 2, rev=True)
            elif c == "p": add(b, p * 2, br._slice(pick(bi, "S" if p % 2 else "K"), 2, .01), 2, g0, pitch=-3 - 2 * (p % 4))
            elif c not in "_=.": raise ValueError(f"chop: unknown letter {c!r} in {w!r}")
            p += q
    ev = []; L = S(bars - 1, M.beats[-1] * 4); lay = [(b, p, c) for b, p, c in lay if p < M.beats[b] * 4 - 1e-9]
    for b, p, c in lay:
        if c == "K" and weight is not None: ev.append((S(b, p), "kick", .86 + .1 * r.random(), dict(style="garage", note=note, decay=1.15, gain=weight)))
        if c in "Ss" and snap is not None: ev.append((S(b, p), "snare", (.86 if c == "S" else .5) + .1 * r.random(), dict(style="garage", note=56, gain=snap - 2)))
    if tops and energy > .5: ev += [(t, q, v, dict(gain=-4)) for t, q, v, _ in write(grid, M, dict(ride="x...m...x...m..." if energy < .95 else "x.g.m.g.x.g.m.gg", hat="..s...s...s...sg"), at, swing=.54, human=.5, seed=seed + 1)]
    if crashes: ev += [(S(b, 0), "crash", .8, dict(gain=-4)) for b in range(0, bars, 8)]
    T = L + 1.2; y = _lay(it, n_(T)).T + render(ev, T, "garage", seed=seed, glue=0); y = _bus(y, .35, .28, .4, .014, .07); y = _fades(y.T, 0, .3).T * F32(db(gain)); y = np.ascontiguousarray(y, F32); return (y, sorted(ev, key=lambda e: e[0])) if give else y
def jungle(grid, bars=None, at=0.0, seed=0, colour="sp12", **k):
    """three breaks from BREAKS at the grid's tempo, chopped. Extra arguments go to chop()"""
    bpm = round(grid.bpm(at), 3); N = list(BREAKS); _rng("jb", seed).shuffle(N); B = [make_break(N[i], bpm, c, q, seed + i) for i, (c, q) in enumerate(((colour, 3), ("tape" if colour == "sp12" else colour, 4), (colour, 1.5)))]; return chop(B, grid, k.pop("meter", "4/4"), bars, at, seed, **k)

# =====================================================================================================================  styles
def _st(bpm, A, F, G=None, **k): return dict(bpm=bpm, A=[A[0]] + [{**A[0], **a} for a in A[1:]], F=F, G=G or F, **{**dict(swing=.5, feel={}, lock=("kick",), human=.2, every=8, crash=(8, "x", .5)), **k})
STYLES = dict(  # A variations of one bar, F fills, G big fills, need = the energy at which a piece comes in, crash = (every n bars, level, from energy)
 french_house=_st(124, [dict(kick="X...X...X...X...", clap="....X.......X...", ohat="..x...x...x...x.", hat="sg.gsg.gsg.gsg.g", shaker="mgxgmgxgmgxgmgxg", tamb="g.s.x.sgg.s.x.sg", conga="......s...m.....", conga_mute="...m....g...m.g.", ride="..m...m...m...m."), dict(hat="sg.gsg.gsg.gsgag", conga="......s..sm.....", conga_mute="...m....g...m..g"), dict(clap="....X..g....X...", conga="...s..m...m...s.", conga_mute="g..........g..g."), dict(clap="....X.......X..s", hat="sg.gsg.ggs.gsg.g", conga_mute="..gm....g..gm.g.")],
  [dict(clap="....X.......X.xm", hat="sg.gsg.gsg.gaaaa"), dict(clap="....X..x..x.X...", snare="..............gs"), dict(kick="X...X...X.......", snare="........g.g.smxX"), dict(kick="X...X...X...X..x", ohat="..x...x...x.x.x.", clap="....X.......X.X.")],
  [dict(kick="X...X...X.......", clap="....X.......X...", snare="........gsgsmxxX", tom1="..........x.....", tom2="...........x....", tom3=".............x.x"), dict(kick="X...X...........", clap="X..X..X.X..X..X.", ohat="................", hat="s.s.s.s.aaaaaaaa"), dict(kick="X...X...X.X.X...", snare="....g..g..g.m.xX", clap="....X.......X.X.")],
  need=dict(clap=.3, ohat=.45, hat=.15, shaker=.35, tamb=.6, conga=.7, conga_mute=.7, ride=.92, snare=.5, tom1=.5, tom2=.5, tom3=.5), swing={"*": .54, "ohat": .5, "clap": .5}, feel=dict(clap=-8, shaker=2, conga=3), lock=("kick", "ohat"), human=.22, crash=(8, "m", .6)),
 bigbeat=_st(104, [dict(kick="X..x......X..x..", snare="....X..g.g..X..g", hat="xgx.xgxgx.x.xgx.", ohat="..............x.", sub="X.........X.....", tamb="....x.......x...", cowbell="................"), dict(kick="X.x....x..X.....", snare="....X.g..g.gX.g.", ohat="......x.........", sub="X......x..X....."), dict(kick="X..x..x...X...x.", snare="..g.X..gg...X.ag", sub="X.....x...X.....", cowbell="x..x..x.x..x..x."), dict(kick="X.....x.x.X.....", snare=".g..F..g.g.gX..g", sub="X.......x.X.....", ohat="..x...........x.")],
  [dict(snare="....X..g.ggsX.xx", ohat="................"), dict(snare="....X..x..x.X..r", kick="X..x......X....."), dict(snare="....X..gg.s.mxxX"), dict(kick="X..x..x.X.......", snare="....X.....x.x.X.", ohat="...............x", sub="X.......X.......")],
  [dict(kick="X..x..x.........", snare="....X...gsmx....", tom1="............xx..", tom2="..............xX", hat="xgx.xgx.........", sub="X..............."), dict(kick="X.....X.X.....X.", snare="...X..X.X..X..XR", hat="................", ohat="................", sub="X.....X.X......."), dict(kick="X..x............", snare="....F.gsmxxXgsxX", hat="xgx.............", sub="X..............."), dict(kick="X..x......X.....", snare="....X..z....r.xX", hat="xgx.xgx.x.......")],
  need=dict(hat=.15, ohat=.3, snare=.2, sub=.4, tamb=.7, cowbell=.85, tom1=.4, tom2=.4), swing=.555, human=.6, feel=dict(snare=4, hat=-2, tamb=2), lock=("sub",), every=4),
 two_step=_st(132, [dict(kick="X.........X.....", snare="....X.......X...", clap="....x.......x...", rim="...g..s..g....s.", ghost=".......g.g......", hat="x.sgx.sgx.sgx.sg", ohat="..............m.", shaker="g,s,g,s,g,s,g,s,", claves="......m....g....", conga="...s.........s..", conga_mute=".....g..m......g"), dict(kick="X.....x...X.....", ghost=".......g.......g", hat="x.sgx.sax.sgx.sg", ohat="......m.........", rim="...s.....g.g..s."), dict(kick="X..x......X..x..", ghost=".........g.....g", hat="xgs.xgsgx.sgxgs.", claves="...........m...."), dict(kick="X.........X....x", ghost="..g....g..g.....", rim=".g....s.g.....s.", hat="x.sgx.sgxgs.x.ba", ohat="......m.......m."), dict(kick="X......x..X.....", rim="...g..g..s....g.", conga="..s......m....s.")],
  [dict(kick="X.........X..x.x", snare="....X.......X..m", ghost=".......g.gg.....", hat="x.sgx.sgx.sababa"), dict(kick="X.....x.........", snare="....X..x..x.X...", clap="....x.......x.x."), dict(kick="X..............x", snare="....X.......X.ad", hat="x.sgx.sgx......."), dict(kick="X..x..x.X.......", snare="....X.......X..x", rim="........x..x..x.")],
  need=dict(snare=.2, hat=.1, ohat=.5, shaker=.5, claves=.75, conga=.8, conga_mute=.8, ghost=.45, rim=.3, clap=.4), swing={"*": .605, "snare": .55, "clap": .55}, human=.3, feel=dict(snare=-1, rim=3, ghost=2, shaker=3, conga=4), crash=(16, "s", .7)),
 triphop_dub=_st(99, [dict(kick="X......x..X.....", snare="....X.......X...", rim="..........m.....", hat="x.s.x.sgx.s.x.s.", ghost=".......g........", shaker="..g...g...g...g."), dict(kick="X.........X..x..", rim="...m............", hat="x.s.x.s.x.sgx.s.", ohat="..............m.", ghost=".........g.....g"), dict(kick="X..x......X.....", rim="......m......s..", hat="x.sgx.s.x.s.x...", ghost=".......g.g......"), dict(kick="X......x..x.....", snare="....X..........m", rim=".........m......", hat="x.s.x.s.x.s.x.sg")],
  [dict(snare="....X.......X.gs", kick="X......x..X...x.", hat="x.s.x.s.x......."), dict(kick="X...............", snare="....X..m..m.X...", hat="x.s.x...........", rim="..............m."), dict(snare="....X.......r...", tom1="..............s.", tom2="...............m", hat="x.s.x.sgx......."), dict(kick="X......x........", snare="....X.....z.....", ohat="............m...", hat="x.s.x.s.........")],
  need=dict(snare=.2, hat=.3, ohat=.5, shaker=.7, rim=.35, ghost=.5, tom1=.5, tom2=.5), swing=.57, human=.45, feel=dict(snare=13, rim=6, hat=3, shaker=5, ghost=8), crash=(16, "s", .6)),
 techno=_st(134, [dict(kick="X...X...X...X...", ohat="..x...x...x...x.", hat="s.gss.gss.gss.gs", clap="............x...", rim="..m..m..m..m..m.", shaker="g,s,g,s,g,s,g,s,", tom3="......s......s..", ride="x...x...x...x..."), dict(rim="...m..m..m....m.", tom3="..........s....g"), dict(clap="....x.......x...", rim=".....m..m....m..", hat="s.gss.gss.gss.aa"), dict(rim="..m..m....m..m..", tom3="...s..s.........")],
  [dict(kick="X...X...X.......", clap="............x.xx"), dict(kick="X...X...X...XgXg", ohat="..x...x........."), dict(hat="aaaaaaaadddddddd", ohat="................"), dict(snare="........g.gsgsmx")],
  [dict(kick="X...............", snare="g.g.gsgssmsmmxmx", ohat="................"), dict(kick="X..X..X.X..X..X.", ohat="................", clap="............x...")],
  need=dict(hat=.15, ohat=.3, clap=.45, rim=.55, shaker=.65, tom3=.75, ride=.92, snare=.4), human=.12, lock=("kick", "ohat")),
 gabber=_st(150, [dict(kick="X...X...X...X...", ohat="..X...X...X...X.", hat="sg.gsg.gsg.gsg.g", clap="....x.......x...", ride="x.x.x.x.x.x.x.x."), dict(kick="X...X...X...X.x."), dict(kick="X...X..xX...X...", clap="....x.......x..m"), dict(kick="X...X...X..xX...", hat="sgagsgagsgagsgag")],
  [dict(kick="X...X...X.X.XxXx", snare="........m.m.xxxX", ohat="..X...X........."), dict(kick="X..X..X.X..X..X.", ohat="................", snare="X..X..X.X..X..X."), dict(kick="X...X...........", snare="24:............mmmmxxxxXXXX"), dict(kick="X...X...XxXxXxXx", ohat="..X...X.........")],
  need=dict(ohat=.35, hat=.5, clap=.3, ride=.85, snare=.4), human=.12, lock=("kick", "ohat", "clap")),
 halftime=_st(150, [dict(kick="X.........x.....", snare="........X.......", hat="x.s.x.s.x.s.x.sa", rim="...g..s....g..s.", clap="........m.......", shaker="g,s,g,s,g,s,g,s,"), dict(kick="X..x......X.....", hat="x.s.x.aas.s.x.bb", rim="......s........g"), dict(kick="X.....X.......x.", hat="x.sgx.s.x.aaaas.", ghost="..............g."), dict(kick="X..X..X.........", hat="x.s.a.s.x.s.x.s.", rim="...........s..s.", ghost=".............g.g", ohat="..............m."), dict(kick="X......x..x..x..", hat="24:x.s.s.x.s.s.x.sssaaaa.s.")],
  [dict(kick="X..x............", snare="........X..x..x.", hat="x.s.aaaa........"), dict(kick="X.........X.X...", snare="........X.....ad", hat="x.s.x.s.........", tom1="............x...", tom2=".............x.."), dict(kick="X..X..X.X..X..X.", snare="........X.......", hat="................", clap="...x..x....x..x."), dict(kick="X...............", snare="........X...mxxX", hat="24:xsxsxsxsx...............")],
  need=dict(snare=.15, hat=.35, rim=.5, clap=.4, shaker=.6, ghost=.5, ohat=.4, tom1=.4, tom2=.4), swing=.52, feel=dict(rim=2, shaker=2), lock=("kick", "snare", "clap"), every=4))
def bank(name, grid, bars=None, at=0.0, energy=1.0, seed=0, fill_every=None, meter=None, human=None, swing=None):
    """a finished groove as events; render with kit=name. See the module docstring."""
    Q = _pick(STYLES, name, "bank"); M = Meter(meter or "4/4", bars if bars is not None or meter else 8); r = _rng("bank", name, seed); L = []; la = lf = -1; fe = Q["every"] if fill_every is None else fill_every
    for b in range(len(M)):
        if b % 2 == 0 or r.random() < .35: la = int(r.choice([i for i in range(len(Q["A"])) if i != la])) if b else 0
        d = dict(Q["A"][la])
        if fe and (b + 1) % fe == 0: S = Q["G"] if (b + 1) % (2 * fe) == 0 else Q["F"]; lf = int(r.choice([i for i in range(len(S)) if i != lf] or [0])); d.update(S[lf])
        d = {k: v for k, v in d.items() if energy >= Q["need"].get(k, 0)}; e, c, need = Q["crash"]
        if b % e == 0 and energy >= need and (b or e < 16): d["crash"] = c + "." * 63
        L.append(d)
    return write(grid, M, L, at, swing=Q["swing"] if swing is None else swing, swing_unit=.25, human=Q["human"] if human is None else human, seed=zlib.crc32(repr((name, seed)).encode()), lock=Q["lock"], feel=Q["feel"])

# =====================================================================================================================  check
def _selftest():
    from .glitch import onsets
    bad = []
    def ok(name, c, v=""): print(f"{'ok  ' if c else 'FAIL'} {name} {v}", flush=True); bad.extend([] if c else [name])
    def sane(x, top=.9): return x.ndim == 2 and x.shape[1] == 2 and x.dtype == np.float32 and bool(np.isfinite(x).all()) and .01 < float(np.abs(x).max()) <= top
    def peak(x, lo, hi, a=0.0, b=None): y = np.asarray(x, float).mean(1)[n_(a):None if b is None else n_(b)]; S = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 20)); f = np.fft.rfftfreq(1 << 20, 1 / SR); m = (f > lo) & (f < hi); return float(f[m][S[m].argmax()])
    def part(x, lo, hi): S = np.abs(np.fft.rfft(np.asarray(x, float).mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return float(S[(f > lo) & (f < hi)].sum() / S.sum())
    def t20(x): e = np.sqrt(np.convolve(np.asarray(x, float).mean(1) ** 2, np.ones(240) / 240, "same")); return float(np.nonzero(e > .1 * e.max())[0][-1] / SR)
    cents = lambda f, m: 1200 * math.log2(f / float(hz(m)))
    # meters
    m = Meter("7/8:2+2+3"); ok("a 7/8 bar is 3.5 beats, counted 2+2+3", m.total == 3.5 and m.downs(0) == [0, 1, 2]); m = Meter("7/8:2+2+3*3, 4/4", 8); ok("changing meters add up", m.total == 2 * (3 * 3.5 + 4) and m.start(4) == 14.5, m.total)
    ok("5/4 and 11/8", (Meter("5/4").total, Meter("11/8").total, len(Meter("11/8").groups[0])) == (5, 5.5, 5)); g = Grid(120); e = write(g, Meter("7/8", 4), {"kick": "@first", "hat": "x."}); k = times(e, "kick")
    ok("7/8 at 120: a bar lasts 1.75 s, 7 hats in it", np.allclose(np.diff(k), 1.75) and len(times(e, "hat")) == 28); e = write(g, "7/8, 4/4, 5/4", {"7/8": {"kick": "X"}, "4/4": {"kick": "X..."}, "5/4": {"snare": "@even"}})
    ok("rows per kind of bar", len(times(e, "kick")) == 14 + 4 and np.allclose(times(e, "snare"), [(3.5 + 4 + 1) / 2, (3.5 + 4 + 3) / 2])); e = poly(g, 4, {"rim": 3, "hat": 4}); a, b = times(e, "rim"), times(e, "hat"); ok("3 against 4 meets only on one", len(set(np.round(a, 6)) & set(np.round(b, 6))) == 1 and np.allclose(np.diff(a), 2 / 3), np.round(a, 3))
    e = write(Grid(120, .6, .5), Meter("7/8:2+2+3", 2), {"hat": "x.x.x.x.x.x.x."}); d = np.diff(times(e, "hat")); ok("8th swing starts again in every odd bar", np.allclose(d[:6], d[7:]) and np.allclose(d[:7], [.3, .2, .3, .2, .3, .2, .25]), np.round(d[:7], 3))
    e = write(g, Meter("4/4", 5), {"rim": "X....", "kick": "X..."}, through=True); ok("a 5-step string runs over the bar lines", np.allclose(np.diff(times(e, "rim")), .625))
    from .drums import steps
    s = "X.x.o.O.5.d.t.q."; a, b = steps(g, s, "hat"), write(g, "4/4", {"hat": s}); ok("the same text means the same in kw.drums", len(a) == len(b) and max(abs(x[0] - y[0]) for x, y in zip(a, b)) < 1e-9 and max(abs(x[2] - y[2]) for x, y in zip(a[:5], b[:5])) < .01)
    # one-shots
    c = {}
    for st, a, b in (("808", .25, .9), ("909", .1, .3), ("dub", .15, .5), ("halftime", .2, .6), ("techno", .15, .4), ("sub", .15, .6)): x = kick(st, "A1"); c[st] = round(cents(peak(x, 40, 80, a, b), 33)); bad.extend([] if sane(x) else [st])
    ok("kick tails sit on the note (cents)", max(map(abs, c.values())) <= 25, c); a, b = kick("gabber", "E1"), kick("909", "E1"); ok("gabber: far more above 200 Hz than a 909", sane(a) and part(a, 200, 9000) > 4 * part(b, 200, 9000), (round(part(a, 200, 9000), 3), round(part(b, 200, 9000), 3)))
    for st in _SN: x = snare(st); ok(f"snare {st}: body and wires", sane(x) and part(x, 120, 700) > .08 and part(x, 1500, 14000) > .04, (round(part(x, 120, 700), 2), round(part(x, 1500, 14000), 2)))
    x = clap("909", verb=0); e = np.abs(x).max(1); e = np.convolve(e, np.ones(96) / 96, "same"); from scipy.signal import find_peaks; q = find_peaks(e, height=.25 * e.max(), distance=n_(.006), prominence=.1 * e.max())[0]; ok("clap: four bursts", sane(x) and len(q) == 4, np.round(q / SR, 3))
    for st in _HAT: a, b = hat(st), ohat(st); ok(f"hats {st}: bright, open rings longer", sane(a) and sane(b) and part(a, 4000, 24000) > (.55 if st == "live" else .75) and t20(b) > 2.2 * t20(a), (round(part(a, 4000, 24000), 2), round(t20(a), 3), round(t20(b), 3)))
    a, b = ride(), crash(); ok("ride and crash ring", sane(a) and sane(b) and t20(b) > .3, (round(t20(a), 2), round(t20(b), 2))); a, b = shaker(), tamb(); ok("shaker and tambourine are hiss and jingle", sane(a) and sane(b) and min(part(a, 3500, 2e4), part(b, 4500, 2e4)) > .8); x = rim(); ok("rim is short", sane(x) and t20(rim(verb=0)) < .02, round(t20(rim(verb=0)), 4))
    f = [cents(peak(tom(note="A2"), 90, 140, .1), 45), cents(peak(conga(note="A3"), 180, 260, .04), 57), cents(peak(claves(), 2300, 2700), 99)]; ok("tom, conga, claves on their notes (cents)", max(map(abs, f)) < 25 and t20(conga(mute=1)) < .5 * t20(conga()), np.round(f)); x = cowbell(); ok("cowbell: 540 and 800 Hz", sane(x) and abs(peak(x, 480, 600) - 540) < 6 and abs(peak(x, 700, 900) - 800) < 8)
    a, b = snare(vel=.3), snare(vel=1); ok("soft hits are quieter and darker", np.abs(a).max() < .3 * np.abs(b).max() and part(a, 3000, 2e4) < part(b, 3000, 2e4)); ok("another take differs, the same take does not", not np.array_equal(snare(rr=1), snare(rr=2)) and np.array_equal(snare(rr=1), snare(rr=1)))
    x = boom([Note(0, 1.5, 33, .9), Note(1.5, 1.5, 33, .9, {"slide_from": 7, "glide": .2})], 3.2); ok("boom: in tune, slides from a fifth above", sane(x) and abs(cents(peak(x, 45, 70, .3, 1.4), 33)) < 10 and abs(cents(peak(x, 45, 70, 1.9, 2.9), 33)) < 10 and peak(x, 45, 100, 1.52, 1.6) > 70, (round(cents(peak(x, 45, 70, .3, 1.4), 33), 1), round(peak(x, 45, 100, 1.52, 1.6), 1)))
    # rendering
    g = Grid(120); e = write(g, Meter("7/8", 4), {"kick": "@odd", "snare": "@even"}); x = render(e, 8, "909", glue=0); o = onsets(x); d = [min(abs(o - t)) for t, *_ in e]; ok("hits land on the grid", len(o) == len(e) and max(d) < .002, f"worst {1000 * max(d):.2f} ms of {len(e)}")
    a = render([(0, "ohat", 1.0), (.25, "hat", .05)], 1, "909", glue=0); b = render([(0, "ohat", 1.0)], 1, "909", glue=0); ok("a closed hat stops the open one", np.abs(a[n_(.29):n_(.5)]).max() < .1 * np.abs(b[n_(.29):n_(.5)]).max())
    e = bank("two_step", Grid(132), 4); a = render(e, 8, "two_step", glue=0); b = render(e, 8, "two_step", glue=0, only={"kick", "snare"}) + render(e, 8, "two_step", glue=0, mute={"kick", "snare"}); ok("only and mute add up to the whole", np.abs(a - b).max() < 1e-4); ok("render is repeatable", np.array_equal(a, render(e, 8, "two_step", glue=0)))
    e = write(g, Meter("4/4", 2), {"kick": "X...", "shaker": "x"}); a = render(e, 4, "house", glue=0, pump=9, only={"shaker"}); b = render(e, 4, "house", glue=0, pump=0, only={"shaker"}); rr = lambda y, o: np.sqrt(np.mean([(y[n_(k * .5 + o):n_(k * .5 + o + .05)] ** 2).mean() for k in range(8)])); ok("pump dips on the kick and lets go", rr(a, .003) < .5 * rr(b, .003) and rr(a, .38) > .9 * rr(b, .38))
    for st, Q in STYLES.items():
        g = Grid(Q["bpm"]); a, b = bank(st, g, 16, energy=.3), bank(st, g, 16); x = render(b, g.sec(16) + .5, st); o = [tuple((round(t - g.sec(4 * k, False), 1), q) for t, q, *_ in b if g.sec(4 * k - .1, False) <= t < g.sec(4 * k + 3.9, False)) for k in range(16)]; lo = part(x, 25, 150)
        ok(f"style {st}", sane(x) and len(a) < .8 * len(b) and len(set(o)) >= 8 and lo > .1, f"{len(b)} hits, {len(a)} at energy .3, {len(set(o))} different bars of 16, peak {np.abs(x).max():.2f}, {100 * lo:.0f} % under 150 Hz")
    g = Grid(150); b = bank("halftime", g, meter="7/8:2+2+3*3, 4/4"); ok("a style in 7/8 and 4/4", max(e[0] for e in b) < g.sec(14.5) and len(b) > 30)
    # breaks
    B = make_break("amber", 165); L = 8 * 60 / 165; j = np.abs(np.diff(np.concatenate([B.audio[-400:], B.audio[:400]]).mean(1))); mid = np.abs(np.diff(B.audio.mean(1))); ok("break: exact length, loops without a click", len(B.audio) == round(L * SR) and sane(B.audio, .96) and j[399] < np.percentile(mid, 99.5), (len(B.audio), "KS map", "".join(B.kind)))
    C = break_from(B.audio, 165); h = [i for i in range(32) if B.kind[i] in "KS"]; w = np.mean([C.kind[i] == B.kind[i] for i in h]); ok("break_from finds the kicks and snares by itself", w >= .8, f"{100 * w:.0f} % of {len(h)}"); g = Grid(165); S = cut(B.audio, [i * L / 16 for i in range(16)]); y = rearrange(S, [(2 * i, i) for i in range(16)], g, beats=8)[:len(B.audio)]
    c = float((y * B.audio).sum() / math.sqrt((y ** 2).sum() * (B.audio ** 2).sum())); ok("slices in their own order give the break back", c > .97, round(c, 4)); y = rearrange(S, [(0, 0), (4, 2, dict(roll=4)), (8, 1, dict(rev=1)), (12, 2, dict(pitch=5))], g, beats=4); ok("rearrange with roll, reverse, pitch", sane(y, 1.5))
    B7 = make_break(pattern=[dict(kick="X..x..x.......", snare="....X..g..X..g", hat="x.x.x.x.x.x.x."), dict(kick="X.x....x......", snare="....X.g...X.gg", hat="x.x.x.x.x.x.x.")], bpm=150, meter="7/8"); ok("a break in 7/8", len(B7.audio) == round(7 * .4 * SR) and B7.n == 28)
    y, e = chop([B], g, "4/4", 8, seed=3, give=True); q = [y[n_(g.sec(4 * k)):n_(g.sec(4 * k)) + 69000].mean(1) for k in range(8)]; w = max(abs(float(np.corrcoef(q[i], q[k])[0, 1])) for i in range(8) for k in range(i)); ok("chop: no bar is another bar", sane(y) and w < .9 and len(times(e, "kick")) > 8, f"closest pair {w:.2f}")
    y = chop(B7, Grid(150), "7/8, 7/8, 4/4", 6, seed=1); ok("chop in changing meters", sane(y) and abs(len(y) / SR - (2 * 11 * .4 + 1.2)) < .01); y = jungle(Grid(165), 4, chaos=.9); ok("jungle", sane(y))
    t = np.arange(n_(.5)) / SR; y = stretch(np.sin(TAU * 440 * t).astype(F32), 2.0); ok("stretch: twice as long, same pitch", len(y) == 2 * len(t) and abs(peak(y, 380, 500) - 440) < 14, round(peak(y, 380, 500), 1))
    for st in ("sp12", "tape", "dusty", "crushed", "dub", "clean"): y = colour(B.audio, st); bad.extend([] if sane(y, .96) and np.abs(y - B.audio).max() > .02 else [st])
    M = Meter("7/8:2+2+3", 6); y = chop([B], g, M); ok("a Meter keeps its own length in chop", abs(len(y) / SR - (g.sec(M.total) + 1.2)) < .01); e = click(g, M); ok("click: one rim a bar, a hat on every group", [len(times(e, q)) for q in ("rim", "hat")] == [6, 18])
    q = B.pitched(12); ok("Break: pitched up an octave = twice as fast, loop, find", q.bpm == 330 and abs(len(q.audio) * 2 - len(B.audio)) < 3 and len(B.loop(3)) == 3 * len(B.audio) and all(B.kind[i] == "S" for i in B.find("S")) and len(B.find("S")) > 1); w = {st: float(np.abs(colour(B.audio, st)).max() / np.abs(B.audio).max()) for st in ("sp12", "tape", "dub")}; ok("colour keeps the peak", all(abs(k - 1) < .12 for k in w.values()), {a: round(k, 2) for a, k in w.items()})
    from .song import Song
    m = Meter("7/8:2+2+3*3, 4/4", 8); s = Song(140, math.ceil(m.total), "odd", beats=1); a = s.seq([(0, 1, "A1")], m.start(4))[0].t; ok("a Song that counts beats follows any Meter", abs(a - 14.5 * 60 / 140) < 1e-9 and abs(s.t(m.start(4)) - a) < 1e-9)
    print("machines OK" if not bad else f"FAILED: {bad}"); return not bad
if __name__ == "__main__": sys.exit(0 if _selftest() else 1)
