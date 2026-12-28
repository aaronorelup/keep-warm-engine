"""kw.core: the contract every module is written against.
Audio: float32 numpy, shape (n, 2), 48 kHz, nominal peak <= 1.0 (stems may exceed; the mix owns headroom).
Notes: times and durations in SECONDS (use Grid to convert from beats), pitch = MIDI float (60 = C4), vel 0..1.
Instruments: fn(notes, length_s, **params) -> (n,2) array starting at t=0. Deterministic: take a seed.
Tuning: A4 = 440 Hz unless the environment variable KW_A4 says otherwise (set it before importing kw). ALWAYS convert pitch with hz().
Folders: HOME holds the recorded instruments (KW_HOME; else this checkout; else ~/.kw). WORK is your song's folder: relative paths in
save() and load(), stems, previews and caches all live there (KW_WORK; else the folder you started Python in)."""
from __future__ import annotations
import os, json, math, hashlib
from dataclasses import dataclass, field
import numpy as np, soundfile as sf
SR = 48000
A4 = float(os.environ.get("KW_A4") or 440.0)      # the record Keep Warm used 448.98 (its G1 is the 50 Hz hum of a fridge)
_CO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.abspath(os.environ.get("KW_HOME") or (_CO if os.path.exists(os.path.join(_CO, "pyproject.toml")) else os.path.expanduser("~/.kw")))
WORK = os.path.abspath(os.environ.get("KW_WORK") or os.getcwd())
def missing(what):
    return FileNotFoundError(f"kw: no recordings for {what} under {os.path.join(HOME, 'instruments')}. `python -m kw.instruments` fetches the drum kits, keyboards and funk guitar; "
                             "for winds, strings, choir, mallets, harp, clean and nylon guitar and kitchen sounds see 'Recordings' in the README")
def _rel(path, base):
    """os.path.relpath, but a path on another Windows drive comes back whole instead of raising"""
    try: return os.path.relpath(path, base)
    except ValueError: return os.path.abspath(path)
STEMS = ["drums", "bass", "harmony", "melody", "vocals", "dialogue", "synthvox", "fx"]

def hz(m, tune=0.0): return A4 * 2.0 ** ((np.asarray(m, float) - 69 + tune / 100) / 12)
def midi(f): return 69 + 12 * np.log2(np.asarray(f, float) / A4)
def db(x): return 10.0 ** (np.asarray(x, float) / 20)
def n_(s): return int(round(s * SR))
def silence(s): return np.zeros((n_(s), 2), np.float32)
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def p(name):
    """'Eb5' -> 75, 'F#4' -> 66. Numbers pass through."""
    if not isinstance(name, str): return float(name)
    i = 1; v = NAMES[name[0].upper()]
    while i < len(name) and name[i] in "#bx": v += {"#": 1, "b": -1, "x": 2}[name[i]]; i += 1
    return float(v + 12 * (int(name[i:]) + 1))
def ch(names): return [p(x) for x in names.split()]

@dataclass
class Note:
    t: float; d: float; p: float; v: float = 0.8
    art: dict = field(default_factory=dict)
    # art keys used across instruments: tech ('slap','pop','finger','ghost','slide','ham','harm','pick'), slide_from (semitones),
    # bend [(t_rel 0..1, semitones),...], vib (depth semitones), vib_rate, vib_delay (s), scoop (semitones), fall (semitones),
    # glide (s, portamento from previous note), acc (0..1), syl (lyric syllable), pan (-1..1)

class Grid:
    """beats <-> seconds with tempo map and swing. tempo: float or [(beat, bpm), ...]; linear ramp when a point is (beat, bpm, 'ramp') to the next.
    swing: 0.5 straight .. 0.66 triplet, applied to off-16ths (swing_unit=0.25) or off-8ths (0.5)."""
    def __init__(s, tempo, swing=0.5, swing_unit=0.25, t0=0.0, human=0.0, seed=0):
        s.map = [(0.0, float(tempo))] if np.isscalar(tempo) else [tuple(x) for x in tempo]
        s.swing, s.u, s.t0, s.human, s.rng = swing, swing_unit, t0, human, np.random.default_rng(seed)
        pts = s.map; end = pts[-1][0] + 4096; g = np.concatenate([np.arange(0, pts[-1][0] + 64, 1 / 32), [end]])
        bpm = np.array([s._bpm(b) for b in g]); dt = np.diff(g) * 60 / ((bpm[:-1] + bpm[1:]) / 2)
        s._b = g; s._t = np.concatenate([[0], np.cumsum(dt)])
    def _bpm(s, b):
        for i in range(len(s.map) - 1, -1, -1):
            if b >= s.map[i][0] - 1e-9:
                m = s.map[i]
                if len(m) > 2 and i + 1 < len(s.map):
                    m2 = s.map[i + 1]; return m[1] + (m2[1] - m[1]) * (b - m[0]) / (m2[0] - m[0])
                return m[1]
        return s.map[0][1]
    def bpm(s, b): return s._bpm(b)
    def sec(s, beat, swing=True):
        b = float(beat)
        if swing and s.swing != 0.5:
            k = math.floor(b / (2 * s.u)); f = b / (2 * s.u) - k
            f = f / 0.5 * s.swing if f < 0.5 else s.swing + (f - 0.5) / 0.5 * (1 - s.swing)
            b = (k + f) * 2 * s.u
        return s.t0 + float(np.interp(b, s._b, s._t)) + (s.rng.normal(0, s.human) if s.human else 0.0)
    def note(s, beat, dur, pitch, vel=0.8, **art):
        a = s.sec(beat); return Note(a, max(0.01, s.sec(beat + dur, swing=False) - s.sec(beat, swing=False)), p(pitch), vel, art)
    def seq(s, rows, at=0.0, transpose=0, vel=0.8, scale=1.0):
        """rows: (beat, dur, pitch[, vel[, art]]) -> Notes, offset by `at` beats, time-scaled by `scale`."""
        out = []
        for r in rows:
            b, d, pp = r[0], r[1], r[2]; v = r[3] if len(r) > 3 and r[3] is not None else vel; a = r[4] if len(r) > 4 else {}
            out.append(s.note(at + b * scale, d * scale, p(pp) + transpose, v, **a))
        return out

def to_stereo(x):
    x = np.asarray(x, np.float32); return np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x
def place(buf, x, t, gain=1.0, pan=0.0):
    """add x into buf (grown if needed) at t seconds; equal-power pan. Returns buf."""
    x = to_stereo(x); i = n_(t)
    if i < 0: x = x[-i:]; i = 0
    if i + len(x) > len(buf): buf = np.concatenate([buf, np.zeros((i + len(x) - len(buf), 2), np.float32)])
    g = np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)]) * math.sqrt(2) * gain
    buf[i:i + len(x)] += (x * g).astype(np.float32); return buf
def fade(x, i=0.002, o=0.005):
    x = np.array(x, np.float32); a, b = min(n_(i), len(x)), min(n_(o), len(x)); sh = (slice(None),) + (None,) * (x.ndim - 1)
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[sh] ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[sh] ** 2
    return x
def fit(x, s):
    n = n_(s); return x[:n] if len(x) >= n else np.concatenate([x, np.zeros((n - len(x), 2), np.float32)])
def mixdown(*xs):
    n = max(len(x) for x in xs); o = np.zeros((n, 2), np.float32)
    for x in xs: o[:len(x)] += to_stereo(x)
    return o
def save(path, x, sr=SR):
    path = path if os.path.isabs(path) else os.path.join(WORK, path); os.makedirs(os.path.dirname(path), exist_ok=True)
    x = np.nan_to_num(np.asarray(x, np.float32)); pk = np.abs(x).max() if len(x) else 0
    sf.write(path, x if pk < 1 else x / pk * 0.999, sr, subtype="PCM_24"); return pk
def load(path, sr=SR):
    path = path if os.path.isabs(path) else os.path.join(WORK, path); x, r = sf.read(path, dtype="float32", always_2d=True)
    if r != sr:
        from scipy.signal import resample_poly; g = math.gcd(r, sr); x = resample_poly(x, sr // g, r // g, axis=0).astype(np.float32)
    return x if x.shape[1] == 2 else np.repeat(x[:, :1], 2, 1)
def cached(fn, *args, **kw):
    """disk cache for slow renders: key = function name + source + args."""
    import inspect, pickle
    k = hashlib.sha1((fn.__name__ + inspect.getsource(fn)).encode() + pickle.dumps((args, sorted(kw.items()), A4))).hexdigest()[:16]
    f = os.path.join(WORK, "out", "cache", f"{fn.__name__}_{k}.npy")
    if os.path.exists(f): return np.load(f)
    os.makedirs(os.path.dirname(f), exist_ok=True); r = fn(*args, **kw); np.save(f, np.asarray(r, np.float32)); return r

# ---- a tune to test with (the theme of the record Keep Warm) (beats = quarter notes; 32 beats; the last note is missing on purpose)
_E = [(0,.5,'D4','ha'),(.5,.5,'G4','ji'),(1,2,'A4','me'),(3,.5,'B4','cho'),(3.5,.5,'G4','ro'),(4,.5,'B4','cho'),(4.5,1.5,'A4','ro'),
      (8,.5,'D4','na'),(8.5,.5,'G4','ka'),(9,.35,'E5','pa'),(10,2,'D5','pa'),
      (16,.5,'B4','a'),(16.5,.5,'D5','ka'),(17,2,'E5','go'),(19,.5,'G5','na'),(19.5,.5,'F#5','i'),(20,.5,'E5','te'),(20.5,2.5,'Eb5','mo'),
      (24,.5,'D5','fu'),(24.5,.5,'B4','ta'),(25,2,'A4','to'),(27,1,'F#4','ru')]
THEME = [(b, d, pp, .85, {"syl": s}) for b, d, pp, s in _E]
THEME_LAST = (28, 4, 'G4', .85, {"syl": "na"})
THEME_CHORDS = [(0,4,'G2 F#3 A3 B3 D4'),(4,4,'E2 G3 B3 D4 F#4'),(8,4,'C2 G3 B3 D4 E4'),(12,4,'D2 G3 C4 E4 A4'),(16,4,'E2 G3 B3 D4 F#4'),(20,4,'C2 G3 A3 D4 Eb4'),(24,2,'A2 G3 B3 C4 E4'),(26,2,'D2 F#3 C4 Eb4 B4')]
RIFF = [(0,.75,'G1',1,{"tech":"slap"}),(1.5,.2,'G1',.45,{"tech":"ghost"}),(1.75,.4,'G2',.95,{"tech":"pop"}),(2.5,.22,'D2',.8,{"tech":"finger"}),(2.75,.25,'E2',.8,{"tech":"finger"}),(3,1,'F2',1,{"tech":"slap","slide_from":-1,"vib":.35,"growl":1}),
        (4,.7,'C2',.9,{"tech":"slap"}),(5.5,.2,'C2',.4,{"tech":"ghost"}),(5.75,.4,'C3',.9,{"tech":"pop"}),(6.5,.25,'Bb2',.75,{"tech":"finger"}),(6.75,.25,'B2',.75,{"tech":"ham"}),(7,.5,'G2',.85,{"tech":"finger"}),(7.5,.25,'F2',.7,{"tech":"finger"}),(7.75,.25,'F#2',.7,{"tech":"finger"})]
CLAVE = [0, .75, 1.5, 2.5, 3]     # beats in one 4/4 bar: the neighbour
