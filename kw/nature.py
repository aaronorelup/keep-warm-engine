"""kw/nature.py: weather, water, footsteps and quiet places, made from their physics.   from kw import nature as N

Nothing here is a recording or a loop. Rain is thousands of separate drops, each with its own size, speed and place, each setting off the real modes of
the thing it falls on. Water is bubbles (the sound of water IS air bubbles ringing). Thunder is a crooked spark kilometres long, heard piece by piece.
So a part can last ten minutes without repeating, and left and right are different everywhere above the bass.

CONVENTIONS
  Audio out: float32 (n, 2) at 48 kHz, exactly length_s long. Same seed = same samples; another seed = another afternoon.
  PATH = a number, or [(t_seconds, value[, 'smooth']), ...], or an array, as in kw.fx. Read 100 times a second.
  PLACE: everything under 110 Hz is mono, width opens up to 550 Hz. Each small sound has a level and an arrival time per ear, so headphones hear places.
  LEVEL: numbers are given below for gain=1; gain is linear (a soft ceiling comes before it: nothing passes -0.5 dBFS, only gales and claps reach it).
         Weather is meant to sit 15 to 30 dB under music: try gain .1 to .4, or fader -10 to -24. width=0 is true mono.
  ENDS: fade=(in, out) seconds. A part starts and ends in true zero. For a rain that stops by itself, take density to 0 and leave 10 s (after .3) to 17 s (after .7) for the gutters.
  SPEED: 1 to 6 s per minute of audio; a full plate roof 4 to 9, a downpour 7 to 13; thunder 3 to 7 s per roll, however short the part. The first call after an edit compiles (about 10 s).
  MEMORY: about .6 GB per minute of dense rain, less for the rest. LONG PARTS: over 5 minutes render pieces with different seeds, overlap them by 4 s and
         give both sides of the join a fade of 3.1 s (fade=(3.1, 3.1)): then the join is no louder and no quieter than the rest.

rain(length_s, surface='glass_roof', density=PATH .5, seed=0, size_of_place=None, high=.5, height=None, gust=.4, drips=1, wash=1, width=1, gain=1, fade=(.02, .3))
    surface: glass_roof (14 panes of different sizes, 3.5 m up, in a big room) | window (4 panes, close, small room) | tin_roof (thin ribbed steel, damped)
        van_roof (padded steel half a metre over your head: dull, close, body at 90..400 Hz) | water (bubbles, bright, no body) | leaves (soft patter, open air)
    density 0 none | .1 single drops you can count, 3 or 4 near ones a second | .3 thirty a second | .5 steady | .7 a full roof | 1 a downpour. Drops also get bigger.
        RMS about -55 dBFS at .1, -42 at .3, -33 at .5, -27 at .7, -20 at 1 (water 10 dB less at .1, 3 at .7). At .1 single drops peak near -24, 30 dB over that: turn them down, do not limit them.
    high 0..1 = hard and bright or soft and dark (.3 sits behind a voice). size_of_place 0..1 = room under it (0 = none at all, .75 hall). height m (None = the surface's
        own): further up = duller, softer drops. gust 0..1 = how much it comes and goes (five strips from left to right, each on its own). drips = water that has
        run together and falls from edges, which goes on after the rain stops. wash = the far drops (0 = only what falls near you).
        N.rain(60, 'glass_roof', [(0, .08), (30, .3, 'smooth'), (50, .7)], high=.4, gain=.4)
drip(times=.5, length_s=None, seed=0, rate=None, pitches=None, size=.5, near=.6, spread=.8, ring=1, rise=None, place=.45, wet=.35, gain=1, fade=(.005, .1))
    drops into water. times = [t, ...] seconds, or a number / PATH = drops per second from three uneven leaks. pitches = 'A5' names or MIDI, taken in turn (else
    size 0..1 = 2600 down to 380 Hz). length_s None = 3 s after the last drop, or 10 s for a rate.
    near 0..1 distance. ring = 1 real (50 to 180 ms), 3 = long enough to be a note. rise = how far the pitch climbs as it dies (None = .18, 18 %; with
    pitches .012, a fifth of a semitone, centred on the note).
    place, wet = the cave or room around it. Best pitches: 260 to 1000 Hz, ring 1.6 to 3: within 8 cents. At ring=1 or higher up a drop is too short to be exact. Peaks near -12 dBFS.      N.drip([0, 2.1, 5], 8, pitches=['E5', 'A5', 'B4'], ring=1.6)
lap(length_s, kind='pool', amount=PATH .5, seed=0, width=1, size_of_place=None, gain=1, fade=(.05, .4))
    slow water against an edge: slaps, gulps, water running back, in uneven groups with pauses; left and right never agree.
    pool (tiled, echoing) | pond (soft, few, open; its pauses, up to 6 s, are digital silence, and pool has some of 1 or 2 s: lay a hush under them) | gutter (a stream that never stops, with a drain that swallows). amount .2 nearly still, .5 calm, 1 restless.
        RMS about -46, -38, -32 dBFS (pond 5 less), single slaps 20 to 25 dB higher.      N.lap(40, 'pool', [(0, .5), (30, .2)])
steps(times, length_s=None, surface='concrete', weight=.6, seed=0, spread=.1, place=None, wet=None, sources=False, gain=1, fade=(.002, .05))
    one person walking. times = [t, ...] or [(t, how hard 0..1), ...], t = the heel. Heel, roll and toe; feet alternate, no two steps are the same.
    wet_tile (barefoot: slap, then the sole letting go) | snow (cold snow: crunch and squeak) | concrete (shoes, grit, sometimes a scuff) | metal (a damped
    steel plate). weight .2 child .. 1 heavy. sources=True returns (stereo, [(t, mono), ...]): each mono step is dry and starts .02 s BEFORE its t,
    for placing yourself. Peaks -12 to -17 dBFS. A slow walk is .9 to 1.2 s a step; vary it by 5 %.      N.steps([(1, .6), (2.05, .55), (3.0, .7)], 5, 'snow')
hush(length_s, kind='still_room', seed=0, level=None, life=1, move=1, gain=1, fade=(.5, .8))
    a place with nothing happening, at -56 to -60 dBFS RMS (level = dBFS to change it). snowfall | night | still_room | indoors_big.
    Its colour drifts by some dB over 1 to 13 s, a little differently left and right; life = how many tiny events; move = how much drift.
    Meant for the gaps of quiet music, where digital silence can read as a fault.      N.hush(60, 'snowfall', level=-58)
thunder(length_s, distance_km=4, seed=0, soft=1, times=None, every=22, tail=1, mids=1, gain=1, fade=(.01, 1))
    distance_km a number: one roll, starting at 0. A PATH: a storm, rolls about `every` seconds apart, each at the distance the path says; or give times.
    soft=1 (default) grows out of nothing and never comes up suddenly: it takes 1 to 3 s to its full level (30 to 55 dB a second, smoothed over .2 s). soft=0 with 0.3 to 1 km cracks and tears: use with care.
    1 km rolls for 12 to 15 s, 3 km for 9 to 13, further off it is dark and lasts 6 to 15 s: try seeds. Leave 6 s more for the last of it. 14 km is a floor moving. mids = the growl at 180..650 Hz that small speakers need (0 = none).
    Peaks: -6 dBFS at .4 km, -12 at 3, -18 at 6, -26 at 14.      N.thunder(90, [(0, 12), (60, 3), (90, 9)], every=25)
wind(length_s, strength=PATH .4, kind='open', seed=0, gust=.5, width=1, pitches=None, gain=1, fade=(.3, .6))
    open (air over open ground, dark) | trees (five trees, a gust takes 4 to 5 s to walk through them from one side to the other, single leaves) | gap (thin
    whistles, each silent a third of the time (gust=0: never); pitches = the notes the gaps like, e.g. ['E4', 'B4', 'F#5']; only those near 260 + 760 * strength Hz sing). strength .15 a breath, .4 breeze, .8 gale. About -51, -37, -27 dBFS RMS.
        N.wind(60, [(0, .1), (25, .5, 'smooth'), (60, .15)], 'trees', gain=.5)

HONEST LIMITS
    A drop is a sum of damped sines, not a splash film: at arm's length and alone, a recording is richer. leaves are a patter, not a species. lap has no big
    waves, no sea. steps on concrete are a neutral shoe. thunder at soft=0 under .3 km is a crack plus a roll, without the electric hiss. wind is not a voice:
    'gap' whistles are narrow noise: centred on the note, some 30 cents wide, breath and not a flute. Nobody has listened to this file: it was built from physics, measured,
    and looked at. Levels depend a little on the seed (1 to 3 dB; lap and short thunder up to 5). A gap whistle sits at one side, so 1 to 4 kHz is less wide there.
"""
from __future__ import annotations
import math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from numba import njit
from scipy import signal as sg
from scipy.fft import next_fast_len
from scipy.interpolate import CubicSpline
from . import core as K
from . import fx as F
SR = K.SR
F32 = np.float32
_CR = 100                                             # control rate of densities and slow movements (Hz)

# =====================================================================================================================
# plumbing
# =====================================================================================================================
@njit(cache=True, nogil=True, fastmath=True)
def _grains(L, R, t, f, a, d, on, chirp, gl, gr, dl, dr, thr):
    """Add damped sines. t = start (samples, fractional), f Hz, a peak, d decay 1/s, on = contact time s (the start is as smooth as t^2),
    chirp = relative pitch rise per second at the start; it slows down as the sound dies, so all of it is chirp / d. Each ear has its own gain and whole-sample delay. A sine stops when it is under thr."""
    n = L.shape[0]; T = 1.0 / 48000.0; Q = 32; xr = np.empty(Q, np.float32); xi = np.empty(Q, np.float32)
    for m in range(t.shape[0]):
        A = abs(a[m])
        if A < thr[m] or f[m] > 21000.0 or t[m] >= n: continue
        i0 = max(int(math.ceil(t[m])), 0); x0 = (i0 - t[m]) * T
        N = min(int((math.log(A / thr[m]) / d[m] + 6 * on[m]) * 48000.0) + 2, n - i0 - max(dl[m], dr[m]))
        if N <= 0: continue
        w = 2 * math.pi * f[m] * T; r = math.exp(-d[m] * T); ir = r * math.cos(w); ii = r * math.sin(w)
        dw = w * chirp[m] * T; dd = math.exp(-d[m] * T)
        p = 2 * math.pi * f[m] * x0; e = a[m] * math.exp(-d[m] * x0); zr = e * math.cos(p); zi = e * math.sin(p)
        ec = math.exp(-T / on[m]); q = math.exp(-x0 / on[m]); u = x0 / on[m]; du = T / on[m]
        jl = i0 + dl[m]; jr = i0 + dr[m]; g0 = gl[m]; g1 = gr[m]
        N1 = N if chirp[m] != 0.0 else min(int(20.0 / du) + 1, N)     # after 20 contact times the start is over
        for k in range(N1):
            v = zi * (1.0 - (1.0 + u) * q); u += du; q = q * ec if u < 40.0 else 0.0
            L[jl + k] += v * g0; R[jr + k] += v * g1
            s = zr * ir - zi * ii; zi = zr * ii + zi * ir; zr = s
            s = ir - ii * dw; ii += ir * dw; ir = s; dw *= dd
        if N1 >= N: continue
        for b in range(Q): xr[b] = zr; xi[b] = zi; s = zr * ir - zi * ii; zi = zr * ii + zi * ir; zr = s         # thirty-two steps at a time, in single precision
        for _ in range(5): s = ir * ir - ii * ii; ii = 2 * ir * ii; ir = s
        k = N1; h0 = np.float32(g0); h1 = np.float32(g1); cr = np.float32(ir); ci = np.float32(ii)
        while k + Q <= N:
            Lb = L[jl + k:jl + k + Q]; Rb = R[jr + k:jr + k + Q]
            for b in range(Q): Lb[b] += xi[b] * h0
            for b in range(Q): Rb[b] += xi[b] * h1
            for b in range(Q): v0 = xr[b] * cr - xi[b] * ci; xi[b] = xr[b] * ci + xi[b] * cr; xr[b] = v0
            k += Q

class _Ev:
    """a bag of small sounds, each at its own time, place and pitch; render() adds them all up."""
    def __init__(s): s.q = []
    def add(s, t, f, a, d, on=.0004, chirp=0.0, pan=0.0):
        v = np.broadcast_arrays(*[np.asarray(x, float) for x in (t, f, a, d, on, chirp, pan)]); s.q.append(np.stack([x.ravel() for x in v]))
    def size(s): return sum(x.shape[1] for x in s.q)
    def render(s, n, gain=1.0, width=1.0, thr=2e-6):
        """thr = where a sine is cut: a number, or a curve at control rate (a dense roof hides more than a single drop)."""
        out = np.zeros((2, n), F32)
        if not s.q: return out.T.astype(float)
        X = np.concatenate(s.q, 1); X = X[:, (X[0] >= 0) & (X[0] < n / SR)]; X[2] *= gain; h = np.broadcast_to(thr, X[0].shape) if np.isscalar(thr) else _at(thr, X[0]); k = np.abs(X[2]) > h
        t, f, a, d, on, ch, pan = np.ascontiguousarray(X[:, k]); h = np.ascontiguousarray(h[k])
        u = np.clip(np.log(np.maximum(f, 20) / 110) / math.log(5), 0, 1); u = u * u * (3 - 2 * u)            # no width below 110 Hz, all of it above 550
        q = np.clip(pan * width, -1, 1) * u; gl = np.cos((q * .8 + 1) * np.pi / 4) * math.sqrt(2); gr = np.sin((q * .8 + 1) * np.pi / 4) * math.sqrt(2)
        itd = .00062 * SR * q; A = (t * SR, f, a, d, on, ch, gl, gr, np.maximum(itd, 0).round().astype(np.int64), np.maximum(-itd, 0).round().astype(np.int64), h)
        if len(t) < 20000: _grains(out[0], out[1], *A); return out.T.astype(float)
        o2 = np.zeros((2, n), F32)                                      # two threads for a crowd
        with ThreadPoolExecutor(2) as ex: list(ex.map(lambda z: _grains(z[0][0], z[0][1], *[y[z[1]::2] .copy() for y in A]), ((out, 0), (o2, 1))))
        return (out + o2).T.astype(float)

def _rng(seed, name): return np.random.default_rng([abs(int(seed)), sum(ord(c) * (i + 1) for i, c in enumerate(name))])
def _pick(d, k, what):
    if k not in d: raise ValueError(f"no {what} '{k}': " + " ".join(d))
    return d[k]
def _narrow(x, w): return x if w >= 1 else x.mean(1, keepdims=True) * (1 - max(w, 0)) + x * max(w, 0)          # width for what has no single place: air and rooms
def _ctl(path, n): return np.asarray(F.curve(path, n)[::SR // _CR], float) if n else np.zeros(1)
def _drift(m, dt, tau, rng, k=1):
    """k slow random curves (m points, dt apart) that wander on a scale of about tau seconds, spread about 1."""
    c = int(m * dt / tau) + 6; nod = np.arange(c) * tau + rng.uniform(-.3, .3, c) * tau; y = CubicSpline(nod, rng.standard_normal((c, k)), axis=0)(tau * 2 + np.arange(m) * dt) * 1.08
    return y[:, 0] if k == 1 else y
def _poisson(lam, rng, dt=1 / _CR):
    """random times for a rate curve (per second)."""
    c = np.concatenate([[0], np.cumsum(np.maximum(lam, 0)) * dt]); k = rng.poisson(c[-1])
    return np.interp(np.sort(rng.uniform(0, c[-1], k)), c, np.arange(len(c)) * dt)
def _at(c, t): return c[np.clip((np.asarray(t) * _CR).astype(int), 0, len(c) - 1)]
def _pts(p, f): p = np.array(p, float); return np.interp(np.log(np.maximum(f, 1)), np.log(p[:, 0]), p[:, 1])

_FB = 20 * 2 ** (np.arange(31) / 3)                    # third octaves for the airs
def _air(n, G, rng, coh=.25, N=4096):
    """noise with a moving colour: G = dB per frame and third octave, (T, 31) or (T, 31, 2) for left and right. Independent spectra every frame,
    so nothing repeats. dB are per band, 0 = that band alone has RMS 1. Low bands are the same left and right."""
    hop = N // 4; T = n // hop + 5; f = np.fft.rfftfreq(N, 1 / SR); lf = np.clip(np.log2(np.maximum(f, 5) / 20) * 3, 0, 30); j = np.minimum(lf.astype(int), 29); u = lf - j
    win = np.hanning(N + 1)[:N]; out = np.zeros(((T + 4) * hop, 2)); bw = 10 * np.log10(np.maximum(f, 20) * .2316 / (SR / 2)); c = np.interp(np.log2(np.maximum(f, 1)), np.log2([110, 400, 6000]), [1, max(coh, .4), coh])
    G = np.asarray(G, float); G = G[:, :, None] if G.ndim == 2 else G; tilt = np.where(f < 16, -80, 0); s = math.sqrt(N / 2 / 1.5)
    for k0 in range(0, T, 256):
        k = np.arange(k0, min(k0 + 256, T)); g = G[np.minimum(k, len(G) - 1)]; g = g[:, j] * (1 - u)[None, :, None] + g[:, j + 1] * u[None, :, None]
        a = 10 ** ((g - bw[None, :, None] + tilt[None, :, None]) / 20) * s; Z = rng.standard_normal((3, len(k), len(f), 2)).view(complex)[..., 0]
        for ch in range(2):
            y = np.fft.irfft((np.sqrt(c) * Z[2] + np.sqrt(1 - c) * Z[ch]) * a[:, :, min(ch, a.shape[2] - 1)], N, axis=1) * win
            for i, kk in enumerate(k): out[kk * hop:kk * hop + N, ch] += y[i]
    return out[N // 2 + hop:][:n]
def _frames(n, N=4096): return n // (N // 4) + 5, N // 4 / SR

def _room(x, size, wet, seed=0, dark=1.0):
    """the place around it: dense decaying noise, .15 s (size 0) to 3.2 s (1), highs dying first, low end mono. Same length out; wet = power against the dry."""
    if wet <= 0 or len(x) <= K.n_(.001 + .018 * size): return x
    rt = .15 * 21 ** size; m = K.n_(rt * 1.15); rng = _rng(seed, "room"); t = np.arange(m) / SR; z = rng.standard_normal((m, 3)); h = np.zeros((m, 2)); N = next_fast_len(m * 2, True); f = np.fft.rfftfreq(N, 1 / SR)
    lf = np.log2(np.maximum(f, 20) / 125)
    for b in range(8):
        w = np.clip(1 - np.abs(np.clip(lf, 0, 7) - b), 0, 1); w = np.sin(np.pi / 2 * w) ** 2; r = rt * np.interp(b, [0, 2, 4, 7], [.8, 1, .75, .22 / dark ** .5]); c = np.interp(b, [0, 1, 2, 3], [1, .7, .3, .05]); e = np.exp(-6.9 * t / r)
        y = np.fft.irfft(np.fft.rfft(np.stack([z[:, 0] * math.sqrt(1 - c) + z[:, 2] * math.sqrt(c), z[:, 1] * math.sqrt(1 - c) + z[:, 2] * math.sqrt(c)], 1), N, axis=0) * w[:, None], N, axis=0)[:m]
        h += y * e[:, None] / math.sqrt((e ** 2).sum()) * (1 if b < 5 else 10 ** (-.12 * dark * (b - 4)))
    h *= np.sqrt(1 - np.exp(-t / (.002 + .02 * size)))[:, None] * math.sqrt(1 / 8 * 2); pd = K.n_(.001 + .018 * size); y = np.array(x, float); s = x * .75 + x[:, ::-1] * .25
    for c in range(2): y[pd:, c] += math.sqrt(wet) * sg.oaconvolve(s[:, c], K.fade(h[:, c], 0, .03 * rt))[:len(x) - pd]
    return y

def _out(x, fade=(.01, .05), hp=28.0, gain=1.0):
    """the end of every function: no DC, nothing but mono under 110 Hz, a soft ceiling (it starts at -4.4 dBFS and never passes -0.5, both ears together), clean edges."""
    x = np.asarray(x, float)
    if not len(x) or not np.abs(x).max(): return np.zeros((len(x), 2), F32)
    m = sg.sosfilt(sg.butter(2, hp, "high", fs=SR, output="sos"), x.mean(1)); s = sg.sosfilt(sg.butter(4, 130, "high", fs=SR, output="sos"), (x[:, 0] - x[:, 1]) / 2)
    y = np.stack([m + s, m - s], 1); p = np.abs(y).max(1)
    if p.max() > .6: y *= np.where(p > .6, (.6 + .345 * np.tanh((p - .6) / .345)) / np.maximum(p, .6), 1)[:, None]
    return K.fade((y * gain).astype(F32), *fade)

# =====================================================================================================================
# water: bubbles
# =====================================================================================================================
def _bub(ev, rng, t, f, a, pan, rise=.15, ring=1.0, on=None, true=False):
    """air bubbles in water: Minnaert pitch (3.26 m/s over the radius), their real damping times 1.3..3 for bubbles close to the surface, and a pitch
    that climbs as the bubble comes up. true = every bubble climbs alike and is centred on f (for notes)."""
    t = np.asarray(t, float); f = np.clip(np.broadcast_to(f, t.shape), 90, 16000); r = 3.26 / f; d = (.13 / r + .0072 * r ** -1.5) * rng.uniform(1.3, 3, t.shape) / ring
    on = np.clip(.35 / f, .00015, .003) * rng.uniform(.7, 1.6, t.shape) if on is None else on
    g = np.full(t.shape, float(rise)) if true else rise * rng.gamma(2, .5, t.shape); ev.add(t, f / (1 + (.6 if true else .4) * g), a, d, on, g * d, pan)                                 # f is the pitch in the middle of the climb

# =====================================================================================================================
# rain
# =====================================================================================================================
_PLATE = {   # panels: count, sides a and b (m), thickness (m), speed of sound, stiffness, loss factor, base damping, radiation corner Hz
    "glass_roof": (14, (.45, .8), (.9, 1.7), (.004, .006), 5300, 1.0, .040, 10, 700),
    "window": (4, (.55, .9), (.9, 1.4), (.004, .005), 5300, 1.0, .050, 14, 600),
    "tin_roof": (12, (.15, .24), (.9, 1.6), (.0006, .0007), 5100, 2.0, .042, 18, 500),
    "van_roof": (4, (.32, .5), (1.1, 1.4), (.0008, .0009), 5100, 1.6, .15, 30, 160)}
#            height, size, wet, contact, tick, dB
_SURF = {"glass_roof": (3.5, .75, .35, 1.0, .05, .5), "window": (1.4, .22, .12, 1.0, .04, 1.7), "tin_roof": (2.6, .35, .15, 1.0, .05, 1.8), "van_roof": (.55, .05, .25, 1.7, .016, 5),
         "water": (2.2, .3, 0, 1.0, .03, 7), "leaves": (3.0, .3, 0, 1.3, .05, -1)}
_RATE = ([0, .02, .1, .3, .5, .7, 1], [-9, 0, 1.25, 3.4, 5.0, 6.25, 7.5])     # near drops per second, as a natural log

def _panels(kind, rng):
    P, A, B, H, cl, st, eta, base, frad = _PLATE[kind]; out = []
    for _ in range(P):
        a, b, h = rng.uniform(*A), rng.uniform(*B), rng.uniform(*H); m, n = np.meshgrid(np.arange(1, 60), np.arange(1, 130)); f = .4534 * h * cl * st * ((m / a) ** 2 + (n / b) ** 2)
        f = f * (1 + rng.normal(0, .02, f.shape)); k = (f > 45) & (f < 14000); o = np.argsort(f[k]); out.append((f[k][o], m[k][o], n[k][o]))
    return out, eta, base, frad

def _drops(ev, rng, kind, pan_, t, D, x, r, full, high, contact, tick):
    """drops of diameter D (mm) at time t, x = side -1..1, r = distance (1 = the nearest)."""
    N = len(t)
    if not N: return
    v = 9.65 - 10.3 * np.exp(-.6 * D); v = np.maximum(v, .8); imp = (D ** 3 * v / 50) ** .55 * rng.lognormal(0, .25, N); imp = imp / (1 + imp / 1.6) / r            # momentum, evened out: 30 dB from smallest to largest instead of 55
    on = .25e-3 * D / v * contact * 2 ** ((.5 - high) * 2.5) * (1 + .25 * (r - 1)) * rng.uniform(.6, 1.1, N); w = lambda f: (1 + (2 * np.pi * f * on[:, None]) ** 2) ** -.6
    if kind in _PLATE:
        P, eta, base, frad = pan_; cl = _PLATE[kind][4]; q = 12 if full else 4; u = (np.arange(q) + rng.uniform(0, 1, (N, q))) / q; f0 = 70 * 185 ** u; g = np.zeros((N, q)); f = np.zeros((N, q))
        cell = (np.floor(x * 2.5).astype(int) * 7 + np.floor(r * 1.3 + rng.uniform(0, .4, N)).astype(int) * 3) % len(P); hx, hy = rng.uniform(.04, .96, (2, N, 1))
        for c in range(len(P)):
            k = cell == c
            if not k.any(): continue
            pf, pm, pn = P[c]; j = np.minimum(np.searchsorted(pf, f0[k]), len(pf) - 1); f[k] = pf[j]; g[k] = np.sin(np.pi * pm[j] * hx[k]) * np.sin(np.pi * pn[j] * hy[k])
        f = f * (1 + rng.normal(0, .007, (N, 1))); rad = np.minimum(1, f / frad) ** .8 * np.sqrt(np.maximum(f, 200) / 1000)           # few modes low down, many high up; low ones radiate badly
        a = imp[:, None] * g * rad * w(f) * math.sqrt(12 / q); d = (np.pi * f * eta * rng.uniform(.8, 1.3, (N, q)) + base) * (1 + .4 * (f > 2000))
        late = rng.uniform(.04, .45, (N, 1)) / (math.sqrt(1.8 * _PLATE[kind][3][0] * cl) * np.sqrt(f))                                # bending waves: the highs get there first, so a drop is a tiny 'tk-ok', not a click
        ev.add(t[:, None] + late, f, a, d, on[:, None], 0, x[:, None])
    elif kind == "leaves":
        q = 6 if full else 3; f = 230 * np.exp(rng.uniform(0, 1, (N, q)) * 3.3) * rng.lognormal(0, .2, (N, 1)); a = imp[:, None] * rng.normal(0, 1, (N, q)) * w(f) * math.sqrt(6 / q) * (f / 700) ** .25
        ev.add(t[:, None], f, a, 45 + f * rng.uniform(.12, .4, (N, q)), on[:, None], 0, x[:, None])
    elif kind == "water":                                        # nearly every drop ticks; those of about 1 mm, and the big ones, leave a bubble
        big = D > 1.7; has = rng.uniform(0, 1, N) < np.where(big, .75, .45); f = np.where(big, 4600 / D * rng.lognormal(0, .45, N), 4800 * rng.lognormal(0, .4, N)); k = has
        _bub(ev, rng, t[k] + rng.uniform(.004, .03, N)[k] * np.sqrt(D[k]), f[k], (.6 * np.sqrt(imp / r) * (f / 1500) ** -.35)[k] * rng.lognormal(0, .4, N)[k], x[k], .14)
        f = rng.uniform(260, 1500, (N, 3 if full else 1)); ev.add(t[:, None], f, imp[:, None] * .16 * rng.normal(0, 1, f.shape), 150 + f * .6, on[:, None], 0, x[:, None])
    if full and tick > 0:                                        # the splash itself: a few milliseconds, no pitch
        f = 1800 * 7.5 ** rng.uniform(0, 1, (N, 3)); a = imp[:, None] * tick * 4 ** (high * 2 - 1) * rng.normal(0, 1, (N, 3)) * np.sqrt(w(f)); ev.add(t[:, None] + rng.exponential(.0012, (N, 3)), f, a, rng.uniform(700, 2400, (N, 3)), on[:, None], 0, x[:, None])

def rain(length_s, surface="glass_roof", density=.5, seed=0, size_of_place=None, high=.5, height=None, gust=.4, drips=1.0, wash=1.0, width=1.0, gain=1.0, fade=(.02, .3)):
    n = K.n_(length_s); rng = _rng(seed, "rain" + surface); den = np.clip(_ctl(density, n), 0, 1); m = len(den); h0, sz, wet, contact, tick, lev = _pick(_SURF, surface, "surface")
    h = h0 if height is None else height; sz = sz if size_of_place is None else size_of_place; wet = wet if size_of_place is None else 0 if size_of_place <= 0 else max(wet, .05) * (.4 + .6 * sz / max(_SURF[surface][1], .05))
    ev = _Ev(); pan_ = _panels(surface, rng) if surface in _PLATE else None; lam = np.where(den > .002, np.exp(np.interp(den, *_RATE)), 0); SL = 5
    slow = _drift(m, 1 / _CR, 6.5, rng, SL) * .7 + _drift(m, 1 / _CR, 1.7, rng, SL) * .5 + _drift(m, 1 / _CR, 19., rng)[:, None] * .5; g = np.exp(gust * .55 * slow - (gust * .5) ** 2 / 2)
    thin = 1 - .5 * np.clip((den - .6) / .4, 0, 1)               # in a downpour half as many far drops, each a little louder, and half the near ones in less detail: nobody can count them
    def flush(): z = ev.render(n, .1 * K.db(lev), width, 2e-6 + 1e-5 * den ** 2 + 1e-4 * np.maximum(den - .7, 0)); ev.q = []; return z
    y = np.zeros((n, 2))
    for full in (True, False):
        for s in range(SL):                                       # five strips from left to right, each with its own gusts
            t = _poisson(lam / SL * g[:, s] * (1 if full else 6 * wash * thin), rng)
            t = t[t < length_s]; N = len(t); R = 90 * _at(den, t) ** 2.6 + .3; D = np.clip(.35 + rng.gamma(1.5, 1, N) * R ** .21 / 4.1, .35, 4.6)       # Marshall and Palmer, weighted by fall speed
            x = (s + rng.uniform(0, 1, N)) / SL * 2 - 1; r = np.sqrt(rng.uniform(0, 1, N) if full else rng.uniform(1, 7, N)) * 1.3; dist = np.sqrt(1 + r ** 2); x = x * np.clip(r / dist * 1.35, .25, 1); dr = (dist if h0 >= 1 else dist ** 1.2) * (1 if full else np.sqrt(_at(thin, t)))
            k = rng.uniform(0, 1, N) < (_at(thin, t) if full else 0)
            for q in (True, False): _drops(ev, rng, surface, pan_, t[k == q], D[k == q], x[k == q], dr[k == q], q, high, contact, tick)
            if ev.size() > 2e6: y += flush()
    if drips > 0 and n:
        if pan_ or surface == "leaves":                           # water that has run together: a file of small drops along one line
            for t0 in _poisson(np.minimum(lam, 200) ** .5 * .035 * drips * (den > .06), rng):
                k = rng.integers(6, 30); t = t0 + np.cumsum(rng.gamma(2, .5, k) * rng.uniform(.02, .06) * np.linspace(.7, 1.8, k)); x0, x1 = rng.uniform(-1, 1, 2); D = rng.uniform(.8, 1.8) * rng.lognormal(0, .15, k)
                _drops(ev, rng, surface, pan_, t, D, x0 + (x1 - x0) * .3 * np.linspace(0, 1, k), np.full(k, rng.uniform(1.1, 2.2)), True, high, contact, tick)
        store = sg.lfilter([1 / (9 * _CR)], [1, -(1 - 1 / (9 * _CR))], den)                                                         # the gutter fills in seconds and empties in seconds
        for e in range(4 if surface != "water" else 0):                                                                            # edges that drip, each at its own pace and with its own puddle
            x0 = rng.uniform(-1, 1); f0 = rng.uniform(600, 1500); t = rng.uniform(.5, 4) + .5 * e; pace = rng.uniform(.6, 1.6); dst = rng.uniform(1.2, 2.6)
            while t < length_s:
                w = float(_at(store, t))
                if w < .03: t += .5; continue
                c = 1 + (rng.uniform() < .12); tt = t + np.arange(c) * rng.uniform(.07, .14); D = rng.uniform(3.4, 4.6, c); a = .5 * drips / dst * rng.lognormal(0, .3, c)
                fb = f0 * rng.lognormal(0, .16, c); _bub(ev, rng, tt + rng.uniform(.006, .02, c), fb, a * .8, x0, .15); fm = rng.uniform(220, 1900, (c, 5))
                ev.add(tt[:, None], fm, a[:, None] * rng.normal(0, .35, (c, 5)), 60 + fm * .16, .0006, 0, x0); t += max(.16, .33 / w ** 1.2 * pace * rng.lognormal(0, .28))
    y += flush(); return _out(y + _narrow(_room(y, sz, wet, seed) - y, width), fade, 32, gain)

# =====================================================================================================================
# drops into water
# =====================================================================================================================
def drip(times=.5, length_s=None, seed=0, rate=None, pitches=None, size=.5, near=.6, spread=.8, ring=1.0, rise=None, place=.45, wet=.35, gain=1.0, fade=(.005, .1)):
    rng = _rng(seed, "drip"); rate = times if rate is None and (np.isscalar(times) or (len(times) and np.ndim(times[0]) > 0)) else rate
    if rate is None: tt = np.array(sorted(times), float); length_s = (tt[-1] if len(tt) else 0) + 3 if length_s is None else length_s; n = K.n_(length_s)
    else:
        length_s = (10 if np.isscalar(rate) or np.ndim(rate) == 1 else float(rate[-1][0])) if length_s is None else length_s; n = K.n_(length_s); lam = _ctl(rate, n); tt = []; src = [(rng.uniform(.6, 1.5), rng.uniform(0, 1)) for _ in range(3)]
        for w, ph in src:                                         # three leaks, each nearly regular, each wandering
            c = np.cumsum(np.maximum(lam, 0)) / _CR * w / sum(q[0] for q in src) * np.exp(.15 * _drift(len(lam), 1 / _CR, 11, rng)); c = np.maximum.accumulate(c); k = np.arange(int(c[-1] + 2)) + ph; k = k + rng.normal(0, .16, len(k))
            k = k[(k < c[-1]) & (k > c[0])]; tt.append(np.interp(k, c, np.arange(len(c)) / _CR))
        tt = np.sort(np.concatenate(tt))
    N = len(tt); ev = _Ev(); far = _Ev(); sz = np.clip(size + rng.normal(0, .16, N), 0, 1); nr = np.clip(near + rng.normal(0, .22, N), 0, 1); x = rng.uniform(-1, 1, N) * spread
    f = 2600 * (380 / 2600) ** sz * rng.lognormal(0, .10, N)
    tuned = pitches is not None and len(pitches) > 0; rise = (.012 if tuned else .18) if rise is None else rise
    if tuned: f = K.hz([K.p(pitches[i % len(pitches)]) for i in range(N)])
    a = .33 * (.25 + .75 * nr) * (.5 + .5 * sz) * rng.lognormal(0, .18, N); gap = rng.uniform(.006, .022, N) * (.6 + sz)
    for e, g in ((ev, nr ** .7), (far, 1 - .6 * nr)):
        j = _rng(seed, "drop")                                  # the same drops in both, so near and far are one place
        _bub(e, j, tt + gap, f, a * g, x, rise, 1.6 * ring, true=tuned); fi = 400 * 14 ** j.uniform(0, 1, (N, 5)) * (1.4 - .6 * sz[:, None])
        e.add(tt[:, None], fi, (a * g)[:, None] * j.normal(0, .14, (N, 5)), 140 + fi * .3, .0002, 0, x[:, None])                      # the drop meets the water
        k = j.uniform(0, 1, N) < .35; _bub(e, j, (tt + gap + j.uniform(.03, .11, N))[k], (f * (2 if tuned else j.uniform(1.5, 2.7, N)))[k], (a * g * j.uniform(.08, .3, N))[k], x[k] * .9, rise * 1.5, true=tuned)     # a smaller one after it (the octave, when the drops are notes)
        e.add(tt, f * .5, a * g * .10 * sz, 55, .004, 0, x)         # the push of the water around it
    y = ev.render(n); w = _room(far.render(n), place, 1.0, seed) - far.render(n) if wet > 0 else 0
    return _out(y + w * wet * 1.6, fade, 40, gain)

# =====================================================================================================================
# slow water against an edge
# =====================================================================================================================
#                 slap f, slap amount, thump, gurgle, trickle, trickle f, pause, room size, wet
_LAP = {"pool": (520, .9, .75, 1.0, 2.6, 1700, 1.0, .72, .30), "pond": (380, .55, .38, .8, 1.3, 1300, 1.35, .25, .03), "gutter": (560, .3, .2, 1.0, 1.4, 2000, 1.2, .18, .15)}
def lap(length_s, kind="pool", amount=.5, seed=0, width=1.0, size_of_place=None, gain=1.0, fade=(.05, .4)):
    n = K.n_(length_s); rng = _rng(seed, "lap" + kind); am = np.clip(_ctl(amount, n), 0, 1); m = len(am); ev = _Ev(); sf, sa, th, gu, tr, tf, pause, sz, wet = _pick(_LAP, kind, "kind"); sz = sz if size_of_place is None else size_of_place
    def cloud(t0, k, span, f, spr, a, x0, dx, rise, late=1.0):
        u = rng.exponential(1, k) ** late; t = t0 + u * span; fr = f * rng.lognormal(0, spr, k); _bub(ev, rng, t, fr, a * (fr / f) ** -.9 * rng.lognormal(0, .5, k) * np.exp(-u * .35), np.clip(x0 + dx * np.minimum(u, 3) + rng.normal(0, .08, k), -1, 1), rise)
    for side in (-1, 1):                                          # two stretches of edge that never agree
        t = rng.uniform(.1, 2.2)
        while t < length_s:
            grp = 1 + rng.poisson(1.5); s0 = rng.lognormal(0, .3)
            for g in range(grp):
                A = float(_at(am, t))
                if A > .01 and t < length_s:
                    s = s0 * A ** .8 * rng.lognormal(0, .3) * (1 - .12 * g); s = s / (1 + s / 2.5); x0 = side * rng.uniform(.15, .95); dx = rng.normal(0, .3); f = sf * rng.lognormal(0, .2) * (1.25 - .4 * min(s, 1))
                    ft = np.array([rng.uniform(62, 88), rng.uniform(105, 150), rng.uniform(170, 260)]); ev.add(t + rng.uniform(0, .02, 3), ft, np.array([.35, .30, .20]) * th * s * rng.uniform(.6, 1.2, 3), rng.uniform(22, 38, 3) * [1, 1.3, 1.8], rng.uniform(.008, .02), -3, x0)     # water against the wall
                    cloud(t, int(8 + 50 * sa * min(s, 1.5)), .035 + .05 * rng.uniform(), f, .5, .11 * sa * s, x0, dx * .3, .1)                 # the slap: a crowd of bubbles at once
                    k = rng.poisson(3.5 * gu * (.4 + s))
                    if k:                                         # air caught under the edge comes out in gulps
                        tg = t + .15 + rng.uniform(0, .25) + np.cumsum(rng.gamma(5, .2, k) * rng.uniform(.07, .16)); fg = rng.uniform(190, 420) * np.exp(np.cumsum(rng.normal(.03, .09, k))); _bub(ev, rng, tg, fg, .14 * gu * s * rng.lognormal(0, .4, k), np.clip(x0 + dx * .6, -1, 1), .35, 1.2, .004)
                        cloud(t + .2, 3 * k, .35, fg.mean() * 2.4, .35, .035 * gu * s, x0, dx, .3)
                    cloud(t + .25 + rng.uniform(0, .3), rng.poisson(110 * min(tr, 1.5) * (.3 + s)), rng.uniform(.35, .9), tf, .55, .020 * tr * s ** .7, x0, dx, .15, 1.2)               # and the rest runs back
                t += rng.gamma(9, 1 / 9) * rng.uniform(1.0, 2.1) * (1.25 - .5 * A)
            t += rng.gamma(2.5, .4) * 3.0 * pause * (1.4 - .8 * float(_at(am, t)))
    if kind == "gutter":                                          # the stream itself, and the drain that swallows
        for x0 in (-.75, .1, .8):
            z = np.exp(.8 * _drift(m, 1 / _CR, 2.6, rng) + .5 * _drift(m, 1 / _CR, .5, rng) - .4); t = _poisson(am * 170 * z, rng); f = tf * rng.uniform(.7, 1.3) * np.exp(.12 * _at(_drift(m, 1 / _CR, 1.3, rng), t)) * rng.lognormal(0, .6, len(t))
            _bub(ev, rng, t, f, .026 * _at(am, t) ** .5 * (f / tf) ** -.9 * rng.lognormal(0, .55, len(t)), np.clip(x0 + rng.normal(0, .12, len(t)), -1, 1), .2)
        pipe = np.array([205., 418, 655]); xd = rng.uniform(-.5, .5)
        for t0 in _poisson(am * .45, rng):
            k = rng.integers(3, 11); t = t0 + np.cumsum(rng.gamma(4, .25, k) * rng.uniform(.06, .13)); j = rng.choice(3, k, p=[.5, .35, .15]); _bub(ev, rng, t, pipe[j] * rng.lognormal(0, .07, k) * np.linspace(.92, 1.12, k), .10 * rng.lognormal(0, .4, k) * [1, .7, .5][0], xd, .3, 1.1, .005)
    y = ev.render(n, .45, width); return _out(y + _narrow(_room(y, sz, wet, seed) - y, width), fade, 35, gain)

# =====================================================================================================================
# footsteps
# =====================================================================================================================
def _step(s, rng, w, v, foot):
    """one step as a bag of small sounds; t = 0 is where the heel lands (placed .02 s in)."""
    ev = _Ev(); t0 = .02; roll = rng.uniform(.13, .19) * (1.1 - .2 * v); low = 1.15 - .3 * w; J = lambda k, a, b: rng.uniform(a, b, k)
    def thump(t, a, f, on): ev.add(t, np.array([f, f * 1.62, f * 2.7]) * J(3, .94, 1.06), a * np.array([1, .55, .3]) * J(3, .7, 1.2), np.array([34, 48, 70]) * J(3, .8, 1.3), on, -4)
    def body(t, a, lo, hi, k, d0, dk, on): f = lo * (hi / lo) ** J(k, 0, 1); ev.add(t + rng.exponential(.0012, k), f, a * rng.normal(0, 1, k) / math.sqrt(k) * 2 / (1 + (6.28 * f * on) ** 2) ** .6, d0 + dk * f, on)
    def grit(t, span, k, a, lo, hi, on=.00012): u = rng.beta(1.3, 2.2, k) * span; f = lo * (hi / lo) ** J(k, 0, 1); ev.add(t + u, f, a * rng.lognormal(0, .8, k) * np.sign(rng.normal(0, 1, k)), 500 + .5 * f, on)
    if s == "concrete":
        thump(t0, .24 * w * v, 82 * low * J(1, .95, 1.05)[0], .005); body(t0, .40 * v, 170, 1500, 18, 70, .20, .0003); body(t0 + J(1, .004, .009)[0], .16 * v, 900, 5000, 14, 150, .25, .00015); grit(t0 + .01, roll, rng.poisson(50), .009 * v, 1500, 8000)
        t1 = t0 + roll; thump(t1, .09 * w * v, 104 * low, .008); body(t1, .22 * v * J(1, .7, 1.2)[0], 200, 2400, 16, 90, .26, .0005); grit(t1, .14, rng.poisson(70), .009 * v, 1300, 7500)
        if rng.uniform() < .35: grit(t1 + .12, .10, rng.poisson(70), .008 * v, 1200, 6000)                               # a scuff now and then
    elif s == "wet_tile":
        thump(t0, .26 * w * v, 88 * low, .006); body(t0, .16 * v, 170, 900, 10, 70, .3, .0012)
        t1 = t0 + roll * .55; k = 70; u = rng.exponential(.006, k); f = 420 * 9 ** rng.beta(1.3, 2.2, k); ev.add(t1 + u, f, .055 * v * rng.normal(0, 1, k) * (f / 900) ** -.5 * np.exp(-u / .02), 110 + .35 * f, .0003)   # the slap: air and water pressed out
        k = rng.poisson(16); f = 1000 * rng.lognormal(0, .45, k); _bub(ev, rng, t1 + .01 + rng.exponential(.05, k), f, .035 * v * rng.lognormal(0, .5, k) * (f / 1000) ** -.8, 0, .2)
        ts = t1 + J(1, .24, .34)[0]; k = rng.poisson(26); u = np.sort(rng.beta(2.4, 1.2, k)) * .09; f = 520 * np.exp(u / .09 * .9) * rng.lognormal(0, .18, k); _bub(ev, rng, ts + u, f, .032 * v * (u / .09) ** 1.3 * rng.lognormal(0, .4, k), 0, .25)   # the sole lets go: faster and higher, then a pop
        _bub(ev, rng, [ts + .095], [J(1, 620, 980)[0]], [.075 * v * J(1, .5, 1.2)[0]], 0, .4); k = rng.poisson(4); _bub(ev, rng, ts + .12 + J(k, 0, .25), J(k, 1300, 3200), .012 * v * rng.lognormal(0, .4, k), 0)
    elif s == "metal":
        P = .4534 * .004 * 5100 * (((np.arange(1, 13)[:, None]) / .62) ** 2 + (np.arange(1, 20)[None] / 1.05) ** 2).ravel(); P = P[(P > 60) & (P < 4200)] * (1 + .01 * foot); P = P * (1 + np.random.default_rng(int(P.sum())).normal(0, .015, len(P)))
        for t, a, on, d in ((t0, 1, .00045, 1), (t0 + roll, .5, .0009, 1.4)):                                         # the plate rings a little, the foot on it stops it
            g = rng.normal(0, 1, len(P)); ev.add(t, P * rng.normal(1, .003, len(P)), .09 * v * a * g * np.minimum(1, P / 500) ** .9 / (1 + (6.28 * P * on) ** 2) ** .6, (13 + P * .036) * d * rng.uniform(.8, 1.4, len(P)), on); thump(t, .16 * w * v * a, 74 * low, .006); body(t, .09 * v * a, 700, 5000, 12, 120, .25, .0002)
        grit(t0, roll, rng.poisson(30), .008 * v, 1500, 7000)
        if rng.uniform() < .5: body(t0 + roll + J(1, .03, .09)[0], .03 * v, 240, 1300, 8, 40, .08, .0012)                  # a loose edge answers
    elif s == "snow":                                             # ice bonds break one by one while the load rises: heel, roll, toe
        L = J(1, .30, .40)[0]; thump(t0 + .03, .13 * w * v, 76 * low, .022); sq = J(1, 0, 1)[0]
        for a, c, wd, k, f in ((1, .14, .08, 400, 2600), (.5, .42, .13, 260, 3200), (.85, .74, .09, 380, 2300)):
            c, wd, a = c * J(1, .9, 1.1)[0], wd * J(1, .8, 1.25)[0], a * J(1, .7, 1.25)[0]; u = rng.normal(c, wd, rng.poisson(k * (.6 + .5 * w))); u = u[(u > 0) & (u < 1.15)]; k = len(u); fr = f * rng.lognormal(0, .68, k); A = .020 * v * a * rng.pareto(2.6, k).clip(0, 9) * (fr / f) ** -.5
            burst = rng.uniform(0, 1, 14); keep = rng.uniform(0, 1, k) < .45 + .55 * burst[np.minimum((u * 13).astype(int), 13)]; ev.add((t0 + u * L)[keep], fr[keep], (A * np.sign(rng.normal(0, 1, k)))[keep], (260 + .45 * fr)[keep], .00012)        # crunch
            u = rng.normal(c, wd, rng.poisson(26 * w)); u = u[(u > 0) & (u < 1.1)]; k = len(u); fl = rng.uniform(170, 620, k); ev.add(t0 + u * L, fl, .030 * v * a * rng.normal(0, 1, k), 60 + .35 * fl, .002)     # the body of it, packed snow giving way
        for a, c, fs in ((.9, .30, 1.0), (1.1, .66, 1.18)):          # the squeak: stick and slip, 170 to 330 times a second, never quite even
            if rng.uniform() < .2: continue
            f = J(1, 175, 265)[0] * fs; dur = J(1, .05, .12)[0] * (1 + .3 * w); k = int(dur * f); e = np.cumsum(1 / (f * (1 + .22 * np.linspace(-.4, 1, k) + .05 * _drift(k, .004, .02, rng)) * rng.normal(1, .055, k).clip(.7, 1.3))); env = np.sin(np.pi * np.clip(e / max(e[-1], 1e-3), 0, 1)) ** 1.4 * rng.lognormal(0, .4, k)
            for fm, g in ((J(1, 680, 900)[0], 1), (J(1, 1500, 2100)[0], .8), (J(1, 2800, 3900)[0], .4)): ev.add(t0 + c * L + e, fm * rng.normal(1, .05, k), .030 * v * a * g * env * (.5 + sq), fm * .75, .00028)
    else: raise ValueError(f"no surface '{s}': concrete metal snow wet_tile")
    return ev

def steps(times, length_s=None, surface="concrete", weight=.6, seed=0, spread=.10, place=None, wet=None, sources=False, gain=1.0, fade=(.002, .05)):
    ts = [(q if np.ndim(q) else (q, .8)) for q in times]; ts = [(float(q[0]), float(q[1])) for q in ts]; length_s = (max((q[0] for q in ts), default=0) + 1.5) if length_s is None else length_s; n = K.n_(length_s); y = np.zeros((n, 2)); src = []
    for i, (t, v) in enumerate(ts):
        rng = _rng(seed * 1009 + i, "step" + surface); foot = i % 2; v = v * rng.lognormal(0, .10) * (.65 + .58 * weight); m = K.n_(1.1); e = _step(surface, rng, weight * rng.uniform(.9, 1.1) * (1 + .06 * foot), v, foot).render(m, {"concrete": .42, "metal": .55, "snow": .8}.get(surface, .8))[:, 0]
        e = _out(np.stack([e, e], 1), (.002, .15), 34, gain)[:, 0]; src.append((t, e)); j = K.n_(t) - K.n_(.02); a = max(0, -j); b = min(m, n - j)
        if b > a: p = spread * (1 if foot else -1) + rng.normal(0, .02); y[j + a:j + b] += e[a:b, None] * np.array([math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)]) * math.sqrt(2)
    pl, we = {"concrete": (.45, .10), "metal": (.5, .10), "wet_tile": (.6, .14), "snow": (.1, .015)}.get(surface, (.3, .05)); y = _out(_room(y, pl if place is None else place, we if wet is None else wet, seed), fade, 30)
    return (y, src) if sources else y

# =====================================================================================================================
# places where nothing happens
# =====================================================================================================================
_HUSH = {   # colour (Hz, dB per third octave), level dBFS RMS, how much the colour drifts (dB)
    "snowfall": ([(20, -14), (60, -3), (120, 0), (300, -4), (800, -12), (2000, -22), (5000, -30), (12000, -44), (20000, -60)], -60, 3.0),
    "night": ([(20, -12), (60, -2), (150, 0), (350, -3), (800, -8), (1800, -15), (4000, -24), (9000, -36), (20000, -58)], -57, 4.0),
    "still_room": ([(20, -12), (45, -4), (90, 0), (180, -2), (400, -9), (1000, -17), (3000, -27), (8000, -38), (20000, -56)], -60, 3.0),
    "indoors_big": ([(20, -10), (40, -2), (80, 0), (160, -1), (320, -4), (700, -8), (1500, -14), (3500, -24), (8000, -38), (20000, -60)], -56, 3.0)}
def hush(length_s, kind="still_room", seed=0, level=None, life=1.0, move=1.0, gain=1.0, fade=(.5, .8)):
    n = K.n_(length_s); rng = _rng(seed, "hush" + kind); col, lv, dr = _pick(_HUSH, kind, "kind"); lv = lv if level is None else level; T, dt = _frames(n); B = len(_FB); G = np.zeros((T, B, 2)) + _pts(col, _FB)[None, :, None]
    if not n: return K.silence(0)
    W = np.exp(-((np.arange(B)[:, None] - np.linspace(0, B - 1, 8)[None]) / 3.2) ** 2); W /= np.sqrt((W ** 2).sum(1, keepdims=True))
    for tau, a in ((13., .75), (4.1, .55), (1.1, .30)):              # broad tides in the colour, left and right only partly together
        c = _drift(T, dt, tau, rng, 8) @ W.T
        for ch in range(2): G[:, :, ch] += move * dr * a * (.7 * c + .7 * (_drift(T, dt, tau, rng, 8) @ W.T))
    x = _air(n, G, rng, .2); x *= K.db(lv) / max(math.sqrt((x ** 2).mean()), 1e-12); ev = _Ev(); P = lambda r: _poisson(np.full(int(length_s * _CR) + 1, r * life), rng); k_ = K.db(lv)
    if kind == "snowfall":                                         # flakes: ticks too soft to count
        t = P(9); k = len(t); ev.add(t, rng.uniform(1800, 7500, k), k_ * .16 * rng.pareto(3, k).clip(0, 6), rng.uniform(350, 1200, k), .0004, 0, rng.uniform(-1, 1, k))
        for t0 in P(.05): k = 40; f = rng.uniform(250, 1400, k); ev.add(t0 + rng.beta(2, 3, k) * .4, f, k_ * .5 * rng.normal(0, .5, k), 50 + .4 * f, .003, 0, rng.uniform(-1, 1))     # some slides off a branch
    if kind == "night":
        t = P(1.6); k = len(t); f = rng.uniform(700, 4200, k); ev.add(t, f, k_ * .30 * rng.pareto(3, k).clip(0, 5), 120 + .3 * f, .0006, 0, rng.uniform(-1, 1, k))
        for t0 in P(.045): k = 25; f = rng.uniform(1200, 4500, k); ev.add(t0 + rng.beta(2, 3, k) * .7, f, k_ * .35 * rng.normal(0, .6, k), 150 + .35 * f, .0008, 0, np.clip(rng.uniform(-1, 1) + rng.normal(0, .15, k), -1, 1))   # one leaf along the ground
    if kind == "still_room":                                        # wood and plaster settling
        for t0 in P(.13):
            q = rng.integers(3, 6); a = k_ * 2.4 * rng.lognormal(-.3, .6); x0 = rng.uniform(-1, 1)
            for j in range(1 + (rng.uniform() < .3)): f = rng.uniform(190, 420) * np.array([1, 2.3, 3.9, 6.1, 8.7])[:q] * rng.uniform(.93, 1.07, q); ev.add(t0 + j * rng.uniform(.04, .2), f, a * rng.uniform(.3, 1, q) / np.arange(1, q + 1) ** .7, 45 + .11 * f, .0009, 0, x0)
    y = ev.render(n)
    if kind == "indoors_big":                                       # something far off, once in a while, and the hall answers
        for t0 in P(.09): q = 6; f = rng.uniform(80, 900, q); ev.add(t0 + rng.uniform(0, .05, q), f, k_ * 5 * rng.normal(0, .5, q) * (f / 200) ** -.5, 25 + .1 * f, .004, 0, rng.uniform(-1, 1))
        y = ev.render(n); y = _room(y, .95, 1.5, seed) - .75 * y
    return _out(x + y, fade, 24, gain)

# =====================================================================================================================
# thunder
# =====================================================================================================================
@njit(cache=True, nogil=True)
def _nwaves(out, t, a, T, gl, gr):
    """N-shaped pressure waves: a jump up, a straight line down through zero, a jump back. Jumps are placed between samples."""
    n = out.shape[0]
    for m in range(len(t)):
        i0 = int(math.ceil(t[m])); i1 = int(math.floor(t[m] + T[m]))
        for i in range(max(i0 - 1, 0), min(i1 + 2, n)):
            u = (i - t[m]) / T[m]; c = min(max(i - t[m] + .5, 0.0), 1.0) * min(max(t[m] + T[m] - i + .5, 0.0), 1.0)
            v = a[m] * (1 - 2 * min(max(u, 0.0), 1.0)) * c; out[i, 0] += v * gl[m]; out[i, 1] += v * gr[m]

def _bolt(rng, km, n, soft):
    """one lightning channel, wandering up and then along the cloud; every piece of it is heard when its sound arrives."""
    N = int(330 * (1 + .1 * np.clip(km - 4, 0, 10))); up = rng.uniform(3.5, 5.5); az = rng.uniform(0, 2 * np.pi); st = .02; v = np.array([0, 0, 1.0]); q = np.array([rng.normal(0, .15) * km, km, 0.0]); pts = [q]; cloud = np.array([np.cos(az), np.sin(az), .02])
    for i in range(N):
        h = 1 / (1 + math.exp(-(pts[-1][2] - up) * 3)); v = .82 * v + .18 * ((1 - h) * np.array([0, 0, 1.0]) + h * cloud) * 1.4 + rng.normal(0, .30, 3); u = v / np.linalg.norm(v); q = pts[-1] + st * u * (1 + h); q[2] = abs(q[2]); pts.append(q)
    p = np.array(pts); sub = np.concatenate([p[:-1] + np.diff(p, axis=0) * s for s in (0, .33, .67)]); dirv = np.tile(np.diff(p, axis=0), (3, 1)); sub = sub + rng.normal(0, .004, sub.shape); r = np.maximum(np.linalg.norm(sub, axis=1), .08)
    cosv = np.abs((dirv * sub).sum(1)) / (np.linalg.norm(dirv, axis=1) * r); a = (1 - cosv ** 2) ** 2 / r * rng.lognormal(0, .5, len(r)); T = np.clip(.0075 * r ** .28, .003, .016) * rng.lognormal(0, .35, len(r)); t = r / .340; t0 = t.min(); t = t - t0; x = np.clip(sub[:, 0] / r * 1.6 + rng.normal(0, .15, len(r)), -1, 1)
    tt, aa, TT, xx, rr = [t], [a], [T], [x], [r]; dly = 0
    for k in range(rng.integers(1, 4)): dly += rng.uniform(.035, .11); tt.append(t + dly); aa.append(a * rng.uniform(.25, .65)); TT.append(T * .8); xx.append(x); rr.append(r)       # the later strokes down the same path
    tear = (1 - soft) * np.clip(1.6 - km, 0, 1)
    if tear > 0:                                                    # near: the branches, short and many, tear before and into the clap
        k = 900; tt.append(np.abs(rng.normal(.10, .16, k)) + rng.exponential(.12, k)); aa.append(tear * .30 * a.max() * rng.lognormal(0, .7, k) * np.exp(-tt[-1] / .35)); TT.append(rng.uniform(.0004, .0016, k)); xx.append(np.clip(rng.normal(x[0], .4, k), -1, 1)); rr.append(np.full(k, max(km, .1)))
    t, a, T, x, r = (np.concatenate(z) for z in (tt, aa, TT, xx, rr)); a = a * np.interp(t, [10, 17], [1, 0]) ** 1.5; y = np.zeros((n, 2)); fc = np.clip(2600 / r ** 1.1, 110, 9000); e = [100, 170, 280, 480, 900, 2000, 9001]
    for lo, hi in zip(e[:-1], e[1:]):                               # air takes the top away, more for the pieces further off
        k = (fc >= lo) & (fc < hi)
        if k.any():
            b = np.zeros((n, 2)); q = x[k]; _nwaves(b, (t[k] + .01) * SR, a[k], T[k] * SR, np.cos((q * .7 + 1) * np.pi / 4), np.sin((q * .7 + 1) * np.pi / 4)); y += sg.sosfilt(sg.butter(1, min(math.sqrt(lo * hi), 9000), "low", fs=SR, output="sos"), sg.sosfilt(sg.butter(1, min(math.sqrt(lo * hi) * 1.6, 12000), "low", fs=SR, output="sos"), b, axis=0), axis=0)
    b = np.zeros((n, 2)); _nwaves(b, (t + .01) * SR, a, T * SR, np.cos((x * .9 + 1) * np.pi / 4), np.sin((x * .9 + 1) * np.pi / 4)); return y, b

def thunder(length_s, distance_km=4.0, seed=0, soft=1.0, times=None, every=22.0, tail=1.0, mids=1.0, gain=1.0, fade=(.01, 1.0)):
    n = K.n_(length_s); rng = _rng(seed, "thunder"); D = _ctl(distance_km, n); y = np.zeros((n, 2)); bp = lambda x, *w: sg.sosfilt(sg.butter(4, w, "band", fs=SR, output="sos"), x, axis=0)
    if times is None: times = [0.0] if np.isscalar(distance_km) else list(np.maximum(np.cumsum(rng.gamma(6, every / 6, int(length_s / every * 2) + 2)) - every * .8, 0))
    for i, t0 in enumerate(times):
        if t0 >= length_s or t0 < 0: continue
        r = _rng(seed * 131 + i, "bolt"); km = max(float(_at(D, t0)), .1); m = K.n_(23); b, raw = _bolt(r, km, m, soft); g = np.arange(m) / SR; s = b * .6 + b[:, ::-1] * .4
        lo = sg.sosfilt(sg.butter(1, 420 / (1 + km / 12), "low", fs=SR, output="sos"), s, axis=0); w = _room(lo, 1.0 + .015 * min(km, 10), 1.0, seed * 7 + i, 1.5) - lo; b = b + tail * (.9 + .12 * min(km, 8)) * w     # ground, clouds and hills send it back
        if mids > 0:                                               # the growl of the reflections, 180..650 Hz, kept in proportion to the body so that it exists on small speakers
            h = bp(sg.sosfilt(sg.butter(1, 260, "low", fs=SR, output="sos"), raw, axis=0), 180, 650); h = _room(h, .9, 1.0, seed * 7 + i + 3, 1.5) - .6 * h; q = lambda x: math.sqrt((x ** 2).mean()) + 1e-15; want = K.db(-11 - .2 * min(km, 20)) * q(bp(b, 45, 130)); have = q(bp(b, 180, 650))
            b = b + h * mids * math.sqrt(max(want ** 2 - have ** 2, 0)) / q(h)
        if soft > 0: u = np.clip(g / 2.6, 0, 1); u = (u * u * (3 - 2 * u)) ** 1.3; b = b * ((1 - soft) + soft * u)[:, None]
        def env(w):                                                # loudness over w seconds, 100 times a second
            q = np.pad((b ** 2).mean(1), (0, -m % 480)).reshape(-1, 480).mean(1); wn = np.hanning(int(w * 100) + 3); return np.sqrt(np.maximum(np.convolve(q, wn / wn.sum(), "full")[len(wn) // 2:][:len(q)], 1e-14))
        up = lambda c: np.interp(np.arange(m) / 480 - .5, np.arange(len(c)), c)[:, None]
        tgt = K.db(np.interp(math.log(km), np.log([.2, 1, 3, 8, 20]), [-16, -18, -22, -28, -36]) - 3 * soft)
        for w in (.4, .07): e = env(w); q = .5 * np.sqrt((e ** 4).sum() / (e ** 2).sum()); b *= up((1 + (e / q) ** 2) ** (-.25 * (.3 + .7 * soft)))                      # the big claps held a little
        if soft > 0:                                               # and none of them comes up suddenly: a limit on how fast the loudness may climb
            L = 20 * np.log10(env(.12)); L = np.maximum(L, L.max() - 50); c = np.empty(len(L)); z = L[0] - 1e-9
            for q in range(len(L)): z = min(L[q], z + .20 / soft); c[q] = z - L[q]
            b *= K.db(up(c))
        e = env(.4); b *= tgt / max(math.sqrt((e[e > .5 * e.max()] ** 2).mean()), 1e-12)       # level set by the distance
        k = K.n_(1.5); b[-k:] *= np.linspace(1, 0, k)[:, None] ** 2; j = K.n_(t0); y[j:j + m] += b[:n - j]
    a = np.abs(y); y = np.where(a > .4, np.sign(y) * (.4 + .35 * np.tanh((a - .4) / .35)), y)
    return _out(y, fade, 26, gain)

# =====================================================================================================================
# wind
# =====================================================================================================================
def _whistle(n, f, a, bw, rng):
    """a tone made of narrow noise: pitch follows f, loudness a (both at control rate); its own amplitude and phase wander bw Hz wide."""
    k = n // 48 + 4; z = _drift(k, .001, .16 / bw, rng, 2); i = np.arange(n) / 48; zz = np.interp(i, np.arange(k), z[:, 0]), np.interp(i, np.arange(k), z[:, 1]); c = np.arange(len(f)) * 480.
    ph = 2 * np.pi * np.cumsum(np.interp(np.arange(n), c, f)) / SR; return np.interp(np.arange(n), c, a) * (zz[0] * np.cos(ph) + zz[1] * np.sin(ph)) * .7

def wind(length_s, strength=.4, kind="open", seed=0, gust=.5, width=1.0, pitches=None, gain=1.0, fade=(.3, .6)):
    _pick(dict.fromkeys(("open", "trees", "gap")), kind, "kind"); n = K.n_(length_s); rng = _rng(seed, "wind" + kind); S = np.clip(_ctl(strength, n), 0, 1); m = len(S); T, dt = _frames(n, 2048); ft = np.minimum((np.arange(T) * dt * _CR).astype(int), m - 1); dirn = rng.choice([-1, 1])
    if not n: return K.silence(0)
    walk = 230 if kind == "trees" else 70; pad = 400; base = _drift(m + 2 * pad, 1 / _CR, 7.5, rng) * .7 + _drift(m + 2 * pad, 1 / _CR, 2.3, rng) * .5; loc = lambda x: np.exp(gust * (.42 * base[pad + int(-dirn * x * walk) + np.arange(m)] + .16 * _drift(m, 1 / _CR, 1.3, rng) + .10 * _drift(m, 1 / _CR, .35, rng)) - gust * .15)
    lvl = lambda u: 34 * np.log10(np.maximum(u, 1e-3)) - 60 * np.clip(.03 - u, 0, .03) / .03              # loudness against speed (u = 0..1 of a gale)
    x = np.zeros((n, 2)); ev = _Ev()
    if kind in ("open", "gap"):
        G = np.zeros((T, len(_FB), 2)); W = [_drift(T, dt, 1.9, rng, len(_FB)) for _ in range(2)]
        for ch, px in enumerate((-1, 1)):
            u = np.clip(S * loc(px * width), 0, 1.6)[ft]; fc = 150 + 700 * u ** 1.2; o = np.log2(_FB[None] / fc[:, None]); G[:, :, ch] = lvl(u)[:, None] - np.logaddexp(0, o * 1.6) * 4.2 - 5 * np.clip(-np.log2(_FB / 75), 0, 9) + 1.3 * W[ch]
        x += _narrow(_air(n, G, rng, .15, 2048), width) * .026 * (1 if kind == "open" else .45)
    if kind == "trees":
        G = np.full((T, len(_FB), 2), -160.); P = np.zeros((T, len(_FB), 2))
        for i, px in enumerate(np.linspace(-1, 1, 5)):
            px = px + rng.normal(0, .08); u = np.clip(S * loc(px * width), 0, 1.6); uf = u[ft]; pk = rng.uniform(1700, 3400); top = rng.uniform(.8, 1.2); near = rng.uniform(.6, 1.2)
            L = lvl(uf)[:, None] + 20 * math.log10(near) + 10 * np.log10(np.exp(-(np.log2(_FB[None] / (pk * (.75 + .4 * uf[:, None]))) / 1.35) ** 2) * .8 * top + np.exp(-(np.log2(_FB[None] / (230 + 120 * uf[:, None])) / 1.5) ** 2) * .55 + 1e-7) + 1.6 * _drift(T, dt, .8, rng, len(_FB))
            a = (np.clip(px * width, -1, 1) * .8 + 1) * math.pi / 4; P[:, :, 0] += 10 ** (L / 10) * math.cos(a) ** 2; P[:, :, 1] += 10 ** (L / 10) * math.sin(a) ** 2
            t = _poisson(380 * u ** 1.6 * (S > .01), rng); k = len(t); f = pk * rng.lognormal(.1, .45, k); ev.add(t, f, .0086 * near * _at(u, t) ** .8 * rng.pareto(2.8, k).clip(0, 7) * np.sign(rng.normal(0, 1, k)) * (f / 2500) ** -.6, 180 + .28 * f, .0003, 0, np.clip(px + rng.normal(0, .14, k), -1, 1) * width)   # single leaves
        x += _narrow(_air(n, 10 * np.log10(P + 1e-16), rng, .15, 2048), width) * .015
    if kind == "gap":                                               # each gap sings when the wind speed fits its size, and slides a little with it
        fs = K.hz([K.p(q) for q in pitches]) if pitches is not None else np.sort(rng.uniform(.88, 1.12, 5) * np.array([215, 330, 470, 700, 1020])); y = np.zeros((n, 2))
        for i, f in enumerate(fs):
            px = rng.uniform(-.9, .9); u = np.clip(S * loc(px * width), 0, 1.6); want = 260 + 760 * u; fit = np.exp(-(np.log2(want / f) / .42) ** 2 * 1.0); a = fit * u ** 1.3 * .085 * (f / 400) ** -.4; bend = f * (1 + (.05 if pitches is None else .006) * np.clip(np.log2(np.maximum(u, .01) / max(S.mean(), .01)) - .15, -1, 1)) * (1 + (.004 if pitches is None else .002) * _drift(m, 1 / _CR, .25, rng))
            q = np.clip(.45 + .85 * _drift(m, 1 / _CR, 3.7, rng), 0, 1); a = a * 1.25 * (1 - min(gust * 2, 1) * (1 - q * q * (3 - 2 * q)))        # every gap falls silent now and then: the wind turns
            s = _whistle(n, bend, a, 3.5 + f * .012, rng) + _whistle(n, bend * 2.01, a * .14 * u, 9 + f * .03, rng); g = (px * width * .8 + 1) * math.pi / 4; y += s[:, None] * np.array([math.cos(g), math.sin(g)])
        x += y + _narrow(_room(y, .35, .25, seed) - y, width)
    x += ev.render(n, 1.0)
    return _out(x, fade, 28, gain)

# =====================================================================================================================
# self test
# =====================================================================================================================
def _oct(x, lo, hi): return sg.sosfilt(sg.butter(4, [lo, hi], "band", fs=SR, output="sos"), np.asarray(x, float), axis=0)
def _selftest():
    import time
    bad = []; dB = lambda v: 20 * math.log10(float(v) + 1e-12); rms = lambda x: dB(np.sqrt((np.asarray(x, float) ** 2).mean()))
    def ok(c, name, msg=""):
        print(f"{'ok  ' if c else 'FAIL'} {name:34s} {msg}", flush=True)
        if not c: bad.append(name)
    def click(x):                                                  # the largest jump of the second difference against its own loud level: a cut in the wave shows as a lone spike
        d = np.abs(np.diff(x.astype(float).mean(1), 2)); w = np.sort(d)[-max(8, len(d) // 20000):]; return dB(w[-1] / (w[0] + 1e-12))
    def common(name, x, L, lo=-90, corr=.6, rich=True):
        c = lambda a, b: float(np.corrcoef(_oct(x, a, b).T)[0, 1]); m = lambda a, b: rms(_oct(x, a, b).mean(1)) - rms(_oct(x, a, b)); l, h, ml, mm = c(35, 100), c(1000, 4000), m(35, 100), m(250, 4000)
        ok(x.shape == (K.n_(L), 2) and x.dtype == F32 and np.isfinite(x).all() and max(np.abs(x[0]).max(), np.abs(x[-1]).max()) < 1e-6 and np.abs(x).max() < .95 and dB(np.abs(x.mean(0)).max()) < -90 and l > .98 and ml > -.1 and h < corr and mm > -4,
           name, f"rms {rms(x):.1f} peak {dB(np.abs(x).max()):.1f} dBFS, L/R corr {l:.2f} at 35-100 Hz, {h:.2f} at 1-4 kHz, mono sum {ml:.1f} / {mm:.1f} dB, dc {dB(np.abs(x.mean(0)).max()):.0f}")
    rain(.3); steps([.1], .3)
    for s in _SURF:
        t = time.time(); x = rain(12, s, .7, 3); t = time.time() - t; common("rain " + s, x, 12); b = _oct(x[:, 0], 1000, 4000); e = (b[:len(b) // 240 * 240].reshape(-1, 240) ** 2).mean(1); g = np.random.default_rng(0).standard_normal(len(b)); g = _oct(g, 1000, 4000); q = (g[:len(g) // 240 * 240].reshape(-1, 240) ** 2).mean(1)
        k = lambda v: float(((v - v.mean()) ** 4).mean() / v.var() ** 2); f = [rms(_oct(x, a, 2 * a)) for a in (1000, 2000, 4000, 8000)]
        ok(k(e) > 1.6 * k(q) and all(np.diff(f) < 0) and f[0] - f[3] < 60 and t < 5, "  grains, falling top, speed", f"5 ms envelope kurtosis {k(e):.0f} (noise {k(q):.1f}); octaves from 1 kHz {' '.join(f'{v:.0f}' for v in f)} dB; {t / 12 * 60:.1f} s per minute")
    x = rain(20, "glass_roof", .1, 3); e = np.sqrt(np.convolve((x.astype(float) ** 2).mean(1), np.ones(480) / 480, "same"))[::240]; ok(dB(np.abs(x).max()) - rms(x) > 18 and np.percentile(e, 20) < .12 * np.percentile(e, 98), "rain .1 is single drops", f"crest {dB(np.abs(x).max()) - rms(x):.0f} dB, gaps {dB(np.percentile(e, 20) / np.percentile(e, 98)):.0f} dB under the drops")
    x = rain(60, "tin_roof", .6, 3); e = (_oct(x[:, 0], 500, 4000) ** 2)[:SR * 60].reshape(-1, 480).mean(1); e -= e.mean(); a = np.correlate(e, e, "full")[len(e) - 1:]; a = a / a[0]; ok(a[100:4500].max() < .25, "no loop in a minute of rain", f"largest repeat of the envelope after 1 s: {a[100:4500].max():.2f} (a loop gives 1)")
    x = rain(30, "tin_roof", [(0, .5), (6, 0)], 3, drips=1); y = rain(6, "tin_roof", 0, 3); ok(np.abs(y).max() == 0 and np.abs(x[-SR:]).max() < 10 ** (-90 / 20) * 40 and rms(x[SR * 7:SR * 12]) < rms(x[:SR * 5]) - 8, "rain stops, gutters go on", f"before {rms(x[:SR * 5]):.0f}, just after {rms(x[SR * 7:SR * 12]):.0f} dBFS; density 0 is digital zero")
    x = drip([.5], 3, 3, pitches=[81], near=1, wet=0); common("drip", drip(.8, 12, 3), 12, corr=1.01); f = np.fft.rfftfreq(1 << 17, 1 / SR); i = K.n_(.5); X = np.abs(np.fft.rfft(x[i:i + K.n_(.3)].mean(1), 1 << 17)); p = f[X.argmax()]; ce = 1200 * math.log2(p / K.hz(81))
    e = np.abs(sg.hilbert(_oct(x.mean(1), 700, 1100))); j = int(e.argmax()); t60 = 3 * (np.argmax(e[j:] < e[j] / 10) / SR); ok(abs(ce) < 20 and .04 < t60 < .35 and rms(x[-SR:]) < -90, "  A5 drop", f"{ce:+.0f} cents, dies in {t60 * 1000:.0f} ms (T60), last second {rms(x[-SR:]):.0f} dBFS")
    ce = []
    for q in (64, 69, 76, 81): x = drip([.2], 2, q, pitches=[q], ring=2, near=1).mean(1); X = np.abs(np.fft.rfft(x, 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1 / SR); w = abs(f / K.hz(q) - 1) < .2; ce.append(1200 * math.log2(f[w][X[w].argmax()] / K.hz(q)))
    ok(max(map(abs, ce)) < 9, "  notes with ring=2", " ".join(f"{v:+.0f}" for v in ce) + " cents")
    for k in _LAP: x = lap(16, k, .6, 3); common("lap " + k, x, 16)
    x = lap(60, "pool", .5, 4); e = np.sqrt((_oct(x, 600, 4000) ** 2).reshape(-1, 4800, 2).mean(1)); v = e.max(1); il = 20 * np.log10(e / v[:, None] + 1e-9)[v > .1 * v.max()]; il = np.abs(il[:, 0] - il[:, 1]); ok(np.median(il) > 2 and np.percentile(v, 15) < .15 * np.percentile(v, 95), "  groups and pauses", f"left and right differ by {np.median(il):.1f} dB (median), pauses {dB(np.percentile(v, 15) / np.percentile(v, 95)):.0f} dB under the slaps")
    for s in ("wet_tile", "snow", "concrete", "metal"):
        x, src = steps([.3 + .9 * i for i in range(6)], 6.5, s, .6, 3, sources=True); common("steps " + s, x, 6.5, corr=1.01); a = np.stack([z for _, z in src]); a = a / np.sqrt((a ** 2).sum(1, keepdims=True)); c = np.abs(a @ a.T)[np.triu_indices(6, 1)].max(); ok(c < .8 and rms(x[-K.n_(.3):]) < -58, "  every step different", f"most alike pair correlates {c:.2f}")
    for k in _HUSH:
        x = hush(20, k, 3); common("hush " + k, x, 20); e = _oct(x[:, 0], 100, 400)[:SR * 20].reshape(-1, SR); v = 20 * np.log10(e.std(1)[1:-1]); ok(-64 < rms(x) < -54 and v.max() - v.min() > 2, "  quiet and never still", f"100-400 Hz moves over {v.max() - v.min():.1f} dB second by second")
    c0 = []
    for km in (.5, 3, 10):
        x = thunder(18, km, 3); common(f"thunder {km} km", x, 18, corr=1.01); P = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); c0.append(float((P * f).sum() / P.sum())); e = 20 * np.log10(np.sqrt(np.convolve((x.astype(float) ** 2).mean(1), np.hanning(K.n_(.2)) / K.n_(.1), "same"))[::480] + 1e-6); u = e > e.max() - 40; r = float((e[10:] - e[:-10])[u[:-10]].max() * 10)
        sm = rms(_oct(x, 180, 700)) - rms(_oct(x, 40, 120)); ok(sm > -26 and rms(x[:K.n_(.1)]) < rms(x) - 25 and r < 65, "  soft start, small speakers", f"fastest rise {r:.0f} dB/s, 180-700 Hz {sm:.0f} dB against 40-120 Hz")
    ok(c0[0] > c0[1] > c0[2] and c0[2] < 110, "  farther is darker", "centre of the spectrum " + " ".join(f"{v:.0f}" for v in c0) + " Hz at .5, 3, 10 km"); x = thunder(8, .4, 3, soft=0); y = thunder(8, .4, 3); z = lambda x: rms(_oct(x[:SR], 1500, 8000)) - rms(_oct(x[:SR], 40, 120)); ok(z(x) > z(y) and np.abs(x[:K.n_(.5)]).max() > 5 * np.abs(y[:K.n_(.5)]).max(), "  soft=0 cracks and tears")
    for k in ("open", "trees", "gap"): x = wind(16, .5, k, 3); common("wind " + k, x, 16, corr=.9 if k == "gap" else .6)
    a, b = wind(8, .15, "open", 3, gust=0), wind(8, .8, "open", 3, gust=0); ok(12 < rms(b) - rms(a) < 32, "  stronger is louder", f"{rms(b) - rms(a):.0f} dB from .15 to .8")
    for fn, a in ((rain, ()), (lap, ()), (hush, ()), (thunder, ()), (wind, ()), (drip, (1.,))):
        g = (lambda s, L=1.5: fn(*a, L, seed=s)) if a else (lambda s, L=1.5: fn(L, seed=s)); ok(np.array_equal(g(1), g(1)) and g(1).shape == (72000, 2) and g(1, .05).shape == (2400, 2) and g(1, 0.).shape == (0, 2), "same seed, same sound; any length", fn.__name__)
    ok(all(np.abs(np.diff(x, axis=1)).max() < 1e-6 for x in (rain(2, width=0), lap(4, width=0), wind(2, width=0), wind(2, .5, "trees", width=0))) and np.abs(wind(20, 1, gust=1)).max() < .95 and rain(.001).shape == (48, 2) and drip().shape == (480000, 2), "width 0 is mono, a gale stays under 0 dBFS")
    c = {n: click(x) for n, x in (("rain", rain(6, "window", .3, 5)), ("lap", lap(8, "pool", .6, 5)), ("wind", wind(6, .5, "gap", 5)), ("thunder", thunder(10, 2, 5)), ("snow", steps([1, 2], 3.5, "snow")))}; ok(max(c.values()) < 24, "no clicks", "worst jump over the loud ones, dB: " + " ".join(f"{k} {v:.0f}" for k, v in c.items()))
    print("nature: all good" if not bad else f"nature: FAIL {bad}"); return not bad

if __name__ == "__main__":
    import sys
    sys.exit(0 if _selftest() else 1)
