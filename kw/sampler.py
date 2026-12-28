"""kw.sampler: a compact SFZ / multisample player that puts every note on core.hz(). Songs normally use kw.keys, which sits on top of this.

QUICK USE
  from kw.sampler import Bank
  bank = Bank.sfz("instruments/keys/upright/UprightPianoKW-20220221.sfz")
  audio = bank.render(notes, length_s=12.0, seed=3, rel=0.25)          # (n,2) float32 at 48 kHz, t=0 at sample 0

Bank.sfz(path, gain=0.0, fix_pitch=True, octave=0, velmap=None)
  Reads SFZ v1 plus the common v2/ARIA opcodes: <control> default_path note_offset octave_offset, #include, #define,
  <global>/<master>/<group>/<region> inheritance, sample lokey hikey key pitch_keycenter tune transpose volume lovel hivel
  lorand hirand seq_position seq_length trigger offset end loop_mode loop_start loop_end. A missing .wav is looked up as .flac.
  Not read: filters, LFOs, CC modulation, keyswitches, choke groups (use the render() parameters instead).
Bank.files(glob, pattern, layers, gain=0.0, octave=0, ring=False, velmap=None, hush=0)
  Builds a bank from file names. pattern = regex with named groups: note (e.g. 'C#4'), and optionally layer, rr.
  layers = layer names from soft to loud, e.g. ['soft', 'med', 'loud']. hush=N: keep only N partials after the attack (hiss).
    Bank.files("instruments/mallets/Marimba/*.flac", r"_(?P<note>[A-G]#?\\d)_(?P<layer>loud|med|soft)", ["soft","med","loud"])

On first use every sample is measured once (onset, true pitch, loudness) and the result is kept in instruments/_cal/*.json, so:
  - every note lands on hz(pitch) within about 3 cents, whatever the library was tuned to;
  - level is even from key to key, and the level of a note comes from its velocity (the `dyn` curve), not from how loud the
    library's author happened to record a layer. The layer only decides the TIMBRE.

render(notes, length_s, seed=0, rel=0.12, ...)   -> (n,2) float32
  rel       release time constant in s after note-off (highs die twice as fast as lows). ring=True ignores note-off.
  dyn       dB between v=0.1 and v=1.0 (default 24). velmap: function v -> v applied before choosing a layer.
  pedal     [(down_s, up_s), ...] sustain pedal: note-offs inside a span wait for its end.
  bright    dB of extra treble tilt on every note (-24..+9), hinged at shelf_hz (default 2.2 x the note's pitch).
  bark      0..1 second harmonic added inside each note (a pickup's own growl: grows with velocity, never muddies chords).
  vtilt     dB of tilt from the softest to the hardest blow; touch = dB of tilt across one velocity layer (default 4).
  attack    fade-in in s (default 0.0007). start = seconds of the sample to skip (0.01 softens a hammer).
  decay     None, or a time constant in s that shortens every note (palm mute, damper on the string).
  spread    0..1 stereo width of a mono bank by key (0 = centre); width scales the side signal of a stereo bank.
  rr        'auto' uses the library's round robins, or a neighbouring sample when a key repeats and there are none; 'off'.
  relnoise  level (0..1) of the library's own release samples, when it has them.
  choke     s: a repeated key fades its previous voice with this time constant (default 0.03; None lets them overlap).
  comb      s, or function(note)->s: adds a copy delayed by that time (second pickup). combmix -1..1.
  human     0..1.5 scales the per-note micro variation (level +-0.8 dB, tilt +-1 dB, pitch +-1.5 cents, start point).
  Note.art keys honoured: vib, vib_rate, vib_delay, bend, slide_from, scoop, fall, glide, pluck (semitones sharp at the attack), pan, plus per-note overrides
  'rel', 'decay', 'bright', 'gain' (dB), 'start' (s), 'ring' (bool), 'layer' (0..1 forces the timbre layer).

HELPERS
  pitch_curve(note, prev=None, n=...)  the frequency-ratio curve used for vib/bend/slides (control rate SR/64)
  sinc_read(x, pos)                    32-point windowed-sinc read of x at fractional positions (used for Doppler, chorus)
  tail(notes, extra=2.0)               length_s that lets the last note ring: max(t+d)+extra

LIMITS
  Nearest-sample repitch: a key far from its sample (vibraphone: up to 3 semitones) shifts the body resonance a little.
  One layer per note, never a crossfade (crossfaded piano layers phase). Slides over more than about 5 semitones sound like tape.
  Tails past length_s are cut with a 15 ms fade: pass tail(notes) when the end matters.
"""
from __future__ import annotations
import os
os.environ.setdefault("NUMBA_NUM_THREADS", "3")
import re, glob as _glob, json, math, hashlib
from dataclasses import dataclass
import numpy as np, soundfile as sf
from numba import njit
from .core import SR, HOME, missing, _rel, Note, hz, midi, n_

CTL = 64                                   # pitch-curve step in samples
_NT, _NP = 32, 512                         # sinc taps, phases
_CUTS = np.array([1.0, .92, .84, .77, .70, .63, .56, .5, .42, .33, .25])

def _tables():
    h = _NT // 2; w = np.kaiser(4097, 8.0); g = np.linspace(-1, 1, 4097); x = np.arange(_NT)[None, :] - (h - 1) - np.arange(_NP + 1)[:, None] / _NP
    wi = np.interp(x / h, g, w, 0, 0); r = np.stack([c * .955 * np.sinc(c * .955 * x) * wi for c in _CUTS]); return (r / r.sum(2, keepdims=True)).astype(np.float32)
_TAB = _tables()

@njit(cache=True, fastmath=True)
def _interp(x, pos, tab, ch):
    i = int(math.floor(pos)); f = (pos - i) * _NP; k = int(f); g = np.float32(f - k); h = _NT // 2; s = np.float32(0.0); n = x.shape[0]; b = i - h + 1
    if b >= 0 and b + _NT <= n:
        for j in range(_NT): s += x[b + j, ch] * (tab[k, j] + g * (tab[k + 1, j] - tab[k, j]))
    else:
        for j in range(_NT):
            q = b + j
            if 0 <= q < n: s += x[q, ch] * (tab[k, j] + g * (tab[k + 1, j] - tab[k, j]))
    return s

@njit(cache=True, fastmath=True)
def _interp2(x, pos, tab):
    """both channels at once: the table row is worked out only once."""
    i = int(math.floor(pos)); f = (pos - i) * _NP; k = int(f); g = np.float32(f - k); s = np.float32(0.0); z = np.float32(0.0); b = i - _NT // 2 + 1
    if b < 0 or b + _NT > x.shape[0]: return _interp(x, pos, tab, 0), _interp(x, pos, tab, 1)
    for j in range(_NT): c = tab[k, j] + g * (tab[k + 1, j] - tab[k, j]); s += x[b + j, 0] * c; z += x[b + j, 1] * c
    return s, z

@njit(cache=True, fastmath=True)
def _voice(out, i0, frac, x, p0, rate, curve, tabs, cuts, nhold, natt, rtau, dtau, gl, gr, width, shelf, lpa, ls, le, end, comb, cmix, bark):
    """one sampler voice, added into out. rate = source samples per output sample; curve = multipliers every CTL samples (or empty)."""
    nout = out.shape[0]; stereo = x.shape[1] > 1; pos = p0 + (1 - frac) * rate if frac > 0 else p0
    l0 = 0.0; l1 = 0.0; nc = curve.shape[0]; rel = 1.0; relh = 1.0; dec = 1.0
    kr = math.exp(-1.0 / max(1.0, rtau)); krh = math.exp(-1.0 / max(1.0, rtau * .45)); kd = math.exp(-1.0 / dtau) if dtau > 0 else 1.0
    ci = 0
    for n in range(nout - i0):
        r = rate
        if nc > 0:
            q = n / CTL; k = int(q)
            r = rate * (curve[k] + (q - k) * (curve[k + 1] - curve[k]) if k + 1 < nc else curve[nc - 1])
        if n % CTL == 0:
            ci = 0
            while ci < cuts.shape[0] - 1 and cuts[ci] * r > 1.0: ci += 1
        if ls >= 0 and pos >= le: pos -= (le - ls)
        if pos >= end: break
        if stereo: a, b = _interp2(x, pos, tabs[ci])
        else: a = _interp(x, pos, tabs[ci], 0); b = a
        if cmix != 0.0 and pos - comb >= 0:
            a += cmix * _interp(x, pos - comb, tabs[ci], 0)
            b = (b + cmix * _interp(x, pos - comb, tabs[ci], 1)) if stereo else a
        if bark != 0.0: a += bark * a * a; b += bark * b * b
        if stereo and width != 1.0:
            m = .5 * (a + b); s = .5 * (a - b) * width; a = m + s; b = m - s
        e = 1.0
        if n < natt: e = .5 - .5 * math.cos(math.pi * (n + .5) / natt)
        if n >= nhold: rel *= kr; relh *= krh
        dec *= kd; e *= dec
        if rel * dec < 2e-4: break
        rem = (end - pos) / r
        if ls < 0 and rem < 240: e *= rem / 240
        l0 += lpa * (a - l0); l1 += lpa * (b - l1)
        out[i0 + n, 0] += gl * e * (l0 * rel + shelf * (a - l0) * relh)
        out[i0 + n, 1] += gr * e * (l1 * rel + shelf * (b - l1) * relh)
        pos += r

@njit(cache=True, fastmath=True)
def _sinc_read(x, pos, tab, out):
    for i in range(pos.shape[0]):
        for c in range(x.shape[1]): out[i, c] = _interp(x, pos[i], tab, c)

def sinc_read(x, pos):
    x = np.asarray(x, np.float32); m = x.ndim == 1
    if m: x = x[:, None]
    o = np.zeros((len(pos), x.shape[1]), np.float32); _sinc_read(np.ascontiguousarray(x), np.asarray(pos, float), _TAB[0], o)
    return o[:, 0] if m else o

def tail(notes, extra=2.0): return max((n.t + n.d for n in notes), default=0.0) + extra

def pitch_curve(note, prev=None, dur=None, rng=None):
    """ratio multipliers at SR/CTL for one note, or an empty array when it has no pitch gestures. prev = previous pitch (for glide)."""
    a = note.art or {}
    if not any(a.get(k) for k in ("vib", "bend", "slide_from", "scoop", "fall", "glide", "pluck")): return np.zeros(0)
    n = int((dur or note.d + .5) * SR / CTL) + 2; t = np.arange(n) * CTL / SR; s = np.zeros(n)
    if a.get("slide_from"): k = a.get("slide_time", min(.09, note.d * .5)); s += float(a["slide_from"]) * (.5 + .5 * np.cos(np.pi * np.clip(t / k, 0, 1)))
    if a.get("scoop"): s -= abs(float(a["scoop"])) * np.exp(-t / .045)
    if a.get("pluck"): s += float(a["pluck"]) * np.exp(-t / .055)
    if a.get("glide") and prev is not None: s += (prev - note.p) * np.exp(-t / (max(.004, float(a["glide"])) / 3))
    if a.get("bend"):
        b = sorted(a["bend"]); s += np.interp(t / max(.01, note.d), [x[0] for x in b], [x[1] for x in b])
    if a.get("vib"):
        dl = a.get("vib_delay", min(.18, note.d * .3)); r = a.get("vib_rate", 5.4); w = np.clip((t - dl) / .25, 0, 1)
        s += float(a["vib"]) * w * np.sin(2 * np.pi * r * np.maximum(t - dl, 0) * (1 + .04 * np.sin(1.7 * t)))
    if a.get("fall"): f0 = note.d * .55; s -= abs(float(a["fall"])) * np.clip((t - f0) / max(.05, note.d * .45), 0, 1) ** 1.7
    return 2.0 ** (s / 12)

# ------------------------------------------------------------------ files, measurement
_N = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
def note_number(s):
    """'C#4' / 'gb3' / '60' -> midi number (C4 = 60)."""
    s = str(s).strip()
    if re.fullmatch(r"-?\d+", s): return int(s)
    m = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d+)", s); return _N[m[1].lower()] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * (int(m[3]) + 1)

_POOL = {}
def load_raw(path):
    """(n, 1 or 2) float32 at the file's own rate, and the rate. Kept in memory."""
    if path not in _POOL:
        x, r = sf.read(path, dtype="float32", always_2d=True)
        if x.shape[1] == 2 and np.abs(x[:, 0] - x[:, 1]).max() < 1e-5: x = x[:, :1]
        _POOL[path] = (np.ascontiguousarray(x[:, :2]), r)
    return _POOL[path]

def _loud(m, r):
    """level in dB of the first 0.4 s after the onset, treble-weighted a little like the ear."""
    from scipy.signal import lfilter
    w = m[:int(.4 * r)]
    if len(w) < 64: return -90.0
    b = 1 - math.exp(-2 * math.pi * 60 / r); hp = w - lfilter([b], [1, b - 1], w); c = 1 - math.exp(-2 * math.pi * 1500 / r); hp = hp + .55 * (hp - lfilter([c], [1, c - 1], hp))
    return 10 * math.log10(float(np.sum(hp ** 2)) / (.4 * r) + 1e-12)

_EXT = {}
def load_ext(path, f0, on, secs=9.0, hush=0):
    """load_raw, but a recording that stops while still sounding is continued: the last periods repeat, decaying at the rate measured."""
    if path in _EXT: return _EXT[path]
    x, r = load_raw(path)
    if hush:                                            # recording hiss: after the attack only `hush` partials are kept
        from scipy.signal import butter, sosfiltfilt
        w = np.exp(-np.maximum(0, np.arange(len(x)) - on - .03 * r) / (.10 * r))[:, None]; x = np.ascontiguousarray((x * w + sosfiltfilt(butter(2, min(.4 * r, max(2200, hush * f0)), "low", fs=r, output="sos"), x, axis=0) * (1 - w)).astype(np.float32))
    m = x.mean(1); h = max(64, r // 100); n = (len(m) - on) // h
    if n < 12 or len(m) > secs * r: _EXT[path] = (x, r); return x, r
    e = 20 * np.log10(np.sqrt(np.mean(m[on:on + n * h].reshape(n, h) ** 2, 1)) + 1e-9); q = e[-max(8, int(n * .5)):]; sl = min(-3.0, float(np.polyfit(np.arange(len(q)) * h / r, q, 1)[0]))
    if e[-3:].mean() < e.max() - 58 or e[-1] < e[-4] - 6: _EXT[path] = (x, r); return x, r
    P = r / f0; ks = np.arange(max(2, int(.05 * r / P)), max(4, int(min(.35 * r, .45 * n * h) / P))); k = ks[np.argmin(np.abs(ks * P - np.round(ks * P)) + .02 * (ks[-1] - ks) / len(ks))]; L = int(round(k * P)); N = len(x); C = min(L // 2, int(.03 * r)); g = 10 ** (sl * L / r / 20)
    c = max(range(L - 2, L + 3), key=lambda l: float(np.dot(m[N - C:], m[N - C - l:N - l]))); L = c; T = min(int(secs * r), N + int(-(62 + e[-3:].mean() - e.max()) / sl * r)); y = np.zeros((max(T, N + 1), x.shape[1]), np.float32); y[:N] = x
    w = (.5 - .5 * np.cos(np.pi * (np.arange(C) + .5) / C))[:, None]; y[N - C:N] = (1 - w) * x[N - C:] + w * g * x[N - C - L:N - L]; i = N
    while i < len(y): j = min(len(y), i + L); y[i:j] = g * y[i - L:j - L]; i = j
    _EXT[path] = (np.ascontiguousarray(y), r); return _EXT[path]

def _f0(m, r, nominal, mode):
    """true pitch in Hz near a nominal pitch. mode 'harm' = strings, reeds, tines; 'bar' = fundamental only."""
    f = 440.0 * 2 ** ((nominal - 69) / 12); a = int(.06 * r); n = int(min(len(m) - a, max(.25 * r, min(1.4 * r, 90 / f * r))))
    if n < 2048: a, n = 0, len(m)
    w = m[a:a + n] * np.hanning(n); N = 1 << int(np.ceil(np.log2(n)) + 2); S = np.abs(np.fft.rfft(w, N)); df = r / N; est, wt = [], []
    for k in ([1] if mode == "bar" else (range(1, 5) if nominal > 45 else range(1, 7))):
        lo, hi = int(f * k * 2 ** (-.9 / 12) / df), int(f * k * 2 ** (.9 / 12) / df) + 1
        if hi >= len(S) - 2: break
        i = lo + int(np.argmax(S[lo:hi]))
        if i in (lo, hi - 1): continue
        y0, y1, y2 = np.log(S[i - 1:i + 2] + 1e-12); i += .5 * (y0 - y2) / (y0 - 2 * y1 + y2)
        est.append(i * df / k); wt.append(S[int(i)] * (1 if mode == "bar" else (1.6 if k == 1 and nominal > 40 else 1)))
    if not est: return f, 0.0
    est, wt = np.array(est), np.array(wt); o = np.argsort(est); c = np.cumsum(wt[o]) / wt.sum()
    v = est[o][np.searchsorted(c, .5)]; near = np.abs(1200 * np.log2(est / v)) < 9
    return float((est[near] * wt[near]).sum() / wt[near].sum()), float(wt.max() / (S.max() + 1e-12))

def measure(path, nominal, mode="harm"):
    x, r = load_raw(path); m = x.mean(1) if x.shape[1] > 1 else x[:, 0]
    if x.shape[1] > 1 and np.sqrt(np.mean(m ** 2)) < .3 * np.sqrt(np.mean(x ** 2)): m = x[:, 0]
    pk = np.abs(m).max() + 1e-9; h = max(1, r // 2000); e = np.abs(m[:len(m) // h * h]).reshape(-1, h).max(1)
    on = int(np.argmax(e > pk * .03)) * h; on = max(0, on - int(.0012 * r)); f, q = _f0(m[on:], r, nominal, mode)
    thr = np.nonzero(e > pk * 1e-4)[0]
    return dict(on=on, f0=f, q=round(q, 3), loud=10 * math.log10(np.mean([10 ** (_loud(x[on:, c], r) / 10) for c in range(x.shape[1])])), peak=float(pk), end=int(min(len(m), (thr[-1] + 2) * h)) if len(thr) else len(m), sr=r)

@dataclass
class Region:
    path: str; key: float; lo: float = 0; hi: float = 127; vlo: float = 0; vhi: float = 1; rr: int = 0; vol: float = 0.0; tune: float = 0.0
    start: int = -1; end: int = -1; ls: int = -1; le: int = -1; trig: str = "attack"; cal: dict = None; layer: int = 0; trim: float = 0.0

def parse_sfz(path):
    """-> list of opcode dicts, one per <region>, inheritance applied; '_dir' is the folder sample paths are relative to."""
    path = path if os.path.isabs(path) else os.path.join(HOME, path)
    if not os.path.exists(path): raise missing(os.path.basename(path))
    base = os.path.dirname(path); defs = {}
    def text(p, depth=0):
        t = open(p, encoding="utf-8", errors="replace").read(); t = re.sub(r"/\*.*?\*/", " ", t, flags=re.S); out = []
        for ln in t.splitlines():
            ln = re.sub(r"//.*", "", ln)
            m = re.match(r"\s*#define\s+(\$\w+)\s+(\S+)", ln)
            if m: defs[m[1]] = m[2]; continue
            for k in sorted(defs, key=len, reverse=True): ln = ln.replace(k, defs[k])
            m = re.match(r'(.*?)#include\s+"([^"]+)"(.*)', ln)
            if m and depth < 8: out += [m[1], text(os.path.join(base, m[2].replace("\\", "/")), depth + 1), m[3]]
            else: out.append(ln)
        return "\n".join(out)
    ctl, lev, regs = {}, {"global": {}, "master": {}, "group": {}}, []
    for m in re.finditer(r"<(\w+)>([^<]*)", text(path)):
        h, ops = m[1], {k: v.strip() for k, v in re.findall(r"([\w$]+)=(.*?)(?=\s+[\w$]+=|\s*$|\s*\n)", m[2], flags=re.M)}
        if h == "control": ctl.update(ops)
        elif h == "global": lev = {"global": ops, "master": {}, "group": {}}
        elif h == "master": lev["master"] = ops; lev["group"] = {}
        elif h == "group": lev["group"] = ops
        elif h == "region":
            d = {**lev["global"], **lev["master"], **lev["group"], **ops}
            if "sample" in d: d["_dir"] = base; d["_pre"] = ctl.get("default_path", ""); d["_off"] = int(ctl.get("note_offset", 0)) + 12 * int(ctl.get("octave_offset", 0)); regs.append(d)
    return regs

def _find(p):
    if os.path.exists(p): return p
    q = os.path.splitext(p)[0] + ".flac"
    if os.path.exists(q): return q
    alt = os.path.normpath(os.path.join(os.path.dirname(p), "..", "..", os.path.basename(q))); return alt if os.path.exists(alt) else None      # normpath: Linux won't walk through a folder that isn't there

class Bank:
    def __init__(s, regions, name="bank", gain=0.0, mode="harm", fix_pitch=True, ring=False, velmap=None, hush=0):
        s.hush = hush; s.name, s.gain, s.ring, s.velmap = name, gain, ring, velmap; s.rel = [r for r in regions if r.trig == "release"]
        s.reg = [r for r in regions if r.trig == "attack"]
        if not s.reg: raise ValueError(f"no regions in {name}")
        key = hashlib.sha1((mode + "|v7|" + "|".join(f"{_rel(r.path, HOME)}:{r.key}" for r in regions)).encode()).hexdigest()[:12]
        f = os.path.join(HOME, "instruments", "_cal", f"{re.sub('[^a-zA-Z0-9]', '_', name)}_{key}.json")
        cal = json.load(open(f)) if os.path.exists(f) else None
        if cal is None or len(cal) != len(regions):
            cal = [measure(r.path, r.key, mode) for r in regions]; os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(cal, open(f, "w"))
        for r, c in zip(regions, cal):
            r.cal = c; c["key"] = 69 + 12 * math.log2(c["f0"] / 440.0)
            if not fix_pitch or c["q"] < .02: c["key"] = r.key - r.tune / 100
        vs = sorted({(r.vlo, r.vhi) for r in s.reg}, key=lambda a: (a[0] + a[1])); s.layers = []
        for v in vs:                                   # merge velocity spans that overlap most of the way into one layer
            c = (v[0] + v[1]) / 2
            if s.layers and c - s.layers[-1][-1] < .04: s.layers[-1].append(c)
            else: s.layers.append([c])
        cs = [float(np.mean(l)) for l in s.layers]; s.vc = cs
        for r in s.reg: r.layer = int(np.argmin([abs((r.vlo + r.vhi) / 2 - c) for c in cs]))
        s.balance()

    def balance(s, smooth=2):
        """level each sample against a smooth curve over the keyboard, per layer; the loudest layer's curve gives the key balance."""
        s.tilt = np.poly1d([0.0]); L = max(range(len(s.vc)), key=lambda l: s.vc[l]); fits = {}
        for l in range(len(s.vc)):
            rs = [r for r in s.reg if r.layer == l]; k = np.array([r.key for r in rs], float); y = np.array([r.cal["loud"] for r in rs])
            deg = min(smooth, max(0, len(set(k)) - 2)); fits[l] = np.poly1d(np.polyfit((k - 60) / 24, y, deg))
            for r, a, b in zip(rs, k, y): r.trim = float(np.clip(-b, -60, 90))
        top = fits[L]; ref = top(0.0); lo, hi = min(r.key for r in s.reg), max(r.key for r in s.reg)
        s.tiltf = lambda k: float(np.clip(.7 * (top((min(max(k, lo), hi) - 60) / 24) - ref), -6, 3))

    @classmethod
    def sfz(cls, path, gain=0.0, octave=0, mode="harm", **kw):
        out = []
        for d in parse_sfz(path):
            p = _find(os.path.join(d["_dir"], (d["_pre"] + d["sample"]).replace("\\", "/")))
            if p is None: continue
            o = d["_off"]; nn = lambda k, df: note_number(d[k]) + o if k in d else df
            key = nn("key", None); kc = nn("pitch_keycenter", key if key is not None else 60)
            lo, hi = nn("lokey", key if key is not None else 0), nn("hikey", key if key is not None else 127)
            rr = int(d.get("seq_position", 1)) - 1
            if "lorand" in d: rr = int(round(float(d["lorand"]) * 24))
            r = Region(os.path.normpath(p), kc + 12 * octave - float(d.get("transpose", 0)), lo, hi, (float(d.get("lovel", 1)) - 1) / 126, float(d.get("hivel", 127)) / 127, rr,
                       float(d.get("volume", 0)), float(d.get("tune", 0)), trig="release" if d.get("trigger", "attack").startswith("release") else "attack")
            if "offset" in d: r.start = int(d["offset"])
            if d.get("loop_mode") in ("loop_continuous", "loop_sustain") and "loop_start" in d: r.ls, r.le = int(d["loop_start"]), int(d["loop_end"]) + 1
            out.append(r)
        return cls(out, os.path.splitext(os.path.basename(path))[0], gain, mode, **kw)

    @classmethod
    def files(cls, pattern_glob, regex, layers=("",), gain=0.0, octave=0, mode="harm", name=None, trig=None, **kw):
        g = pattern_glob if os.path.isabs(pattern_glob) else os.path.join(HOME, pattern_glob); out = []; nl = len(layers)
        for f in sorted(_glob.glob(g)):
            m = re.search(regex, os.path.basename(f))
            if not m: continue
            q = m.groupdict(); l = list(layers).index(q["layer"]) if q.get("layer") is not None and q["layer"] in layers else (0 if nl == 1 or q.get("layer") else 0)
            if "layer" in q and q["layer"] is not None and q["layer"] not in layers: continue
            k = note_number(q["note"]) + 12 * octave
            out.append(Region(f, k, k, k, l / nl, (l + 1) / nl, int(q["rr"]) if q.get("rr") else 0, trig="attack"))
        if not out: raise missing(_rel(os.path.dirname(g), os.path.join(HOME, "instruments")).replace(os.sep, "/"))
        return cls(out, name or re.sub(r"\W+", "_", _rel(os.path.dirname(g), HOME)), gain, mode, **kw)

    def pick(s, p440, layer, count, rng, rr="auto"):
        """region for a pitch (midi, A=440 scale) in a layer. count = how many times this key has just been repeated."""
        c = [r for r in s.reg if r.layer == layer]; d = np.array([abs(r.cal["key"] - p440) for r in c]); m = d.min()
        near = [r for r, e in zip(c, d) if e < m + .6]
        if len(near) > 1 and rr != "off":
            near.sort(key=lambda r: (r.rr, r.path)); return near[(count + int(rng.integers(0, 2) if len(near) > 3 else 0)) % len(near)]
        if rr == "auto" and count % 2 == 1:
            alt = sorted(((e, i) for i, e in enumerate(d) if e >= m + .6))
            if alt and alt[0][0] < 2.6: return c[alt[0][1]]
        return near[0]

    def render(s, notes, length_s, seed=0, rel=.12, dyn=24.0, pedal=None, bright=0.0, touch=4.0, attack=.0007, start=0.0, decay=None, spread=0.0, width=1.0,
               rr="auto", relnoise=0.0, choke=.03, comb=None, combmix=0.0, human=1.0, ring=None, velmap=None, shelf_hz=None, vtilt=0.0, bark=0.0, gain=0.0, tune=None):
        n = n_(length_s); out = np.zeros((n + 8, 2), np.float32); rng = np.random.default_rng(seed); ring = s.ring if ring is None else ring
        notes = sorted(notes, key=lambda q: (q.t, q.p)); last, cnt, prev, vm = {}, {}, None, velmap or s.velmap
        for q in notes: last.setdefault(round(q.p, 1), []).append(q.t)
        for q in notes:
            if q.t >= length_s or q.v <= 0: continue
            a = q.art or {}; v = float(np.clip(q.v, .02, 1.0)); k = round(q.p, 1); vv = float(np.clip(vm(v) if vm else v, 0, 1)); j = rng.normal(0, 1, 4) * human
            f = float(hz(q.p)); p440 = 69 + 12 * math.log2(f / 440.0)
            lay = int(np.argmin([abs(c - a.get("layer", vv)) for c in s.vc])); t0, c0 = cnt.get(k, (-9, -1)); c0 = c0 + 1 if q.t - t0 < 1.5 else int(rng.integers(0, 4)) * 2; cnt[k] = (q.t, c0)
            r = s.pick(p440, lay, c0, rng, rr); c = r.cal; x, sr = load_ext(r.path, c["f0"], c["on"], hush=s.hush) if r.ls < 0 else load_raw(r.path)
            half = .5 * (1.0 / len(s.vc)); u = float(np.clip((vv - s.vc[lay]) / max(.05, half), -1, 1)) if len(s.vc) > 1 else float(np.clip((vv - .62) / .38, -1.6, 1))
            tl = bright + a.get("bright", 0.0) + vtilt * (v - .62) + touch * u * (1 if len(s.vc) > 1 else 1.8) + j[0] * 1.0
            lev = s.gain + gain + a.get("gain", 0.0) + r.trim + s.tiltf(p440) - 18 + dyn * (math.log10(max(v, .02)) if v > .1 else -1 + (v - .1) * 4.34) + j[1] * .8
            g = 10 ** (lev / 20); t1 = q.t + q.d; rg = a.get("ring", ring)
            for dn, up in (pedal or []):
                if dn <= t1 < up and q.t < up: t1 = max(t1, up)
            rt = a.get("rel", rel); nh = 10 ** 9 if rg else n_(t1 - q.t)
            if choke is not None:                       # same key struck again: the old string/tine is stopped by the new blow
                nx = [w for w in last[k] if w > q.t + 1e-4]
                if nx and n_(nx[0] - q.t) < nh: nh, rt = n_(nx[0] - q.t) + 24, min(choke, 9)
            rate = f / c["f0"] * c["sr"] / SR * 2 ** (j[2] * 1.5 / 1200) if c["q"] >= .02 else 2 ** ((p440 - c["key"]) / 12) * c["sr"] / SR
            if tune: rate *= 2 ** (tune / 1200)
            pan = float(np.clip(a.get("pan", 0.0) + spread * (q.p - 62) / 30, -1, 1)); gl, gr = math.cos((pan + 1) * math.pi / 4) * 1.41421, math.sin((pan + 1) * math.pi / 4) * 1.41421
            crv = pitch_curve(q, prev, dur=min(length_s - q.t, (t1 - q.t) + rt * 7 + .05)); prev = q.p
            pos = float((r.start if r.start >= 0 else c["on"]) + (start + a.get("start", 0.0) + abs(j[3]) * .0004) * sr); i = q.t * SR; i0 = int(math.floor(i)); fr = i - i0; dc = a.get("decay", decay)
            cm = comb(q) if callable(comb) else (comb or 0.0)
            _voice(out, i0, fr, x, pos, rate, crv, _TAB, _CUTS, nh, max(2, attack * SR), max(1.0, rt * SR), dc * SR if dc else 0.0, g * gl, g * gr, width, 10 ** (float(np.clip(tl, -30, 12)) / 20),
                   1 - math.exp(-2 * math.pi * (shelf_hz or min(5000, max(450, 2.2 * f))) / SR), r.ls, r.le, float(len(x) - 1) if r.ls < 0 else 1e12, cm * sr, combmix if cm else 0.0, bark * 10 ** (-c["loud"] / 20) * (.4 + .9 * v))
            if relnoise > 0 and s.rel and not rg and t1 < length_s:
                z = min(s.rel, key=lambda w: abs(w.cal["key"] - p440)); y, sy = load_raw(z.path); gz = relnoise * 10 ** ((s.gain + gain - 18 - 14) / 20) * (.35 + .65 * v) * math.exp(-(t1 - q.t) / 4) / max(1e-4, 10 ** (z.cal["loud"] / 20))
                rz = 2 ** ((p440 - z.key) / 12) * sy / SR if abs(p440 - z.key) < 5 else sy / SR
                _voice(out, n_(t1), 0.0, y, float(z.cal["on"]), rz, np.zeros(0), _TAB, _CUTS, 10 ** 9, 24, 1.0, 0.0, gz * gl, gz * gr, width, 1.0, .2, -1, -1, float(len(y) - 1), 0.0, 0.0, 0.0)
        out = out[:n]; k = min(n, n_(.015))
        if k: out[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
        return out

if __name__ == "__main__":
    import time
    t = time.time(); b = Bank.sfz("instruments/keys/rhodes/_jRhodes3d-mono-no-xfade-flac.sfz")
    ns = [Note(.5 * i, .45, 43 + 4 * i, .3 + .06 * i) for i in range(11)]; x = b.render(ns, tail(ns)); assert np.isfinite(x).all() and np.abs(x).max() < 2
    print("layers", len(b.vc), "regions", len(b.reg), "peak %.2f" % np.abs(x).max(), "%.1f s" % (time.time() - t)); bad = 0
    for q in ns:
        s = x[n_(q.t + .1):n_(q.t + .44)].mean(1); N = 1 << 18; S = np.abs(np.fft.rfft(s * np.hanning(len(s)), N)); f = float(hz(q.p)); lo, hi = int(f * .94 * N / SR), int(f * 1.06 * N / SR)
        e = 1200 * math.log2((lo + np.argmax(S[lo:hi])) * SR / N / f); bad = max(bad, abs(e))
    print("worst pitch error %.1f cents" % bad); assert bad < 8
