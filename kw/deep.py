"""kw/deep.py: slow, deep instruments with weight, and two slow movements for finished audio.   from kw import deep as D

CONVENTIONS
  Instruments: fn(notes, length_s, seed=0, ...) -> float32 (n, 2) at 48 kHz, exactly length_s long, starting at t = 0. Same seed, same samples.
  notes = core.Note list in seconds. length_s cuts what still rings (8 ms fade): leave room for the tail. One note at velocity .8 peaks at .3 to .6
  (bow .55 to .85, the most at the bottom),
  at 1 near 1; chords add up, so trim with gain=. Velocity changes tone as well as level, about 2.5 dB for each .1: .3 veiled, .6 easy, .8 full, 1 the
  limit (more is held to 1), 0 silent. A note that starts a little before 0 starts at 0.
  PATH = a number, or [(t_seconds, value[, 'smooth']), ...], or an array of samples, as in kw.fx.
  Everything is DRY except pulse (room=): give it a room in the mix. Below about 110 Hz everything is mono; width opens from 160 Hz upwards.
  Nothing loops. Every partial, stroke, player and bell mode has its own irregular movement, drawn from the seed.
  SPEED for a minute of sound, one instance on two busy cores: ground 1.5-3 s per held note, bow 1.5 s (12 players 11 s), bell 3 s for 15 strikes,
  pulse 5 s for 60 strokes, bloom .7 s, tidal .2 s. The first call after an edit of this file compiles (about 20 s). MEMORY grows with length_s, silent
  or not: about .25 GB for each minute of one part, .5 for a section of players (20 minutes of ground is 5 GB). Render long pieces in sections and place them.

ground(notes, length_s, seed=0, attack=2.5, release=4, bright=.4, breath=.3, move=.5, width=.7, sub=.15, drive=.35, gain=1)      polyphonic
  The thing that holds everything up: between bowed basses, a very big soft organ pipe and air in a tunnel. 12 to 30 slightly stiff partials a note,
  each with its own slow wandering level, a few cents of drift, narrow noise riding on it, and its own moment to speak and to leave.
      attack, release   seconds (.03 and .05 are the floor). Slow is the point: 1.5..6 and 3..10. release starts at the END of the note.
      bright PATH 0..1  .15 a dark floor, .4 warm, .8 bowed and present, 1 nearly brassy. A slow path over a long note is its best trick.
      breath 0..1       air on and round the partials: .15 clean, .3 a pipe (20 dB below the tone), .8 a tunnel.       move 0..1.5   0 = frozen, .5 alive, 1 restless.
      sub 0..1          a sine an octave below (1 = as loud as the note's own first partial); fades itself out under 30 Hz.   drive 0..1  even harmonics.
  Note.art: attack, release (this note only), bend [(rel, semitones), ...], slide_from and slide_time.
  Best C1 to C3, one or two notes at a time, a fifth or an octave apart. The body sits at 60-130 Hz whatever the note, with 150-700 Hz only 4-5 dB
  below the whole, so a phone still names the pitch. Two notes an octave or a fifth apart share partials and beat, slowly and unevenly, by 3 to 6 dB: alive when
  loud, restless when alone and very soft (then use one note, or put the upper note on another instrument).
      D.ground([Note(0, 18, 36, .7), Note(16, 20, 41, .7)], 42, bright=[(0, .25), (30, .6)])

bow(notes, length_s, seed=0, players=1, bright=.45, vib=.24, vib_rate=4.7, noise=.35, attack=.26, release=1.1, glide=.13, swell=.5, bowlen=5.5,
    width=.6, loose=1, gain=1)      one line, never a chord
  A singing low voice, cello leaning to horn. A Helmholtz sawtooth made harmonic by harmonic, all locked to one phase as on a real string, its corner
  rounded by bow force, noise let through while the string slips, all of it through a wooden body of about 90 modes. So vibrato makes the tone shimmer
  and every pitch has its own colour. Notes that touch (gap under .05 s) are one bow stroke or a hidden bow change on ONE continuous pitch curve, with
  a portamento that differs each time; a gap, or art bow=1, is a new soft bow and the string rings out by itself. Touching notes of the SAME pitch get a new
  bow each, 7 to 10 dB deep, so a repeated note is heard as two; art tie=1 makes them one long note.
      vib          depth in semitones each way. It comes in late, only on notes over .6 s, and its rate and depth wander. 0 = straight.
      bright PATH  .2 muted and far, .45 warm, .8 close to the bridge.    noise 0..1  bow hair: .35 is 35 dB below the tone, .8 a close microphone.
      attack       of a new bow, seconds: .12 speaks, .26 soft, .6 out of nothing.    release  seconds the string rings (to -60 dB).
      glide        typical portamento, seconds; wide leaps take longer. .06 clean, .13 sung, .3 heavy.    swell 0..1  the arch inside long notes.
      bowlen       seconds one bow lasts before it must turn: inside a long note a dip of 2 to 4 dB for a tenth of a second, at uneven distances.
                   bowlen=60 for no turns at all (the pressure still wanders by a few dB, slowly).
      players 1..12   a small section on up to 4 different bodies: each player has his own tuning, vibrato, timing, bow turns, tone and seat. 5 to 8 is
                   warm; loose 0 tight .. 2 tired. They do not start together: the first may be 40 ms early.
  Note.art: vib, vib_rate, vib_delay, glide, dyn [(rel, 0..1), ...] (replaces velocity), bend, slide_from or scoop with slide_time, bow=1, tie=1, attack (first note).
  Best C2 to A4, velocities .4 to .85, notes of 1 to 9 s, and a reverb. C5 is the top of its good range.
      D.bow([Note(0, 3, 50, .6), Note(3, 1.5, 53, .7), Note(4.5, 5, 57, .8)], 11)        D.bow(line, 30, players=6, width=.9)

bell(notes, length_s, seed=0, kind='bowl', ring=1, hard=0, bright=.5, beat=1, width=.8, mallet=.4, third=None, damp=0, gain=1)      polyphonic
  Large bowls and bells struck with felt. kind 'bowl' (the strike note IS the lowest mode: plain, safe over any chord) or 'bell' (hum an octave below,
  a minor third in it; third='major' for a major one, or any ratio). Every mode is a pair of leaning modes that beat slowly, unevenly, never to silence,
  and lean left and right. The same pitch is the same piece of metal at every strike; the strike itself differs.
      ring         multiplies the ring time: at 1, T60 is 28 s at C3, 17 s near 360 Hz, 9 s near 1.1 kHz.
      hard         added to velocity for the mallet only: -.3 wool .. +.4 leather.    beat 0..3  speed of the beating.    mallet 0..1 the felt's own thud.
      damp         0 = let it ring; otherwise a hand on the metal at the end of the note, seconds to silence.
  bend and slides are ignored: the pitch moves by dip only. ring=2 and more rings for a minute or two: leave the room.
  Note.art: ring, and   dip = semitones: the bell is lowered into water as it rings. The pitch sinks by that much, each mode by its own share, the top goes
  first, the surface laps at both. dip_at (.5 s after the strike) and dip_time (2.5 s) place it; dip=[(s, semitones), ...] draws it, up again too.
  Best C2 to C5, velocities .2 to .8, dips of 1 to 5. Above C5 it is nearly a sine.
      D.bell([Note(0, 1, 48, .6), Note(5, 1, 55, .5, {'dip': 3, 'dip_time': 4})], 34)

pulse(times, length_s, seed=0, kind='press', pitch=None, tone=1, vary=1, room=None, strength=.8, gain=1)
  A felt low beat for slow pulses that live in the body. times = [t, ...] or [(t, strength 0..1), ...]. No two strokes are alike (vary=0 comes close).
      'pump'    a big water pump in a distant room: soft thud, water pushed along, a valve falling shut a third of a second later
      'engine'  a slow, big steam engine: two breaths to a turn, the second weaker, and a rod taking up its play
      'press'   a soft push, like a palm or a bellows: no knock, only weight and the air it moves
      'heart'   one round swell and a much smaller, higher second one
      pitch     MIDI or name, default B1 A1 C2 D2 (55 to 73 Hz). F1 to F#2 keeps it in the body.    tone 0..2  the quiet 200-900 Hz layer a phone can play.
      room 0..1 a small dull room behind the layer; the low end stays dry.
  All kinds peak alike, but press is about 3 LU louder than heart, pump and engine in between.
  Strokes closer than .95 s shorten themselves, so a run can speed up to 4 or 5 a second and stay clean.
      D.pulse([(0, .5), (2.2, .6), (4.4, .6), (6.6, .7)], 10, kind='pump')

bloom(x, times, up=.22, fall=6, lo=900, hi=9000, width=.4, rise=.28, match=True, curve=False)
  Finished audio into which every pulse pushes a little light. A 12 dB/oct low-pass stands at lo Hz when nothing happens and opens towards hi as the light
  rises; the sides widen with it. Each pulse adds up * (what is missing), so a run climbs and levels off, and the light sinks with a time constant of
  fall seconds. match keeps the loudness (3 s window) within .3 LU of the input (1.2 for lone high bells), so it is colour, not volume.
      up .1 slow dawn .. .35 every pulse is seen.    A pulse a second with up=.22, fall=6 settles near .6.    curve=True returns (y, light 0..1).
      NOTE: before the first pulse the audio is DARKER than what you put in. lo=2500 for a gentler start.     bloom_curve(times, n, up, fall) = the light alone.
      D.bloom(pad, [0, 2.2, 4.4, 6.6], up=.3)

tidal(x, period=14, depth=.5, seed=0, tone=1, curve=False)
  A very slow uneven swell in level and colour, like something enormous breathing. Breaths of .5 to 1.9 periods, of unequal height and lean, some with a
  rest; the top follows the level a little late. It only takes away.
      depth PATH 0..1  .5 breathes over about 6 dB, 1 over 12.    tone 0..1.5  how much the colour goes with it.    Another seed for each layer.
      D.tidal(strings, 18, .4, seed=3)

HONEST LIMITS
  ground is not a double bass: no bow direction, no pizzicato, and below velocity .3 a chord of it turns to fog. Three notes closer than a fifth under C3 are mud.
  bow has no bouncing, no harmonics, no double stops, and fast notes (under .15 s) smear. Straight tone held for long exposes it: let vibrato or a swell
  in, or add players. It is quite centred with one player; the room has to make the space. Its loudness still differs by up to 2.5 dB between pitches.
  bell never cracks or buzzes. pulse needs a speaker that reaches 60 Hz; a phone only suggests it (tone=1.6 helps there). bloom and tidal do nothing useful to
  material without anything above lo. ground needs up to 1.5 GB of memory for a three-minute note.
  TEST   python -m kw.deep
"""
from __future__ import annotations
import math, sys, zlib
import numpy as np
from numba import njit
from scipy import signal as sg
from scipy.ndimage import gaussian_filter1d
from . import core as K, fx as F
from .core import SR, Note, hz, p as _p
F32 = np.float32
HOP = 48                    # control period in samples: envelopes and pitch are drawn at 1000 points a second
CR = SR // HOP
PI = math.pi

# =====================================================================================================================
# plumbing
# =====================================================================================================================
def _rng(seed, *tag): return np.random.default_rng([int(seed) & 0x7FFFFFFF] + [zlib.crc32(str(t).encode()) for t in tag])
@njit(cache=True)
def _herm(t, v, n, dt):
    """Catmull-Rom through unevenly spaced knots."""
    o = np.empty(n); j = 1; m = len(t)
    for i in range(n):
        x = i * dt
        while j < m - 3 and x >= t[j + 1]: j += 1
        h = t[j + 1] - t[j]; u = (x - t[j]) / h
        a = (v[j + 1] - v[j - 1]) / (t[j + 1] - t[j - 1]) * h; b = (v[j + 2] - v[j]) / (t[j + 2] - t[j]) * h
        u2 = u * u; u3 = u2 * u
        o[i] = (2 * u3 - 3 * u2 + 1) * v[j] + (u3 - 2 * u2 + u) * a + (3 * u2 - 2 * u3) * v[j + 1] + (u3 - u2) * b
    return o
def _wander(n, rate, rng, cr=CR):
    """smooth random curve (sd about 1, bounded) with about `rate` uneven turns a second: it has no period to notice."""
    m = int(n / cr * rate * 2) + 9; g = rng.uniform(.5, 1.7, m); t = (np.cumsum(g) - g[0] - g[1] - rng.uniform(0, g[2])) / rate
    return _herm(t, np.clip(rng.normal(0, 1.25, m), -2.1, 2.1), n, 1 / cr)
def _s(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def _hann(u): return np.sin(np.clip(u, 0, 1) * PI / 2) ** 2
def _oct(f, lo, hi): return _s(np.log(np.asarray(f, float) / lo) / math.log(hi / lo))
def _hp(x, f, order=2): return sg.sosfilt(sg.butter(order, f, "high", fs=SR, output="sos"), x, axis=0)
def _lp(x, f, order=2): return sg.sosfilt(sg.butter(order, f, "low", fs=SR, output="sos"), x, axis=0)
def _side(x, f=200.0):
    """keeps the lows in the middle: only L-R is filtered, so L+R is untouched."""
    m = x.mean(1); s = _hp((x[:, 0] - x[:, 1]) * .5, f, 4); return np.stack([m + s, m - s], 1)
_TINY = np.random.default_rng(0).normal(0, 1e-16, (4801, 2))
def _tiny(n):
    """noise at -320 dB: without it filters and FFTs crawl through denormal numbers wherever a long part is silent (ten times slower). _fin takes it out."""
    return np.resize(_TINY, (n, 2))
def _notes(notes, strike=False):
    """(index, clean note): velocity held to 0..1, names as pitches, a note that starts a little before 0 starts at 0 (a strike more than .25 s early is left out)."""
    for j, q in enumerate(notes):
        d = q.d if strike else q.d + min(q.t, 0.0); v = min(max(float(q.v), 0.0), 1.0)
        if v > 0 and (q.t >= -.25 if strike else d > 0): yield j, Note(max(float(q.t), 0.0), d, float(_p(q.p)), v, q.art or {})
def _fin(x, n, gain=1.0):
    x = np.asarray(x, np.float64)[:n] * gain; k = min(n, 384); x[np.abs(x) < 1e-10] = 0
    if k: x[-k:] *= (np.cos(np.linspace(0, PI / 2, k)) ** 2)[:, None]
    return np.ascontiguousarray(x, dtype=F32)
def _ctl(path, n): return F.curve(path, n)[::HOP].astype(float)
def _seg(c, i, m):
    """m control points of c from sample i on (the last value holds)."""
    return c[np.minimum(np.arange(m) + i // HOP, len(c) - 1)]

@njit(cache=True, fastmath=True)
def _bank(out, i0, f, L, R, ph0):
    """partials with complex envelopes. f[p, m] Hz; L, R[p, m] complex levels, drawn as straight lines between control points."""
    n = out.shape[0]; P, M = f.shape
    for p in range(P):
        ph = ph0[p]
        for m in range(M - 1):
            b = i0 + m * HOP
            if b + HOP > n: break
            w = math.pi * (f[p, m] + f[p, m + 1]) / SR
            l = L[p, m]; r = R[p, m]; dl = (L[p, m + 1] - l) / HOP; dr = (R[p, m + 1] - r) / HOP
            if abs(l) + abs(r) + abs(dl) + abs(dr) > 1e-9:
                z = complex(math.cos(ph), math.sin(ph)); q = complex(math.cos(w), math.sin(w))
                for i in range(HOP):
                    out[b + i, 0] += l.real * z.imag + l.imag * z.real; out[b + i, 1] += r.real * z.imag + r.imag * z.real
                    z *= q; l += dl; r += dr
            ph = (ph + w * HOP) % (2 * math.pi)

def _cnoise(P, M, bw, rng):
    """(P, M) complex noise of unit power, each row low-passed at bw[p] Hz: one narrow band of noise around each partial."""
    x = rng.standard_normal((P, M + 400, 2)).astype(F32).view(np.complex64)[..., 0]
    for p in range(P):
        a = 1 - math.exp(-2 * PI * bw[p] / CR); y = sg.lfilter([a], [1, a - 1], sg.lfilter([a], [1, a - 1], x[p])); x[p] = y / math.sqrt(float(np.mean(np.abs(y[200:]) ** 2)) + 1e-20)
    return x[:, 400:]

def _pitch_art(n, d, m):
    """semitone offsets from slide_from / scoop / bend, at control rate."""
    c = np.zeros(m); t = np.arange(m) / CR; a = n.art; s0 = a.get("slide_from", 0) - abs(a.get("scoop", 0))
    if s0: c += s0 * (1 - _s(t / a.get("slide_time", a.get("scoop_time", .25))))
    if a.get("bend"): b = np.array([(0, 0)] + [q[:2] for q in a["bend"]] if a["bend"][0][0] > 0 else [q[:2] for q in a["bend"]], float); c += gaussian_filter1d(np.interp(t / d, b[:, 0], b[:, 1]), .05 * CR, mode="nearest")
    return c

# =====================================================================================================================
# 1. ground
# =====================================================================================================================
def ground(notes, length_s, seed=0, attack=2.5, release=4.0, bright=.4, breath=.3, move=.5, width=.7, sub=.15, drive=.35, gain=1.0):
    n = K.n_(length_s)
    if n <= 0: return K.silence(0)
    out = np.zeros((n + HOP, 2)); air = np.zeros(n // HOP + 2); br = _ctl(bright, n)
    for j, q in _notes(notes):
        i0 = K.n_(q.t); at = max(.03, q.art.get("attack", attack)); re = max(.05, q.art.get("release", release))
        if i0 >= n: continue
        g32 = lambda x: np.asarray(x, F32); rng = _rng(seed, "ground", j); M = min(int((q.d + re) * CR) + 3, (n - i0) // HOP + 2); t = np.arange(M) / CR; f0 = float(hz(q.p))
        k = np.arange(1, int(np.clip(2400 / f0, 12, 30)) + 1); k = k[(k == 1) | (k * f0 < 11000)]; u = (k - 1) / 29.0
        if sub > 0 and f0 > 52: k = np.append(k, .5); u = np.append(u, 0)
        P = len(k); B = 2.2e-5; W = lambda rates: np.array([_wander(M, z, rng).astype(F32) for z in rates]); ct = W(rng.uniform(.08, .2, P)) * (1 + 2.2 * u[:, None]) + 1.6 * _wander(M, .11, rng) + 100 * _pitch_art(q, q.d, M)
        f = f0 * k[:, None] * np.sqrt((1 + B * k * k) / (1 + B))[:, None] * 2 ** (ct / 1200); f = g32(f); del ct
        # level: a broad body round 85 Hz, a slope above it that light and force lay flatter, two wide formants of a big box
        fk = f0 * k; o = np.log2(fk / 85.0)[:, None]; b = np.clip(_seg(br, i0, M) + .45 * (q.v - .7), -.2, 1.3)[None]
        dB = np.where(o < 0, -4.2 * np.abs(o) ** 1.5, -(8.8 - 5.6 * b) * np.maximum(o, 0)) - (1.15 - .8 * np.minimum(b, 1.2)) * np.maximum(o - 2.2, 0) ** 2 * 3
        dB = dB + (2.5 * np.exp(-(np.log2(fk / 235) / .45) ** 2) + 2 * np.exp(-(np.log2(fk / 560) / .4) ** 2) + rng.normal(0, 1.1, P) * (k > 1))[:, None]
        dB = dB - 14 * (np.maximum(k / k[k >= 1].max() - .6, 0)[:, None] / .4) ** 2                    # no cliff at the last partial
        if k[-1] == .5: dB[-1] = dB[0] + 20 * math.log10(sub) - 12 * (1 - float(_oct(f0 / 2, 24, 34)))
        dB = g32(dB); w = g32(_oct(fk, 120, 260) * width)[:, None]; sd = move * (1.9 + 3.2 * (1 - np.exp(-(fk - f0).clip(0) / 260)))[:, None]
        wa = lambda: W(rng.uniform(.1, .3, P) * (1 + u))
        mv = wa() * g32(sd) + g32(move * 1.7 * _wander(M, .16, rng) * (1 + u[:, None])); dv = wa() * g32(sd * .75) * w; pan = g32(rng.uniform(-1, 1, P))[:, None] * w * 3; th = (g32(rng.uniform(-.55, .55, P))[:, None] + g32(.3) * wa()) * w
        A = 10 ** ((dB - 10 * np.log10(np.sum(10 ** (dB / 10), 0))) / 20) * 10 ** (np.clip(mv, -9, 7) / 20); del mv, dB
        # each partial speaks and leaves in its own time; the air is there first
        ta = at * rng.uniform(.8, 1.1, P) * (.75 + .25 * np.minimum(u * 2, 1)); d0 = at * .22 * rng.uniform(0, 1, P) * (k > 1); tr = re * rng.uniform(.88, 1, P) * (1 - .45 * np.minimum(u * 1.5, 1))
        rise = g32(_hann((t - d0[:, None]) / ta[:, None])); fall = g32((1 - _hann((t - q.d) / tr[:, None])) ** 1.4); bw = 1.1 + 1.0 * np.maximum(k, 1) ** .7
        lv = .165 * 10 ** (24 * (q.v - .8) / 20) * (f0 / 65.4) ** -.12; y = np.zeros((min(n - i0, M * HOP) + HOP, 2)); p0 = rng.uniform(0, 2 * PI, P)
        for a in range(0, P, 6):            # a few partials at a time: long notes stay small in memory
            c = slice(a, a + 6); ri, e, wc = rise[c], lv * A[c] * fall[c], .8 * w[c]; N0, N1, N2 = (_cnoise(len(ri), M, bw[c], rng) for _ in range(3)); spr = 10 ** ((dv[c] + pan[c]) / 20)
            nl = breath * (.17 + .80 * np.minimum(u[c] * 1.6, 1))[:, None] * np.sqrt(np.maximum(ri, _hann(t / (.6 * ta[c, None])))); tn = ri * np.exp(1j * th[c]); r1 = np.sqrt(1 - wc); r2 = np.sqrt(wc)
            _bank(y, 0, f[c], (e * spr * (tn + nl * (r1 * N0 + r2 * N1))).astype(np.complex64), (e / spr * (tn.conj() + nl * (r1 * N0 + r2 * N2))).astype(np.complex64), p0[c])
        if drive > 0: m = y.mean(1) / (lv * 2.2); y += (lv * .22 * drive * m * m)[:, None]        # even harmonics, note by note: a chord does not turn to mud
        e = min(len(y), len(out) - i0); out[i0:i0 + e] += y[:e]
        g = np.sqrt(rise[0] * fall[0]) * lv; a0 = i0 // HOP; e = min(M, len(air) - a0); air[a0:a0 + e] = np.hypot(air[a0:a0 + e], g[:e])
    x = _hp(out[:n] + _tiny(n), 19)
    if breath > 0: x += _air(n, _rng(seed, "air"), width) * (np.interp(np.arange(n) / HOP, np.arange(len(air)), air) * .13 * breath)[:, None]
    return _fin(_side(x), n, gain)
def _air(n, rng, width=.7):
    """wind in something long: soft low noise whose colour drifts, unit RMS, wide above the lows."""
    c, s = rng.standard_normal((n, 1)).astype(F32), rng.standard_normal((n, 1)).astype(F32); m = n // HOP + 2; o = 0
    for f0, r in ((210.0, .23), (520.0, .31)):
        fc = np.interp(np.arange(n) / HOP, np.arange(m), f0 * 2 ** (.45 * _wander(m, r, rng))).astype(F32); lv = np.interp(np.arange(n) / HOP, np.arange(m), 10 ** (.12 * _wander(m, r * 1.7, rng)))[:, None]
        o = o + F._svf(np.concatenate([c + .8 * width * s, c - .8 * width * s], 1), fc, np.full(n, .9, F32), 2, 1) * lv
    o = _lp(_hp(o, 130), 1500); return o / (math.sqrt(float(np.mean(o ** 2))) + 1e-12)

# =====================================================================================================================
# 2. bow
# =====================================================================================================================
@njit(cache=True, fastmath=True)
def _k_bow(out, nz, white, f, lev, fc, beta, onset, stop, tatt, tring, nlev, ph0):
    """one string. A Helmholtz sawtooth built harmonic by harmonic on ONE phase (a bowed string is locked: no loose partials),
    its corner rounded by fc (bow force), combed lightly by the bow's place beta, noise let through while the string slips."""
    M = len(f); H = 160; a0 = np.zeros(H + 1); a1 = np.zeros(H + 1); ph = ph0; c = np.empty(HOP); s = np.empty(HOP); pr = np.empty(HOP); pi = np.empty(HOP); acc = np.empty(HOP); n = len(out)
    for m in range(M - 1):
        b = m * HOP
        if b + HOP > n: break
        f1 = f[m + 1]; ta = (m + 1) / CR - onset; tr = (m + 1) / CR - stop; top = min(H, int(9500.0 / f1))
        for k in range(1, H + 1):
            if k > top or ta <= 0 or tr > tring * 2.2: a1[k] = 0.0; continue
            x = k * f1 / fc[m + 1]; a = lev[m + 1] / k / (1 + x * x) ** .8 * (1 - .30 * math.cos(6.2831853 * k * beta[m + 1]))
            u = ta / (tatt * (.7 + .9 * min(1.0, k / 14.0)))
            if u < 1: a *= u * u * (3 - 2 * u)
            if tr > 0: a *= math.exp(-6.9 * tr / tring * (1 + .16 * (k - 1)))
            q = k * f1
            if q > 6500: a *= max(0.0, 1 - (q - 6500) / 2800) ** 2
            a1[k] = a
        w = math.pi * (f[m] + f1) / SR
        for i in range(HOP): x = ph + w * i; c[i] = math.cos(x); s[i] = math.sin(x); pr[i] = c[i]; pi[i] = s[i]; acc[i] = 0.0
        for k in range(1, H + 1):
            x = a0[k]; d = (a1[k] - x) / HOP
            if k > top and x == 0.0: break
            for i in range(HOP):
                acc[i] += (x + d * i) * pi[i]; y = pr[i] * c[i] - pi[i] * s[i]; pi[i] = pr[i] * s[i] + pi[i] * c[i]; pr[i] = y
            a0[k] = a1[k]
        g = nlev[m]; dg = (nlev[m + 1] - g) / HOP
        for i in range(HOP):
            out[b + i] += acc[i]; x = (ph + w * i) / 6.2831853; x -= math.floor(x); x = min(x, 1 - x) / .11
            nz[b + i] += white[b + i] * (g + dg * i) * (.45 + 1.5 / (1 + x * x * x * x))
        ph = (ph + w * HOP) % 6.283185307179586
_BODY = {}
def _body(kind, seed, width):
    """impulse responses (L, R) of a wooden body: about 90 modes from 60 Hz to 7 kHz give every harmonic its own strength, so vibrato
    makes the tone shimmer and no two pitches are the same colour. The phase is minimum phase plus a few ms of scatter, so the wave is not a train of spikes."""
    key = (kind, int(seed), round(float(width), 3))
    if key in _BODY: return _BODY[key]
    rng = _rng(seed, "body", kind); N = 1 << 15; f = np.fft.rfftfreq(N, 1 / SR); f[0] = .5; H = []
    fm = [96 * rng.uniform(.97, 1.03), 172 * rng.uniform(.97, 1.03), 214 * rng.uniform(.97, 1.03)]
    while fm[-1] < 7000: fm.append(fm[-1] + rng.uniform(.35, 1.65) * min(95.0, 30 + fm[-1] * .06))
    fm = np.array(fm); Q = rng.uniform(14, 26, len(fm)); g = rng.lognormal(0, .45, len(fm))
    for c in range(3):
        sgn = rng.choice([-1, 1], len(fm)) * g * rng.lognormal(0, .35, len(fm)); h = np.zeros(len(f), complex)
        for a, b, q in zip(fm, sgn, Q): h += b * (1j * f / a / q) / (1 - (f / a) ** 2 + 1j * f / a / q)
        l = 20 * np.log10(np.abs(h) + 1e-4); lf = np.log2(f); gr = np.linspace(math.log2(20), math.log2(20000), 1200); de = np.interp(lf, gr, (3.4 + 2.5 * np.clip(_wander(1200, .035, _rng(seed, "wood", kind), 1), -1.3, 1.3)) / (1 + np.maximum(gr - 9.5, 0))) / 1000; lg = np.interp(gr, lf, l)
        H.append(np.interp(lf, gr, np.clip(lg - gaussian_filter1d(lg, 26, mode="nearest"), -9, 6)))        # the ripple of the modes, flat on average
    o = np.log2(f); env = -12 * np.log2(1 + (52 / f) ** 2) / 2 + 2.5 * np.exp(-((o - math.log2(330)) / .8) ** 2) - 2.0 * np.exp(-((o - math.log2(900)) / .45) ** 2) + 2.0 * np.exp(-((o - math.log2(2000)) / .45) ** 2)
    env -= 7 * np.log2(1 + (f / 3000) ** 2) / 2 + 2.5 * np.log2(1 + (f / 900) ** 2) / 2; w = _oct(np.maximum(f, 1), 170, 700) * min(1.0, 1.1 * width); r = []; av = 0; rip = .34 + .46 * _oct(np.maximum(f, 1), 180, 700)
    for c in (1, 2):
        mag = 10 ** ((env + rip * (H[0] * (1 - w) + H[c] * w)) / 20); av = av + mag / 2; L = np.fft.irfft(np.log(mag), N); L[1:N // 2] *= 2; L[N // 2 + 1:] = 0
        h = np.roll(np.fft.irfft(np.exp(np.fft.rfft(L) - 2j * PI * np.cumsum(de) * (SR / N)), N), 120)[:K.n_(.3)]; h[:96] *= np.linspace(0, 1, 96); h[-2400:] *= np.linspace(1, 0, 2400) ** 2; r.append(h)
    _BODY[key] = (np.stack(r, 1), f, av); return _BODY[key]

def _phrases(notes, gap=.05):
    out = []; last = None
    for q in sorted(notes, key=lambda z: z.t):
        q = Note(q.t, max(q.d, .02), float(q.p), q.v, q.art)
        if last is not None and q.t - (last.t + last.d) < gap and not (q.art.get("bow") or q.art.get("tongue")): last.d = max(.02, q.t - last.t); out[-1].append(q)
        else:
            if last is not None: last.d = max(.02, min(last.d, q.t - last.t - .01))
            out.append([q])
        last = q
    return out
def bow(notes, length_s, seed=0, players=1, bright=.45, vib=.24, vib_rate=4.7, noise=.35, attack=.26, release=1.1, glide=.13, swell=.5, bowlen=5.5, width=.6, loose=1.0, gain=1.0):
    n = K.n_(length_s); attack, release, bowlen = max(attack, .02), max(release, .05), max(bowlen, .3)
    if n <= 0: return K.silence(0)
    players = int(np.clip(players, 1, 12)); G = min(players, 4); dry = np.zeros((G, n + HOP, 2), F32); nzb = np.zeros((G, n + HOP, 2), F32); ph = _phrases([q for _, q in _notes(notes)]); br = _ctl(bright, n)
    bod = [_body("low", 11 + seed * 7 + g, width) for g in range(G)]; bf = bod[0][1]
    # loudness of each pitch through the body, so that a strong mode colours a note but does not shout it
    pg = np.arange(24, 90, .25); ks = np.arange(1, 40)[:, None] * hz(pg); av = np.sqrt(sum(b[2] ** 2 for b in bod) / G); a = np.interp(ks, bf, av) / (ks / ks[0]) / (1 + (ks / (970 * np.clip(ks[0] / 200, .8, 2.2) ** .45)) ** 2) ** .8 * 10 ** (.2 * _oct(ks, 900, 3000)) / (1 + (38 / ks) ** 2)
    lv = gaussian_filter1d(10 * np.log10(np.sum(a ** 2, 0)), 1.0)        # as the ear weighs it
    for pl in range(players):
        g0 = _rng(seed, "player", pl); solo = players == 1; spread = 0 if solo else (2 * ((pl * .618 + .13) % 1) - 1) * width; a = (spread + 1) * PI / 4; pan = np.array([math.cos(a), math.sin(a)], F32) * F32(math.sqrt(2) * 10 ** (g0.normal(0, 0 if solo else 1.2) / 20))
        tune = 0 if solo else g0.normal(0, 5.5) * loose; vr = vib_rate * (1 if solo else g0.uniform(.9, 1.1)); vd = vib * (1 if solo else g0.uniform(.6, 1.25)); tone = 0 if solo else g0.normal(0, .07); late = 0 if solo else g0.normal(0, .014) * loose
        for i, P in enumerate(ph):
            rng = _rng(seed, "bow", pl, i); jit = lambda: 0.0 if solo else rng.normal(0, .022) * loose + late
            st = np.array([q.t + (jit() if c or not solo else 0) for c, q in enumerate(P)]); st[0] = max(0.0, st[0]); st = np.maximum.accumulate(st + np.arange(len(st)) * 1e-4); end = max(st[-1] + .05, P[-1].t + P[-1].d + jit())
            i0 = K.n_(st[0]); nx = ph[i + 1][0].t if i + 1 < len(ph) else 1e9
            if i0 >= n: continue
            M = min(int((end - st[0] + release * 2.2) * CR) + 3, (n - i0) // HOP + 2); t = np.arange(M) / CR; rel = st - st[0]; e = end - st[0]; ds = np.diff(np.append(rel, e))
            pit = np.full(M, float(P[0].p)); vdp = np.zeros(M); vrt = np.full(M, vr); D = np.zeros(M); slip = np.zeros(M); offs = rng.normal(0, 1.6 + 2 * (not solo), len(P)) * loose; arts = np.zeros(M)
            for c, q in enumerate(P):
                d = ds[c]; m0 = min(M, int(rel[c] * CR)); m1 = M if c + 1 == len(P) else min(M, int(rel[c + 1] * CR)); tt = t[m0:m1] - rel[c]; u = tt / d
                if c:
                    iv = q.p - P[c - 1].p; gt = q.art.get("glide", glide * (.75 + .05 * min(abs(iv), 12)) * rng.uniform(.75, 1.35)); pit += (iv + (offs[c] - offs[c - 1]) / 100) * _s((t - rel[c] + .42 * gt) / max(gt, .012)); slip += min(1, abs(iv) / 5) * np.exp(-((t - rel[c] - .08 * gt) / max(.5 * gt, .02)) ** 2)
                art = _pitch_art(q, d, m1 - m0 + 1)[:m1 - m0]
                if len(art): arts[m0:m1] = art
                dl = q.art.get("vib_delay", np.clip(.30 + .16 * d, .35, 1.1) * rng.uniform(.8, 1.25)); dep = q.art.get("vib", vd * rng.uniform(.8, 1.2) * (.75 + .4 * q.v) * float(_s((d - .55) / .7)))
                vdp[m0:m1] = dep * _s((tt - dl) / rng.uniform(.6, 1.1)) * (1 - .5 * _s((tt - d + .4) / .4) * (c + 1 == len(P))); vrt[m0:m1] = q.art.get("vib_rate", vr * rng.uniform(.96, 1.05)) * (1 + .05 * np.clip(u, 0, 1))
                if q.art.get("dyn"): x = np.array(q.art["dyn"], float); D[m0:m1] = np.interp(u, x[:, 0], x[:, 1])
                else: top = rng.uniform(.42, .66); hump = np.where(u < top, _s(u / top), 1 - _s((u - top) / (1 - top)) * .9); D[m0:m1] = q.v + rng.normal(0, .015) + swell * .26 * min(1, max(0, d - .5) / 2.5) * (hump - .45)
            pit += offs[0] / 100 + (gaussian_filter1d(arts, .018 * CR, mode="nearest") if arts.any() else 0); D = gaussian_filter1d(D, .09 * CR, mode="nearest") + .03 * _wander(M, .7, rng) + .014 * _wander(M, 3.3, rng); vdp = gaussian_filter1d(vdp, .06 * CR, mode="nearest")
            vp = 2 * PI * np.cumsum(gaussian_filter1d(vrt, .1 * CR, mode="nearest") * (1 + .055 * _wander(M, .9, rng))) / CR + rng.uniform(0, 6.28); am = np.clip(1 + .28 * _wander(M, .8, rng), .25, 1.8)
            fst = _wander(M, 9.0, rng); f = hz(pit + vdp * am * (np.sin(vp) - .12 + .10 * np.sin(2 * vp + .8)) + (tune + 2.4 * _wander(M, .3, rng) + 1.9 * _wander(M, 3.0, rng) + 1.3 * fst) / 100 - .10 * np.exp(-t / .07))
            # one bow after another: a new one where notes change if the old one is used up, or softly inside a very long note
            ta = P[0].art.get("attack", attack) * (1.35 - .6 * P[0].v) * rng.uniform(.88, 1.15); off = min(.45, .3 * ds[-1]); D -= .17 * np.exp(-t / (1.8 * ta)) + .24 * _s((t - e + off) / off)        # the bow settles in, and eases off before it leaves
            E = 1 - .24 * np.clip(slip, 0, 1); bump = np.zeros(M); bl = bowlen * (1 if solo else rng.uniform(.75, 1.25)); used = 0.0 if solo else rng.uniform(0, .6) * bl * (len(P) > 1 or ds[0] > bl); turns = []        # (when, how much the tone gives way, width)
            for c, d in enumerate(ds):
                if c and abs(P[c].p - P[c - 1].p) < .3 and not P[c].art.get("tie"): turns.append((rel[c] + .01, rng.uniform(.58, .7), rng.uniform(.045, .06))); used = 0        # the same pitch again: a new bow, or it would be one long note
                elif c and (used + d > bl * 1.15) and used > .35 * bl: turns.append((rel[c] + .01, rng.uniform(.3, .45), rng.uniform(.035, .055))); used = 0
                while used + d > bl * 1.35: x = rng.uniform(.62, 1.2) * (bl - used if used else min(bl, d * .55)); turns.append((rel[c] + ds[c] - d + x, rng.uniform(.16, .36), rng.uniform(.045, .08))); d -= x; used = 0
                used += d
            for x, a, w in turns:
                z = t - x; E *= 1 - a * np.exp(-(z / np.where(z < 0, w, w * 1.7)) ** 2); bump += min(1, 2 * a) * np.exp(-((z - .02) / .045) ** 2)
            force = np.clip(D, .05, 1.1)
            b = _seg(br, i0, M) + tone; cut = 2 ** (np.log2(520) + 2.0 * b + 2.7 * (force - .55) + .09 * _wander(M, 5, rng) + .10 * _wander(M, .5, rng)) * (1 - .25 * bump.clip(0, 1)) * (.72 + .28 * _s(t / (2.2 * ta))) * np.clip(hz(pit) / 200, .8, 2.2) ** .45
            comp = np.interp(pit, pg, lv); L = .33 * 10 ** ((23 * (force - .8) - comp - .1 * (60 - pit).clip(0, 24)) / 20) * E * (1 + .012 * fst) / math.sqrt(players) ** .92
            nl = .135 * noise * L * (.75 + .5 * force) * (_hann(t / (.45 * ta)) * (1 + 1.6 * np.exp(-t / (.55 * ta))) * (1 + 1.3 * bump)) * (1 - _s((t - e) / .07)) * 10 ** (.1 * _wander(M, 4, rng))
            N = min(n - i0, M * HOP) + HOP; o = np.zeros(N); z = np.zeros(N); beta = .115 + .014 * _wander(M, .5, rng)
            _k_bow(o, z, rng.standard_normal(N), f, L, cut, beta, 0.0, e, ta, release, nl, rng.uniform(0, 6.28))
            if nx < 1e8: x = nx - st[0]; w = _s((np.arange(N) / SR - x + .03) / .25); o *= 1 - w; z *= 1 - w
            g = pl % G; k = min(N, dry.shape[1] - i0); dry[g, i0:i0 + k] += (o[:k, None] * pan).astype(F32); nzb[g, i0:i0 + k] += (z[:k, None] * pan).astype(F32)
    y = np.zeros((n, 2)); s = np.concatenate([sg.butter(1, 420, "high", fs=SR, output="sos"), sg.butter(2, 4200, "low", fs=SR, output="sos")])
    for g in range(G):
        x = dry[g] + _tiny(n + HOP) + sg.sosfilt(s, nzb[g] + _tiny(n + HOP), axis=0)
        for c in range(2): y[:, c] += sg.oaconvolve(x[:, c], bod[g][0][:, c])[:n]
    return _fin(_side(_hp(y, 28)), n, gain)

# =====================================================================================================================
# 3. bell
# =====================================================================================================================
#            ratio, level dB, share of the ring time, late bloom 0..1
_BELLS = {"bowl": [(1, 0, 1, 0), (2.005, -15, .8, .3), (2.76, -5.5, .85, .2), (4.09, -19, .7, .7), (5.23, -11, .75, .5), (6.74, -23, .6, .8), (8.36, -19, .6, .6), (11.9, -26, .5, .8), (15.7, -31, .45, .7)],
          "bell": [(.5, -7, 1.1, .1), (1, 0, 1, 0), (1.196, -8, .9, .1), (1.502, -20, .7, .3), (2.0, -4, .85, .05), (2.51, -21, .7, .5), (2.67, -20, .7, .3), (3.01, -13, .75, .3), (4.17, -17, .65, .4), (5.44, -22, .6, .4), (6.8, -27, .5, .5), (8.2, -31, .5, .5)]}
def bell(notes, length_s, seed=0, kind="bowl", ring=1.0, hard=0.0, bright=.5, beat=1.0, width=.8, mallet=.4, third=None, damp=0.0, gain=1.0):
    if kind not in _BELLS: raise ValueError(f"bell: kind {kind!r}? one of {list(_BELLS)}")
    if isinstance(third, str) and third not in ("major", "minor"): raise ValueError(f"bell: third {third!r}? 'major', 'minor' or a ratio such as 1.25")
    n = K.n_(length_s); tab = np.array(_BELLS[kind], float); ring = max(ring, .02)
    if n <= 0: return K.silence(0)
    out = np.zeros((n + HOP, 2))
    if third and kind == "bell": tab[2, 0] = {"major": 1.26, "minor": 1.196}.get(third, third)
    for j, q in _notes(notes, strike=True):
        i0 = K.n_(q.t)
        if i0 >= n: continue
        body = _rng(seed, "metal", kind, round(q.p * 100)); rng = _rng(seed, "strike", j); f0 = float(hz(q.p)); r = tab[:, 0] * np.where(tab[:, 0] == 1, 1, 2 ** (body.normal(0, 7, len(tab)) / 1200))     # the same bell each time it is struck
        fm = r * f0; keep = fm < 9000; fm, T = fm[keep], tab[keep]; P = len(fm); soft = np.clip(q.v + hard, .03, 1.3)
        tc = .0165 * 2 ** (-1.9 * soft) * (261.6 / f0) ** .22 * rng.uniform(.93, 1.07); x = fm * tc                 # time the felt stays on the metal
        lv = T[:, 1] - 2.0 * x + (bright - .5) * 5 * np.log2(np.maximum(fm / f0, .5)) + rng.normal(0, 1.4, P) * (T[:, 0] != 1); lv -= 10 * math.log10(np.sum(10 ** (lv / 10)))
        t60 = np.clip(25 * (fm / 130.8) ** -.40, 2.5, 26) * T[:, 2] ** .5 * body.uniform(.88, 1.12, P) * max(ring * q.art.get("ring", 1), .02)
        M = int(t60.max() * 1.8 * CR) + 2; t = np.arange(M) / CR
        # lowered into water: the pitch sinks (every mode by its own share), the top goes first, the surface laps at both
        dip = q.art.get("dip"); st = np.zeros(M); depth = np.zeros(M)
        if dip is not None and np.any(np.asarray(dip)):
            dt = q.art.get("dip_time", 2.5); pts = [(0, 0), (q.art.get("dip_at", .5), 0, "smooth"), (q.art.get("dip_at", .5) + dt, -abs(dip))] if np.isscalar(dip) else [(a[0], -abs(a[1]), "smooth") for a in dip]
            st = gaussian_filter1d(F.curve([(a[0] / HOP,) + tuple(a[1:]) for a in pts], M).astype(float), .12 * CR, mode="nearest"); depth = np.clip(-st / 3, 0, 1.6); stir = np.convolve(np.abs(np.gradient(st)) * CR, np.exp(-np.arange(int(3 * CR)) / (.9 * CR)) / CR / .9)[:M]
            wob = (.7 * _wander(M, 3.1, rng) + .45 * _wander(M, 5.3, rng)) * np.clip(.10 * depth ** .5 + .16 * stir, 0, .5); st = st + wob
        f2, L, R = [], [], []
        for m in range(P):
            split = beat * body.uniform(.16, 1.0) * (.55 + .3 * math.log2(1 + fm[m] / 200)) * (1 if m else .8); ratio = body.uniform(.22, .5) if T[m, 1] > -6 else body.uniform(.3, .8); w = float(_oct(fm[m], 120, 260)) * width; side = body.choice([-1, 1]); a0 = 10 ** (lv[m] / 20) / math.sqrt(1 + ratio ** 2)
            up = _hann(t / (tc * 1.6)) * (1 - T[m, 3] * .75 * np.exp(-t / (.10 + .25 * T[m, 3]))); dk = np.cumsum(np.concatenate([[0], (1 + 2.6 * depth * max(0.0, math.log2(fm[m] / f0)) + .35 * depth)[:-1]])) / CR
            if damp: dk = dk + np.maximum(0, t - max(q.d, .02)) * t60[m] / damp
            share = body.uniform(.82, 1.2); spl = split * np.clip(1 + .45 * _wander(M, .16, rng), .2, 2); lap = 10 ** (-(.8 + .9 * m) * np.clip(depth, 0, 1) * (1.0 + .5 * _wander(M, 3.7, rng)) / 20 * 2) if depth.any() else 1.0
            for s, (sg_, am) in enumerate(((-ratio, 1.0), (1.0, ratio))):                 # two leaning modes per ring: their beat is slow, uneven and never complete
                ff = (fm[m] + sg_ * spl / (1 + ratio)) * 2 ** ((st * share + .035 * q.v * np.exp(-t / .16) + .012 * _wander(M, .25, rng)) / 12)
                e = a0 * am * up * np.exp(-6.9 * dk / (t60[m] * (.90 if s else 1.06))) * lap; e = np.where(e < a0 * 1.2e-5, 0, e - a0 * 1.2e-5 * _s(t)) ; pn = side * (.75 if s else -.55) * w; th = body.uniform(-.7, .7) * w
                f2.append(ff); L.append(e * math.cos((pn + 1) * PI / 4) * 1.414 * np.exp(1j * th)); R.append(e * math.sin((pn + 1) * PI / 4) * 1.414 * np.exp(-1j * th))
        g = .34 * 10 ** (26 * (q.v - .8) / 20); N = min(n - i0, M * HOP) + HOP; y = np.zeros((N, 2)); _bank(y, 0, np.array(f2), np.array(L, np.complex64), np.array(R, np.complex64), np.zeros(len(f2)))
        if mallet > 0:
            k = min(N, K.n_(.22)); tt = np.arange(k) / SR; c, s = rng.standard_normal(k), rng.standard_normal(k); z = np.stack([c + .5 * width * s, c - .5 * width * s], 1); z = _hp(_lp(z, 480 * 2 ** (1.7 * soft)), 150); z /= math.sqrt(np.mean(z ** 2))
            y[:k] += z * (_hann(tt / (tc * .9)) * np.exp(-tt / (.012 + tc)) * (1 - _s(tt / .21)) * .30 * mallet)[:, None] + (np.sin(2 * PI * 118 * tt * (1 + .2 * np.exp(-tt / .02))) * _hann(tt / .012) * np.exp(-tt / .035) * (1 - _s(tt / .21)) * .16 * mallet)[:, None]
        k = min(len(y), len(out) - i0); out[i0:i0 + k] += y[:k] * g
    return _fin(_side(out[:n] + _tiny(n)), n, gain)

# =====================================================================================================================
# 4. pulse
# =====================================================================================================================
def _band(T, lo, hi, rng, wide=.6):
    """soft-edged stereo noise, unit RMS, T seconds."""
    k = K.n_(T); c, s = rng.standard_normal(k + 2400), rng.standard_normal(k + 2400); z = np.stack([c + wide * s, c - wide * s], 1)
    z = _lp(_hp(z, lo, 2), hi, 2)[2400:]; return z / math.sqrt(float(np.mean(z ** 2)) + 1e-20)
def _low(T, f, at, dec, drop, h2, h3, rng):
    """a round low push: attack at, decay dec (s), falling drop semitones into its pitch, with enough 2nd and 3rd harmonic to be found on a small speaker."""
    t = np.arange(K.n_(T)) / SR; ph = 2 * PI * np.cumsum(f * 2 ** (drop / 12 * np.exp(-t / .05))) / SR
    x = (t / dec / 1.15) ** 1.2; e = _hann(t / at) * np.exp(-x); return e * np.sin(ph) + h2 * _hann(t / (at * .8)) * np.exp(-x * 1.5) * np.sin(2 * ph + rng.uniform(.2, .6)) + h3 * _hann(t / (at * .7)) * np.exp(-x * 2.1) * np.sin(3 * ph + rng.uniform(.6, 1.2))
def _knock(T, fs, dec, at, rng):
    t = np.arange(K.n_(T)) / SR; return sum(a * np.sin(2 * PI * f * rng.uniform(.97, 1.03) * t) * np.exp(-t / (dec * rng.uniform(.8, 1.2))) for f, a in fs) * _hann(t / at)
def _gust(T, t0, at, dec):
    t = np.arange(K.n_(T)) / SR - t0; return _hann(t / at) * np.exp(-np.maximum(t, 0) / dec)
_KINDS = {"pump": ("B1", .30), "engine": ("A1", .26), "press": ("C2", .10), "heart": ("D2", .06)}      # default pitch, default room
def pulse(times, length_s, seed=0, kind="press", pitch=None, tone=1.0, vary=1.0, room=None, strength=.8, gain=1.0):
    if kind not in _KINDS: raise ValueError(f"pulse: kind {kind!r}? one of {list(_KINDS)}")
    n = K.n_(length_s); ev = sorted((max(a, 0.0) if a > -.25 else a, min(b, 1.0)) for a, b in ((float(x), strength) if np.isscalar(x) else (float(x[0]), float(x[1])) for x in times))
    if n <= 0: return K.silence(0)
    out = np.zeros((n, 2)); far = np.zeros((n, 2), F32); f0 = float(hz(_p(pitch if pitch is not None else _KINDS[kind][0]))); room = _KINDS[kind][1] if room is None else room
    for j, (t0, v) in enumerate(ev):
        if t0 >= n / SR or t0 < 0 or v <= 0: continue
        rng = _rng(seed, "pulse", kind, j); gap = min((ev[j + 1][0] - t0) if j + 1 < len(ev) else 9.0, 9.0); q = float(np.clip(gap / .95, .32, 1)); T = 2.4 * max(q, .5); var = lambda s: 1 + vary * rng.normal(0, s)
        f = f0 * 2 ** (vary * rng.normal(0, .12) / 12); hrd = np.clip(v, .1, 1.1); k = K.n_(T); lo = np.zeros(k); hi = np.zeros((k, 2)); at = (1.5 - .6 * hrd) * max(q, .7)
        if kind == "pump":        # the piston lands, water is pushed along, the valve falls shut
            lo += _low(T, f, .024 * at, .15 * q * var(.08), 2.6 * var(.2), .30, .10, rng) + _low(T, f * .97, .16 * q, .13 * q, 0, .25, .05, rng) * .22 * var(.2)
            g = _gust(T, .05 * q, .17 * q * var(.15), .20 * q * var(.15)); w = _wander(k // HOP + 2, 11, rng); w = np.interp(np.arange(k) / HOP, np.arange(len(w)), 10 ** (.28 * w)); hi += _band(T, 190, 620 * var(.1), rng) * (g * w * .12 * var(.2))[:, None]
            a = K.n_(.33 * q * var(.06)); z = _knock(.4, ((286, 1), (451, .6), (683, .3)), .030, .006, rng); z = z[:max(0, k - a)]; hi[a:a + len(z)] += z[:, None] * .085 * var(.2)
            z = _knock(.3, ((342, 1), (560, .5)), .018, .005, rng)[:k]; hi[:len(z)] += z[:, None] * .035 * var(.3)
        elif kind == "engine":    # two breaths of steam to a turn, the second one weaker, and a rod that takes up its play
            sec = min(.46 * gap, .62) * var(.03); lo += _low(T, f, .034 * at, .21 * q * var(.08), 1.2, .32, .12, rng); a = K.n_(sec); z = _low(T, f * 1.03, .040 * at, .16 * q, .8, .32, .10, rng)[:k - a] * .36 * var(.12); lo[a:a + len(z)] += z
            hi += _band(T, 170, 560 * var(.08), rng) * (_gust(T, .008, .040 * at, .13 * q * var(.12)) * .14 * var(.12) + _gust(T, sec, .055, .12 * q) * .065 * var(.2))[:, None] + _band(T, 420, 900, rng) * (_gust(T, .05, .12, .24 * q) * .018 * var(.2))[:, None]
            a = K.n_(.10 * q * var(.12)); z = _knock(.4, ((231, 1), (377, .5), (612, .25)), .028, .007, rng); z = z[:max(0, k - a)]; hi[a:a + len(z)] += z[:, None] * .06 * var(.25)
        elif kind == "press":     # a palm, a bellows: no knock at all, only weight and the air it moves
            lo += _low(T, f, .040 * at, .26 * q * var(.08), .7, .28, .10, rng); hi += _band(T, 180, 480 * var(.1), rng) * (_gust(T, .012, .075 * at, .17 * q * var(.12)) * .17 * var(.15))[:, None] + _band(T, 160, 380, rng) * (_gust(T, .30 * q, .14, .15 * q) * .035 * var(.25))[:, None]
        elif kind == "heart":     # one round swell; the second lobe is far smaller, a little higher and softer still
            lo += _low(T, f, .038 * at, .13 * q * var(.07), 1.0, .26, .09, rng); a = K.n_(.29 * q ** .6 * var(.03)); z = _low(T, f * 1.10, .040 * at, .075 * q, .5, .2, .05, rng)[:k - a] * .30 * var(.1); lo[a:a + len(z)] += z
            hi += _band(T, 190, 430 * var(.1), rng) * (_gust(T, .006, .035 * at, .055 * q) * .19 * var(.15) + _gust(T, a / SR, .04, .04 * q) * .045)[:, None]
        e = 1 - _s((np.arange(k) / SR - T + .3) / .3); g = .46 * 10 ** (26 * (v - .8) / 20); hi *= tone * 10 ** (9 * (min(v, 1.0) - .8) / 20)
        i0 = K.n_(t0); m = min(k, n - i0); lo = _hp(lo, 18) * e; hi = hi * e[:, None]; out[i0:i0 + m] += g * (lo[:m, None] + hi[:m]); far[i0:i0 + m] += (g * (.35 * lo[:m, None] + hi[:m])).astype(F32)
    if room > 0 and ev: out += F.reverb(far, "room", wet=1.0, dry=0, decay=1.7, bright=-.6, hp=170, lp=1100, tail=0, seed=seed)[:n] * room * 2.2
    return _fin(_side(out + _tiny(n)), n, gain)

# =====================================================================================================================
# 5, 6. bloom and tidal
# =====================================================================================================================
def _loudfix(x, y, win, lim=9.0):
    """slow gain (dB) that gives y the loudness x had: K-weighted power under a window of `win` seconds, both sides of now."""
    b = [gaussian_filter1d(F.kblocks(np.concatenate([z, np.zeros((SR // 5, 2), F32)]), .1), win / .1 / 2, mode="nearest") for z in (x, y)]; e = 1e-4 * b[0].max() + 1e-14
    g = np.clip(10 * np.log10((b[0] + e) / (b[1] + e)), -lim, lim); return np.interp(np.arange(len(x)) / SR, (np.arange(len(g)) + .5) * .1, g)
def bloom_curve(times, n, up=.22, fall=6.0, rise=.28, strength=.8):
    """the light itself, 0..1 per sample: every pulse adds up*(what is still missing), nothing jumps, and it sinks by itself."""
    m = n // HOP + 2; x = np.zeros(m); fall, rise = max(fall, .05), max(rise, .01); ev = sorted((float(q), strength) if np.isscalar(q) else (float(q[0]), float(q[1])) for q in times); s = 0.0; last = 0.0
    for t, v in ev:
        i = int(round(t * CR))
        if t < 0: continue
        s *= math.exp(-(t - last) / fall); a = min(1.0, up * v / .8) * (1 - s); s += a; last = t
        if i < m: x[i] += a
    x = sg.lfilter([1], [1, -math.exp(-1 / (fall * CR))], x); a = 1 - math.exp(-2.6 / (rise * CR))
    for _ in range(3): x = sg.lfilter([a], [1, a - 1], x)
    return np.interp(np.arange(n) / HOP, np.arange(m), np.clip(x, 0, 1)).astype(F32)
def bloom(x, times, up=.22, fall=6.0, lo=900.0, hi=9000.0, width=.4, rise=.28, match=True, curve=False):
    x = F._in(x); n = len(x)
    if n == 0: return (x, x[:, 0]) if curve else x
    c = bloom_curve(times, n, up, fall, rise); y = F.filt(x, "lp", (lo * (hi / lo) ** c).astype(F32), slope=12)
    if width: y = F.width(y, 1 + F32(width) * c, lowcut=200)
    if match: y = y * (10 ** (_loudfix(x, y, 3.0) / 20))[:, None].astype(F32)
    return (y, c) if curve else y
def tidal_curve(n, period=14.0, seed=0):
    """0 (out) .. 1 (full): breaths of uneven length, height and lean, with a rest now and then."""
    rng = _rng(seed, "tidal"); t = [-period * rng.uniform(.2, .9)]; v = [0.0]; T = n / SR
    while t[-1] < T + 2 * period:
        d = period * float(np.clip(rng.lognormal(-.04, .33), .5, 1.9)); a = rng.uniform(.38, .6); t.append(t[-1] + d * a); v.append(rng.uniform(.62, 1.0))
        if rng.random() < .3: t.append(t[-1] + d * rng.uniform(.08, .2)); v.append(v[-1] * rng.uniform(.9, 1.0))
        t.append(t[-2] + d if t[-2] + d > t[-1] + .2 * d else t[-1] + .4 * d); v.append(rng.uniform(.05, .36))
    cr = 100; m = int(T * cr) + 3; y = F.curve([(a * cr / SR, b, "smooth") for a, b in zip(np.array(t) - t[0], v)], m + int(-t[0] * cr))[int(-t[0] * cr):].astype(float)
    y = gaussian_filter1d(y, .035 * period * cr, mode="nearest") + .035 * _wander(len(y), 3.2 / period, rng, cr); return np.interp(np.arange(n) / SR * cr, np.arange(len(y)), np.clip(y, 0, 1.05)).astype(F32)
def tidal(x, period=14.0, depth=.5, seed=0, tone=1.0, curve=False):
    x = F._in(x); n = len(x); c = tidal_curve(n, period, seed); lag = K.n_(.045 * period); ct = np.concatenate([np.full(min(lag, n), c[0] if n else 0, F32), c[:max(0, n - lag)]]); d = F.curve(depth, n)
    if tone: lo = F.filt(x, "lp", 700.0, slope=12); a = 10 ** (-tone * d * 11 * (1 - ct) / 20); y = lo + (x - lo) * a[:, None].astype(F32)          # the top follows a little late
    else: y = x
    y = y * (10 ** (-d * 13 * (1 - c) / 20))[:, None].astype(F32); return (y, c) if curve else y

# =====================================================================================================================
# self-test: what the manual claims, measured
# =====================================================================================================================
def _track(x, f, bw=8.0, step=480):
    """level (dB) and frequency (Hz) of whatever rings near f, 100 points a second."""
    m = np.asarray(x, float).mean(1) if x.ndim > 1 else x; z = m * np.exp(-2j * PI * f * np.arange(len(m)) / SR); s = sg.butter(2, bw, fs=SR, output="sos")
    z = (sg.sosfiltfilt(s, z.real) + 1j * sg.sosfiltfilt(s, z.imag))[::step]; return 20 * np.log10(2 * np.abs(z) + 1e-9), f + np.gradient(np.unwrap(np.angle(z))) * SR / step / 2 / PI
def _bp(x, lo, hi): return sg.sosfiltfilt(sg.butter(3, (lo, hi), "band", fs=SR, output="sos"), np.asarray(x, float), axis=0)
def _pw(x): return 10 * math.log10(float(np.mean(np.square(x, dtype=float))) + 1e-20)
def _corr(x, lo, hi): y = _bp(x, lo, hi); return float(np.sum(y[:, 0] * y[:, 1]) / math.sqrt(np.sum(y[:, 0] ** 2) * np.sum(y[:, 1] ** 2) + 1e-30))
def _monoloss(x, lo, hi): y = _bp(x, lo, hi); return _pw(y) - _pw(y.mean(1))
def _click(x):
    """loudest 2 ms above 6 kHz against the whole (dB), and the same if the wave were cut dead at its peak."""
    h = sg.butter(4, 6000, "high", fs=SR, output="sos"); x = np.asarray(x, float); c = x.copy(); c[np.argmax(np.abs(c[:, 0])):] = 0
    return [10 * math.log10(np.convolve(np.square(sg.sosfilt(h, z, axis=0)).mean(1), np.ones(96) / 96, "same").max() + 1e-20) - _pw(x) for z in (x, c)]
def _selftest():
    import time
    bad = []; N = lambda t, d, p, v=.8, **a: Note(t, d, _p(p), v, a)
    def ok(name, cond, val): print(("ok   " if cond else "FAIL ") + f"{name}: {val}", flush=True); bad.append(name) if not cond else None
    line = [N(.5, 3, "D3", .6), N(3.5, 1.5, "F3", .7), N(5, 5, "A3", .75), N(11, 2, "G3", .7), N(13, 6, "D3", .65)]
    g = ground([N(.5, 20, "C2", .7)], 28); b = bow(line, 23); b6 = bow(line, 23, players=6); be = bell([N(.5, 1, "C3", .8)], 30); pu = {k: pulse([.5 + 2 * i for i in range(8)], 19, kind=k) for k in _KINDS}
    # all of them
    al = {"ground": g, "bow": b, "bow x6": b6, "bell": be, **pu}
    ok("lengths, type, finite", all(x.dtype == F32 and np.isfinite(x).all() and len(x) == K.n_(s) for x, s in zip(al.values(), (28, 23, 23, 30, 19, 19, 19, 19))), "exact")
    ok("same seed same samples, other seed other samples", np.array_equal(bow(line[:2], 6), bow(line[:2], 6)) and not np.array_equal(ground([N(0, 2, "C2")], 3), ground([N(0, 2, "C2")], 3, seed=1)), "yes")
    line9 = [N(i * 1.5, 1.5, 50 + i % 7, .6) for i in range(8)]; odd = [Note(-.02, 2, 48, .7), Note(1, 1, 50, 0), Note(2, 1, 52, 3.0)]; z = [f(q, s) for f in (ground, bow, bell) for q, s in ((odd, 0), (odd, .01), ([], 1), (odd, 4), (line9, 3.7))] + [pulse(q, s) for q, s in (([0], 0), ([], 1), ([(-.02, .8), (1, 5.0)], 3))] + [bloom(z0, [0]) for z0 in (g[:0], g[:9])] + [tidal(z0) for z0 in (g[:0], g[:9])]
    ok("empty, very short, cut inside a line, a hair early, too loud: nothing breaks", all(np.isfinite(x).all() and (not len(x) or np.abs(x).max() < 1.5) for x in z), "yes"); y = bell([N(0, 1, "C2", .8)], 120, ring=3); r = _pw(y[64 * SR:70 * SR]) - _pw(y[52 * SR:58 * SR]); ok("bell: a long ring is never chopped", -16 < r < 0, f"{r:.0f} dB from 55 s to 67 s at ring=3")
    ok("peaks", all(.15 < np.abs(x).max() < .98 for x in al.values()), " ".join(f"{k} {np.abs(x).max():.2f}" for k, x in al.items()))
    ok("DC under -90 dBFS", all(20 * np.log10(abs(x.astype(float).mean()) + 1e-12) < -90 for x in al.values()), f"worst {max(20 * np.log10(abs(x.astype(float).mean()) + 1e-12) for x in al.values()):.0f}")
    ok("mono below 110 Hz", all(_corr(x, 40, 105) > .95 and _monoloss(x, 40, 105) < .1 for x in al.values()), f"worst L/R correlation {min(_corr(x, 40, 105) for x in al.values()):.3f}")
    w = {k: max(_monoloss(x, a, 2 * a) for a in (200, 400, 800, 1600)) for k, x in al.items()}; ok("mono sum loses under 2.2 dB in any octave 200-3200 Hz", max(w.values()) < 2.2, " ".join(f"{k} {v:.1f}" for k, v in w.items()))
    ok("silent before the first note and after the tail (under -90 dBFS)", all(np.abs(x[:K.n_(.42)]).max() < 3.2e-5 for x in al.values()) and all(np.abs(x[-K.n_(.5):]).max() < 3.2e-5 for x in (g, b, b6)), "yes")
    ph = {k: _pw(_bp(x, 150, 700)) - _pw(x) for k, x in al.items()}; ok("150-700 Hz share", all(v > (-19 if k in pu else -12) for k, v in ph.items()), " ".join(f"{k} {v:.0f}" for k, v in ph.items()) + " dB")
    # ground
    c = [(_track(g, 65.406 * k, 6)[1][600:1900].mean() / (65.406 * k * math.sqrt((1 + 2.2e-5 * k * k) / (1 + 2.2e-5)))) for k in range(1, 9)]; c = 1200 * np.log2(c); ok("ground: partials 1-8 in tune", np.abs(c).max() < 8, f"within {np.abs(c).max():.1f} cents")
    L = np.array([_track(g, 65.406 * k, 6)[0][400:1950] for k in range(1, 13)]); r = np.corrcoef(L)[np.triu_indices(12, 1)]; ok("ground: partials move, each by itself", L[1:].std(1).min() > .5 and np.abs(r).mean() < .55, f"level sd {L.std(1).min():.1f}-{L.std(1).max():.1f} dB, mean |correlation| {np.abs(r).mean():.2f}")
    q = ground([N(.5, 20, "C2", .7)], 28, breath=0, drive=0); ok("ground: nothing above the last partial (no steps in the envelopes)", _pw(_bp(q, 6000, 20000)) - _pw(q) < -100, f"{_pw(_bp(q, 6000, 20000)) - _pw(q):.0f} dB above 6 kHz"); ok("ground: breath under the tone", -34 < _pw(g - ground([N(.5, 20, 'C2', .7)], 28, breath=0)) - _pw(g) < -18, f"{_pw(g - ground([N(.5, 20, 'C2', .7)], 28, breath=0)) - _pw(g):.0f} dB")
    e = 10 * np.log10(np.convolve(np.square(g, dtype=float).mean(1), np.ones(4800) / 4800, "same")[::480] + 1e-16); m = np.median(e[600:1900]); ok("ground: soft start", np.argmax(e > m - 3) / 100 - .5 > .8, f"-20 dB after {np.argmax(e > m - 20) / 100 - .5:.2f} s, -3 dB after {np.argmax(e > m - 3) / 100 - .5:.2f} s (attack=2.5)")
    # bow
    f = _track(b, 220, 25)[1]; mc = 1200 * np.log2(f / 220); st = mc[560:600]; v = mc[750:980] - gaussian_filter1d(mc[750:980], 25); z = np.nonzero(np.diff(np.sign(v)) > 0)[0]; per = np.diff(z) / 100
    ok("bow: in tune, straight at first, vibrato later", abs(np.median(mc[600:980])) < 12 and np.ptp(st) < 14 and v.std() > 6, f"A3 {np.median(mc[600:980]):+.1f} cents, first half second within {np.ptp(st):.0f} cents, then +-{v.std() * 1.41:.0f}"); ok("bow: vibrato is slow and uneven", 4 < 1 / per.mean() < 5.6 and per.std() / per.mean() > .02, f"{1 / per.mean():.1f} Hz, cycle length varies {100 * per.std() / per.mean():.0f} %")
    e = 10 * np.log10(np.convolve(np.square(b, dtype=float).mean(1), np.ones(1440) / 1440, "same")[::480] + 1e-16); ok("bow: legato never opens a hole", e[330:520].min() > np.median(e[330:520]) - 14, f"deepest dip {np.median(e[330:520]) - e[330:520].min():.1f} dB")
    lv = np.array([F.lufs(bow([Note(0, 2.0, q, .6)], 2.0, vib=0)) for q in range(38, 70, 3)]); ok("bow: even over D2-B4", np.ptp(lv) < 4.5, f"range {np.ptp(lv):.1f} LU"); h = [_pw(_bp(y, 1000, 6000)) - _pw(y) for y in (bow([N(0, 3, "A2", s)], 3) for s in (.3, .9))]; ok("bow: velocity is tone", h[1] - h[0] > 5, f"above 1 kHz {h[0]:.0f} dB at .3, {h[1]:.0f} at .9")
    x = bow([N(0, 6, "D3", .65)], 7); r = _pw((x - bow([N(0, 6, "D3", .65)], 7, noise=0))[SR:5 * SR]) - _pw(x[SR:5 * SR]); ok("bow: hair", -42 < r < -28, f"{r:.0f} dB below the tone"); ok("bow: a section is wider than a player", _corr(b6, 400, 3000) < _corr(b, 400, 3000) - .03, f"L/R {_corr(b, 400, 3000):.2f} -> {_corr(b6, 400, 3000):.2f}")
    lx = 10 * np.log10(np.convolve(np.square(bow([N(.5, 1.5, "G3", .6), N(2, 2, "G3", .6)], 4.5), dtype=float).mean(1), np.ones(1440) / 1440, "same")[::480] + 1e-16); r = np.median(lx[120:280]) - lx[185:225].min(); ok("bow: the same pitch twice is two notes", 4 < r < 14, f"dip {r:.1f} dB")
    lx = 10 * np.log10(np.convolve(np.square(bow([N(0, 40, "D3", .6)], 40), dtype=float).mean(1), np.ones(1440) / 1440, "same")[::480] + 1e-16)[100:3900]; q = sg.find_peaks(gaussian_filter1d(-lx, 1), prominence=1.8)[0]; r = max(np.median(lx[max(0, i - 60):i + 60]) - lx[i] for i in q); ok("bow: turns inside a long note are shallow", r < 6, f"deepest {r:.1f} dB in 40 s")
    # bell
    f0 = 130.813; a, fr = _track(be, f0, 6); ok("bell: strike note in tune", abs(1200 * math.log2(np.average(fr[60:1500], weights=10 ** (a[60:1500] / 10)) / f0)) < 6, f"{1200 * math.log2(np.average(fr[60:1500], weights=10 ** (a[60:1500] / 10)) / f0):+.1f} cents")
    def t60(k, s): y = _track(be, f0 * k, min(25, 6 * k))[0][70:70 + int(s * 100)]; return -60 / np.polyfit(np.arange(len(y)) / 100, y, 1)[0]
    T = [t60(1, 20), t60(2.76, 9), t60(5.23, 6), t60(8.36, 4)]; ok("bell: rings long, the top goes first", 20 < T[0] < 34 and T[0] > T[1] > T[2] > T[3] > 4, "T60 " + ", ".join(f"{t:.0f} s at {f0 * k:.0f} Hz" for t, k in zip(T, (1, 2.76, 5.23, 8.36))))
    y = _track(be, f0, 6)[0][100:2500]; y = y - np.polyval(np.polyfit(np.arange(len(y)), y, 1), np.arange(len(y))); mn = sg.argrelmin(gaussian_filter1d(y, 15), order=40)[0]; d = np.diff(mn); ok("bell: beats are uneven and never close", len(d) < 2 or (d.std() / d.mean() > .06 and y.min() > -16), f"gaps {np.round(d / 100, 1)} s, deepest {y.min():.0f} dB")
    y = bell([N(.2, 1, "A3", .7, dip=3, dip_time=2)], 9); _, fr = _track(y, 200, 40); s = 12 * np.log2(fr[330:500] / 220); ok("bell: dip sinks and laps", -3.6 < s.mean() < -2.4 and s.std() > .02, f"to {s.mean():.2f} semitones, wobble sd {100 * s.std():.0f} cents"); h = [_pw(_bp(z, 500, 8000)[:SR * 3]) - _pw(z[:SR * 3]) for z in (bell([N(0, 1, "A3", s)], 4) for s in (.3, .9))]; ok("bell: velocity is felt or hard", h[1] - h[0] > 4, f"above 500 Hz {h[0]:.0f} dB at .3, {h[1]:.0f} at .9")
    # pulse
    for k, x in pu.items():
        s = np.array([x[K.n_(.5 + 2 * i):K.n_(.5 + 2 * i) + 40000].astype(float) for i in range(8)]); hi = np.array([_bp(q, 200, 900).ravel() for q in s]); r = np.corrcoef(hi)[np.triu_indices(8, 1)].mean(); e = np.abs(sg.hilbert(_bp(s[0], 30, 120).mean(1))); t = (np.argmax(e > .9 * e.max()) - np.argmax(e > .1 * e.max())) / 48
        tp = np.fft.rfftfreq(1 << 17, 1 / SR)[np.argmax(np.abs(np.fft.rfft(s[0].mean(1), 1 << 17)))]; ok(f"pulse {k}: round, low, never the same twice", 6 < t < 45 and 45 < tp < 95 and r < .5, f"rise {t:.0f} ms, body {tp:.0f} Hz, 200-900 Hz layer correlates {r:.2f} between strokes")
    j = {k: _click(x) for k, x in al.items()}; ok("no clicks: loudest 2 ms above 6 kHz (in brackets: the same sound cut dead)", all(a < b - 18 for a, b in j.values()), " ".join(f"{k} {a:.0f} ({b:.0f})" for k, (a, b) in j.items()) + " dB")
    # bloom, tidal
    x = ground([N(0, 30, "C2", .6), N(0, 30, "G2", .5)], 34, bright=.8) + bow([N(0, 30, "E3", .6)], 34, players=5); T = [6 + 1.1 * i for i in range(10)]; y, c = bloom(x, T, curve=True); hf = lambda z, a: _pw(_bp(z, 1500, 9000)[a * SR:(a + 3) * SR])
    ok("bloom: loudness neutral", abs(F.lufs(y) - F.lufs(x)) < 1.5 and max(abs(F.lufs(y[i * SR:(i + 3) * SR]) - F.lufs(x[i * SR:(i + 3) * SR])) for i in range(1, 28, 2)) < 1.5, f"{F.lufs(y) - F.lufs(x):+.2f} LU overall"); u = (hf(y, 13) - hf(x, 13)) - (hf(y, 2) - hf(x, 2)); ok("bloom: light adds up and sinks", u > 5 and c[int(15.9 * SR)] > 2 * c[int(6.9 * SR)] and c[-1] < .15, f"top +{u:.0f} dB, light {c[int(6.9 * SR)]:.2f} after one pulse, {c[int(16.5 * SR)]:.2f} after ten, {c[-1]:.2f} 17 s later")
    ok("bloom: no zipper noise", _pw(_bp(bloom(np.repeat((.5 * np.sin(2 * PI * 200 * np.arange(20 * SR) / SR))[:, None], 2, 1), T, width=0), 3000, 20000)[SR:-SR]) < -95, f"{_pw(_bp(bloom(np.repeat((.5 * np.sin(2 * PI * 200 * np.arange(20 * SR) / SR))[:, None], 2, 1), T, width=0), 3000, 20000)[SR:-SR]):.0f} dB above a 200 Hz sine")
    r = []
    for s in range(4): z = tidal_curve(280 * SR, 14, s)[::4800].astype(float); z -= z.mean(); a = np.correlate(z, z, "full")[len(z) - 1:]; r.append((a / a[0])[80:].max())
    ok("tidal: not periodic", max(r) < .5, f"highest autocorrelation beyond 8 s {max(r):.2f} (a sine gives 1)")
    t0 = time.time(); ground([N(0, 28, "C2")], 30); a = time.time(); bow(line, 30, players=12); d = time.time(); ok("speed", (a - t0) * 2 < 12 and (d - a) * 2 < 25, f"a minute costs ground {2 * (a - t0):.1f} s, 12 players {2 * (d - a):.1f} s")
    print("deep: " + ("all ok" if not bad else f"{len(bad)} FAILED: {bad}")); return not bad
if __name__ == "__main__": sys.exit(0 if _selftest() else 1)
