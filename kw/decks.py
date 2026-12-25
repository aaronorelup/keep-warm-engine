"""decks: two finished songs become one set. Tempo, keys, hand-overs and stunts.   from kw import decks as Dk

CONVENTIONS   Audio in: mono or (n,2) at 48 kHz. Out: a new (n,2) float32, t=0 at sample 0. Musical lengths in BEATS, tempo = a bpm or a core.Grid (one that starts with the audio).
  PATH = a number or [(t_seconds, value[, shape]), ...], as in kw.fx. The functions that glue two songs return (audio, seconds where the next one starts):
  use that number for everything you lay on top. Apart from dicts of stems and a very resonant
  sweep, no result is more than a dB louder than the loudest song that went in.

BEFORE THE MIX: TEMPO AND KEY
  conform(x, src, dst, at=0, start=0, beats=None, mode="music", swing=False)     a song or loop made at tempo src, put on tempo dst. dst may move: a Grid with ramps.
      x = an array, or a dict of stems: {"drums": .., "bass": ..} -> the same dict. All stems share one time map and one list of attacks, so they stay locked.
      The audio begins at beat `start` of src and is laid at beat `at` of dst: place(mix, y, dst.sec(at)). beats = how much of it (None: to the end).
      mode "music" | "drums" | "voice" | "smooth": pitch stays, attacks are copied (kw.morph.warp). "tape": pitch moves with the tempo, as on a deck without key lock,
      no artefacts at all: under 3 % nobody minds. For stems, mode may be a dict: {"vocals": "voice", "drums": "drums"}. swing=True also takes over the swing of dst.
  tempo_glide(x, bpm, to, at=0, beats=None, shape="smooth", mode="music") -> (audio, Grid)      a song that changes speed while it plays: steady until beat `at`,
      then `beats` long on its way to `to` bpm, then steady. The Grid is its new tempo: write drums and the next song on it.   y, g = Dk.tempo_glide(song, 124, 132, at=64, beats=32)
  key_of(x) -> Key     .name "A minor"  .conf 0..1 (under .15 = check it by ear)  .cents how far the whole song sits from A4 of this engine
  key_fit(a, b, reach=3) -> [Fit, ...] best first     which shift of song b makes its key fit song a. a, b = audio, or names: Dk.key_fit("A minor", "F# minor")
      .semis (give it to kw.morph.pitch_shift, or transpose the notes of b)  .key b's key after it  .relation same | relative | fifth | clash  .cost  .cents fine tuning.
      A small shift into a neighbouring key beats a big one into the same key. print(fits[0]) says it in words.

THE HAND-OVER
  sweep(x, path, reso=.3)                   the one filter knob of a DJ mixer: -1 closed low-pass .. 0 open (untouched, bit for bit) .. +1 closed high-pass.
  echo_join(a, b, bpm, cut=None, beats=1, div=.75, fb=.6, level=1, hp=300, lp=4200, duck=5) -> (audio, t)     a stops dead at `cut` seconds (None: its end), its last
      `beats` go round as echoes over the start of b, without lows and ducking under it. div = echo time in beats. b=None: only the echoes die away.
  double_drop(a, b, bpm, swap=8, carve=.6, crossover=140, first="a", own=None)      two drops at once without mud: one song at a time owns everything under the crossover,
      changing hands every `swap` beats (or own = PATH 0 a .. 1 b); above it each gives way where the other is louder. Both start on a downbeat, same tempo, keys that fit.
  radio_dial(stations, path, land=True, static=1, whistle=1, seed=0)      a dial moving between stations. Station i sits at position i, between them static; near one a whistle
      falls in and a thin voice of the song appears.   path [(0, 0), (1.5, 0), (2.2, 1, "smooth"), (3, 1), (4, 2, "smooth")]
      land=True: when the dial has stopped, that song opens up to full sound within 1.2 s and is itself from there on. A station may be (audio, t): it starts at second t.

STUNTS
  false_drop(build, drop, bpm, kind="stutter", fake=1, gap=.5, cut=.5, word=None) -> (audio, t)     the drop that is not one, then the real one at t.
      kind silence | stop (starts, the tape dies) | stutter (the first hit catches three times) | thin (through a tiny speaker). fake, gap, cut in beats: length of the
      fake, silence after it, silence bitten off the end of the build. word = a sound laid into the hole; when it is longer than the gap it ends exactly at t.
  rewind(x, dur=3.9, pulls=4, speed=5, dust=.3)         the wheel-up: what was playing (it ends at the grab) hauled back by hand in several pulls. Then start the song again.
  platter(x, speed, start=0, dust=0)        a record under a hand: speed PATH, 1 normal, 0 held, -1 backwards. The needle hears velocity and the pressing curve,
      so slow is dull and quiet, fast is thin and bright. [(0, 1), (1, 1), (1.6, 0, "out")] = the motor switched off. dust = crackle in the groove.
  sampler_spam(pads, bpm, pattern="X.xxX.xxx.X.xxxx", at=0, unit=.25, pitches=(0,), starts=None, steps=None, vel=.35, choke=True, rush=0, pan=.2, gate=1, seed=0)
      finger-drumming with any sound or list of sounds. x X = pad 0, a digit = that pad, . rest. pitches (semitones) and starts (seconds into the pad: chops) are walked
      through hit by hit. rush = ms the hands run ahead by the end.

A HAND-OVER IN FOUR LINES     A at 124 in A minor, B at 128 in C minor
  fit = Dk.key_fit("A minor", "C minor")[0];  B = Mf.pitch_shift(B, fit.semis)                      # Mf = kw.morph; better: change the notes of B
  A, g = Dk.tempo_glide(A, 124, 128, at=A_beats - 64, beats=32)
  A = Dk.sweep(A, [(g.sec(A_beats - 32), 0), (g.sec(A_beats), .8, "in")]);  mix, t = Dk.echo_join(A, B, 128, cut=g.sec(A_beats))

LIMITS  Tempo changes beyond about 8 % on a finished mix: conform the stems instead, or render the song again at the new tempo, which is always best.
  key_of hears the notes that ring longest: a song that never leaves one chord, or swaps between a key and its relative, can be named after the wrong one of the two.
  Already elsewhere: delay throws and dub echoes (kw.fx.throws, dub, delay with PATHs), gates, spinbacks, tape stops, scratching (kw.glitch), limiting (kw.mix).
`python -m kw.decks` measures all of it."""
from __future__ import annotations
import copy, math
from dataclasses import dataclass
import numpy as np
from scipy import signal as sg
from . import core as K, fx as F, morph as M
from .core import SR, Grid, db, n_
from .glitch import _read
from .morph import _in, _edge, _rms, _tame, _splice, _smooth
F32, PI = np.float32, math.pi
__all__ = ["conform", "tempo_glide", "key_of", "key_fit", "sweep", "echo_join", "double_drop", "radio_dial", "false_drop", "rewind", "platter", "sampler_spam"]
LOUD = 1.12                                                                 # the promise about level: at most 1 dB over the loudest input
def _peak(*x): return max(float(np.abs(v).max(initial=0)) for v in x) + 1e-6
def _grid(g, swing=True):
    if not isinstance(g, Grid): return Grid(float(g))
    g = copy.copy(g); g.human = 0.0
    if not swing: g.swing = .5
    return g
def _spb(bpm, t=0.0):
    """seconds per beat; of a Grid, at second t."""
    return 60.0 / (bpm.bpm(float(np.interp(t - bpm.t0, bpm._t, bpm._b))) if isinstance(bpm, Grid) else float(bpm))

# =====================================================================================================================
# tempo
# =====================================================================================================================
def conform(x, src, dst, at=0.0, start=0.0, beats=None, mode="music", swing=False):
    D = {k: _in(v) for k, v in x.items()} if isinstance(x, dict) else {0: _in(x)}; A, B = _grid(src, swing), _grid(dst, swing); L = max(len(v) for v in D.values())
    if beats is None: beats = float(np.interp(L / SR - A.t0, A._t, A._b)) - start
    if beats <= 0: raise ValueError("conform: nothing left after beat `start`")
    k = np.arange(0, beats, .25 if swing else .5); k = np.append(k[k < beats - .02], beats); s = np.array([A.sec(start + i) for i in k]); d = np.array([B.sec(at + i) for i in k]); i0 = n_(s[0]); s = s - s[0]; d = d - d[0]
    D = {q: K.fit(v[i0:], s[-1]) for q, v in D.items()}; m = {q: mode.get(q, "music") if isinstance(mode, dict) else mode for q in D}; hits = M._attacks(sum(D.values())) if set(m.values()) - {"tape", "smooth"} else None
    Y = {q: M.warp(v, s, d, m[q], _hits=hits) for q, v in D.items()}; return Y if isinstance(x, dict) else _tame(Y[0], LOUD * _peak(D[0]))
def tempo_glide(x, bpm, to, at=0.0, beats=None, shape="smooth", mode="music"):
    L = max(len(v) for v in x.values()) if isinstance(x, dict) else len(x); total = L / SR * bpm / 60; beats = total - at if beats is None else beats
    if beats <= 0: raise ValueError("tempo_glide: `at` lies behind the end")
    u = np.linspace(0, 1, 2 if shape == "lin" else max(3, int(beats) + 1)); v = {"lin": u, "smooth": u * u * (3 - 2 * u), "in": u ** 2.5, "out": 1 - (1 - u) ** 2.5}[shape]
    g = Grid(([(0.0, bpm)] if at > 0 else []) + [(at + beats * a, bpm + (to - bpm) * b, "ramp") for a, b in zip(u[:-1], v[:-1])] + [(at + beats, to)]); return conform(x, bpm, g, mode=mode), g

# =====================================================================================================================
# keys
# =====================================================================================================================
_PC = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
_PROF = np.array([[.238, .006, .111, .006, .137, .094, .016, .214, .009, .080, .008, .081], [.220, .006, .104, .123, .019, .103, .012, .214, .062, .022, .061, .052]])      # how much each step of a major and a minor key sounds
@dataclass
class Key:
    name: str; conf: float = 1.0; cents: float = 0.0
@dataclass
class Fit:
    semis: int; key: str; relation: str; cost: float; cents: float = 0.0
    def __str__(s): return f"shift b by {s.semis:+d} semitones{f' {s.cents:+.0f} cents' if abs(s.cents) >= 5 else ''}: {s.key}, {dict(same='the same key', relative='the relative key', fifth='a fifth away', clash='these clash')[s.relation]}"
def key_of(x):
    m = sg.resample_poly(_in(x).mean(1).astype(np.float64), 1, 4); r = SR / 4; N = 8192; m = np.pad(m, (0, max(0, N - len(m))))
    fr = np.lib.stride_tricks.sliding_window_view(m, N)[::2048]; S = np.abs(np.fft.rfft(fr * np.hanning(N), axis=1)); a, b = int(60 * N / r), int(2000 * N / r); C = S[:, a:b]; k, j = np.nonzero((C > S[:, a - 1:b - 1]) & (C >= S[:, a + 1:b + 1]) & (C > .02 * C.max(1, keepdims=True)) & (C > 1e-3 * C.max(initial=0)))
    if not len(k): return Key("C major", 0.0, 0.0)
    y0, y1, y2 = (np.log(S[k, a + j + i] + 1e-12) for i in (-1, 0, 1)); f = (a + j + .5 * (y0 - y2) / (y0 - 2 * y1 + y2 - 1e-12)) * r / N; p = K.midi(f); w = np.sqrt(C[k, j])
    t = float(np.angle((w * np.minimum(1, 500 / f) * np.exp(2j * PI * p)).sum()) / (2 * PI)); G = np.zeros((len(S) + 2, 128)); np.maximum.at(G, (k + 1, np.clip(np.round(p - t).astype(int), 0, 127)), w); G[0], G[-1] = G[1], G[-2]
    G = np.median(np.stack([G[:-2], G[1:-1], G[2:]]), 0).sum(0) * np.minimum(1, 500 / K.hz(np.arange(128))); h = np.array([G[i::12].sum() for i in range(12)]); z = lambda v: (v - v.mean(-1, keepdims=True)) / (v.std(-1, keepdims=True) + 1e-12)
    c = np.array([[float((z(np.roll(q, i)) * z(h)).mean()) for i in range(12)] for q in _PROF]); o = np.argsort(-c.ravel()); q, i = divmod(int(o[0]), 12); return Key(f"{_PC[i]} {('major', 'minor')[q]}", float(np.clip((c.ravel()[o[0]] - c.ravel()[o[1]]) * 3, 0, 1)), 100 * t)
def _key(k):
    k = Key(k) if isinstance(k, str) else k if isinstance(k, Key) else key_of(k); a = k.name.replace("m", " minor", 1).split() if len(k.name) < 4 and k.name.endswith("m") else (k.name.split() + ["major"])[:2]
    if a[1] not in ("major", "minor"): raise ValueError(f"key_fit: {k.name!r}, use 'A minor' or 'F# major'")
    return int(round(K.midi(K.hz(K.p(a[0] + "4"))))) % 12, a[1] == "minor", k
def key_fit(a, b, reach=3):
    ra, ma, ka = _key(a); rb, mb, kb = _key(b); out = []; home = lambda r, m: (r + 3 * m) % 12                                          # the major key with the same notes
    for s in range(-reach, reach + 1):
        r = (rb + s) % 12; e = (home(r, mb) - home(ra, ma)) % 12; rel = ("same" if ma == mb else "relative") if e == 0 else "fifth" if e in (5, 7) else "clash"; cost = {"same": 0, "relative": .4, "fifth": 1 + .4 * (ma != mb), "clash": 6}[rel] + .5 * abs(s)
        out.append(Fit(s, f"{_PC[r]} {'minor' if mb else 'major'}", rel, round(cost, 2), ka.cents - kb.cents))
    return sorted(out, key=lambda q: (q.cost, abs(q.semis), q.semis))

# =====================================================================================================================
# the hand-over
# =====================================================================================================================
def sweep(x, path, reso=.3):
    x = _in(x); v = np.clip(F.curve(path, len(x)), -1, 1).astype(np.float64); u = np.abs(v); w = np.clip(u / .06, 0, 1); w = (w * w * (3 - 2 * w)).astype(F32)[:, None]; y = np.zeros_like(x)
    for side, kind, fc in ((v < 0, "lp", 20000 * (90 / 20000) ** u), (v > 0, "hp", 20 * (9000 / 20) ** u)):
        if side.any(): y += F.filt(x, kind, np.where(side, fc, 20000 if kind == "lp" else 20).astype(F32), reso) * side[:, None].astype(F32)
    return np.where(w > 0, x * (1 - w) + y * w, x).astype(F32)
def echo_join(a, b, bpm, cut=None, beats=1.0, div=.75, fb=.6, level=1.0, hp=300.0, lp=4200.0, duck=5.0):
    a = _in(a); i = len(a) if cut is None else min(n_(cut), len(a)); b = np.zeros((0, 2), F32) if b is None else _in(b); one = _spb(bpm, i / SR); S = min(n_(beats * one), i); w = F.delay(F.eq(K.fade(a[i - S:i], .01, .004), ("hp", hp, 24)), div * one, fb, level, True, lp, hp, 2.0, .1, wet_only=True)
    if len(b):                                                              # the echoes make room where b is loud
        e = np.sqrt(_smooth((b[:len(w)].astype(np.float64) ** 2).mean(1), .06)); g = np.ones(len(w)); q = min(len(e), len(w) - S); g[S:S + q] = db(-duck * np.clip(e[:q] / (_rms(b[:len(w)]) * 1.4 + 1e-9), 0, 1)); w = w * g[:, None]
    n = max(i + len(b), i - S + len(w)); y = np.zeros((n, 2), F32); y[:i] = K.fade(a[:i], 0, .004); y[i:i + len(b)] += b; y[i - S:i - S + len(w)] += w.astype(F32); return _tame(y, LOUD * _peak(a, b)), i / SR
def double_drop(a, b, bpm, swap=8.0, carve=.6, crossover=140.0, first="a", own=None):
    from scipy.ndimage import convolve1d
    a, b = _in(a), _in(b); n = min(len(a), len(b)); a, b = a[:n], b[:n]; (la, ha), (lb, hb) = F.split(a, crossover), F.split(b, crossover); g = _grid(bpm, False)
    if own is None:
        o = np.zeros(n); k = 0
        while n_(g.sec(k * swap) - g.sec(0)) < n: o[n_(g.sec(k * swap) - g.sec(0)):] = (k + (first != "a")) % 2; k += 1
        w = np.hanning(n_(.012) | 1); o = np.convolve(np.pad(o, len(w) // 2, mode="edge"), w / w.sum(), "valid")
    else: o = np.clip(F.curve(own, n), 0, 1)
    o = o[:, None].astype(F32); s = np.array([1, 2, 3, 2, 1]) / 9
    def fn(X): p, q = (convolve1d(convolve1d((np.abs(z) ** 2).sum(1), s, 0, mode="nearest"), s, 1, mode="nearest") + 1e-9 for z in X); r = p / (p + q); return X[0] * (1 - carve + carve * np.clip(2 * r, 0, 1))[:, None] + X[1] * (1 - carve + carve * np.clip(2 - 2 * r, 0, 1))[:, None]
    return _tame(M._spectral([ha, hb], 2048, 512, fn) + la * (1 - o) + lb * o, LOUD * _peak(a, b))
def radio_dial(stations, path, land=True, static=1.0, whistle=1.0, seed=0):
    st = [(_in(q[0]), n_(q[1])) if isinstance(q, (tuple, list)) else (_in(q), 0) for q in stations]; t1 = path[-1][0]; k = int(round(path[-1][1])); land = land and abs(path[-1][1] - k) < .02 and 0 <= k < len(st); n = max(len(st[k][0]) + st[k][1], n_(t1)) if land else n_(t1); m = min(n, n_(t1 + 1.3)) if land else n
    at = lambda i: K.fit(np.concatenate([np.zeros((st[i][1], 2), F32), st[i][0][:max(0, m - st[i][1])]]), m / SR)[:m]; pos = F.curve(path, m).astype(np.float64); r = np.random.default_rng(seed); X = [at(i) for i in range(len(st))]; ref = float(np.median([_rms(q[np.abs(q).max(1) > 1e-4]) if np.abs(q).max(initial=0) > 1e-4 else .05 for q in X])); y = np.zeros(m); near = np.zeros(m); ph = 0.0
    for i, q in enumerate(X):
        d = np.abs(pos - i)
        if d.min() > .5: continue
        mo = q.mean(1); wide, thin = (sg.sosfilt(sg.butter(3, b, "band", fs=SR, output="sos"), mo) for b in ((180, 4500), (550, 1900))); up = min(4.0, .9 * _rms(q) / _rms(wide)); wide, thin = wide * up, thin * up; s = np.clip((d - .04) / .2, 0, 1); g = np.clip((.42 - d) / .3, 0, 1) ** 1.5; v = wide * (1 - s) + thin * 1.4 * s; v = np.tanh(v / (3 * ref)) * 3 * ref; y += v * g
        near = np.maximum(near, g); f = np.minimum(d * 9000, 4200); y += whistle * .35 * ref * np.sin(2 * PI * np.cumsum(f) / SR + i) * np.clip(d / .03 - .3, 0, 1) * np.clip((.4 - d) / .25, 0, 1)      # two carriers beat: the whistle falls to nothing in tune
    z = sg.sosfilt(sg.butter(4, (250, 4800), "band", fs=SR, output="sos"), r.normal(0, 1, m)); z /= z.std() + 1e-9; slow = np.interp(np.arange(m) / SR, np.arange(0, m / SR + .2, .09), 1 + .35 * r.normal(0, 1, len(np.arange(0, m / SR + .2, .09)))); c = np.zeros(m); q = r.random(m) < 14 / SR; c[q] = r.normal(0, 14, int(q.sum())); c = sg.sosfilt(sg.butter(3, (400, 4000), "band", fs=SR, output="sos"), c)
    y += static * ref * (.5 * z * np.clip(slow, .3, 2) + c) * (1 - .93 * near); y = np.repeat(y[:, None], 2, 1); top = LOUD * _peak(*X)
    if not land: return _edge(_tame(y, top), .01, .01)
    u = np.clip((np.arange(m) / SR - t1) / 1.2, 0, 1); u = np.sin(u * u * (3 - 2 * u) * PI / 2)[:, None]; y = _tame(y * np.sqrt(1 - u * u), top) * (u < 1) + X[k] * u; out = np.zeros((n, 2), F32); s0 = st[k][1]; out[s0:s0 + len(st[k][0])] = st[k][0]; y[np.arange(m) / SR >= t1 + 1.2] = out[:m][np.arange(m) / SR >= t1 + 1.2]; out[:m] = K.fade(y, .01, 0); return out

# =====================================================================================================================
# stunts
# =====================================================================================================================
def false_drop(build, drop, bpm, kind="stutter", fake=1.0, gap=.5, cut=.5, word=None):
    b, d = _in(build).copy(), _in(drop); one = _spb(bpm, len(b) / SR); nb = len(b); c = min(n_(cut * one), nb); m, h = n_(fake * one), n_(gap * one)
    if c: k = min(n_(.004), nb - c); b[nb - c - k:nb - c] *= np.linspace(1, 0, k)[:, None].astype(F32); b[nb - c:] = 0
    head = K.fit(d[:m], m / SR)
    if kind == "silence": f = np.zeros((m, 2), F32)
    elif kind == "stop": u = np.arange(m) / m; v = np.clip((1 - u) / .55, 0, 1) ** 1.3; f = _read(d, np.cumsum(v) - v[0]) * np.minimum(1, v / .12)[:, None]
    elif kind == "stutter": f = _splice(d, [(m * j / 8, m * l / 8 * .85, 0, 1.0, 1.0, 0.0, 60) for j, l in ((0, 3), (3, 3), (6, 2))], m)                # 3 + 3 + 2
    elif kind == "thin": f = F.eq(head, ("hp", 500, 24), ("lp", 2600, 24)); f = f * min(4.0, .5 * _rms(head) / _rms(f))
    else: raise ValueError(f"false_drop: kind {kind!r}")
    mid = np.zeros((m + h, 2), F32); mid[:m] = _edge(f, 0 if kind == "stop" else .001, .004)[:m]
    if word is not None: w = _in(word)[-(m + h):]; o = m if len(w) <= h else m + h - len(w); mid[o:o + len(w)] += w
    return _tame(np.concatenate([b, mid, d]), LOUD * _peak(b, d)) if word is not None or kind == "thin" else np.concatenate([b, mid, d]).astype(F32), (nb + m + h) / SR
def _pressing():
    """the playback curve of a record (3180, 318, 75 us), with a fourth corner so that it can be undone exactly."""
    return sg.bilinear(np.polymul([318e-6, 1], [3.18e-6, 1]), np.polymul([3180e-6, 1], [75e-6, 1]), SR)
_PB, _PA = _pressing(); _RUMBLE = sg.butter(2, 22, "high", fs=SR, output="sos")
def _groove(x, pos, dust, seed):
    v = np.gradient(pos); y = _read(sg.lfilter(_PA, _PB, x, axis=0).astype(F32), pos) * v[:, None]
    if dust:                                                                # cut into the groove: it moves with the hand
        r = np.random.default_rng(seed); m = 1 << 18; h = r.normal(0, 1, (m, 2)); h = (.6 * h + .8 * h.mean(1, keepdims=True)) * .1; h[:, :] += (np.convolve((r.random(m) < 5 / SR) * r.normal(0, 1, m), sg.windows.hann(11), "same") * .9)[:, None]; q = np.abs(np.mod(pos, 2 * (m - 64)) - (m - 64)) + 32
        y += _read(h.astype(F32), q) * v[:, None] * dust * .55 * np.percentile(np.abs(x), 97)
    return sg.sosfilt(_RUMBLE, sg.lfilter(_PB, _PA, y, axis=0), axis=0)
def platter(x, speed, start=0.0, dust=0.0, length=None, seed=0):
    x = _in(x); n = n_(length) if length is not None else (n_(speed[-1][0]) if isinstance(speed, (list, tuple)) else int(len(x) / max(abs(speed), .05))); v = F.curve(speed, n).astype(np.float64); return _tame(_edge(_groove(x, start * SR + np.concatenate([[0], np.cumsum(v)[:-1]]), dust, seed), .001, .004), LOUD * _peak(x))
def rewind(x, dur=3.9, pulls=4, speed=5.0, dust=.3, stop=.35, seed=0):
    x = _in(x); n = n_(dur); t = np.arange(n) / SR; T = dur - stop; ph = np.clip(t / T, 0, 1) * pulls; s = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1)); v = -speed * (.45 + .55 * np.sin(PI * (ph % 1)) ** .8) * s(t / .12) * np.where(t < T, 1, (1 - s((t - T) / stop)) * .8); q = np.cumsum(v)
    need = int(-q[-1]) + SR; x = np.concatenate([x] * math.ceil(need / max(len(x), 1)))[-need:] if len(x) < need else x[-need:]; return _tame(_edge(_groove(x, len(x) - 1 + q, dust, seed), .004, .01), _peak(x))
def sampler_spam(pads, bpm, pattern="X.xxX.xxx.X.xxxx", at=0.0, unit=.25, pitches=(0,), starts=None, steps=None, vel=.35, choke=True, rush=0.0, pan=.2, gate=1.0, seed=0):
    P = [_in(v) for v in (pads if isinstance(pads, (list, tuple)) else [pads])]; g = _grid(bpm); q = pattern.replace(" ", "").replace("|", ""); N = steps or len(q); r = np.random.default_rng(seed); gap = n_(.125); off = np.cumsum([gap] + [len(v) + gap for v in P]); X = np.concatenate([np.zeros((gap, 2), F32)] + [z for v in P for z in (v, np.zeros((gap, 2), F32))])
    bad = set(q) - set("xX.-0123456789")
    if bad: raise ValueError(f"sampler_spam: unknown character {sorted(bad)}")
    H = [(i, q[i % len(q)]) for i in range(int(N)) if q[i % len(q)] not in ".-"]; T = lambda i: (g.sec(at + i * unit) - g.sec(at)) * SR; n = int(round(T(N))); a = [max(0.0, T(i) - rush * SR / 1000 * i / N + (r.normal(0, .0012) * SR if vel > 0 and i else 0)) for i, _ in H]; ev = []
    for k, (i, c) in enumerate(H):
        j = (int(c) if c.isdigit() else 0) % len(P); s = off[j] + (n_(starts[k % len(starts)]) if starts else 0); rt = 2 ** (pitches[k % len(pitches)] / 12); e = a[k + 1] if choke and k + 1 < len(H) else n
        ev.append((a[k], min((e - a[k]) * gate, (off[j] + len(P[j]) - s) / rt), s, rt, db((1.5 if c == "X" else 0) - vel * (6 * r.random() + (3.6 if i % 4 else 0))), pan * r.uniform(-1, 1), .003 * SR if starts else .0008 * SR))
    return _tame(_edge(_splice(X, ev, n), 0, .004), LOUD * _peak(X))

# =====================================================================================================================
# check
# =====================================================================================================================
def _selftest():
    import time
    from . import drums as D, synth as S
    from .glitch import onsets
    from .morph import _cents, _good, _band_db, _fpk, _period
    t0 = time.time(); say = lambda *a: print(f"[{time.time() - t0:5.1f}s]", *a, flush=True); miss = [q for q in __all__ if q not in __doc__]; assert not miss, miss
    half = lambda x, p=.5: (_in(x) / np.abs(x).max() * p).astype(F32); same = lambda f: np.array_equal(f(), f())
    def beat(bpm, bars, hats=""): g = _grid(bpm); ev = D.groove(g, {"kick": "X...x...", "snare": "....X...", **({"hat": hats} if hats else {})}, bars=bars); return half(D.render(ev, g.sec(bars * 4), "chip")), np.array(sorted({e[0] for e in ev}))
    tone = lambda note, s: _in(.3 * np.sin(2 * PI * float(K.hz(K.p(note))) * np.arange(n_(s)) / SR).astype(F32)); saw = lambda note, s: half(K.fade(F.eq(_in(S.osc("saw", float(K.hz(K.p(note))), n_(s))), ("lp", 3500, 12)), .003, .03))
    def off(y, want): f = np.asarray(onsets(y)); w = np.abs(f[:, None] - np.asarray(want)[None]); return 1000 * float(max(w.min(0).max(), w.min(1).max()))

    # tempo: every beat measured on the drums, pitch on a tone
    x, hit = beat(124, 4); T = 16 * 60 / 124; g = Grid([(0, 124, "ramp"), (16, 134)]); want = [g.sec(b) for b in range(0, 16, 2)]; want = sorted(set(want) | {g.sec(h * 124 / 60) for h in hit})
    y = _good(conform(x, 124, g), n_(g.sec(16))); e = off(y, want); y2 = conform(tone("A4", T), 124, g); c = _cents(y2, "A4", .5, 6); assert e < 4 and abs(c) < 4, (e, c); say(f"conform 124 bpm onto a ramp 124..134: worst hit {e:.2f} ms off the grid, tone moved {c:+.1f} cents, length right")
    y = conform(tone("A4", T), 124, 130, mode="tape"); c = 1200 * math.log2(_fpk(y, 400, 500, .5, 6) / float(K.hz(69))); q = 1200 * math.log2(130 / 124); assert abs(c - q) < 3; e = off(conform(x, 124, 130, mode="tape"), hit * 124 / 130); assert e < 3; say(f"conform tape 124 -> 130: {c:+.0f} cents, {q:+.0f} expected; hits {e:.2f} ms")
    assert np.array_equal(conform(x, 124, 124), x); y = _good(conform(x, 124, 124, start=4, beats=8), n_(8 * 60 / 124)); assert np.abs(y - x[n_(4 * 60 / 124):][:len(y)])[200:-200].max() < 1e-6
    st = {"drums": x, "bass": saw("A1", T), "vocals": K.fit(half(np.roll(x, 0)), T)}; Y = conform(st, 124, 118, mode={"vocals": "voice", "drums": "drums"}); assert set(Y) == set(st) and len({len(v) for v in Y.values()}) == 1; e = [off(Y[k], hit * 124 / 118) for k in ("drums", "vocals")]; assert max(e) < 15, e; say(f"conform a dict of stems: same length, drums {e[0]:.1f} ms and the voice stem {e[1]:.1f} ms off the shared grid")
    a, b = Grid(120, swing=.5), Grid(120, swing=.62); h = half(D.render(D.steps(a, "x..x..x...x.x..x" * 2, "snare"), 4, "chip")); w = [b.sec(i * .25) for i, c in enumerate("x..x..x...x.x..x" * 2) if c == "x"]; e = off(conform(h, a, b, swing=True), w); assert e < 6 < off(h, w), e; say(f"conform swing=True: straight 16ths swung to .62, worst {e:.1f} ms")
    y, g = tempo_glide(x, 124, 140, at=4, beats=8); _good(y, n_(g.sec(16))); e = off(y, [g.sec(h * 124 / 60) for h in hit]); assert e < 4 and abs(g.bpm(2) - 124) < 1e-6 and abs(g.bpm(14) - 140) < 1e-6 and 130 < g.bpm(8) < 134; last = np.diff([t for t in onsets(y)])[-1]; say(f"tempo_glide 124 -> 140 in 8 beats: worst hit {e:.2f} ms off its Grid")

    # keys: progressions in all 24 keys, then the arithmetic
    right = near = 0; tri = lambda r, m: [r, r + (3 if m else 4), r + 7]
    for m, prog in ((0, ((0, 0), (5, 0), (7, 0), (0, 0))), (1, ((0, 1), (5, 1), (7, 1), (0, 1)))):
        for r in range(12):
            z = np.zeros((n_(6), 2), F32)
            for i, (d, q) in enumerate(prog):
                for p in tri(48 + r + d, q) + [36 + r + d]: K.place(z, saw(p, 1.45) * .2, i * 1.5)
            k = _key(key_of(z)); right += (k[0], k[1]) == (r, bool(m)); near += k[1] == bool(m)
    assert right >= 22, right; k = key_of(conform(z, 120, 122, mode="tape")); q = 1200 * math.log2(122 / 120); assert abs(k.cents - q) < 6; say(f"key_of: {right} of 24 keys right on plain chord progressions; a song {q:.0f} cents sharp is read as {k.cents:+.0f}")
    fit = lambda a, b: (lambda f: (f.semis, f.relation))(key_fit(a, b)[0]); assert fit("A minor", "A minor") == (0, "same") and fit("A minor", "C major") == (0, "relative") and fit("C major", "G major") == (0, "fifth") and fit("A minor", "Bb minor") == (-1, "same") and fit("A minor", "F# minor")[0] in (-2, 3) and fit("Am", "Em") == (0, "fifth")
    f = key_fit("A minor", "C minor"); assert f[0].relation != "clash" and f[-1].cost > f[0].cost; z = M.pitch_shift(z, key_fit("C minor", key_of(z))[0].semis); assert key_fit("C minor", z)[0].semis == 0; say(f"key_fit A minor / C minor: {f[0]}; after its own advice nothing is left to shift")

    # hand-over
    mix = half(x + .5 * saw("A2", T)); y = _good(sweep(mix, [(0, 0), (2, 0), (3, -.6), (5, 0), (5.5, 0), (6.5, .7)]), len(mix)); assert np.array_equal(y[:n_(1.99)], mix[:n_(1.99)]) and np.array_equal(sweep(mix, 0), mix); part = lambda v, a, b: v[n_(a):n_(b)]
    ns = _in(np.random.default_rng(0).normal(0, .1, SR)); fall = lambda v, *b: _band_db(sweep(ns, v), *b) + 20 * math.log10(_rms(sweep(ns, v)) / _rms(ns)) - _band_db(ns, *b); lo, hi = fall(-.6, 3000, 20000), fall(.5, 30, 120); assert lo < -20 and hi < -20; say(f"sweep: centre is bit exact, at -.6 the top falls {lo:.0f} dB, at +.5 the bottom {hi:.0f} dB")
    y, t = echo_join(x, None, 124, cut=4 * 60 / 124 + 3.5 * 60 / 124, beats=1); one = 60 / 124; wet = y[n_(t) + n_(.02):]; lag = _period(wet[:n_(4)], .2, .6); assert abs(lag - .75 * one) < .006 and abs(t - 7.5 * one) < 1e-3, (lag, .75 * one); lows = _band_db(wet, 0, 120); b2 = saw("E4", 4); y2, t = echo_join(x, b2, 124); _good(y2); d = _rms(y2[n_(t) + 100:][:n_(1)] - b2[100:][:n_(1)]); tail = _rms(y2[-n_(.2):] - b2[-n_(.2):]) if len(y2) == n_(t) + len(b2) else 0; assert t == len(x) / SR and d > .004 and lows < -20, (t, d, lows); say(f"echo_join: echoes every {1000 * lag:.0f} ms ({750 * one:.0f} asked), {lows:.0f} dB under 120 Hz, song b starts at {t:.3f} s")
    A, B = half(x + .8 * saw("A1", T)), half(x * .5 + .8 * saw("D2", T)); y = _good(double_drop(A, B, 124, swap=8), len(A)); lv = lambda f, a, b: _band_db(part(y, a, b), f - 2.5, f + 2.5); s8 = 8 * one; q = (lv(55, .2, s8 - .2) - lv(73.4, .2, s8 - .2), lv(55, s8 + .2, 2 * s8 - .2) - lv(73.4, s8 + .2, 2 * s8 - .2)); assert q[0] > 15 and q[1] < -15, q; assert _rms(double_drop(A, B, 124, carve=0) - (A + B)) > 0; say(f"double_drop: bass note of a over that of b {q[0]:+.0f} dB in the first 8 beats, {q[1]:+.0f} dB in the next")
    s1, s2 = half(mix, .4), half(saw("C4", 9) + .4 * _in(beat(120, 5)[0][:n_(9)]), .4); path = [(0, 0), (1.5, 0), (2.5, .5, "smooth"), (3.5, .5), (4.2, 1, "smooth")]; y = _good(radio_dial([s1, (s2, .5)], path), n_(9.5)); assert np.array_equal(y[n_(5.41):], np.concatenate([np.zeros((n_(.5), 2), F32), s2])[n_(5.41):]) and same(lambda: radio_dial([s1, s2], path, land=False, seed=5))
    hiss = part(y, 2.7, 3.4); like = lambda v, w: abs(float(np.corrcoef(v.mean(1), F.eq(w, ("hp", 180, 18), ("lp", 4500, 18)).mean(1))[0, 1])); tuned = max(like(part(y, .3, 1.4), s1[n_(.3) + d:n_(1.4) + d]) for d in range(-12, 13, 3)); assert tuned > .6 and _rms(hiss) > .01 and _band_db(hiss, 9000, 24000) < -18 and like(hiss, part(s1, 2.7, 3.4)) < .1, (tuned, _rms(hiss), _band_db(hiss, 9000, 24000)); say(f"radio_dial: in tune {tuned:.2f} like the song, between stations {like(hiss, part(s1, 2.7, 3.4)):.2f}, static ends {_band_db(hiss, 9000, 24000):.0f} dB above 9 kHz; after landing song b is bit exact")

    # stunts
    build = half(saw("A3", 4)); dr = beat(124, 2)[0]
    for kind in ("silence", "stop", "stutter", "thin"):
        y, t = false_drop(build, dr, 124, kind); _good(y, len(build) + n_(1.5 * one) + len(dr)); i = n_(t); assert np.array_equal(y[i:], dr) if kind != "thin" else np.abs(y[i + 600:] - dr[600:]).max() < 1e-6; assert np.abs(y[i - n_(.48 * one):i]).max() < 1e-3 and np.abs(y[len(build) - n_(.45 * one):len(build)]).max() < 1e-6; loud = _rms(y[len(build):len(build) + n_(one)]); assert (loud < 1e-6) == (kind == "silence")
    y, t = false_drop(build, dr, 124, "silence", word=tone("E5", .4)); assert _rms(y[n_(t) - n_(.2):n_(t) - 50]) > .1; h = [q - 4 for q in onsets(false_drop(build, dr, 124, "stutter")[0]) if 3.99 < q < 4 + one]; assert len(h) == 3 and max(abs(np.array(h) - np.array([0, 3, 6]) / 8 * one)) < .004, h; say("false_drop: four kinds, real drop bit exact at the returned second, stutter hits 3+3+2")
    s = tone("A3", 5); y = platter(s, 1.0); e = 20 * math.log10(_rms((y - sg.sosfilt(_RUMBLE, s, axis=0))[2000:-2000]) / _rms(s)); s = saw("A3", 5); lvl = [_rms(platter(s, v, length=1)[n_(.2):n_(.8)]) for v in (.12, 1, 3)]; c = 1200 * math.log2(_fpk(platter(s, .5, length=2), 60, 160, .3, 1.7) / float(K.hz(45))); assert e < -100 and lvl[0] < .5 * lvl[1] and abs(c) < 4, (e, lvl, c); b = [_band_db(platter(s, v, length=1), 1500, 20000) for v in (.5, 1, 2)]; assert b[0] < b[1] < b[2]; _good(platter(s, [(0, 1), (1, 1), (1.6, 0, "out")], dust=.5)); say(f"platter: speed 1 nulls to {e:.0f} dB, half speed is an octave down ({c:+.1f} cents), a slow hand {20 * math.log10(lvl[0] / lvl[1]):.0f} dB, brightness {b[0]:.0f} / {b[1]:.0f} / {b[2]:.0f} dB at .5 / 1 / 2")
    y = _good(rewind(mix, 3.0), n_(3)); v = np.concatenate([np.zeros((n_(1), 2), F32), _in(np.sin(2 * PI * 200 * np.arange(20 * SR) / SR) * .4)]); f = [_fpk(rewind(v, 3.9, dust=0), 80, 3000, a, a + .06) for a in (.44, .87)]; assert f[0] > 1.4 * f[1] and same(lambda: rewind(mix, 3.0)); say(f"rewind: a 200 Hz tone runs at {f[0]:.0f} Hz in a pull and {f[1]:.0f} Hz between two")
    pad, pad2 = half(D.kit("chip").hit("snare", .9)), saw("A3", .5); pat = "X..xx.1."; y = _good(sampler_spam([pad, pad2], 120, pat, vel=0), n_(1)); e = off(y, [i * .125 for i, c in enumerate(pat) if c != "."]); assert e < 6; y = sampler_spam(pad2, 120, "x...", pitches=(0, 3, 7), steps=12, vel=0); c = [_cents(y, 57 + p, i * .5 + .03, i * .5 + .4) for i, p in enumerate((0, 3, 7))]; assert max(map(abs, c)) < 6; y = sampler_spam(pad2, 120, "x...", steps=4, starts=[.2]); _good(y); assert same(lambda: sampler_spam([pad, pad2], 120, pat, seed=3)); say(f"sampler_spam: hits {e:.2f} ms off the grid, walked pitches within {max(map(abs, c)):.1f} cents")
    say("DECKS OK")
if __name__ == "__main__": _selftest()
