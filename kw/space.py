"""kw/space.py: real places and positions for loudspeakers, width that survives mono, very long smooth reverbs.   from kw import space as S

Every function: audio in = mono or (n,2) at 48 kHz, audio out = a new (n,2) float32. Deterministic (seed=). PATH parameters as in kw.fx:
a number or [(t_seconds, value[, shape]), ...] with shapes 'lin' 'smooth' 'in' 'out' 'hold'.
LENGTH: put, spread and halo return input + tail, ending where everything is under -100 dBFS, faded. tail=0 keeps the input length, tail=3 gives exactly
three seconds more. The tail carries on over whatever comes next: place the result with core.place and let it ring.

POSITIONS are metres FROM THE LISTENER: (x right, y ahead, z height above the floor). (0, 4, 1.5) = four metres ahead at head height, (-3, -2, 1) = left and
    behind, low. Without z it is 1.5. Moving = a path of positions: [(0, (-3, 2, 1.5)), (8, (4, 9, 1.5), 'smooth'), ...]. Corners are rounded over 0.4 s and nothing travels
    faster than vmax (12 m/s). Positions outside the walls stop at the wall: room('chapel').box() says how far you can go.
    Everything is made of level, tone and reflections. Both channels get each sound at the same moment, so a driver who sits off centre still
    gets the place, and mono loses nothing by cancellation. Below 110 Hz direct sound, reflections and tails are (nearly) mono; full width from 250 Hz.

put(x, room='pool_hall', pos=(0, 4, 1.5), listener=None, wet=PATH 1, dry=PATH 1, early=PATH 1, late=PATH 1, q=2, height=.5, width=1, doppler=1, far=1,
    near=.4, travel=False, span=1.5, vmax=12, tail='auto', parts=False, seed=0)
    x at a place in a room. wet=1 is what physics gives, and real halls are very wet: START WITH the wet of the table below.
    Level: x comes back unchanged at `ref` metres (each room has its own, see the table), 6 dB less per doubling. far=.5 makes that 3 dB, for long
        journeys that must stay audible. Closer than ref is louder: 1 m in the pool hall is +9 dB. The late tail hardly changes with distance: that is
        what makes far things sound far. To come nearer, move the source, do not turn it up.
    early, late scale the reflections and the tail apart (more early = closer to a wall, more late = bigger).   q: how much the source beams at you:
        1 = a bell or a crowd, 2 = voice, piano, 5 = a horn. Higher = drier.
    height 0..1: tone cues for above (+6 dB at 8 kHz at 1), behind (+3 dB at 1 kHz, less treble) and below. A cue, not a trick: it needs content at 8 kHz
        and it works together with the first reflections, which always come from the true places. .5 is gentle, 1 for bells and birds overhead.
    doppler 1 = nature's: walking pace is 6 cents. MOVING A HELD NOTE OR CHORD: USE doppler=0. With 1, direct sound, reflections and tail slide past each
        other and every steady partial flutters, one or two holes a second, 20 dB deep and more (as in a real hall, and ugly under a tune). With 0
        only level, tone and side move: flutter under .5 dB. Keep 1 for steps, voices, bells, engines, birds.
    travel=True keeps the time of flight (29 ms per 10 m). By default the nearest point of the path is on the beat.   near: metres within which it stops
        getting louder.   span: metres between the two channels of a stereo x (at most .4 of the room's width); they arrive together, so nothing combs.   listener=(x from the left wall, y from the back wall, ear height).
    parts=True returns (sum, {'direct', 'early', 'late'}).
        y = S.put(piano, 'pool_hall', (1.5, 5, 1), wet=.4)            y = S.put(steps, 'chapel', S.walk([(-3, 2), (0, 9), (3, 12)], 1.0), wet=.5)

    room          size m         RT60 125 / 1k / 8k s   ref m  try wet
    pool_hall     16 x 36 x 9    5.0  4.2  1.5          3      .3-.5   tiles, glass roof, water below. Hum and slow piano; speech drowns past 4 m
    chapel        9 x 19 x 8.5   2.7  2.2  .85          3      .4-.7   plaster, wood. The safe one for voices and strings
    great_hall    38 x 92 x 31   10   8.5  2.0          6      .6-1    for enormous slow music; first reflections come late, so notes stay clear. Held notes
                                                                       pile up to +5 dB at .8: for organ and strings .4-.6
    van           1.75 x 3.3 x 1.35  .28 .2 .1          .7     .4-.8   padded metal box; standing waves at 50-260 Hz are the room
    small_tiled   2.4 x 3.3 x 2.5    .8 1.15 .55        1      .2-.4   hard and close
    courtyard     11.5 x 9 x 6       1.2 1.05 .4            2      .3-.6   four stone walls and no roof: short, then really silent
    ruin          70 x 82 x 24       2.6  2.7  .9           5      .5-1    a cathedral without its roof: the walls slap back late, from both sides and the far end. early=2 for more slap
    open_valley   outdoors                              5      1       ground, strong air loss, four hillsides answering after .8 1.4 2 2.9 s, 31-45 dB down and dark (late=3 to hear them)
    snow          outdoors                              3      1       nothing comes back. Use it next to a hall: the change is the effect

spread(items, room, length=None, ...same as put)     many sounds in one place at once: items = [(audio, pos[, t[, gain]]), ...]. One shared tail, so 300 drops
    cost seconds. Equal to the sum of the single puts.       y = S.spread([(drop, (rng.uniform(-6, 6), rng.uniform(1, 25), 3), t) for t in times], 'pool_hall', wet=.6)
walk(points, speed=1.1, loop=False, seed=0, start=0) -> path      someone's way through these (x, y[, z]) points: rounded, slightly uneven, eases in and out.
room(name, **change) -> Room      a preset, changed: S.room('pool_hall', rt=2.5, alive=0).  .box() .rt60(hz) .critical() (metres at which tail = direct)
Room(size, rt, listener=None, ref=2, scatter=.3, faces=(left, right, back, front, floor, ceiling), air=1, alive=.3, modal=0, ground=None, hills=(), smear=1, seed=0)
    your own. rt: seconds, seven octave values 125 Hz .. 8 kHz, or {Hz: s}. faces: how much each absorbs compared with the others. scatter .1 mirror
    walls .. .5 broken up. alive: slow wandering of the reflections and the tail (0 = frozen). modal: below this many Hz the tail is the standing waves of the box
    (small rooms only). size=None is outdoors: ground = reflection per octave, hills = [(delay s, pan, blur s, dB), ...].
        S.put(x, S.Room((5, 7, 3), (.9, .8, .7, .6, .55, .5, .4)), (1, 2, 1.4), wet=.5)

widen(x, amount=PATH .6, lo=180, move=.3, seed=0)     a mono or narrow sound fills the width. Only the side signal changes: L+R is bit for bit what it was (within
    rounding), nothing below lo is touched. .3 a little, .6 wide (correlation about .45), 1 = no centre left. Channels get up to 3 dB louder at 1.
    move: the place of each partial wanders slowly (0 = fixed). For pads, tails, breath; keep the tune itself narrower.       y = S.widen(pad, .5)

halo(x, rt=9, size=1, damp=.5, mod=.4, bloom=0, wet=PATH .4, dry=PATH 1, hp=45, lp=0, send=PATH 1, tail='auto', seed=0)
    a very long, dense, colourless reverb for held notes. rt = seconds at 1 kHz (2..20) or a table as for Room; damp 0 = all bands alike, .5 = 8 kHz dies in
    under half the time, 1 = in a fifth; halo_rt(rt, damp) prints the aims.   bloom: seconds the tail takes to open, fullest after two thirds of
    that at rt = 4 x bloom, after about all of it with a longer rt (1.5-4 for a chord that opens after it was struck; the attack stays dry). It needs an rt of 4 x bloom or more, or it fades before it is open.   size: how soft the start is (.5 plate-like, 1 hall, 3 cloud).   mod: levels of the partials wander, pitch does not:
    .2-.5 breathes over 10-20 s, 0 stands still, 1 swims: single partials fall away for a second at a time (chords and breath, not a bare tune).   wet 1 = a held note is as loud as the dry; for single struck notes and long rt use 1-3.   send: [(7, 1), (8, 0)] stops feeding it between 7 and 8 s, the tail rings on.
        y = S.halo(piano, 12, bloom=2, wet=1.2)            only the tail: S.halo(x, 9, dry=0, wet=1)

MEASURED (python -m kw.space repeats it)   RT60 per octave within 10 % of the table (van: 15 % below 250 Hz), late tail left/right correlation under .15 from 250 Hz (small rooms .2) and over .95 at 63 Hz;
    reflections hand over to the tail within 4 dB of a straight decay; a 3 kHz tone walked past the listener stays 70 dB clean. halo: decay within 10 %, no
    third-octave bump over 2.5 dB, echo density full from 80 ms, pitch error under .5 cent at mod .4.
SPEED   a minute of audio: put 4-8 s, outdoors 1-2 s, halo 3-6 s, widen under 1 s; one thread. The first call builds the tail (.5-3 s), the very first compiles (10 s).
LIMITS  No binaural tricks: behind and above are hints on loudspeakers, not certainties. Rooms are boxes. The direct sound and the floor bounce comb a
    little, as they do in life. A tail filters a steady partial by chance, as every real room does: from one held note to the next the level spreads by 2-3 dB (sd)
    in put at the wet above and in halo with the dry in, 4 dB in halo alone, more in mono and in the chapel and van below 350 Hz, and now and then a note nearly
    drops out of one channel. If it is a note of the tune: move pos by half a metre, take another seed (halo) or room(..., seed=), or less wet.
    Jumps in a path are travelled at vmax; for a cut, use two puts. Closer than ref is louder: leave headroom. Memory: about .25 GB per minute of audio.
"""
from __future__ import annotations
import math
import numpy as np
from numba import njit
from scipy import signal as sg
from scipy import fft as sfft
from scipy.ndimage import uniform_filter1d
from . import core as K
from . import fx as F
SR = K.SR; F32 = np.float32; C = 343.0

# =====================================================================================================================
# shared: bands, fractional delay, noise tails, convolution with several slowly turning impulse responses
# =====================================================================================================================
_EB = np.array([80., 200., 500., 1000., 2000., 4000., 8000., 15000.])          # the 8 bands of the early reflections
_LB = 31.25 * 2 ** (np.arange(19) / 2)                                         # half-octave bands of the tails, 31 Hz .. 16 kHz
_AF = np.array([63., 125., 250., 500., 1000., 2000., 4000., 8000., 16000.])
_AD = np.array([.0001, .0004, .0012, .0026, .0047, .0092, .029, .105, .33])    # air at 20 C and 50 % humidity, dB per metre
_OCT = np.array([125., 250., 500., 1000., 2000., 4000., 8000.])
def _air(f): return np.exp(np.interp(np.log(f), np.log(_AF), np.log(_AD)))
def _table(v, f):
    """one number, seven octave values (125 Hz .. 8 kHz) or {Hz: value} -> values at the frequencies f (log-log; a little less above 8 kHz)."""
    if np.isscalar(v): return np.full(len(f), float(v))
    if isinstance(v, dict): q = sorted(v.items()); fr = np.array([a for a, _ in q], float); va = np.array([b for _, b in q], float)
    else: va = np.array(v, float); fr = _OCT[:len(va)]
    if fr[-1] == 8000: fr = np.append(fr, 16000.); va = np.append(va, va[-1] * .62)
    return np.exp(np.interp(np.log(f), np.log(fr), np.log(np.maximum(va, 1e-4))))
def _fdtab(P=256, T=8, w=((.72, 1.), (.45, 30.), (.2, 200.))):
    """least-squares fractional delay filters, good to 17 kHz and best below 5."""
    j = np.arange(T); s_ = lambda x: sum(g * a * np.sinc(a * x) for a, g in w); p = np.arange(P + 1) / P
    c = np.linalg.solve(s_(j[:, None] - j) + 1e-7 * np.eye(T), s_(j[:, None] - (T // 2 - 1) - p[None])).T; return (c / c.sum(1, keepdims=True)).astype(F32)
_FD = _fdtab()
def _split8(x, pad):
    """mono -> (8, len + 2 pad) bands with raised-cosine flanks in log frequency; they add up to x exactly."""
    n = len(x) + 2 * pad; N = sfft.next_fast_len(n, True); b = np.zeros(N, F32); b[pad:pad + len(x)] = x; X = sfft.rfft(b)
    lf = np.interp(np.log(np.maximum(sfft.rfftfreq(N, 1 / SR), 1.)), np.log(_EB), np.arange(8.)); out = np.empty((8, n), F32)
    for k in range(8):
        w = np.sin(np.pi / 2 * np.clip(1 - np.abs(lf - k), 0, 1)) ** 2; i = np.nonzero(w)[0]; Y = np.zeros_like(X); Y[i[0]:i[-1] + 1] = X[i[0]:i[-1] + 1] * w[i[0]:i[-1] + 1].astype(F32)
        out[k] = sfft.irfft(Y, N, overwrite_x=True)[:n]
    return out
_CORR = np.interp(np.arange(19), [2, 3, 4, 5, 6], [1., .985, .6, .15, 0.])     # left/right correlation of the tails: 62 88 125 177 250 Hz
def _as_measured(rt):
    """an octave filter lets the slower neighbours in, so a steep table would measure too long: shorten the bands until it measures as asked."""
    rt = np.array(rt, float); x = rt.copy(); t = np.linspace(0, 1, 160)[None] * rt[:, None]
    for _ in range(6):
        E = sum(w * (np.exp(-13.8155 * t / x[j][:, None]) * x[j][:, None] / rt[:, None]) for w, j in ((.5, np.maximum(np.arange(19) - 1, 0)), (1., np.arange(19)), (.5, np.minimum(np.arange(19) + 1, 18))))
        d = 10 * np.log10(E / E[:, :1]); T = np.array([2 * (np.interp(35, -d[b], t[b]) - np.interp(5, -d[b], t[b])) for b in range(19)]); x = np.maximum(x * np.exp(np.convolve(np.pad(np.log(np.clip(rt / T, .6, 1.6)), 1, "edge"), [.2, .6, .2], "valid")), .3 * rt)
    return x
def _noise_tail(want, amp, env, rng, corr=_CORR, floor=90.0):
    """stereo decaying noise. want = decay times, amp: per half octave. env(t, band) = extra envelope. Each band is its own noise, long enough to fall by `floor` dB."""
    rt = _as_measured(want); amp = amp * np.sqrt(want / rt)
    n = [max(4096, int(r * floor / 60 * SR)) for r in rt]; out = np.zeros((max(n), 2), F32)
    for b in range(19):
        N = sfft.next_fast_len(n[b], True); f = sfft.rfftfreq(N, 1 / SR); lo, hi = np.searchsorted(f, [_LB[b] / math.sqrt(2) ** .9999, _LB[b] * math.sqrt(2) if b < 18 else 21000.])
        lo = max(lo, 1); u = np.log2(f[lo:hi] / _LB[b]) * 2; w = np.where((b == 18) & (u > 0), 1., np.cos(np.pi / 2 * np.clip(np.abs(u), 0, 1))).astype(F32)     # power complementary
        z = rng.standard_normal((3, hi - lo, 2), F32); z = (z[..., 0] + 1j * z[..., 1]) * w * F32(math.sqrt(N / 2)); c = float(corr[b]); t = np.arange(n[b], dtype=F32) / SR
        e = np.exp(-6.9078 / rt[b] * t) * F32(amp[b]); e = e * env(t, b) if env else e; m = min(len(e), int(.2 * n[b])); e[-m:] *= np.cos(np.linspace(0, np.pi / 2, m, dtype=F32)) ** 2
        for ch in range(2):
            Y = np.zeros(N // 2 + 1, np.complex64); Y[lo:hi] = z[ch] * F32(math.sqrt(1 - c)) + z[2] * F32(math.sqrt(c)); out[:n[b], ch] += sfft.irfft(Y, N, overwrite_x=True)[:n[b]] * e
    return out
def _smooth3(P, f, width=1 / 3):
    """power spectrum averaged over a sliding window, `width` octaves wide."""
    c = np.concatenate([[0], np.cumsum(P, dtype=float)]); r = 2 ** (width / 2); i0 = np.searchsorted(f, f / r); i1 = np.maximum(np.searchsorted(f, f * r), i0 + 1); return (c[i1] - c[i0]) / (i1 - i0)
def _flatten(h, below=2500.0):
    """take out the chance bumps of a random tail: third-octave level against its own two-octave trend."""
    pad = 8192; N = sfft.next_fast_len(len(h) + 2 * pad, True); f = sfft.rfftfreq(N, 1 / SR); H = sfft.rfft(np.pad(h, ((pad, 0), (0, 0))), N, axis=0); k = (f > 25) & (f < below * 2)
    P = (np.abs(H) ** 2).mean(1); g = np.ones(len(f)); a = _smooth3(P[k], f[k]); b = _smooth3(P[k], f[k], 2.0)
    g[k] = np.clip(np.sqrt(b / (a + 1e-30)), .55, 1.8); r = np.clip(np.log2(np.maximum(f, 1) / below), 0, 1); g = g ** (1 - r); g[f <= 25] = g[np.argmax(k)]; r = np.fft.irfft(g, N); w = np.zeros(N); w[:4096] = np.hanning(8193)[4096:-1]; w[-4096:] = np.hanning(8193)[:4096]; g = np.fft.rfft(r * w).real      # as an 85 ms filter: it must not ring on under the tail
    y = sfft.irfft(H * g[:, None].astype(F32), N, axis=0)[pad:pad + len(h)]; m = 96; y[:m] *= (np.arange(m, dtype=F32) / m)[:, None]; return y
def _wander(n, rate, rng):
    """smooth random curve, unit variance, with nothing faster than about `rate` Hz; at control rate SR / 64."""
    m = int(n * rate * 2 / 750) + 8; o = rng.uniform(0, 2); v = rng.standard_normal(m); from scipy.interpolate import CubicSpline      # (the knots last: a longer sound wanders the same way)
    return CubicSpline(np.arange(m), v)(o + np.arange(n) * rate * 2 / 750)
def _convolve(x, H, total, turn=0.0, rate=.06, seed=0):
    """mono x with K stereo impulse responses H (K, m, 2). The mix of the K wanders slowly at constant power (turn = 0: only the first), so no partial
    stands still and none is detuned: what moves is level and phase, slower than `rate` Hz."""
    K_ = len(H) if turn > 0 else 1; m = H[0].shape[0]; out = np.zeros((total, 2), F32); nz = np.nonzero(x)[0]
    if not len(nz): return out
    W = None
    if K_ > 1:
        nc = total // 64 + 3; g = np.stack([_wander(nc, rate * rng.uniform(.8, 1.25), rng) for rng in (np.random.default_rng([seed, 991, k]) for k in range(K_ - 1))]) * turn * (.25 + .95 * turn); a = np.sqrt((g ** 2).sum(0)); g = np.concatenate([np.cos(a)[None], g * np.sinc(a / np.pi)])       # a point strolling on a sphere: never faster than the stroll
        tc = np.arange(total, dtype=np.float64) / 64; W = [np.interp(tc, np.arange(nc), v).astype(F32) for v in g]
    seg = max(m, 1 << 20); N = sfft.next_fast_len(seg + m, True); FH = [sfft.rfft(H[k], N, axis=0) for k in range(K_)]
    for a in range(nz[0], nz[-1] + 1, seg):
        s = x[a:a + seg]
        if not s.any(): continue
        X = sfft.rfft(s.astype(F32), N)[:, None]
        for k in range(K_):
            y = sfft.irfft(X * FH[k], N, axis=0, overwrite_x=True)[:min(len(s) + m - 1, total - a)]; b = a + len(y); out[a:b] += y if W is None else y * W[k][a:b, None]
    return out
def _ending(y, nmin, tail, floor=1e-5):
    """tail 'auto': stop where everything is under -100 dBFS (300 ms fade). A number: exactly that many seconds after the input."""
    if tail != "auto": m = nmin + K.n_(tail); y = y[:m] if len(y) >= m else np.pad(y, ((0, m - len(y)), (0, 0))); return K.fade(y, 0, .02 if tail else .005)
    k = np.nonzero(np.abs(y).max(1) > floor)[0]; e = min(len(y), max(nmin, (k[-1] if len(k) else 0) + int(.3 * SR))); return K.fade(y[:e], 0, .3 if e > nmin + .3 * SR else .005)

# =====================================================================================================================
# places
# =====================================================================================================================
class Room:
    """See the manual at the top. size None = outdoors."""
    def __init__(s, size=None, rt=1.0, listener=None, ref=2.0, scatter=.3, faces=(1, 1, 1, 1, 1, 1), air=1.0, alive=.3, modal=0.0, ground=None, hills=(), smear=1.0, seed=0, name="custom"):
        s.size = None if size is None else np.array(size, float); s.rt = rt; s.ref, s.scatter, s.air, s.alive, s.modal, s.hills, s.smear, s.seed, s.name = ref, scatter, air, alive, modal, tuple(hills), smear, seed, name
        s.listener = np.array(listener if listener is not None else ((0, 0, 1.5) if size is None else np.array([.44, .31, 0]) * s.size + [0, 0, min(1.5, .45 * s.size[2])]), float); s.ground = ground; s._ir = {}
        if s.size is not None:
            L = s.size; s.V = L.prod(); A = np.array([L[1] * L[2]] * 2 + [L[0] * L[2]] * 2 + [L[0] * L[1]] * 2); s.S = A.sum(); s.mft = 4 * s.V / s.S / C          # mean time between two reflections
            fc = np.array(faces, float); fc = fc * s.S / (A * fc).sum(); r = _table(rt, _EB); ab = np.maximum(.161 * s.V / (s.S * r) - 4 * s.V / s.S * _air(_EB) * .23, .004)
            s.beta = np.exp(-.5 * ab[None] * fc[:, None])                                      # pressure reflection factor per face and band (Eyring, air taken out)
    def rt60(s, f=1000.0): return 0.0 if s.size is None else float(_table(s.rt, np.array([float(f)]))[0])
    def box(s):
        """how far you can go from the listener: ((x left, x right), (y behind, y ahead), (z floor, z ceiling)) in metres."""
        if s.size is None: return ((-1e3, 1e3), (-1e3, 1e3), (0., 1e3))
        l = s.listener; return ((-l[0], s.size[0] - l[0]), (-l[1], s.size[1] - l[1]), (0., s.size[2]))
    def critical(s, q=2.0):
        """distance at which direct sound and reverb are equally loud (1 kHz)."""
        return math.inf if s.size is None else math.sqrt(q * .161 * s.V / s.rt60() / (16 * math.pi))
    # ---- images: position = sgn * source + off (room coordinates), a gain per band, a group (0 direct, 1..3 = order), a fixed irregularity
    def images(s, order=3):
        rng = np.random.default_rng([s.seed, 5]); rows = []
        if s.size is None:
            rows.append(((1, 1, 1), (0, 0, 0), np.ones(8), 0, 0.0))
            if s.ground is not None: rows.append(((1, 1, -1), (0, 0, 0), _table(s.ground, _EB), 1, 0.0))
        else:
            for ix in range(-2, 3):
                for iy in range(-2, 3):
                    for iz in range(-2, 3):
                        for q in range(8):
                            p = (q & 1, q >> 1 & 1, q >> 2 & 1); i = (ix, iy, iz); h = [v for a in range(3) for v in (abs(i[a] - p[a]), abs(i[a]))]; o = sum(h)
                            if o > order: continue
                            g = np.prod(s.beta ** np.array(h)[:, None], 0) * math.sqrt(s.spec(o))
                            if o: g = g * 10 ** ((rng.normal(0, .9) * min(o, 2) + rng.normal(0, .8, 8) * min(o, 2)) / 20)
                            rows.append((tuple(1 - 2 * v for v in p), tuple(2 * i[a] * s.size[a] for a in range(3)), g, o, rng.uniform(0, .02) * o if o else 0.0))
        rows.sort(key=lambda r: r[3]); sgn, off, g, o, j = zip(*rows); n = len(rows); w = np.stack([rng.uniform(.4, 1.7, n), rng.uniform(1.0, 3.8, n), rng.uniform(0, 6.28, n), rng.uniform(0, 6.28, n)], 1)
        return np.array(sgn, float), np.array(off, float), np.array(g, F32), np.array(o, np.int64), np.array(j, float), w
    def spec(s, o):
        """energy share of a reflection of order o that is still a mirror image; the rest is in the tail."""
        return (1 - s.scatter) ** o * (1., 1., .9, .7)[o] if o < 4 else 0.0
    def smears(s):
        """walls are not mirrors: orders 1..3 are blurred over a few ms, differently left and right (not below 200 Hz)."""
        rng = np.random.default_rng([s.seed, 6]); n = 2048; N = 8192; f = np.fft.rfftfreq(N, 1 / SR); t = np.arange(n) / SR; out = []; z = np.clip(np.log2(np.maximum(f, 1) / 150), 0, 1); size = 1.0 if s.size is None else min(1.6, max(.25, s.mft / .025))
        for m, tau in ((.3, .0012), (.55, .0028), (.8, .0055)):
            m = min(.95, m * s.smear); e = np.exp(-t / (tau * size)); V = np.fft.rfft(rng.standard_normal((n, 2)) * e[:, None], N, axis=0) / math.sqrt((e ** 2).sum()); b = np.sqrt(m) * z[:, None]
            out.append(np.fft.irfft((np.sqrt(1 - b ** 2) + V * b) * np.exp(-2j * np.pi * f / SR * 1024)[:, None], N, axis=0)[:4096].astype(F32))
        return out                                                                              # delayed by 1024 samples
    def tail_ir(s, banks=2):
        """(banks, n, 2) impulse responses of everything that is not an image, for a source that is at unity level at `ref` metres and radiates evenly."""
        if banks in s._ir: return s._ir[banks]
        H = []
        for k in range(banks):
            rng = np.random.default_rng([s.seed, 7, k])
            if s.size is None:
                if not s.hills: return None
                n = K.n_(max(d + 6 * w for d, _, w, _ in s.hills)); h = np.zeros((n, 2), F32); rh = np.random.default_rng([s.seed, 8])
                for d, pan, w, g in s.hills:                                                    # (seconds, pan, blur s, dB): a gamma-shaped burst, dulled by the air on the way
                    a = 10 ** (-_air(_LB) * s.air * d * C / 20) * np.clip(_LB / 160, .05, 1) ** 1.2; t0 = K.n_(d); ew = 10 ** (g / 20) / math.sqrt(w * SR * 1.1)
                    y = _noise_tail(np.full(19, w * 9.), a, lambda t, b: np.minimum(1, (t / (w * .8))) ** 1.5, rng, floor=60) * ew; m = min(len(y), n - t0); th = (pan + 1) * math.pi / 4
                    h[t0:t0 + m] += y[:m] * np.array([math.cos(th), math.sin(th)], F32) * F32(1.414)
                H.append(h); continue
            rt = _table(s.rt, _LB); base = math.sqrt(4 * math.pi * C / s.V / SR) * s.ref; sp = [s.spec(o) for o in range(4)]; mft = s.mft
            def on(t, b=0): u = t / F32(mft); return np.sqrt(np.clip(1 - np.exp(-u) * (1 + sp[1] * u + sp[2] * u * u / 2 + sp[3] * u ** 3 / 6), 0, 1))
            amp = np.full(19, base) * (np.sqrt(1 - np.clip(np.log2(s.modal / _LB) + .5, 0, 1) ** 2) if s.modal else 1.0); h = _noise_tail(rt, amp, on, rng); h = _flatten(h) if not s.modal else h
            if s.modal: h += s._modes(len(h), on, np.random.default_rng([s.seed, 9]), k)
            H.append(h)
        s._ir[banks] = np.stack(H); return s._ir[banks]
    def _modes(s, n, on, rng, k):
        """the standing waves of the box below `modal` Hz, at their physical level for an ear and a source both off the middle."""
        L = s.size; r = L * np.array([.19, .23, .21]); src = L * np.array([.80, .14, .24]); t = np.arange(n, dtype=float) / SR; h = np.zeros((n, 2)); top = s.modal * 1.4; N = [int(top * 2 * v / C) + 1 for v in L]
        for i in np.ndindex(*[v + 1 for v in N]):
            f = C / 2 * math.sqrt(sum((i[a] / L[a]) ** 2 for a in range(3))) * (1 + rng.normal(0, .012)); q = [math.cos(i[a] * math.pi * r[a] / L[a]) * math.cos(i[a] * math.pi * src[a] / L[a]) * (2 if i[a] else 1) for a in range(3)]
            T = float(_table(s.rt, np.array([max(f, 31.)]))[0]) * rng.uniform(.75, 1.2); ph = rng.uniform(-.6, .6); pan = rng.uniform(-.5, .5) * np.clip(np.log2(max(f, 1) / 110), 0, 1)
            if f < 20 or f > top: continue
            g = 4 * math.pi * C * C * s.ref / (s.V * 2 * math.pi * f) * np.prod(q) / SR * np.clip(np.log2(s.modal / f) + .5, 0, 1) * f / (f + 50); e = g * np.exp(-6.9078 * t / T) * np.sin(2 * math.pi * f * t + ph)
            h[:, 0] += e * (1 - pan); h[:, 1] += e * (1 + pan)
        return (h * on(t)[:, None] * K.fade(np.ones((n, 1)), 0, min(.05, n / SR / 4))).astype(F32)

_PRESETS = {
 "pool_hall":   dict(size=(16., 36., 9.), rt=(5.0, 4.8, 4.5, 4.2, 3.4, 2.4, 1.5), listener=(6.7, 5.3, 1.3), ref=3., scatter=.22, faces=(1, 1.1, 1.2, 1.3, .5, 1.1), alive=.6),
 "chapel":      dict(size=(9., 19., 8.5), rt=(2.7, 2.6, 2.4, 2.2, 1.9, 1.4, .85), listener=(4.1, 6.2, 1.3), ref=3., scatter=.35, faces=(1, 1, 1, .8, 1.3, 1), alive=.3),
 "great_hall":  dict(size=(38., 92., 31.), rt=(10., 9.6, 9.0, 8.5, 6.8, 4.2, 2.0), listener=(17., 27., 1.6), ref=6., scatter=.4, faces=(1, 1, 1, 1, 1.4, .8), alive=.5),
 "van":         dict(size=(1.75, 3.3, 1.35), rt=(.28, .24, .22, .20, .17, .14, .10), listener=(.62, 1.05, .75), ref=.7, scatter=.35, faces=(1, 1, 1.6, 1.2, 1.7, .6), alive=.1, modal=260.),
 "small_tiled": dict(size=(2.4, 3.3, 2.5), rt=(.80, .95, 1.1, 1.15, 1.05, .85, .55), listener=(.95, 1.15, 1.45), ref=1., scatter=.25, faces=(1, 1.1, .9, 1, 1, 1.5), alive=.2, modal=170.),
 "courtyard":   dict(size=(11.5, 9., 6.), rt=(1.2, 1.15, 1.1, 1.05, .85, .6, .4), listener=(5.2, 1.9, 1.25), ref=2., scatter=.2, faces=(1, 1, 1, 1, 2., 40.), alive=.2),
 "ruin":        dict(size=(70., 82., 24.), rt=(2.6, 2.8, 2.8, 2.7, 2.2, 1.6, .9), listener=(29., 15., 1.6), ref=5., scatter=.2, faces=(1, 1.3, 1, 1.2, 3., 40.), alive=.3),
 "open_valley": dict(size=None, ground=(.8, .7, .5, .4, .35, .3, .25), listener=(0, 0, 1.6), ref=5., air=2.5, alive=.5, smear=1.3, hills=((.82, -.75, .07, -21.), (1.37, .6, .11, -25.), (2.05, -.25, .17, -28.), (2.9, .8, .24, -32.))),
 "snow":        dict(size=None, ground=(.75, .5, .25, .13, .08, .05, .03), listener=(0, 0, 1.6), ref=3., air=1.6, alive=.2, smear=1.0),
}
ROOMS = {}
def room(name, **change):
    """a preset, optionally changed: room('pool_hall', rt=2.5). Rooms are remembered, so a tail is only built once."""
    if isinstance(name, Room): return name
    if name not in _PRESETS: raise ValueError(f"no room '{name}': {sorted(_PRESETS)}")
    k = (name, repr(sorted(change.items())))
    if k not in ROOMS: ROOMS[k] = Room(**{**_PRESETS[name], "name": name, **change})
    return ROOMS[k]

# =====================================================================================================================
# put: the moving part
# =====================================================================================================================
_CB = 64                                                                                      # control block, samples
_UP = np.array([0, 0, -1., -1., 0, -3., 6., 0]); _BACK = np.array([0, 0, -1.5, 3., 0, -4., -5., -2.]); _DOWN = np.array([0, 0, 0, 0, 0, 0, -3., -2.])
@njit(cache=True, fastmath=True, nogil=True)
def _mixbands(yl, yr, B, j, m, g0, dg):
    """yl, yr = the 8 bands weighted with ramping gains, read from sample j on."""
    yl[:m] = 0; yr[:m] = 0
    for b in range(8):
        s = B[b, j:j + m]; a = g0[b]; c = g0[b + 8]; da = dg[b]; dc = dg[b + 8]
        for i in range(m): f = np.float32(i); yl[i] += (a + da * f) * s[i]; yr[i] += (c + dc * f) * s[i]
@njit(cache=True, fastmath=True, nogil=True)
def _read(ol, or_, yl, yr, x0, dx, FD, n):
    """fractional reading of both channels at x0 + dx * i (8 taps)."""
    PH = FD.shape[0] - 1; e = x0 + (dx - 1) * n
    if abs(e - x0) < .03 and int(e) == int(x0):                                              # hardly moving: the 8 weights ramp
        j = int(x0)
        for t in range(8):
            f = (x0 - j) * PH; q = min(int(f), PH - 1); a = np.float32(FD[q, t] + (f - q) * (FD[q + 1, t] - FD[q, t])); f = (e - j) * PH; q = max(min(int(f), PH - 1), 0); d = np.float32((FD[q, t] + (f - q) * (FD[q + 1, t] - FD[q, t]) - a) / n)
            for i in range(n): w = a + d * np.float32(i); ol[i] += w * yl[j + t + i]; or_[i] += w * yr[j + t + i]
        return
    for i in range(n):
        x = x0 + dx * i; j = int(x); f = np.float32((x - j) * PH); p = min(int(f), PH - 1); u = f - np.float32(p); l = np.float32(0); r = np.float32(0); A = FD[p]; Z = FD[p + 1]
        for t in range(8): w = A[t] + u * (Z[t] - A[t]); l += w * yl[j + t]; r += w * yr[j + t]
        ol[i] += l; or_[i] += r
@njit(cache=True, fastmath=True, nogil=True)
def _walkers(B, pad, P, P0, lis, sgn, off, base, grp, jit, wan, air, cue, prm, FD, n):
    """B: (8, time) source bands, index 0 = -pad. P: source position per control block, room coordinates (P0: at the start). -> (4 groups, 2, n + 2 pad)"""
    ref, near, far, shift, dop, alive, width, t00, side = prm; nk = len(grp); tot = (n + 2 * pad) // _CB * _CB; out = np.zeros((4, 2, tot), np.float32); m = B.shape[1]
    G0 = np.zeros((nk, 16), np.float32); G1 = np.zeros((nk, 16), np.float32); D0 = np.zeros(nk); D1 = np.zeros(nk); Dr = np.zeros(nk); sc = 48000.0 / 343.0
    dg = np.zeros(16, np.float32); yl = np.zeros(512, np.float32); yr = np.zeros(512, np.float32); rn = (ref * ref + near * near) ** .5
    for c in range(-1, tot // _CB):
        p = min(max(c + 1, 0), len(P) - 1); tt = t00 + (c + 1) * _CB / 48000.0
        for k in range(nk):
            G0[k] = G1[k]; D0[k] = D1[k]
            if c > 0 and p > 0 and P[p, 0] == P[p - 1, 0] and P[p, 1] == P[p - 1, 1] and P[p, 2] == P[p - 1, 2] and (alive == 0.0 or k == 0): continue
            dx = sgn[k, 0] * P[p, 0] + off[k, 0] - lis[0]; dy = sgn[k, 1] * P[p, 1] + off[k, 1] - lis[1]; dz = sgn[k, 2] * P[p, 2] + off[k, 2] - lis[2]
            d = math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9); lag = d * (1 + jit[k])                          # time of flight: from the middle of a stereo source
            if side != 0: dx += sgn[k, 0] * side; d = math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9)          # level and direction: from its own side
            de = math.sqrt(d * d + near * near); a = (rn / de) ** far
            sx = dx / de; q = min(max(.88 * sx * (1.3 - .3 * sx * sx) * width, -1.0), 1.0); up = max(dz / de, 0.0); dn = max(-dz / de, 0.0); bk = max(-dy / de, 0.0)
            if alive > 0 and k > 0: s1 = math.sin(wan[k, 0] * tt + wan[k, 2]); s2 = math.sin(wan[k, 1] * tt + wan[k, 3]); a *= 1 + alive * .1 * (s1 + s2); lag += alive * .004 * (s1 - s2)
            for i in range(8):
                e = 1.41421356 * a * base[k, i] * math.exp(-.11513 * (air[i] * d - cue[0, i] * up - cue[1, i] * bk - cue[2, i] * dn))
                if i < 3: th = (q * (0. if i == 0 else .65 if i == 1 else 1.) + 1) * .7853981634; cl = math.cos(th); cr = math.sin(th)         # nothing is panned at the bottom
                G1[k, i] = e * cl; G1[k, i + 8] = e * cr
            if c < 0: Dr[k] = (1 + jit[k]) * math.sqrt((sgn[k, 0] * P0[0] + off[k, 0] - lis[0]) ** 2 + (sgn[k, 1] * P0[1] + off[k, 1] - lis[1]) ** 2 + (sgn[k, 2] * P0[2] + off[k, 2] - lis[2]) ** 2)
            D1[k] = (Dr[k] + dop * (lag - Dr[k]) - shift) * sc
        if c < 0: continue
        i0 = c * _CB
        for k in range(nk):
            dx = 1 - (D1[k] - D0[k]) / _CB; x0 = i0 - D0[k]; e = x0 + dx * _CB
            if min(x0, e) < 4 or max(x0, e) > m - 8: continue
            j = int(min(x0, e)) - 3; w = int(abs(dx) * _CB) + 12
            if w > 500 or j + w > m: continue
            for i in range(16): dg[i] = (G1[k, i] - G0[k, i]) / _CB
            _mixbands(yl, yr, B, j, w, G0[k], dg); _read(out[grp[k], 0, i0:i0 + _CB], out[grp[k], 1, i0:i0 + _CB], yl, yr, x0 - j - 3, dx, FD, _CB)
    return out
@njit(cache=True)
def _slew(P, step):
    for i in range(1, len(P)):
        d = P[i] - P[i - 1]; l = math.sqrt((d * d).sum())
        if l > step: P[i] = P[i - 1] + d * (step / l)
    return P
def _track(pos, r, n, vmax):
    """-> (blocks, 3) positions in room coordinates, inside the walls, never faster than vmax, corners rounded over about 0.4 s."""
    l = r.listener; nc = n // _CB + 2; c3 = lambda v: tuple(map(float, v)) + ((1.5,) if len(v) == 2 else ()); lo = np.array([-1e9, -1e9, .02]); hi = np.full(3, 1e9)
    if r.size is not None: m = np.minimum(.12, r.size * .05); lo = m.copy(); hi = r.size - m
    lo[:2] -= l[:2]; hi[:2] -= l[:2]                                                         # stopped at the wall first, then rounded: no kink in the speed
    if np.isscalar(pos[0]): P = np.repeat(np.clip(np.array(c3(pos)), lo, hi)[None], 2, 0)
    else:
        q = [(e[0], np.clip(c3(e[1]), np.maximum(lo, -1e6), hi), e[2] if len(e) > 2 else "lin") for e in pos]; P = np.stack([F.curve([(t / _CB, v[a], sh) for t, v, sh in q], nc) for a in range(3)], 1).astype(float)
        P = _slew(np.ascontiguousarray(P), vmax * _CB / SR); w = int(.2 * SR / _CB)
        for _ in range(2): P = uniform_filter1d(P, w, axis=0, mode="nearest")
    return P + np.array([l[0], l[1], 0.])

def _stage(items, r, length, wet, dry, early, late, q, height, width, doppler, far, near, travel, span, vmax, tail, parts, seed):
    r = room(r); L = r.listener; per = []; end = 0
    for it in items:
        x, pos, t, g = (tuple(it) + (0.0, 1.0)[len(it) - 2:])[:4]; x = np.asarray(x, F32); t = max(0, K.n_(t))
        if x.ndim == 2 and (x.shape[1] == 1 or np.array_equal(x[:, 0], x[:, 1])): x = x[:, 0]
        P = _track(pos, r, len(x), vmax); end = max(end, t + len(x))
        if x.ndim == 1: per.append((x, P, g, t, 0.)); continue
        e = float((x.astype(float) ** 2).sum()); g = g / math.sqrt(2 + 2 * max(-.5, 2 * float((x[:, 0].astype(float) * x[:, 1]).sum()) / e if e else 0.)); w = span if r.size is None else min(span, .4 * r.size[0])
        per += [(x[:, c], P, g, t, (c - .5) * w) for c in range(2)]
    n = end if length is None else K.n_(length); im = r.images(); sm = r.smears(); cue = np.stack([_UP, _BACK, _DOWN]) * height; air = _air(_EB) * r.air; pad = 2048; ql = 1 / math.sqrt(q)
    far_ = [K.n_(1.03 * max(np.sqrt(((im[0][:, None] * P[None, ::max(1, len(P) // 50)] + im[1][:, None] - L) ** 2).sum(2)).max(), 1) / C) for _, P, _, _, _ in per]; ext = max(far_, default=0) + K.n_(.1); send = np.zeros(end, F32); D = np.zeros((end + ext + 4 * pad, 2), F32); E = np.zeros_like(D)
    for (x, P, g, t, side), hold in zip(per, far_):
        d = np.sqrt(((P - L) ** 2).sum(1)); shift = 0.0 if travel else float(d[0] + doppler * (d.min() - d[0])); lead = K.n_(d[0] / C) if travel else 0
        if travel and len(D) < end + lead + ext + 4 * pad: D, E = (np.pad(z, ((0, end + lead + ext + 4 * pad - len(z)), (0, 0))) for z in (D, E))
        nz = np.nonzero(x)[0]
        if r.size is not None: s = x * np.interp(np.arange(len(x)), np.arange(len(d)) * _CB, np.exp(-6.9 * d / C / r.rt60())).astype(F32) if len(P) > 2 else x * F32(math.exp(-6.9 * d[0] / C / r.rt60()))
        else: s = x
        if len(send) < t + lead + len(x): send = np.pad(send, (0, t + lead + len(x) - len(send)))
        send[t + lead:t + lead + len(x)] += s * F32(g * ql)
        if not len(nz) or (not _any(dry) and not (_any(early) and _any(wet))): continue
        for a in range(int(nz[0]) // _CB * _CB, int(nz[-1]) + 1, 20 * SR // _CB * _CB):
            s = x[a:min(a + 20 * SR // _CB * _CB, nz[-1] + 1)]
            if not s.any(): continue
            nn = len(s) + hold + 64; B = _split8(s, pad); Pc = P[np.clip(np.arange(-(pad // _CB), nn // _CB + 2 * (pad // _CB) + 2) + a // _CB, 0, len(P) - 1)]
            Y = _walkers(B, pad, Pc, P[0], L, *im, air, cue, np.array([r.ref, near, far, shift, doppler, r.alive, width, (a + t) / SR, side]), _FD, nn); Y *= F32(g); o = t + a - pad
            _into(D, Y[0].T, o)
            for k in (1, 2, 3):
                if Y[k].any(): e = np.stack([sg.oaconvolve(Y[k, c], sm[k - 1][:, c]) for c in range(2)], 1); _into(E, e * F32(ql), o - 1024)
    H = r.tail_ir(1 if r.alive == 0 else 2) if _any(late) and _any(wet) else None; m = 0 if H is None else H.shape[1]; tot = max(len(D), len(send) + m) if tail == "auto" else max(n + K.n_(tail), 1)
    W = np.zeros((tot, 2), F32) if H is None else _convolve(send[:tot], H, tot, .5 * r.alive ** .5, .05, seed + r.seed)
    lev = lambda z, v: z if np.isscalar(v) and v == 1 else z * (F32(v) if np.isscalar(v) else F.curve(v, len(z), smooth=.01)[:, None])
    D = lev(D, dry); E = lev(lev(E, early), wet); W = lev(lev(W, late), wet); fin = lambda z: np.pad(z, ((0, max(0, tot - len(z))), (0, 0)))[:tot]
    D, E, W = fin(D), fin(E), fin(W); y = _ending(D + E + W, n, tail); return y if not parts else (y, {k: _ending(z, len(y), 0) for k, z in (("direct", D), ("early", E), ("late", W))})
def _any(v):
    """is this number, array or path ever different from 0?"""
    return bool(np.any(v)) if np.isscalar(v) or isinstance(v, np.ndarray) else any(e[1] != 0 for e in v)
def _into(out, y, at):
    a = max(0, -at); b = min(len(y), len(out) - at)
    if b > a: out[at + a:at + b] += y[a:b]

def put(x, room="pool_hall", pos=(0., 4., 1.5), listener=None, wet=1.0, dry=1.0, early=1.0, late=1.0, q=2.0, height=.5, width=1.0, doppler=1.0, far=1.0, near=.4, travel=False, span=1.5, vmax=12.0, tail="auto", parts=False, seed=0):
    return spread([(x, pos)], room, None, listener, wet, dry, early, late, q, height, width, doppler, far, near, travel, span, vmax, tail, parts, seed)
def spread(items, room="pool_hall", length=None, listener=None, wet=1.0, dry=1.0, early=1.0, late=1.0, q=2.0, height=.5, width=1.0, doppler=1.0, far=1.0, near=.4, travel=False, span=1.5, vmax=12.0, tail="auto", parts=False, seed=0):
    r = _room(room)
    if listener is not None: import copy; r = copy.copy(r); r.listener = np.array(listener, float); 
    return _stage(items, r, length, wet, dry, early, late, q, height, width, doppler, far, near, travel, span, vmax, tail, parts, seed)
_room = room
def walk(points, speed=1.1, loop=False, seed=0, start=0.0):
    """a person's way through these points (x, y) or (x, y, z): a rounded line at a slightly uneven pace -> a path for pos."""
    rng = np.random.default_rng([seed, 21]); q = np.array([tuple(p) + ((1.5,) if len(p) == 2 else ()) for p in points], float); from scipy.interpolate import CubicSpline
    if len(q) < 2: return [(start, tuple(map(float, q[0])))]
    if loop: q = np.concatenate([q, q[:1]])
    u = np.concatenate([[0], np.cumsum(np.sqrt(np.maximum(np.linalg.norm(np.diff(q, axis=0), axis=1), 1e-3)))]); cs = CubicSpline(u, q, bc_type="periodic" if loop else "natural"); f = cs(np.linspace(0, u[-1], 2000))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); t = 0.0; a = 0.0; out = []
    while a < s[-1]:
        out.append((start + t, tuple(float(np.interp(a, s, f[:, k])) for k in range(3)))); ease = min(1., .25 + t / 1.2, .25 + (s[-1] - a) / 1.2 / speed) if not loop else 1.
        a += speed * .25 * ease * (1 + .1 * rng.standard_normal()); t += .25
    return out + [(start + t, tuple(map(float, f[-1])))]

# =====================================================================================================================
# widen, halo
# =====================================================================================================================
_WD = {}
def _sidefir(lo, seed, k, n=1536):
    """short velvet-noise burst bent into an all-pass (flat within 1 dB, 99 % of it inside 20 ms), silent below lo. Of 96 tries the one that leans
    least to either side in any octave."""
    key = (float(lo), seed, k)
    if key in _WD: return _WD[key]
    rng = np.random.default_rng([seed, 31, k]); N = 8192; m = 40; e = np.exp(-np.arange(n) / (n * .3)) * np.minimum(1, np.arange(n) / 48); best = None; f = np.fft.rfftfreq(N, 1 / SR); i = np.nonzero((f > lo * 1.2) & (f < 16000))[0]
    def bend(h, times):
        for _ in range(times): H = np.fft.rfft(h, axis=-1); h = np.fft.irfft(H / (np.abs(H) + 1e-9), N, axis=-1); h[..., n:] = 0; h[..., :n] *= np.minimum(1, (n - np.arange(n)) / 200)
        return h
    h = np.zeros((96, N)); j = ((np.arange(m) + rng.random((96, m))) * n / m).astype(int); np.put_along_axis(h, j, rng.choice([-1, 1], (96, m)) * e[j], 1); h = bend(h, 15); H = np.fft.rfft(h).real
    lean = [max(abs(_smooth3(H[c, i], f[i], .8)[(f[i] > lo * 1.4) & (f[i] < 11000)][::8])) for c in range(96)]; h = np.pad(bend(h[int(np.argmin(lean))], 40), (0, N)); f = np.fft.rfftfreq(2 * N, 1 / SR)
    z = np.sin(np.pi / 2 * np.clip(np.log2(np.maximum(f, 1) / lo) / .6, 0, 1)) ** 2; h = np.roll(np.fft.irfft(np.fft.rfft(h) * z, 2 * N), 3072)[:3072 + n + 3072]; h *= sg.windows.tukey(len(h), .4)
    _WD[key] = h.astype(F32); return _WD[key]                                                    # delayed by 3072 samples
def widen(x, amount=.6, lo=180.0, move=.3, seed=0):
    x = F._in(x); n = len(x); m = (x[:, 0] + x[:, 1]) * F32(.5); a = F.curve(amount, n, smooth=.01) if not np.isscalar(amount) else F32(amount)
    D = [sg.oaconvolve(m, _sidefir(lo, seed, k))[3072:3072 + n].astype(F32) for k in range(2 if move > 0 else 1)]
    if move > 0:
        rng = np.random.default_rng([seed, 32]); nc = n // _CB + 3; ph = np.interp(np.arange(n) / _CB, np.arange(nc), move * .9 * _wander(nc, .12, rng)); s = D[0] * np.cos(ph).astype(F32) + D[1] * np.sin(ph).astype(F32)
    else: s = D[0]
    s = s * a; return np.stack([x[:, 0] + s, x[:, 1] - s], 1)

def halo_rt(rt=9.0, damp=.5, f=(125, 250, 500, 1000, 2000, 4000, 8000)):
    """the decay times halo() aims at: {Hz: seconds}."""
    f = np.atleast_1d(np.array(f, float))
    if not np.isscalar(rt): v = _table(rt, f)
    else: m = .15 ** -damp - 1; g = lambda z: 1 / (1 + m * (z / 8000) ** 1.2); v = rt * g(f) / g(1000.)
    return {float(a): float(b) for a, b in zip(f, v)}
_HL = {}
def _halo_ir(rt, size, damp, bloom, banks, seed):
    key = (repr(rt), size, damp, bloom, banks, seed)
    if key in _HL: return _HL[key]
    r = np.array(list(halo_rt(rt, damp, _LB).values())); H = []; rise = .022 * size * (1 + 1.2 / (1 + (_LB / 250) ** 2))
    for k in range(banks):
        rng = np.random.default_rng([seed, 41, k]); jit = rng.uniform(.88, 1.14, 19)
        def on(t, b):
            a = 1 - np.exp(-(t / F32(rise[b])) ** 2)
            return a if bloom <= 0 else a * (1 - np.exp(-(t / F32(bloom * .85 * jit[b])) ** 1.6))
        H.append(F._norm_ir(_flatten(_noise_tail(r, np.ones(19), on, rng))).astype(F32))
    if len(_HL) > 6: _HL.clear()
    _HL[key] = np.stack(H); return _HL[key]
def halo(x, rt=9.0, size=1.0, damp=.5, mod=.4, bloom=0.0, wet=.4, dry=1.0, hp=45.0, lp=0.0, send=1.0, tail="auto", seed=0):
    x = F._in(x); n = len(x); s = x if np.isscalar(send) and send == 1 else x * F.curve(send, n, smooth=.01)[:, None]; b = ([("hp", hp, 12)] if hp else []) + ([("lp", lp, 12)] if lp else []); s = F.eq(s, *b) if b else s
    H = _halo_ir(rt, size, damp, bloom, 3 if mod > 0 else 1, seed); tot = n + H.shape[1] if tail == "auto" else n + K.n_(tail); mid = (s[:, 0] + s[:, 1]) * F32(.5); sd = (s[:, 0] - s[:, 1]) * F32(.5); nz = np.abs(sd).max() if n else 0
    y = _convolve(mid, H, tot, min(1., mod), .03 + .08 * mod, seed)
    if nz > 1e-6: y += _convolve(sd, _halo_ir(rt, size, damp, bloom, len(H), seed + 1000), tot, min(1., mod), .03 + .08 * mod, seed + 1)
    y = y * (F32(wet) if np.isscalar(wet) else F.curve(wet, tot, smooth=.01)[:, None]); y[:n] += x * (F32(dry) if np.isscalar(dry) else F.curve(dry, n, smooth=.01)[:, None]); return _ending(y, n, tail)

# =====================================================================================================================
def _selftest():
    import time; T0 = time.time(); ok = []; OCT = [63, 125, 250, 500, 1000, 2000, 4000, 8000]; rng = np.random.default_rng(0)
    def chk(n, c, v=""): print(("ok   " if c else "FAIL ") + n, v, flush=True); ok.append(bool(c))
    band = lambda h, f: sg.sosfiltfilt(sg.butter(4, [f / 1.41, f * 1.41], "band", fs=SR, output="sos"), np.pad(np.asarray(h, float), ((4800, 4800), (0, 0))), axis=0)
    def rt(h, f): e = np.cumsum((band(h, f) ** 2).sum(1)[::-1])[::-1]; d = 10 * np.log10(e / e[0] + 1e-15); return (np.argmax(d < -35) - np.argmax(d < -5)) / SR * 2
    corr = lambda h, f: (lambda y: float((y[:, 0] * y[:, 1]).sum() / np.sqrt((y[:, 0] ** 2).sum() * (y[:, 1] ** 2).sum())))(band(h, f)); lev = lambda z, f: 10 * math.log10((band(z, f) ** 2).mean() + 1e-20)
    dens = lambda h, a, b: [float((np.abs(w) > w.std()).mean() / .3173) for w in h[K.n_(a):K.n_(b), 0][:K.n_(b - a) // 960 * 960].reshape(-1, 960)]
    i = np.zeros(4800, F32); i[0] = 30.0; tone = lambda f, s: (.2 * np.sin(2 * np.pi * f * np.arange(K.n_(s)) / SR) * np.clip(np.minimum(np.arange(K.n_(s)), K.n_(s) - 1 - np.arange(K.n_(s))) / 24000, 0, 1)).astype(F32)
    for nm in ("pool_hall", "chapel", "great_hall", "small_tiled", "van"):
        r = room(nm); y, p = put(i, r, tuple(np.array([.12, .25, .5]) * r.size + [0, 0, 0]), parts=True); l = p["late"]; e = [100 * (rt(l, f) / r.rt60(f) - 1) for f in OCT[1:]]; c = [corr(l, f) for f in OCT]
        chk(f"{nm}: RT60 as asked", max(map(abs, e)) < (10.5 if r.V > 100 else 18), "error % " + " ".join(f"{v:+.0f}" for v in e)); chk(f"{nm}: tail mono at the bottom, independent above", c[0] > .9 and max(map(abs, c[3:])) < (.15 if r.V > 100 else .3), " ".join(f"{v:.2f}" for v in c))
        if r.V > 100: d = dens(l, 5 * r.mft, 5 * r.mft + .4); chk(f"{nm}: dense", min(d) > .8, f"echo density {np.mean(d):.2f}")
    y, p = put(i, "snow", (2, 6, 1.5), parts=True); en = lambda z: 10 * math.log10((z.astype(float) ** 2).sum() + 1e-20); chk("snow: nothing comes back", not np.abs(y[K.n_(.12):]).max() > 3e-4 and en(p["direct"]) - en(p["early"]) > 15, f"reflections {en(p['early']) - en(p['direct']):.0f} dB")
    n = sg.sosfilt(sg.butter(2, [700, 1400], "band", fs=SR, output="sos"), rng.standard_normal(SR)).astype(F32); a = [put(n, "pool_hall", (0, d, 1.3), wet=0, tail=0) for d in (3, 6, 12)]; g = [lev(z, 1000) - lev(K.to_stereo(n), 1000) for z in a]; chk("distance: unity at ref, 6 dB per doubling", abs(g[0]) < .5 and abs(g[1] + 6) < .5 and abs(g[2] + 12) < .7, [round(v, 1) for v in g])
    w = rng.standard_normal(SR).astype(F32) * .1; hi, lo = (put(w, "chapel", (0, 3, z), height=1, parts=True, tail=0)[1]["direct"] for z in (7.5, .1)); d = lev(hi, 8000) - lev(hi, 2000) - lev(lo, 8000) + lev(lo, 2000); chk("height cue at 8 kHz", 4 < d < 11, f"{d:.1f} dB between ceiling and floor")
    for f in (440., 3000.):
        z = put(tone(f, 8), "snow", [(0, (-4, .8, 1.5)), (8, (4, .8, 1.5))], height=0, wet=0, tail=0).sum(1).astype(float); Z = 20 * np.log10(np.abs(np.fft.rfft(z * np.blackman(len(z)))) + 1e-9); q = np.fft.rfftfreq(len(z), 1 / SR); s = Z[np.abs(q - f) > 60].max() - Z.max(); chk(f"walking past with a {f:.0f} Hz tone", s < -65, f"worst spurious {s:.0f} dB")
    z = put(tone(330, 24), "pool_hall", walk([(-4, 2), (3, 6), (4, 20), (-4, 22), (-5, 5)], 1.2), tail=0).astype(float); Z = np.abs(np.fft.rfft(z[:, 0] * np.blackman(len(z)))); q = np.fft.rfftfreq(len(z), 1 / SR); s = 20 * math.log10(Z[np.abs(q - 330) > 60].max() / Z.max()); chk("round the pool: no clicks, no zipper", s < -90, f"{s:.0f} dB")
    it = [(w[:6000], (1, 3, 1), .2), (w[6000:15000], (-2, 5, 1), .7, .5), (w[:4000], [(0, (0, 2, 1)), (.08, (.05, 2, 1))], 1.)]; a = spread(it, "chapel", tail=1.); b = sum(K.fit(spread([k], "chapel", tail=4.), 2.) for k in it); m = min(len(a), len(b)) - 2400; chk("spread = the sum of the puts, same every time", np.abs(a[:m] - b[:m]).max() < 1e-5 and np.array_equal(a, spread(it, "chapel", tail=1.)))
    chk("silence in, silence out", not put(np.zeros(4800), "chapel").any() and np.abs(halo(np.zeros(4800))).max() < 1e-12 and np.abs(put(w[:4800], "chapel")[-480:]).max() < 1e-5)
    y = put(tone(330, 3), "pool_hall", (0, 4, 1)); e = [10 * math.log10((y[K.n_(a):K.n_(a + .5)].astype(float) ** 2).mean() + 1e-20) for a in (3.2, 7.2)]; chk("a tail falls all the way down, no plateau", e[0] - e[1] > 45, f"{e[0]:.0f} dBFS just after the note, {e[1]:.0f} four seconds later")
    h = tone(330, 14); z = put(h, "pool_hall", [(0, (-3, 3, 1.5)), (14, (3, 9, 1.5), "smooth")], wet=[(0, .4), (14, .5, "smooth")], doppler=0, tail=0).astype(float); e = 10 * np.log10((np.abs(sg.hilbert(z, axis=0)) ** 2).sum(1)[SR:-SR:480]); e -= sg.savgol_filter(e, 401, 2); chk("a held note moved with doppler=0 does not flutter", e.std() < .5, f"{e.std():.2f} dB")
    st = np.stack([w, .97 * w + .03 * w[::-1]], 1); a, b = (put(v, "snow", (3, 3, 1.5), wet=0, tail=0, height=0).sum(1, keepdims=True) for v in (st, w)); d = [lev(a, f) - lev(b, f) for f in OCT[2:]]; chk("a stereo source to the side does not comb", max(map(abs, d)) < 1, " ".join(f"{v:+.1f}" for v in d))
    a, b = (halo(h, 9, mod=1, dry=0, wet=1, tail=v) for v in ("auto", 3)); chk("a longer tail does not change what came before", np.abs(a[:12 * SR] - b[:12 * SR]).max() < 1e-4)
    X = np.fft.rfft(rng.standard_normal(6 * SR)); pink = np.fft.irfft(X / np.sqrt(np.arange(len(X)) + 100)); pink = (pink / pink.std() * .1).astype(F32); m2 = K.to_stereo(pink)
    y = widen(pink, 1.); ms = max(abs(lev(y.sum(1, keepdims=True), f) - lev(m2.sum(1, keepdims=True), f)) for f in OCT); c = [corr(y, f) for f in OCT]; ln = [lev(y[:, :1], f) - lev(y[:, 1:], f) for f in OCT]; chk("widen(1): mono sum untouched, sides balanced", ms < .01 and max(map(abs, c[3:])) < .2 and max(map(abs, ln)) < 2.5, f"mono {ms:.3f} dB, correlation " + " ".join(f"{v:.2f}" for v in c) + ", lean " + " ".join(f"{v:+.1f}" for v in ln))
    y = put(pink, "chapel", (3, 5, 1.5), wet=.6, tail=0); ml = [lev(y.sum(1, keepdims=True) / math.sqrt(2), f) - lev(y, f) - 3.01 for f in OCT]; chk("put: folding to mono never cancels (0 dB = centred, -3 = all of it independent)", min(ml) > -2.9, " ".join(f"{v:.1f}" for v in ml))
    for kw in (dict(rt=9), dict(rt=20, damp=.7, bloom=3), dict(rt=4, damp=.2)):
        h = halo(i * 30, **kw, wet=1, dry=0, hp=0); want = halo_rt(kw["rt"], kw.get("damp", .5), OCT); b = K.n_(2.2 * kw.get("bloom", 0)); e = [100 * (rt(h[b:], f) / v - 1) for f, v in want.items()]; N = 1 << 21; P = (np.abs(np.fft.rfft(h, N, axis=0)) ** 2).mean(1); q = np.fft.rfftfreq(N, 1 / SR)
        fc = 50 * 2 ** (np.arange(48) / 6); T = np.array([10 * math.log10(P[(q > v / 2 ** (1 / 6)) & (q < v * 2 ** (1 / 6))].mean()) for v in fc]); bump = (T - np.convolve(np.pad(T, 6, "edge"), np.ones(13) / 13, "valid")).max(); d = dens(h, .08, 1.0)
        chk(f"halo {kw}", max(map(abs, e)) < 10 and bump < 4 and min(d) > .8, f"RT error % {' '.join(f'{v:+.0f}' for v in e)}, third-octave bump {bump:.1f} dB, echo density {np.mean(d):.2f}")
    c = []
    for f in (131., 523., 2093.): z = sg.hilbert(halo(tone(f, 24), 6, wet=1, dry=0, tail=0)[K.n_(8):K.n_(22), 0].astype(float))[4800:-4800]; v = np.convolve(np.diff(np.unwrap(np.angle(z))) * SR / 2 / np.pi, np.ones(9600) / 9600, "valid"); g = np.abs(z[4800:4800 + len(v)]) ** 2; c.append(float(np.sqrt((g * (1200 * np.log2(v / f)) ** 2).sum() / g.sum())))
    chk("halo moves level, not pitch", max(c) < .6, "cents rms " + " ".join(f"{v:.2f}" for v in c))
    x = np.tile(pink, 10); o = []
    for nm, fn in (("put, walking", lambda: put(x, "pool_hall", walk([(-4, 2), (3, 6), (4, 20), (-4, 22)], 1.2))), ("put, standing", lambda: put(x, "great_hall")), ("halo", lambda: halo(x, 11.)), ("widen", lambda: widen(x))): t = time.process_time(); fn(); o.append((nm, round(time.process_time() - t, 1)))
    chk("speed: a minute under 12 s", max(v for _, v in o) < 12, o)
    print(f"{sum(ok)}/{len(ok)} passed in {time.time() - T0:.0f} s"); assert all(ok)
if __name__ == "__main__": _selftest()
