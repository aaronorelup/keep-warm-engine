"""disc.py: music that has been on a record. A 33 rpm disc with a needle that can jump, get stuck and come back, and a recording made in 1924 by playing into a horn.
kw.decks has the hand on the record (scratch, brake, spin) and kw.fx.radio has a narrow wireless. Here everything belongs to the DISC: the same dust comes back when the same groove is played again, a scratch ticks
once per turn, the hole is a little off centre and the pitch breathes with it. No groove under the needle, no crackle.

    from kw import disc as D
    y = D.vinyl(song, wear=.5)                                                 # simply from a record
    g, ticks = D.cut(song, scratch=(40, 60)); y, u = D.play(g, D.stuck(12.0, times=4))       # the needle sticks at 12 s: that turn five times in all, then on
    z = D.horn1924({"cornet": (x1, 3.0), "banjo": (x2, [(0, 2.5), (20, .8)]), "tuba": (x3, 2.0)})          # the banjo player steps up to the horn at 20 s

vinyl(x, wear=.5, scratch=None, seed=0) -> same length as x, (n, 2)      cut and played once from the start
cut(x, wear=.5, scratch=None, seed=0) -> (groove, ticks)
    Lows in mono, a rolled-off top, the bent tracing of a round needle (worse towards the end of the side), surface noise, dust. wear 0 new .. 1 from a cellar floor.
    scratch=(first, last[, loudest]) seconds of music: one line across the disc, one tick per turn; ticks = where they fall.
play(groove, path=((0, 0),), length_s=None, wow=1, drift=1, thump=.5, rumble_db=-60, seed=0) -> (sound (n, 2), u)      u[i] = which second of the music sounds at sample i (nan = needle up)
    path = [(t, u), ...]: at time t the needle comes down at second u of the music; u=None lifts it. A real needle can only jump by whole turns: u changes by TURN (1.8 s) each time.
    TURN is also one bar of 4/4 at 133.3 bpm, or two at 66.7 with the half bar: a jump at that tempo stays in time.      wow 1 = +-9 cents once per turn; thump = the knock of the landing arm.
stuck(t, times=4, turns=1, start=0) -> path      plays from `start`, and when it reaches second t of the sound falls back `turns` turns, `times` times, then goes on
horn1924(parts, inner=.6, wow=1, noise=1, strain=1, needle=True, level=.1, seed=0) -> (n, 2), the same on both sides
    parts = {name: (dry sound, metres from the horn)}; metres may be [(t, m), ...], people take a third of a second to lean in. Nearer is louder and brighter: distance is the only fader.
    One horn for everybody: nothing under 190 Hz or over 3.6 kHz, bumps at 300 and 800 Hz, a draped room, a diaphragm that bends more one way when all shout, wax that turns unsteadily (+-.13 %),
    hiss, frying, pops and scratches that tick once per turn at 78. inner = how much of the top the last grooves lose. level = rms of the music under the noise.
horn(x, metres, inner=0, room=.16)   groove_noise(length_s, seed, needle)      the pieces, to mix yourself: horn -> (n,), noise -> {"hiss", "crackle", "thump"}

LIMITS  Both are drawn, not measured from one machine (the horn's curve follows two transfers of one 1920s side). Low bass is gone from a horn record: give the tuba or a slapped bass its overtones.
Check: python -m kw.disc"""
from __future__ import annotations
import numpy as np
from scipy.signal import butter, lfilter, oaconvolve, sosfilt, sosfiltfilt
from .core import SR, n_
from .sampler import sinc_read
TURN = 1.8; REV78 = 60 / 78.26
_so = lambda k, f, o=2: butter(o, f, k, fs=SR, output="sos")
def _two(x): x = np.asarray(x, np.float32); return np.stack([x, x], 1) if x.ndim == 1 else x
def _one(x): x = np.asarray(x, np.float64); return x if x.ndim == 1 else x.mean(1)

# ---------------------------------------------------------------- 33 1/3
def cut(x, wear=.5, scratch=None, seed=0):
    x = _two(x).astype(np.float64); r = np.random.default_rng(seed); n = len(x); m = x.mean(1); s = sosfiltfilt(_so("hp", 160), (x[:, 0] - x[:, 1]) / 2); m = sosfilt(_so("hp", 34), m); y = sosfilt(_so("lp", 12500), np.stack([m + s, m - s], 1), axis=0); u = np.arange(n)
    y = sinc_read(y.astype(np.float32), np.clip(u + 1.1 * np.linspace(.6, 1.3, n) * m / (np.abs(m).max() + 1e-9), 0, n - 1)).astype(np.float64)      # a round needle reads one flank early, the other late
    h = .8 * r.normal(0, 1, (n, 2)) + .6 * r.normal(0, 1, (n, 1)); h = sosfilt(_so("bp", [90, 9500], 1), lfilter([1], [1, -.93], h, axis=0), axis=0); a = 2 * np.pi * u / SR / TURN; y += h / h.std() * 10 ** ((12 * wear - 63) / 20) * (1 + .35 * np.sin(a + 2.) + .2 * np.sin(2 * a))[:, None]
    d = np.zeros((n + 4000, 2)); k = r.poisson(57.6 * wear * n / SR); at = r.integers(0, max(1, n), k); g = 10 ** (-(16 + r.exponential(1, k) ** -.35 * 14 + 9 * r.random(k)) / 20); big = r.random(k) < .018; g = np.where(big, 10 ** (-(15 + 9 * r.random(k)) / 20), g * .8)
    for p, v, b in zip(at, g, big):
        L = int(SR * (.0004 + .0011 * r.random() * (2 if b else 1))); t = np.arange(L * 6) / L; c = np.exp(-t * 1.4) * np.sin(2 * np.pi * r.uniform(.6, 1.6) * t + r.uniform(0, .6)) * v * r.choice([-1, 1]); q = r.uniform(-.9, .9); c = c[:len(d) - p]; d[p:p + len(c), 0] += c * min(1, 1 - q); d[p:p + len(c), 1] += c * min(1, 1 + q)
    ticks = []
    if scratch:                                                                # one straight line, so one tick per turn, always at the same angle
        a0, a1 = scratch[:2]; top = scratch[2] if len(scratch) > 2 else (a0 + a1) / 2; q = top - TURN * np.floor((top - a0) / TURN + 1e-9)
        while q <= min(a1, n / SR - .02):
            L = int(SR * .0011); t = np.arange(L * 14) / L; c = (np.exp(-t * .9) * np.sin(2 * np.pi * .55 * t) + .55 * np.exp(-t * .28) * np.sin(2 * np.pi * .13 * t)) * 10 ** (-(12.5 + 1.15 * abs(q - top) / TURN) / 20) * r.uniform(.85, 1.1); i = int(round(q * SR)); c = c[:len(d) - i]; d[i:i + len(c), 0] += c * .9; d[i:i + len(c), 1] += c * 1.05; ticks.append(round(float(q), 4)); q += TURN
    return (y + sosfilt(_so("lp", 9000, 1), d[:n], axis=0)).astype(np.float32), ticks

def _run(u0, dur, t0, wow, drift):
    """where in the music the needle is: the angle of the disc drives the speed, not a clock"""
    n = int(round(dur * SR)); v = u0; h = 32; g = np.empty(n // h + 2)
    for i in range(len(g)): g[i] = v; t = t0 + i * h / SR; v += h / SR * (1 + wow * (.0052 * np.cos(2 * np.pi * v / TURN + 1.1) + .0009 * np.cos(4 * np.pi * v / TURN)) + drift * (.0004 * np.sin(2 * np.pi * .11 * t) + .00025 * np.sin(2 * np.pi * 7.7 * t)))
    return np.interp(np.arange(n) / h, np.arange(len(g)), g)

def play(groove, path=((0, 0),), length_s=None, wow=1.0, drift=1.0, thump=.5, rumble_db=-60.0, seed=0):
    path = sorted(path, key=lambda q: q[0]); L = len(groove) / SR; length_s = length_s or (path[-1][0] + L - path[-1][1] if path[-1][1] is not None else path[-1][0]); r = np.random.default_rng(seed); n = int(round(length_s * SR)); out = np.zeros((n, 2), np.float32); U = np.full(n, np.nan)
    for (t, u), (t1, _) in zip(path, path[1:] + [(length_s, None)]):
        i, j = int(round(t * SR)), min(n, int(round(t1 * SR)))
        if u is None or j - i < 200: continue
        q = _run(u, (j - i) / SR, t, wow, drift); q = q[:j - i]; ok = q * SR < len(groove) - 1; U[i:j] = np.where(ok, q, np.nan); y = sinc_read(groove, np.clip(q * SR, 0, len(groove) - 1)); a, b = n_(.0012), n_(.002); y[:a] *= np.linspace(0, 1, a)[:, None]; y[-b:] *= np.linspace(1, 0, b)[:, None]; out[i:j] += y * ok[:, None]
        if thump and t > 0: tt = np.arange(n_(.16)) / SR; c = thump * (.34 * np.exp(-tt / .032) * np.sin(2 * np.pi * (58 + 40 * np.exp(-tt / .012)) * tt) + .10 * np.exp(-tt / .003) * r.normal(0, 1, len(tt))); c = c[:n - i]; out[i:i + len(c)] += c[:, None].astype(np.float32)
    t = np.arange(n) / SR; ok = ~np.isnan(U); g = sosfilt(_so("bp", [18, 60], 1), r.normal(0, 1, n)); g *= 10 ** (rumble_db / 20) / (g.std() + 1e-12) * (1 + .4 * np.sin(2 * np.pi * t / TURN)); out[ok] += g[ok, None].astype(np.float32)
    return out, U

def stuck(t, times=4, turns=1, start=0.0):
    b = turns * TURN; u = start + t - b
    if u < 0: raise ValueError(f"kw.disc.stuck: the needle cannot fall back {b:g} s from second {start + t:g}")
    return [(0., start)] + [(t + k * b, u) for k in range(times)]

def vinyl(x, wear=.5, scratch=None, seed=0): return play(cut(x, wear, scratch, seed)[0], length_s=len(x) / SR, thump=0, seed=seed)[0]

# ---------------------------------------------------------------- 1924
_CURVE = [(20, -60), (60, -36), (100, -29), (140, -20), (180, -8.5), (220, -1), (300, 5.0), (380, 2.5), (500, 1.5), (640, -.5), (800, 3.5), (1000, -2), (1260, -1.5), (1600, .5), (2000, 4.5), (2500, 8.), (3000, 11.), (3400, 5.), (3800, -9), (4300, -24), (5500, -36), (8000, -50), (24000, -70)]
def _fir(shift=1.0, n=4096):
    """minimum phase; shift < 1 pulls the cliff at the top down, as the shorter grooves near the label do"""
    f = np.fft.rfftfreq(n * 2, 1 / SR); c = [(a if a < 1500 else 1500 + (a - 1500) * shift if a < 20000 else a, b) for a, b in _CURVE]; L = np.interp(np.log(np.maximum(f, 1)), np.log([a for a, _ in c]), [b for _, b in c]) / 20 * np.log(10)
    q = np.fft.ifft(np.r_[L, L[-2:0:-1]]).real; q[1:n] *= 2; q[n + 1:] = 0; h = np.fft.ifft(np.exp(np.fft.fft(q))).real[:n]; h[-512:] *= np.hanning(1024)[512:]; return h

def _metres(m, n):
    if np.isscalar(m): return np.full(n, float(m))
    k = np.arange(0, n + 240, 240) / SR; T = [p[0] for p in m]; v = np.array([p[1] for p in m], float)[np.clip(np.searchsorted(T, k, "right") - 1, 0, len(T) - 1)]; w = np.hanning(141); w /= w.sum(); return np.interp(np.arange(n), np.arange(len(k)) * 240, np.convolve(np.pad(v, 70, "edge"), w, "valid"))

def _draped(seed=3):
    r = np.random.default_rng(seed); n = n_(.32); h = r.normal(size=n) * np.exp(-6.9 * np.arange(n) / SR / .26) * (1 - np.exp(-np.arange(n) / (.008 * SR))); h = sosfilt(_so("band", [250, 2300], 1), h); h = h / np.sqrt((h ** 2).sum()) * .7
    for t, g in ((.0043, .5), (.0091, -.42), (.0137, .36), (.0212, .3), (.0304, -.22)): h[int(t * SR)] += g * .6
    return h

def horn(x, metres=1.0, inner=0.0, room=.16):
    x = _one(x); n = len(x); d = _metres(metres, n); y = x / d; far = np.clip((d - 1.) / 3., 0, 1); y = y * (1 - .45 * far) + sosfilt(_so("lp", 1800, 1), y) * .45 * far + room * oaconvolve(x, _draped())[:n]; a = oaconvolve(y, _fir())[:n]
    if inner: w = np.linspace(0, 1, n) * inner; a = a * (1 - w) + oaconvolve(y, _fir(.80))[:n] * w
    return a.astype(np.float32)

def _wow78(x, amount, seed=5):
    n = len(x); t = np.arange(0, n + 64, 64) / SR; r = np.random.default_rng(seed); w = 2 * np.pi / REV78; p = .0013 / w * np.sin(w * t + .4) + .0002 / w * np.sin(2 * w * t + 1.9) + np.convolve(r.normal(size=len(t) + 2000), np.hanning(2001) / 1000, "valid")[:len(t)] * .0009
    q = np.arange(n) - amount * np.interp(np.arange(n), np.arange(len(t)) * 64, p) * SR; i = np.floor(q).astype(np.int64); f = q - i; i = np.clip(i, 1, max(1, n - 3)); a, b, c, e = x[i - 1], x[i], x[i + 1], x[i + 2]; return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - e + f * (3 * (b - c) + e - a)))

def groove_noise(length_s, seed=78, needle=True):
    n = n_(length_s); r = np.random.default_rng(seed); t = np.arange(n) / SR; ph = 2 * np.pi * t / REV78; a = sosfilt(_so("band", [500, 6500], 1), r.normal(size=n)) + .5 * sosfilt(_so("band", [2200, 5200]), r.normal(size=n)); H = .0028 * a / np.sqrt((a ** 2).mean()) * (1 + .22 * np.sin(ph + 1.1) + .10 * np.sin(2 * ph)); C = np.zeros(n)
    def tick(at, amp, f, q, w): i = int(at * SR); k = np.arange(int(w * SR)); y = amp * np.exp(-k / (q * SR)) * np.sin(2 * np.pi * f * k / SR + 1.2) * (1 - np.exp(-k / 3.)); C[i:i + len(k)] += y[:max(0, n - i)]
    for at in np.cumsum(r.exponential(1 / 34., max(1, int(length_s * 40)))):                 # the frying: many, tiny
        if at < length_s: tick(at, .0085 * r.pareto(2.6) * r.choice([-1, 1]), r.uniform(1400, 4800), r.uniform(.00015, .0006), .006)
    for at in np.cumsum(r.exponential(1 / 1.7, max(1, int(length_s * 3)))):                  # the pops: few, dull
        if at < length_s: tick(at, float(np.clip(.030 * (1 + r.pareto(2.2)), 0, .16)) * r.choice([-1, 1]), r.uniform(500, 2200), r.uniform(.0004, .0014), .014)
    k = 0.
    while k < length_s:                                                                   # scratches: the same tick once a turn, growing and going
        k += r.exponential(11.); m = int(r.integers(5, 17)); at = k; amp = r.uniform(.03, .085); f = r.uniform(900, 2600)
        for j in range(m):
            if at < length_s - .05: tick(at, amp * np.sin(np.pi * (j + 1) / (m + 1)), f, .0009, .014)
            at += REV78 * (1 + r.normal(0, .0006))
    T = .0050 * np.maximum(0, np.sin(ph + .3)) ** 14 * np.sin(2 * np.pi * 46 * t) + .0128 * sosfilt(_so("band", [28, 75]), r.normal(size=n))
    if needle and length_s > 1:                                                           # somebody lowers the arm at the start and lifts it at the end
        e = np.clip((t - .10) / .05, 0, 1) * np.clip((length_s - .42 - t) / .03, 0, 1); H *= e; C *= e; T *= np.clip((t - .10) / .3, 0, 1) * np.clip((length_s - .42 - t) / .1, 0, 1)
        for at, amp, f in ((.09, .055, 95), (length_s - .43, .035, 120)): i = int(at * SR); k = np.arange(n_(.12)); y = amp * np.exp(-k / (.018 * SR)) * np.sin(2 * np.pi * f * k / SR * (1 + .6 * np.exp(-k / (.006 * SR)))); C[i:i + len(k)] += y[:max(0, n - i)]
        tick(.105, .06, 1500, .0012, .014); tick(.128, .035, 2300, .0007, .014); tick(length_s - .425, .04, 1900, .0010, .014)
    return dict(hiss=H.astype(np.float32), crackle=C.astype(np.float32), thump=T.astype(np.float32))

def horn1924(parts, inner=.6, wow=1.0, noise=1.0, strain=1.0, needle=True, level=.1, seed=0):
    n = max(len(x) for x, _ in parts.values()); y = np.zeros(n)
    for x, m in parts.values(): a = horn(x, m, inner); y[:len(a)] += a
    y = _wow78(y, wow, seed + 5); e = np.sqrt(np.convolve(y ** 2, np.ones(4800) / 4800, "same")[::2400] + 1e-20); y = y * level / (np.sqrt((e[e > .1 * e.max()] ** 2).mean()) + 1e-12)
    if strain: L = np.percentile(np.abs(y), 98.4) + 1e-9; z = y / L; y = y + strain * sosfiltfilt(_so("band", [160, 5200]), (np.tanh(z * .9 + .10 * z ** 2 / (1 + z ** 2)) / .9 - z) * L)
    if noise: y = y + noise * sum(groove_noise(n / SR, seed + 78, needle).values())[:n]
    return np.stack([y, y], 1).astype(np.float32)

def _cents(x, f, a, b):
    """how far a tone swings around itself, in cents, peak to peak"""
    from scipy.signal import hilbert
    y = sosfiltfilt(_so("bp", [f * .85, f * 1.18]), _one(x)); p = np.unwrap(np.angle(hilbert(y)))[n_(a):n_(b):480]; q = np.diff(p) * 100 / 2 / np.pi; q = np.convolve(q, np.ones(9) / 9, "valid"); return float(1200 * np.log2(q.max() / q.min()))

def _selftest():
    ok = True; t = np.arange(n_(14)) / SR; x = np.stack([.2 * np.sin(2 * np.pi * 1000 * t)] * 2, 1); y = vinyl(x, .2); c = _cents(y, 1000, 1, 13); ok &= len(y) == len(x) and 14 < c < 24; print(f"33 rpm: the pitch swings {c:.1f} cents")
    g, k = cut(np.zeros((n_(14), 2)), 0, (3, 12)); e = [np.abs(g[n_(q):n_(q + .01)]).max() for q in k]; ok &= len(k) == 5 and np.allclose(np.diff(k), TURN, atol=1e-3) and min(e) > 5 * np.abs(g[:n_(2)]).max(); print("one scratch ticks at", k)
    r = np.random.default_rng(0).normal(0, .1, (n_(14), 2)).astype(np.float32); y, u = play(r, stuck(6, 3), wow=0, drift=0, thump=0, rumble_db=-200); a = y[n_(4.3):n_(5.9)]; ok &= all(np.abs(y[n_(4.3 + TURN * j):][:len(a)] - a).max() < 1e-3 for j in (1, 2, 3)) and abs(len(y) / SR - 14 - 3 * TURN) < .01 and abs(u[-10] - 14) < .01; print("stuck: that turn four times, then on to the end;", round(len(y) / SR, 2), "s")
    w = np.random.default_rng(1).normal(0, .1, n_(6)); z = horn1924({"a": (w, 2.), "b": (w * .5, [(0, 3.), (3, .8)])}, noise=0); f = np.fft.rfftfreq(len(z), 1 / SR); P = np.abs(np.fft.rfft(z[:, 0])) ** 2; b = lambda lo, hi: 10 * np.log10(P[(f > lo) & (f < hi)].mean()); ok &= b(300, 3300) - b(50, 120) > 25 and b(300, 3300) - b(5000, 9000) > 30; print(f"horn: {b(50, 120) - b(300, 3300):.0f} dB at 50 to 120 Hz, {b(5000, 9000) - b(300, 3300):.0f} dB at 5 to 9 kHz")
    c = _cents(horn1924({"a": (.2 * np.sin(2 * np.pi * 1000 * t), 1.)}, noise=0, strain=0), 1000, 1, 13); ok &= 3 < c < 9; print(f"78 rpm: the pitch swings {c:.1f} cents"); print("DISC OK" if ok else "DISC FAILED"); return bool(ok)

if __name__ == "__main__":
    import sys
    sys.exit(not _selftest())
