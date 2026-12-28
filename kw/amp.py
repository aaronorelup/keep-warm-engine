"""amp.py: a guitar amplifier for anything dry, and a low electric guitar that plays riffs into it.
kw.fx.saturate is one gentle curve for warmth; this is the chain a guitar goes through: the pedal's narrow bass, valve stages with coupling capacitors, a loudspeaker cabinet. Two strings played into it
together growl or snarl against each other, so sum a chord before the amp and never after it.

    from kw import amp as A
    y = A.riff([Note(0, .2, 36, .9, {"tech": "mute"}), Note(.25, .2, 36, .9, {"tech": "mute"}), Note(.5, 1.4, 36, .95, {"tech": "power"})], 2.2)      # two takes, left and right, through "rust"
    z = A.amp(kw.strings.guitar(notes, 8), "crunch")                          # any dry sound: a clean guitar, a bass, a keyboard, a voice

amp(x, voice="crunch", gain=0, bright=0, rust=1, tight=1, gate=None, cab=None, seed=3) -> same shape as x (n,) or (n, 2); every channel has an amp of its own
    voice  clean   one stage, hardly driven, an open cabinet          crunch  two stages, a rhythm guitar          lead  hotter, sings longer
           dark    crunch with the speaker a third lower, for music that is sped up afterwards
           rust    three stages into a transformer that sticks like rusty iron (hysteresis), eight times oversampled: low metal riffs
    gain   dB on top of the voice's own setting. An amp answers to level: it expects a dry guitar of about .1 rms (peaks .3 to .8), so half the level is a cleaner sound. Out come peaks of .3 to .8.
    bright, rust, tight  only for "rust": more pick; how much the iron sticks (0 = clean iron); how far the bass is cut before the stages (1.5 for faster riffs)
    gate   closes the amp when the hands stop. None = only "rust". False for bowed or held sounds that fade out.
    cab    cabinet(...) or None for the voice's own, False for none.
cabinet(name="closed", scale=1, seed=3) -> impulse response, mono, from a drawn curve: "closed", "scooped", "scooped2" (a second box for the other side). scale moves it in pitch.
riff(notes, length_s, voice="rust", gain=0, seed=0, takes=2, human=1, **amp settings) -> (n, 2)       takes=2: played twice, hard left and right, two cabinets. takes=1: middle.
di(notes, length_s, seed=0, human=1) -> (n,) the same guitar straight from the pickup
    One line. art tech: "power" (root fifth octave) "fourth" "octave" "flat5" | "open" one string ringing | "mute" palm on the bridge | "pick" fast alternate picking. No tech: one string.
    C2 (36) to about F#4, every pitch played by the nearest recorded string, corrected by its measured pitch (six open notes came out within 7 cents).

NEEDS  riff and di: the clean electric guitar recordings that kw.keys.funkgtr plays (see Recordings in the README). amp needs nothing.
LIMITS The cabinet is a drawn curve with a ripple, not a measured one. No slides or bends in riff.
Check: python -m kw.amp"""
from __future__ import annotations
import glob, math, os, re
import numpy as np
from numba import njit
from scipy.signal import butter, fftconvolve, minimum_phase, resample_poly, sosfilt
from .core import HOME, SR, Note, hz, missing, n_, p as _p
_B = None; _CAB = {}
_so = lambda k, f, o=2: butter(o, f, k, fs=SR, output="sos")
_CURVE = {"closed": [(20, -40), (60, -16), (85, -3), (120, 2), (200, .5), (400, -2.5), (800, -1), (1500, 1), (2400, 4), (3400, 3.5), (4400, -1), (5200, -9), (6500, -22), (9000, -38), (24000, -70)],
          "scooped": [(20, -40), (45, -16), (70, -5), (90, 1.5), (110, 3), (140, 2.5), (190, .5), (260, -1.5), (400, -4), (550, -4.5), (720, -3), (950, -1.5), (1250, .5), (1700, 2.5), (2250, 5), (2800, 6), (3300, 5), (3900, 3.5), (4500, .5), (5000, -5), (5600, -12), (6500, -19), (8000, -28), (11000, -42), (24000, -70)]}
_VOICE = {"clean": 6.0, "crunch": 22.0, "lead": 26.0, "dark": 22.0, "rust": 0.0}

# ---------------------------------------------------------------- loudspeaker
def cabinet(name="closed", scale=1.0, seed=3):
    k = (name, scale, seed)
    if k in _CAB: return _CAB[k]
    if name == "closed":
        pts = _CURVE["closed"]; n = 2048; f = np.fft.rfftfreq(n, 1 / SR); L = np.log(np.maximum(f, 15)); g = np.interp(L, np.log([a * scale for a, _ in pts]), [b for _, b in pts]); q = np.geomspace(200, 9000, 40)
        g = g + np.interp(L, np.log(q), np.random.default_rng(seed).normal(0, 1.6, 40)) * np.clip((f - 250) / 800, 0, 1)       # a cone is never smooth
        c = np.fft.irfft(g / 20 * math.log(10), n); w = np.zeros(n); w[0] = w[n // 2] = 1; w[1:n // 2] = 2; h = np.fft.irfft(np.exp(np.fft.rfft(c * w)), n)[:1200]
    elif name in ("scooped", "scooped2"):
        two = name == "scooped2"; pts = [(a * scale, b) for a, b in _CURVE["scooped"]]; n = 2400
        if two: pts = [(f * 1.045, d + (1.2 if 700 < f < 1500 else -1.5 if 2000 < f < 3500 else 0)) for f, d in pts]
        f = np.fft.rfftfreq(n * 2, 1 / SR); m = np.interp(np.log(np.maximum(f, 10)), np.log([a for a, _ in pts]), [b for _, b in pts]); r = np.convolve(np.random.default_rng(41 + two + (seed - 3) * 10).normal(0, 1, len(f)), np.hanning(9) / np.hanning(9).sum(), "same"); m += 2.2 * r * np.clip((f - 300) / 1200, 0, 1)
        lin = np.roll(np.fft.irfft(10 ** (m / 10)), n)[:2 * n - 1]; h = minimum_phase(lin * np.hanning(len(lin)), method="homomorphic", half=True)[:n] * np.r_[np.ones(n // 2), np.cos(np.linspace(0, np.pi / 2, n - n // 2)) ** 2]; h = h / np.sqrt((h ** 2).sum())
    else: raise ValueError(f"kw.amp: no cabinet called {name!r}; there are closed, scooped, scooped2")
    _CAB[k] = h; return h

# ---------------------------------------------------------------- the amplifier
def _peak(f, db, q):
    A = 10 ** (db / 40); w = 2 * math.pi * f / SR; a = math.sin(w) / (2 * q); c = math.cos(w); return np.array([[(1 + a * A) / (1 + a / A), -2 * c / (1 + a / A), (1 - a * A) / (1 + a / A), 1, -2 * c / (1 + a / A), (1 - a / A) / (1 + a / A)]])

def _stage(x, g, bias, os_=4):
    """one valve stage, oversampled, ten seconds at a time"""
    out = np.zeros_like(x); B = SR * 10; P = 960
    for i in range(0, len(x), B): a = max(0, i - P); u = np.tanh(resample_poly(x[a:i + B + P], os_, 1) * g + bias) - math.tanh(bias); d = resample_poly(u, 1, os_); out[i:i + B] = d[i - a:i - a + len(out[i:i + B])]
    return out

@njit(cache=True)
def _iron(x, sr, drive, bias, rust, hpc):
    """three triodes with coupling capacitors, then the transformer: a bundle of elements that stick (play operators)"""
    n = len(x); y = np.zeros(n); a1 = np.exp(-2 * np.pi * hpc / sr); a2 = np.exp(-2 * np.pi * 70. / sr); a3 = np.exp(-2 * np.pi * 40. / sr); l1 = 1 - np.exp(-2 * np.pi * 9500. / sr); l2 = 1 - np.exp(-2 * np.pi * 7800. / sr)
    h1 = h2 = h3 = p1 = p2 = p3 = z1 = z2 = 0.; R = 9; st = np.zeros(R); rr = np.linspace(.0, .42, R) * rust
    for i in range(n):
        u = np.tanh(x[i] * drive + bias) - np.tanh(bias)
        h1 = a1 * (h1 + u - p1); p1 = u; z1 += l1 * (h1 - z1); u = z1 * 7.
        u = np.tanh(u - 1.3 * bias) + np.tanh(1.3 * bias); h2 = a2 * (h2 + u - p2); p2 = u; z2 += l2 * (h2 - z2); u = z2 * 3.2
        u = np.tanh(u + .6 * bias) - np.tanh(.6 * bias); h3 = a3 * (h3 + u - p3); p3 = u; u = h3; s = 0.
        for k in range(R):
            if u - rr[k] > st[k]: st[k] = u - rr[k]
            elif u + rr[k] < st[k]: st[k] = u + rr[k]
            s += st[k]
        y[i] = s / R
    return y

@njit(cache=True)
def _gate(e, th, sr):
    g = np.zeros(len(e)); s = 0.; up = 1 - np.exp(-1 / (.0008 * sr)); dn = 1 - np.exp(-1 / (.016 * sr)); h = 0
    for i in range(len(e)):
        if e[i] > th: h = int(.006 * sr)
        t = 1. if h > 0 else 0.; h -= 1; s += (up if t > s else dn) * (t - s); g[i] = s
    return g

def amp(x, voice="crunch", gain=0.0, bright=0.0, rust=1.0, tight=1.0, gate=None, cab=None, seed=3):
    x = np.asarray(x, np.float64)
    if x.ndim == 2: return np.stack([amp(x[:, c], voice, gain, bright, rust, tight, gate, cab, seed) for c in range(x.shape[1])], 1)
    if voice not in _VOICE: raise ValueError(f"kw.amp: no voice called {voice!r}; there are {', '.join(_VOICE)}")
    g = 10 ** ((_VOICE[voice] + gain) / 20); box = (lambda name, s=1.0: cabinet(name, s, seed)) if cab is None else lambda *a: cab; speak = lambda y, h: y if h is False else fftconvolve(y, h)[:len(x)]
    if voice == "rust":
        pre = np.tanh((.55 * sosfilt(_so("hp", 105 * tight, 1), x) + sosfilt(_so("bp", [420, 1900], 1), x) + (.35 + .1 * bright) * sosfilt(_so("hp", 1500, 1), x)) * 5.) * .5; C, W = n_(10), n_(.25); y = np.zeros(len(x))        # less bass in, more middle
        for a in range(0, len(x), C): s = max(0, a - W); e = min(len(x), a + C); q = resample_poly(_iron(resample_poly(pre[s:e], 8, 1), SR * 8, 3.4 * g, .22, .55 * rust, 95.), 1, 8); y[a:e] = q[a - s:a - s + e - a]
        y = sosfilt(_so("hp", 28), y); y = speak(y + .7 * sosfilt(_so("bp", [85, 150], 1), y), box("scooped")) * .15
    elif voice == "clean": y = speak(_stage(sosfilt(_peak(2600, 3, .7), sosfilt(_so("hp", 90), x)), g, .1), box("closed", 1.25)) * .7
    else: d = voice == "dark"; y = _stage(sosfilt(_peak(600 if d else 750, 6, .7), sosfilt(_so("hp", 85 if d else 110), x)), g, .18); y = _stage(sosfilt(_so("lp", 6500, 1), sosfilt(_so("hp", 60), y)), 2.2 if voice == "lead" else 1.6, -.12); y = speak(y, box("closed", .78 if d else 1.0)) * .3
    if gate or gate is None and voice == "rust": w = np.hanning(n_(.012)); y = y * _gate(np.sqrt(np.maximum(fftconvolve(x ** 2, w / w.sum(), "same"), 0)), .0022, SR)
    return y.astype(np.float32)

# ---------------------------------------------------------------- the low guitar
def _bank():
    global _B
    if _B is None:
        import soundfile as sf
        B = {}
        for f in sorted(glob.glob(os.path.join(HOME, "instruments", "guitar", "strat", "*.flac"))):
            m = re.match(r"([A-G]#?\d)_s(\d)_(soft_)?(\d+)", os.path.basename(f))
            if not m or _p(m[1]) > 66: continue
            x, _ = sf.read(f, dtype="float32", always_2d=True); x = x.mean(1); e = np.abs(x); x = x[max(0, int(np.argmax(e > .06 * e.max())) - 24):]; y = x[n_(.12):n_(1.6)]; f0 = float(hz(_p(m[1]))); N = 1 << 19
            X = np.abs(np.fft.rfft(y * np.hanning(len(y)), N)); fr = np.fft.rfftfreq(N, 1 / SR); q = (fr > f0 * .94) & (fr < f0 * 1.06); x = x / (np.sqrt((x[n_(.05):n_(.6)] ** 2).mean()) + 1e-9) * .12; B.setdefault((_p(m[1]), "soft" if m[3] else "hard"), []).append((x, fr[q][X[q].argmax()]))        # its true pitch, a moment after the pick
        if not B: raise missing("clean electric guitar")
        _B = B
    return _B

@njit(cache=True)
def _read(x, step, n):
    out = np.zeros(n, np.float32); L = len(x) - 6; pos = 2.
    for i in range(n):
        k = int(pos)
        if k >= L: break
        f = pos - k; a, b, c, d = x[k - 1], x[k], x[k + 1], x[k + 2]; out[i] = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))); pos += step
    return out

_TECH = {"power": (0, 7, 12), "fourth": (0, 5, 12), "octave": (0, 12), "flat5": (0, 6, 12), "open": (0,), "mute": (0,), "pick": (0,)}
def di(notes, length_s, seed=0, human=1.0):
    B = _bank(); r = np.random.default_rng(seed); out = np.zeros(n_(length_s) + n_(1), np.float32); up = 0; last = -1; N = sorted((q for q in notes if q.d > 0), key=lambda q: q.t); lo, hi = _so("lp", 260), _so("lp", 1400); keys = [k for k in B if k[1] == "hard"]
    for i, q in enumerate(N):
        k = (q.art or {}).get("tech", "open")
        if k not in _TECH: raise ValueError(f"kw.amp: no tech called {k!r}; there are {', '.join(_TECH)}")
        if not 34 <= q.p <= 68: raise ValueError(f"kw.amp: the low guitar plays 34 to 68 (A#1 to G#4), not {q.p}")
        t = max(0, q.t + r.normal(0, .0028) * human + (.001 if k == "mute" else 0)); nx = N[i + 1].t if i + 1 < len(N) else 1e9; up = 1 - up if k in ("mute", "pick") else 0; v = q.v * (1 - .05 * up) + r.normal(0, .02) * human; C = _TECH[k]; one = len(C) == 1
        for j, s in enumerate(C):
            w = 0. if one else j * (.0025 + .003 * r.random()); K = min(keys, key=lambda z: abs(z[0] - q.p - s) + (0 if z[0] <= q.p + s else .4) + r.random() * .9); tk = B[K]; a = int(r.integers(len(tk)))
            if a == last and len(tk) > 1: a = (a + 1) % len(tk)
            last = a; x, f1 = tk[a]; n = n_(q.d + .03); y = _read(x, float(hz(q.p + s + r.normal(0, .025) * human)) / f1, n) * 10 ** ((v - .03 * j - .9) * 14 / 20); tt = np.arange(n) / SR
            if k == "mute": l = sosfilt(lo, y); m = sosfilt(hi, y) - l; y = 1.5 * l * np.exp(-tt / (.085 + .02 * r.random() - .015 * up)) + 1.1 * m * np.exp(-tt / (.042 - .008 * up)) + .8 * (y - l - m) * np.exp(-tt / .011)
            if k == "pick" and up: y = y * .93
            d = min(q.d, max(.02, nx - t + .004) if one or nx - t < q.d else q.d); e = np.ones(n); a = n_(d); c = min(n_(.012), a); e[a:] = 0; e[a - c:a] = np.cos(np.linspace(0, np.pi / 2, c)) ** 2; a = n_(t + w); y = (y * e * (1. if one else .78 if len(C) == 2 else .66)).astype(np.float32); out[a:a + n] += y[:max(0, len(out) - a)]
    return out[:n_(length_s)]

def riff(notes, length_s, voice="rust", gain=0.0, seed=0, takes=2, human=1.0, **kw):
    if takes == 1: y = amp(di(notes, length_s, seed, human), voice, gain, **kw); return np.stack([y, y], 1) * .7
    side = [cabinet("scooped"), cabinet("scooped2")] if voice == "rust" and "cab" not in kw else [None, None]
    return np.stack([amp(di(notes, length_s, seed + 101 * c, human), voice, gain, **({"cab": side[c]} | kw | {"seed": kw.get("seed", 3) + c})) for c in (0, 1)], 1)

def _pluck(f, d, seed=0):
    """a dry test string"""
    t = np.arange(n_(d)) / SR; r = np.random.default_rng(seed); return sum(np.sin(2 * np.pi * f * h * t + r.uniform(0, 6)) * np.exp(-t * (.8 + .5 * h)) / h for h in range(1, 12)) * .12 * np.minimum(1, t / .002)

def _selftest():
    ok = True; x = _pluck(65.4, 1.5) + _pluck(98., 1.5, 1); W = np.hanning(n_(1)); f = np.fft.rfftfreq(n_(1), 1 / SR)
    for v in _VOICE:
        y = amp(x, v); Y = np.abs(np.fft.rfft(y[n_(.2):n_(1.2)] * W)); at = lambda q: Y[(f > q - 2) & (f < q + 2)].max(); diff = 20 * np.log10(at(163.4) / at(65.4)); s = amp(.3 * np.sin(2 * np.pi * 2217 * np.arange(n_(1.2)) / SR), v, gate=False)[n_(.1):n_(1.1)]; S = np.abs(np.fft.rfft(s * W)); h = np.zeros(len(S), bool)
        for k in range(1, 12): h |= abs(f - 2217 * k) < 12
        al = 20 * np.log10(S[~h & (f > 60)].max() / S[h].max()); a = np.abs(y).max(); ok &= np.isfinite(y).all() and .05 < a < 1.5 and al < -55; print(f"{v:7s} peak {a:.2f}, a fifth makes its sum tone at {diff:+.0f} dB, strongest false tone {al:.0f} dB")
    q = amp(np.r_[x, np.zeros(n_(.5))], "rust"); ok &= np.abs(q[-n_(.2):]).max() < 1e-3
    try: y = riff([Note(0, .15, 36, .9, {"tech": "mute"}), Note(.2, 1.2, 36, .9, {"tech": "power"})], 1.6); print("riff", y.shape, "peak", round(float(np.abs(y).max()), 2)); ok &= np.isfinite(y).all()
    except FileNotFoundError as e: print("riff not checked:", e)
    print("AMP OK" if ok else "AMP FAILED"); return bool(ok)

if __name__ == "__main__":
    import sys
    sys.exit(not _selftest())
