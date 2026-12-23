"""kw.synth: oscillators, filters, finished synths, 2A03 chip, piezo, and the fridge.
IMPORT  from kw import synth as S      TEST  python -m kw.synth [group ...]   (demos in out/demo/synth/)

CONVENTIONS. Instruments are fn(notes, length_s=None, seed=0, **p) -> float32 (n, 2) starting at t=0, exactly length_s long
(None = last note + tail; a tail that does not fit is faded in 8 ms). A mono line at vel .85, or a 4-note chord at vel .75, peaks
near 0.5. gain=1.0 is a linear trim on everything. Same seed = same samples. Velocity changes brightness as well as level.
Note.art honoured everywhere: glide (s) slide_from/slide_time scoop/scoop_time bend vib/vib_rate/vib_delay fall; also pan (bell), syl (talkbox).
Any "path" parameter takes a number, a list [(t_seconds, value), ...] or an array. Cost: 1 to 20 s of CPU for 2 minutes.
Most instruments carry a small built-in plate (space=.10 to .16). Set space=0 when the mix adds its own reverb.

PHRASING
play(notes, seed=0, time_ms=5, vel=.07, arch=.16, legato=0) -> notes   arched dynamics and small timing drift; use it on every flat line.
arp(grid, chords, pattern='up', rate=.25, octaves=1, gate=.8, vel=.75, accent=.2, accents=None, at=0, transpose=0, lo=None, hi=None, skip=0, seed=0, **art) -> notes
    chords = [(beat, dur, 'G3 B3 D4'), ...], so core.THEME_CHORDS works. pattern: up down updown converge alberti random, or a list of
    chord indices with None = rest. rate in beats. lo/hi ('G4','G6') spread the chord over that range.
    S.pluck(S.arp(g, THEME_CHORDS, 'up', .25, lo='G4', hi='G6'), 20)

MELODY
lead(notes, length_s, seed, style='mono', cutoff=None, res=None, env=None, drive=None, sub=None, glide=None, vib=None, legato=True, width=.5, air=.012, space=.16)
    Monophonic, continuous phase, so it never clicks. style: mono (3 oscillators and a ladder), sync (hard-sync scream), square (soft PWM,
    J-pop), theremin (always glides), talkbox (vowels and soft consonants from art['syl']; robotic, not a human voice).
    cutoff Hz, env = filter envelope in octaves, sub 0..0.5 = octave-down level (over .3 reads an octave lower), vib = auto-vibrato
    depth in semitones on notes over .33 s (0 = off), width 0..1. As a bass: style='mono', cutoff=300, env=2.2, sub=.4, width=0, space=0.
pluck(notes, length_s, seed, bright=.55, decay=.32, sustain=0, body=.5, chiff=.35, spread=.5, space=.12)      polyphonic
fm_bell(notes, length_s, seed, style='dx', index=1, decay=1, spread=.6, strike=.4, space=.14)     dx glass toy tubular temple (last two are long and inharmonic)
fm_ep(notes, length_s, seed, tine=.5, warmth=.5, tremolo=.35, trem_rate=4.6, chorus_mix=.45, space=.10)      DX electric piano, not a Rhodes
brass_synth(notes, length_s, seed, style='jump', bright=.5, detune=None, width=.8, rip=.35, space=.12)     jump (poly stabs) cs80 (slow bloom) fanfare

CHORDS AND BEDS
supersaw_chords(notes, length_s, seed, voices=7, detune=28, mix=.75, width=1, cutoff=9000, res=.08, attack=.004, decay=.6, sustain=.75, release=.28, noise=.05, sub=.18, kicks=None, depth=.85)
    detune = cents of the outer voices (18 tight, 28 trance, 45 wide), cutoff is a path for build-ups, kicks = list of kick times that duck it.
    S.supersaw_chords(ch, 32, kicks=[g.sec(b) for b in range(64)], cutoff=[(0, 700), (15, 12000)])
pad(notes, length_s, seed, style='warm', attack=None, release=None, cutoff=None, movement=1, width=1, vowel='a')
    warm (poly analog) glass (shimmering partials) string-machine (ensemble + phaser) choir-ish (vowel='ao' morphs a to o; a i u e o n)
    frozen (spectral freeze: no attack, never repeats). movement 0..1.5. No built-in plate.
stab(notes, length_s, seed, chord='min7', style='rave', base=60, grit=.5, tone=1, choke=True)
    One sampled chord repitched in parallel (chord memory): each note is a ROOT. style rave hoover dub organ. chord: a name in CHORDS
    (min min7 min9 maj maj7 maj9 7sus 6/9 m6 power) or semitones (0, 3, 7). grit = 12-bit sampler dirt. More than 9 semitones from base sounds chipmunked.

TRANSITIONS (no notes)
noise_riser(length_s, seed, lo=250, hi=9500, tone=.35, root=None, semis=12, curve=2, pulse=0)     ends dead on length_s; pulse = gate Hz, doubling three times
downlifter(length_s, seed, hi=9000, lo=180, tone=.25, root=None, semis=-24)
impact(length_s=2.5, seed, root='G1', metal=.35, size=1)      sub_drop(length_s=1.6, seed, start='G3', end='G0', curve=2.4, drive=1.6)
pump(times, length_s, depth=.85, hold=.03, release=.24) -> gain curve (n,); use x * pump(...)[:, None]

CHIP: an event-driven Ricoh 2A03
chip(channels, length_s, seed, pan=None, bits=4, fps=60, mixer='2a03', board='famicom', clock=1789773, waves=None)
    channels = {'p1': notes, 'p2': notes, 'tri': notes, 'noise': notes, 'w1': notes, ...}: two pulses, a stepped triangle with no volume,
    a 15-bit LFSR, and any number of w* 32-step 4-bit wavetable channels. Each channel is monophonic: a new note cuts the old one.
    Hardware period tables (so up to 6 cents off below 800 Hz, 15 above 1.6 kHz), non-linear DAC mixer, 60 Hz macros that restart on every note.
    Onsets are sample-accurate, not frame-quantised. pan={} is true mono; {'p1': -.8, 'p2': .8} for a hocket. bits=3, 2, 1 = 'smaller'.
    Note.art for the chip: inst (a name in CHIP_INST: lead soft square thin pluck stab echo harp wah brass bass full, or your own dict of
    vol/duty/rel/pitch frame lists), arp=[0,4,7] with arp_rate=1 frame, duty 0..3 or a list (12.5 25 50 75 %), vol list 0..15,
    slide_from, scoop, bend, fall, glide, vib; wave (a name in CHIP_WAVES: sine bass organ bell strings vox nasal saw square).
    Noise notes: art drum = hat openhat snare clap kick crash shaker tick zap tom; pitch ignored; np = -3..3 shifts the period.
    Triangle notes with drum = kick, tom or snare steal the channel for 3 to 7 frames, then the bass note comes back.
    Limits: pulses stop at 55 Hz (A1), triangle at 27 Hz. Below C3 use tri.
chip_echo(notes, delay_s, vel=.45, free=None, repeats=1, **art) -> notes for p2: free (its own part) plus echoes that fit in its gaps
chip_drums(kick=[t], snare=[t], hat=[t], openhat=[t], other=[(t, name, vel)], vel=.9) -> {'tri': notes, 'noise': notes}
    d = S.chip_drums(k, s, h); S.chip({'p1': mel, 'p2': S.chip_echo(mel, .3), 'tri': bass + d['tri'], 'noise': d['noise']}, 30)

PIEZO: the rice cooker's voice
piezo(notes, length_s, seed, octave=2, decay=.6, sustain=.42, style='melody', timer_hz=1e6, body=1, room=.22, size=1)
    Plays `octave` octaves above the written notes (2 for core.THEME, giving 1.2 to 3.2 kHz; 1 is buzzier and lower). Monophonic. style='beep' is
    a hard gate: door alarm = piezo([Note(k*.25, .12, 86) for k in range(3)], octave=0, style='beep'). timer_hz=0 removes the few cents of
    timer error. room 0..1 = kitchen around it. size 1.4 = bigger box. No energy below 400 Hz: it sits on top of any mix.

THE FRIDGE. Everything here is a pure function of ABSOLUTE record time t0, so separate renders join without a click.
fridge_hum(length_s, seed=0, mains=50, level=-36, t0=0, harm=None)
    level = dB RMS. mains = Hz or path of (absolute t, Hz): Osaka is [(0,50),(400,50),(404,60),(9999,60)] with t0 = the movement's start.
    harm = dB offsets per harmonic, number or path: {7: 9} brings out the F (350 Hz, a true 7/4, 31 cents under the keyboard F).
    Use the SAME seed, mains, level and harm for the whole record, or the joins will jump.
hum_stop(length_s=4, seed=0, mains=50, level=-36, t0=0, at=0, shudder=1, harm=None)
    Goes on from fridge_hum at t0, runs until `at`, then relay click, falling pitch, slowing strokes, thunk, jars settling, digital zero about
    2 s after `at`. The thunk peaks near the hum's own peak. S.fridge_hum(60, t0=1180) followed by S.hum_stop(4, t0=1240) is seamless.
kitchen_tone(length_s, seed=0, level=-58, t0=0, life=.5)     2 a.m. room tone; life = distant cars, one every 35 s or so (0 = none). dB RMS.

BUILDING BLOCKS (mono (n,) or stereo (n,2) in, same out; sr=48000 unless given)
osc(kind, f, n=None, phase=0, pw=.5, ratio=2, gain=1)     saw pulse tri sine sync; f Hz scalar (give n) or array; pw and ratio are paths
supersaw(f, n=None, voices=7, detune=28, mix=.75, width=1, seed=0) -> stereo       wavetable(f, pos=0, table='basic', n=None)   basic vox glass digital; pos 0..1 path
fm(f, ratios, levels, route, out=(1,0,0,0), fb=0)     levels: carrier amplitude or modulator index (rad), paths; route = [(carrier, modulator, amount)], modulator > carrier
svf(x, fc, q=.707, mode='lp')   lp bp hp notch, 12 dB        ladder(x, fc, res=.2, drive=1, poles=4)   res 1 = self-oscillation edge. fc and res are paths at audio rate
adsr(n, a, d, s, r, gate=None)   n, gate in samples          lfo(n, rate, shape='sine', phase=0)   sine tri saw square random
pitch_curve(note, dur, prev=None, rng=None, ...) -> MIDI pitch at 1 kHz          chorus(x, rate, depth, delay, mix)   ensemble(x, amount=1)   phaser(x, rate=.18, lo, hi, fb, mix)

HONEST LIMITS. The bare leads are plain when soloed: give them play(), a delay and a counter-line. brass_synth and pad choir-ish are synths, never
pass them off as people. fm_ep gets muddy with close voicings under C3. supersaw_chords has a lot of 200 to 500 Hz: high-pass it at 150 under a bass.
"""
from __future__ import annotations
import os
os.environ.setdefault("OMP_NUM_THREADS", "3")
import math, sys, zlib
import numpy as np
from numba import njit
from scipy import signal
from .core import SR, Note, hz, db, n_, p as _p, fit, mixdown, place, silence, THEME, THEME_CHORDS, Grid

TAU = 2 * math.pi
OS = 2                      # non-linear voices run at 96 kHz and are decimated on the bus
CR = 1000                   # control rate for pitch curves

# ============================================================ helpers
def _rng(seed, *tag): return np.random.default_rng([int(seed) & 0x7FFFFFFF] + [zlib.crc32(str(t).encode()) for t in tag])
def _len(notes, length_s, tail): return float(length_s) if length_s is not None else max((x.t + x.d for x in notes), default=0.0) + tail
def _path(v, n, sr=SR, log=False):
    """scalar | [(t, value), ...] | array -> float64 array of n samples."""
    if np.isscalar(v): return np.full(n, float(v))
    v = v if isinstance(v, np.ndarray) else np.asarray(v, float)
    if v.ndim == 2:
        t = np.arange(n) / sr
        return np.exp(np.interp(t, v[:, 0], np.log(v[:, 1]))) if log else np.interp(t, v[:, 0], v[:, 1])
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(v)), v)
@njit(cache=True, fastmath=True)
def _k_up(c, n, st):
    """linear interpolation of a control curve, st control points per sample."""
    out = np.empty(n); m = len(c) - 2; x = 0.0
    for i in range(n):
        x = i * st; j = min(m, int(x)); w = min(1.0, x - j); out[i] = c[j] * (1 - w) + c[j + 1] * w
    return out
@njit(cache=True, fastmath=True)
def _exp2(x):
    out = np.empty(len(x))
    for i in range(len(x)): out[i] = math.exp(0.6931471805599453 * x[i])
    return out
def _slow(n, rate, rng, sr=SR):
    """smooth random curve in about -1..1 that wanders `rate` times a second."""
    m = int(n / sr * rate) + 5; y = rng.uniform(-1, 1, m); q = min(sr, max(100.0, rate * 24)); k = int(n / sr * q) + 3; x = np.arange(k) / q * rate + 1
    i = np.minimum(x.astype(np.int64), m - 2); f = x - i; f = f * f * (3 - 2 * f); c = y[i] * (1 - f) + y[i + 1] * f
    return _k_up(c, n, q / sr)
_HB = signal.firwin(127, 0.47, window=("kaiser", 9.0)).astype(np.float32)
def _dec(x):
    """96k -> 48k, linear phase."""
    return signal.resample_poly(x, 1, 2, axis=0, window=_HB).astype(np.float32)
def _fin(x, T, gain=1.0):
    x = fit(np.asarray(x, np.float32), T) * np.float32(gain); k = min(n_(0.008), len(x))
    if k: x[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 2)[:, None].astype(np.float32)
    return np.ascontiguousarray(x, dtype=np.float32)
def _pan(pan): return math.cos((pan + 1) * math.pi / 4) * math.sqrt(2), math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
def _sos(x, kind, fc, order=2, sr=SR):
    return signal.sosfilt(signal.butter(order, np.asarray(fc) / (sr / 2), kind, output="sos"), x, axis=0)
def _peak(x, f0, q, g_db, sr=SR):
    A = 10 ** (g_db / 40); w = TAU * f0 / sr; al = math.sin(w) / (2 * q); c = math.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return signal.lfilter(b / a[0], a / a[0], x, axis=0)
def _shelf(x, f0, g_db, high=True, sr=SR):
    A = 10 ** (g_db / 40); w = TAU * f0 / sr; c = math.cos(w); al = math.sin(w) / 2 * math.sqrt(2); s = 2 * math.sqrt(A) * al; h = 1 if high else -1
    b = np.array([A * ((A + 1) + h * (A - 1) * c + s), -2 * h * A * ((A - 1) + h * (A + 1) * c), A * ((A + 1) + h * (A - 1) * c - s)])
    a = np.array([(A + 1) - h * (A - 1) * c + s, 2 * h * ((A - 1) - h * (A + 1) * c), (A + 1) - h * (A - 1) * c - s])
    return signal.lfilter(b / a[0], a / a[0], x, axis=0)
class _Bus:
    def __init__(s, T, sr=SR): s.sr = sr; s.x = np.zeros((int(math.ceil(T * sr)) + 8, 2), np.float32)
    def add(s, t, y, pan=0.0, g=1.0):
        i = int(round(t * s.sr)); y = y[:max(0, len(s.x) - i)]
        if i < 0 or not len(y): return
        if y.ndim == 1:
            a, b = _pan(pan); s.x[i:i + len(y), 0] += (y * (a * g)).astype(np.float32); s.x[i:i + len(y), 1] += (y * (b * g)).astype(np.float32)
        else: s.x[i:i + len(y)] += (y * g).astype(np.float32)

# ============================================================ band-limited step tables (32-tap linear-phase BLEP / BLAMP)
_HT, _NP = 16, 256
def _mk_blep():
    N = 2 * _HT * _NP + 1; x = (np.arange(N) - N // 2) / _NP
    h = np.sinc(0.9 * x) * np.kaiser(N, 9.0); h /= h.sum()
    S = np.cumsum(h) - h / 2; ramp = np.cumsum(S) / _NP
    R = np.zeros((_NP + 1, 2 * _HT)); L = np.zeros_like(R); I = np.zeros_like(R)
    for ph in range(_NP + 1):
        for k in range(-_HT, _HT):
            j = (k + _HT) * _NP + ph; xx = k + ph / _NP
            R[ph, k + _HT] = S[j] - (k >= 0); L[ph, k + _HT] = ramp[j] - ramp[-1] + (N // 2) / _NP - max(xx, 0.0); I[ph, k + _HT] = h[j] * _NP
    I /= I.sum(1, keepdims=True)
    return R, L, I
_BLEP, _BLAMP, _BLIP = _mk_blep()
_SN = 16384
_SIN = np.sin(TAU * np.arange(_SN + 1) / _SN)

@njit(cache=True, fastmath=True)
def _ins(out, i, d, h, R):
    x = d * 256; a = int(x)
    if a > 255: a = 255
    w = x - a; n = len(out); lo = max(0, 16 - i); hi = min(32, n - i + 16)
    for k in range(lo, hi): out[i - 16 + k] += h * (R[a, k] * (1 - w) + R[a + 1, k] * w)
@njit(cache=True, fastmath=True)
def _k_saw(out, f, ph, g, R):
    p = ph
    for i in range(len(f)):
        p += f[i]
        if p >= 1.0: p -= 1.0; _ins(out, i, p / f[i], -2.0 * g, R)
        out[i] += g * (2.0 * p - 1.0)
    return p
@njit(cache=True, fastmath=True)
def _k_pulse(out, f, pw, ph, g, R):
    p = ph; hi = p < pw[0]
    for i in range(len(f)):
        p += f[i]
        if hi and p >= pw[i]: hi = False; _ins(out, i, min(1.0, (p - pw[i]) / f[i]), -2.0 * g, R)
        if p >= 1.0:
            p -= 1.0; hi = True; _ins(out, i, p / f[i], 2.0 * g, R)
            if p >= pw[i]: hi = False; _ins(out, i, (p - pw[i]) / f[i], -2.0 * g, R)
        out[i] += g * ((1.0 if hi else -1.0) - (2.0 * pw[i] - 1.0))
    return p
@njit(cache=True, fastmath=True)
def _k_tri(out, f, ph, g, L):
    p = ph
    for i in range(len(f)):
        q = p; p += f[i]
        if q < 0.5 and p >= 0.5: _ins(out, i, (p - 0.5) / f[i], -8.0 * f[i] * g, L)
        if p >= 1.0: p -= 1.0; _ins(out, i, p / f[i], 8.0 * f[i] * g, L)
        out[i] += g * (1.0 - 4.0 * abs(p - 0.5))
    return p
@njit(cache=True, fastmath=True)
def _k_sync(out, f, ratio, ph, g, R):
    pm = ph; ps = 0.0
    for i in range(len(f)):
        fs = f[i] * ratio[i]; pm += f[i]
        if pm >= 1.0:
            pm -= 1.0; dm = pm / f[i]; pe = ps + fs * (1.0 - dm)
            while pe >= 1.0: pe -= 1.0; _ins(out, i, min(1.0, dm + pe / fs), -2.0 * g, R)
            _ins(out, i, dm, -2.0 * pe * g, R); ps = dm * fs
        else:
            ps += fs
            while ps >= 1.0: ps -= 1.0; _ins(out, i, min(1.0, ps / fs), -2.0 * g, R)
        out[i] += g * (2.0 * ps - 1.0)
@njit(cache=True, fastmath=True)
def _sn(x, T):
    x = (x - math.floor(x)) * 16384.0; i = int(x); w = x - i
    return T[i] * (1 - w) + T[i + 1] * w
@njit(cache=True, fastmath=True)
def _k_sine(out, f, ph, g, T):
    p = ph
    for i in range(len(f)): p += f[i]; p -= math.floor(p); out[i] += g[i] * _sn(p, T)
@njit(cache=True, fastmath=True)
def _k_wt(out, f, pos, ph, W, g):
    """W[morph, mip, 2049]; mip m holds harmonics up to 1024 >> m."""
    p = ph; M = W.shape[0]; K = W.shape[1]
    for i in range(len(f)):
        p += f[i]; p -= math.floor(p)
        lv = max(0.0, math.log2(max(f[i], 1e-9) * 2048 / 0.92)); m = min(K - 1, int(math.ceil(lv)))
        z = min(max(pos[i], 0.0), 1.0) * (M - 1); a = min(M - 2, int(z)); w = z - a
        x = p * 2048; j = int(x); u = x - j
        y = (W[a, m, j] * (1 - u) + W[a, m, j + 1] * u) * (1 - w) + (W[a + 1, m, j] * (1 - u) + W[a + 1, m, j + 1] * u) * w
        out[i] += g * y
@njit(cache=True, fastmath=True)
def _k_fm(out, f, ratio, off, lev, M, w, fb, ph0, T, sr):
    """N-operator FM. lev[op, i] = amplitude (carriers) or index in radians (modulators); M[c, m] routes m into c (m > c)."""
    N = len(ratio); ph = ph0.copy(); y = np.zeros(N); last = 0.0; last2 = 0.0
    for i in range(len(f)):
        for o in range(N - 1, -1, -1):
            ph[o] += f[i] * ratio[o] + off[o] / sr; ph[o] -= math.floor(ph[o]); m = 0.0
            for j in range(o + 1, N):
                if M[o, j] != 0.0: m += M[o, j] * y[j]
            if o == N - 1: m += fb * 0.5 * (last + last2)
            y[o] = lev[o, i] * _sn(ph[o] + m / 6.283185307179586, T)
            if o == N - 1: last2 = last; last = _sn(ph[o] + m / 6.283185307179586, T)
        s = 0.0
        for o in range(N): s += w[o] * y[o]
        out[i] += s
@njit(cache=True, fastmath=True)
def _k_fm2(out, f, rc, rm, oc, om, A, I, st, pc, pm, atk, T, g):
    """one carrier, one modulator; A, I are control curves at st points per sample; atk = attack in samples."""
    m = len(A) - 2; k = 6.283185307179586
    for i in range(len(f)):
        pc += f[i] * rc + oc; pc -= math.floor(pc); pm += f[i] * rm + om; pm -= math.floor(pm); x = i * st; j = min(m, int(x)); w = x - j
        a = (A[j] * (1 - w) + A[j + 1] * w) * g * min(1.0, i / atk); b = I[j] * (1 - w) + I[j + 1] * w; out[i] += a * _sn(pc + b * _sn(pm, T) / k, T)
@njit(cache=True, fastmath=True)
def _k_parts(out, f, ra, ph, gl, gr, E, st, T):
    m = E.shape[1] - 2
    for h in range(len(ra)):
        p = ph[h]
        for i in range(len(f)):
            p += f[i] * ra[h]; p -= math.floor(p); x = i * st; j = min(m, int(x)); w = x - j; y = (E[h, j] * (1 - w) + E[h, j + 1] * w) * _sn(p, T); out[i, 0] += gl[h] * y; out[i, 1] += gr[h] * y
@njit(cache=True, fastmath=True)
def _tan(x): z = x * x; return x * (945.0 - 105.0 * z + z * z) / (945.0 - 420.0 * z + 15.0 * z * z)
@njit(cache=True, fastmath=True)
def _k_svf(x, fc, q, mode, sr):
    a = 0.0; b = 0.0; out = np.empty(len(x), np.float32); lim = 0.47 * sr
    for i in range(len(x)):
        g = _tan(math.pi * min(max(fc[i], 10.0), lim) / sr); k = 1.0 / q[i]; a1 = 1.0 / (1.0 + g * (g + k)); a2 = g * a1; a3 = g * a2
        v3 = x[i] - b; v1 = a1 * a + a2 * v3; v2 = b + a2 * a + a3 * v3; a = 2 * v1 - a; b = 2 * v2 - b
        if mode == 0: out[i] = v2
        elif mode == 1: out[i] = k * v1
        elif mode == 2: out[i] = x[i] - k * v1 - v2
        else: out[i] = x[i] - k * v1
    return out
@njit(cache=True, fastmath=True)
def _sat(x):
    x = min(3.0, max(-3.0, x)); return x * (27.0 + x * x) / (27.0 + 9.0 * x * x)
@njit(cache=True, fastmath=True)
def _k_ladder(x, fc, res, drive, poles, sr):
    s1 = s2 = s3 = s4 = 0.0; out = np.empty(len(x), np.float32); lim = 0.45 * sr
    for i in range(len(x)):
        g = _tan(math.pi * min(max(fc[i], 10.0), lim) / sr); G = g / (1.0 + g); h = 1.0 / (1.0 + g); k = 4.0 * res[i]
        S = h * (G * G * G * s1 + G * G * s2 + G * s3 + s4)
        u = _sat((x[i] * drive * (1.0 + 0.45 * k) - k * S) / (1.0 + k * G * G * G * G))
        v = (u - s1) * G; y1 = v + s1; s1 = y1 + v
        v = (y1 - s2) * G; y2 = v + s2; s2 = y2 + v
        v = (y2 - s3) * G; y3 = v + s3; s3 = y3 + v
        v = (y3 - s4) * G; y4 = v + s4; s4 = y4 + v
        out[i] = y4 if poles == 4 else y2
    return out
@njit(cache=True, fastmath=True)
def _k_env(n, gate, a, d, s, r, sr):
    out = np.empty(n, np.float32); e = 0.0; st = 0
    ca = 1 - math.exp(-1.609 / (max(a, 2e-4) * sr)); cd = 1 - math.exp(-3.0 / (max(d, 1e-3) * sr)); cr = 1 - math.exp(-4.6 / (max(r, 1e-3) * sr))
    for i in range(n):
        if i >= gate: e -= e * cr
        elif st == 0:
            e += (1.25 - e) * ca
            if e >= 1.0: e = 1.0; st = 1
        else: e += (s - e) * cd
        out[i] = e
    return out
@njit(cache=True, fastmath=True)
def _k_monoenv(n, on, off, ret, vel, a, d, s, r, sr, smooth):
    """one envelope running through a whole phrase: retriggers from where it is, so it can never click."""
    E = np.empty(n, np.float32); V = np.empty(n, np.float32); e = 0.0; st = 2; v = vel[0]; k = -1; K = len(on)
    ca = 1 - math.exp(-1.609 / (max(a, 2e-4) * sr)); cd = 1 - math.exp(-3.0 / (max(d, 1e-3) * sr)); cr = 1 - math.exp(-4.6 / (max(r, 1e-3) * sr)); cv = 1 - math.exp(-1.0 / (smooth * sr))
    for i in range(n):
        while k + 1 < K and i >= on[k + 1]:
            k += 1
            if ret[k]: st = 0
            elif st == 2: st = 0
        if k >= 0 and i >= off[k]: st = 2
        if st == 0:
            e += (1.25 - e) * ca
            if e >= 1.0: e = 1.0; st = 1
        elif st == 1: e += (s - e) * cd
        else: e -= e * cr
        if k >= 0: v += (vel[k] - v) * cv
        E[i] = e; V[i] = v
    return E, V
@njit(cache=True, fastmath=True)
def _k_vdel(x, dl, fb):
    """fractional delay line, dl in samples (array), 4-point Hermite."""
    n = len(x); N = 1 << 14; b = np.zeros(N, np.float32); out = np.empty(n, np.float32)
    for i in range(n):
        q = i - max(2.0, min(dl[i], N - 4.0)); j = int(math.floor(q)); w = q - j
        a = b[(j - 1) & (N - 1)]; c = b[j & (N - 1)]; d = b[(j + 1) & (N - 1)]; e = b[(j + 2) & (N - 1)]
        c1 = 0.5 * (d - a); c2 = a - 2.5 * c + 2 * d - 0.5 * e; c3 = 0.5 * (e - a) + 1.5 * (c - d)
        y = ((c3 * w + c2) * w + c1) * w + c; out[i] = y; b[i & (N - 1)] = x[i] + fb * y
    return out
@njit(cache=True, fastmath=True)
def _k_phaser(x, fc, stages, fb, mix, sr):
    n = len(x); z = np.zeros(stages); out = np.empty(n, np.float32); y = 0.0
    for i in range(n):
        g = _tan(math.pi * min(max(fc[i], 20.0), 0.45 * sr) / sr); a = (g - 1) / (g + 1); y = x[i] + fb * y
        for k in range(stages): v = a * y + z[k]; z[k] = y - a * v; y = v
        out[i] = x[i] * (1 - 0.5 * mix) + 0.5 * mix * y * 1.0
    return out
@njit(cache=True, fastmath=True)
def _k_resamp(x, inc, n, hold):
    """sampler playback at varying speed. hold=1: drop-sample (old 12-bit samplers), 0: Hermite."""
    out = np.zeros(n, np.float32); q = 1.0; N = len(x)
    for i in range(n):
        j = int(q)
        if j + 3 >= N: break
        if hold: out[i] = x[j]
        else:
            w = q - j; a = x[j - 1]; c = x[j]; d = x[j + 1]; e = x[j + 2]
            out[i] = (((0.5 * (e - a) + 1.5 * (c - d)) * w + a - 2.5 * c + 2 * d - 0.5 * e) * w + 0.5 * (d - a)) * w + c
        q += inc[i]
    return out

# ============================================================ building blocks (public)
def osc(kind, f, n=None, phase=0.0, pw=0.5, ratio=2.0, gain=1.0, sr=SR):
    f = np.asarray(f, float); f = np.full(int(n), float(f)) if f.ndim == 0 else f; fi = f / sr; out = np.zeros(len(f))
    if kind == "saw": _k_saw(out, fi, phase % 1.0, gain, _BLEP)
    elif kind == "pulse": _k_pulse(out, fi, np.clip(_path(pw, len(f), sr), 0.03, 0.97), phase % 1.0, gain, _BLEP)
    elif kind == "tri": _k_tri(out, fi, phase % 1.0, gain, _BLAMP)
    elif kind == "sync": _k_sync(out, fi, np.maximum(1.0, _path(ratio, len(f), sr)), phase % 1.0, gain, _BLEP)
    elif kind == "sine": _k_sine(out, fi, phase % 1.0, np.full(len(f), float(gain)), _SIN)
    else: raise ValueError(kind)
    return out.astype(np.float32)
_DET = {7: [-1, -.5716, -.1774, 0, .181, .565, .9766], 8: [-1, -.66, -.35, -.09, .11, .37, .69, .98], 9: [-1, -.72, -.44, -.17, 0, .18, .46, .75, .98]}
def supersaw(f, n=None, voices=7, detune=28.0, mix=0.75, width=1.0, seed=0, sr=SR):
    f = np.asarray(f, float); f = np.full(int(n), float(f)) if f.ndim == 0 else f; r = _rng(seed, "ssaw")
    D = np.array(_DET.get(voices) or list(np.linspace(-1, 1, voices))); L = np.zeros(len(f)); R = np.zeros(len(f)); c = int(np.argmin(np.abs(D)))
    gc, gs = 1.0 - 0.45 * mix, 0.12 + 0.62 * mix; nrm = 1 / math.sqrt(gc ** 2 + (voices - 1) * gs ** 2)
    for i, d in enumerate(D):
        g = (gc if i == c else gs) * nrm; side = (1 if i % 2 else -1) * (0.45 + 0.55 * abs(d)) * width if i != c else 0.0
        o = np.zeros(len(f)); _k_saw(o, f / sr * 2 ** (d * detune / 1200), r.random(), g, _BLEP); a, b = _pan(side); L += a * o; R += b * o
    return np.stack([L, R], 1).astype(np.float32)
def _mk_tables(specs):
    """list of (cos, sin) amplitude arrays for harmonics 1..1024 -> W[morph, mip, 2049], each frame unit-peak."""
    W = np.zeros((len(specs), 11, 2049))
    for a, (C, S) in enumerate(specs):
        C, S = (np.pad(np.asarray(z, float)[:1023], (0, max(0, 1023 - len(z)))) for z in (C, S)); X = np.concatenate([[0], C - 1j * S, [0]])
        for m in range(11):
            Y = X.copy(); Y[(1024 >> m) + 1:] = 0; W[a, m, :2048] = np.fft.irfft(Y) * 1024
        W[a, :, 2048] = W[a, :, 0]; W[a] /= np.abs(W[a, 0]).max() + 1e-12
    return W
def _wt_specs(name):
    k = np.arange(1, 1024.0); z = np.zeros(1023); odd = (np.arange(1, 1024) % 2).astype(float)
    if name == "basic": S = [(k == 1) * 1.0, odd / k ** 2 * np.where(np.arange(1, 1024) % 4 == 1, 1, -1), 1 / k, odd / k]
    elif name == "vox":
        S = []
        for F in ("u", "o", "a", "e", "i"):
            e = sum(g * np.exp(-0.5 * ((k * 130 - f) / (60 + 0.06 * f)) ** 2) for f, g in zip(VOWEL[F], (1, .6, .3, .18))); S.append((e + 0.02 / k) / k ** 0.25)
    elif name == "glass": S = [np.isin(k, h) * np.exp(-0.12 * np.arange(1, 1024)) for h in ([1, 2], [1, 3, 6], [2, 5, 9, 13], [1, 4, 7, 11, 17])]
    elif name == "digital":
        r = _rng(7, "digital"); S = [r.random(1023) ** 3 / k ** e for e in (1.4, 1.1, 0.9, 0.8)]
    else: raise ValueError(name)
    return [(z, s) for s in S]
VOWEL = {"a": (800, 1250, 2650, 3500), "i": (300, 2300, 3050, 3700), "u": (330, 1150, 2400, 3300), "e": (490, 1950, 2650, 3500), "o": (480, 860, 2550, 3300), "n": (270, 1050, 2200, 3200)}
_WT = {}
def wavetable(f, pos=0.0, table="basic", n=None, phase=0.0, sr=SR):
    if table not in _WT: _WT[table] = _mk_tables(_wt_specs(table))
    f = np.asarray(f, float); f = np.full(int(n), float(f)) if f.ndim == 0 else f; out = np.zeros(len(f))
    _k_wt(out, f / sr, _path(pos, len(f), sr), phase % 1.0, _WT[table], 1.0); return out.astype(np.float32)
def fm(f, ratios, levels, route, out=(1, 0, 0, 0), fb=0.0, offset=None, phase=None, sr=SR):
    N = len(ratios); f = np.asarray(f, float); M = np.zeros((N, N))
    for c, m, a in route: M[c, m] = a
    lev = np.stack([_path(l, len(f), sr) for l in levels]); y = np.zeros(len(f))
    _k_fm(y, f / sr, np.asarray(ratios, float), np.asarray(offset if offset is not None else np.zeros(N), float), lev, M, np.asarray(out[:N], float), float(fb), np.asarray(phase if phase is not None else np.zeros(N), float), _SIN, float(sr))
    return y.astype(np.float32)
def _each(x, fn):
    x = np.asarray(x, np.float32)
    return fn(x) if x.ndim == 1 else np.stack([fn(np.ascontiguousarray(x[:, c])) for c in range(x.shape[1])], 1)
def svf(x, fc, q=0.707, mode="lp", sr=SR):
    n = len(x); F = _path(fc, n, sr, log=True); Q = _path(q, n, sr); m = {"lp": 0, "bp": 1, "hp": 2, "notch": 3}[mode]
    return _each(x, lambda c: _k_svf(c, F, Q, m, float(sr)))
def ladder(x, fc, res=0.2, drive=1.0, poles=4, sr=SR):
    n = len(x); F = _path(fc, n, sr, log=True); Q = _path(res, n, sr)
    return _each(x, lambda c: _k_ladder(c, F, Q, float(drive), poles, float(sr)))
def adsr(n, a=0.005, d=0.2, s=0.6, r=0.2, gate=None, sr=SR): return _k_env(int(n), int(n if gate is None else gate), a, d, s, r, float(sr))
def lfo(n, rate, shape="sine", phase=0.0, sr=SR, seed=0):
    if shape == "random": return _slow(n, rate, _rng(seed, "lfo"), sr)
    x = (np.arange(n) * (rate / sr) + phase) % 1.0
    return {"sine": lambda: np.sin(TAU * x), "tri": lambda: 4 * np.abs((x + .75) % 1 - .5) - 1, "saw": lambda: 2 * x - 1, "square": lambda: np.where(x < .5, 1.0, -1.0)}[shape]()
def pitch_curve(nt, dur, prev=None, rng=None, drift=0.0, rate=CR, glide=0.0, vib=0.0, vib_rate=5.4, vib_delay=0.22):
    """MIDI pitch over `dur` seconds at `rate` Hz, honouring every pitch key of note.art."""
    a = nt.art; m = max(2, int(dur * rate) + 2); t = np.arange(m) / rate; d = max(nt.d, 0.02); c = np.full(m, float(nt.p)); gl = a.get("glide", glide)
    if gl and prev is not None and prev != nt.p: c += (prev - nt.p) * np.exp(-4.6 * t / gl)
    if a.get("slide_from"): st = a.get("slide_time", min(0.11, 0.45 * d)); c += a["slide_from"] * (0.5 + 0.5 * np.cos(np.pi * np.clip(t / st, 0, 1)))
    if a.get("scoop"): st = a.get("scoop_time", min(0.16, 0.5 * d)); c -= a["scoop"] * (1 - np.clip(t / st, 0, 1)) ** 2.2
    if a.get("bend"): b = np.asarray(a["bend"], float); c += np.interp(t / d, b[:, 0], b[:, 1])
    v = a.get("vib", vib if d > 0.33 else 0.0)
    if v:
        dl = a.get("vib_delay", min(vib_delay, 0.4 * d)); vr = a.get("vib_rate", vib_rate); u = np.clip((t - dl) / 0.28, 0, 1)
        w = 0 if rng is None else 0.09 * _slow(m, 2.0, rng, rate); c += v * (1 if rng is None else 1 + .28 * _slow(m, 1.6, rng, rate)) * u * u * (3 - 2 * u) * np.sin(TAU * np.cumsum(vr * (1 + w + 0.06 * u)) / rate)
    if a.get("fall"): t0 = d - min(0.45 * d, 0.22); c -= a["fall"] * np.clip((t - t0) / max(0.05, dur - t0), 0, 1) ** 1.5
    if drift and rng is not None: c += drift * _slow(m, 1.3, rng, rate)
    return c
def _up(c, n, sr, rate=CR): return _k_up(np.asarray(c, float), int(n), rate / sr)
def chorus(x, rate=0.55, depth=1.6, delay=3.6, mix=0.5, sr=SR, phase=0.0):
    x = np.asarray(x, np.float32); x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x; n = len(x); l = lfo(n, rate, "tri", phase, sr); m = x.mean(1).astype(np.float32); o = np.empty_like(x)
    for c, s in ((0, 1), (1, -1)): o[:, c] = x[:, c] * (1 - 0.35 * mix) + mix * _k_vdel(m, (delay + s * depth * l) * sr / 1000, 0.0)
    return o
def ensemble(x, amount=1.0, sr=SR):
    """the string-machine triple chorus: three lines 120 degrees apart, a slow and a fast LFO each."""
    x = np.asarray(x, np.float32); m = x if x.ndim == 1 else x.mean(1).astype(np.float32); n = len(m); t = np.arange(n) / sr; o = np.zeros((n, 2), np.float32)
    for k, pn in enumerate((-0.8, 0.0, 0.8)):
        ph = k * TAU / 3; dl = 7.5 + amount * (1.9 * np.sin(TAU * 0.62 * t + ph) + 0.28 * np.sin(TAU * 5.9 * t + ph)); y = _k_vdel(m, dl * sr / 1000, 0.0); a, b = _pan(pn); o[:, 0] += 0.58 * a * y; o[:, 1] += 0.58 * b * y
    return o
def phaser(x, rate=0.18, lo=300.0, hi=2600.0, fb=0.35, mix=1.0, stages=6, phase=0.0, sr=SR):
    x = np.asarray(x, np.float32); x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x; n = len(x); o = np.empty_like(x)
    for c in (0, 1): o[:, c] = _k_phaser(np.ascontiguousarray(x[:, c]), lo * _exp2(math.log2(hi / lo) * (.5 + .5 * lfo(n, rate, "sine", phase + .17 * c, sr))), stages, fb, mix, float(sr))
    return o * (1 + .25 * mix)
def pump(times, length_s, depth=0.85, hold=0.03, release=0.24):
    """gain curve (n,) for sidechain ducking on the given kick times (seconds)."""
    n = n_(length_s); g = np.ones(n, np.float32); m = n_(hold + release * 1.6); t = np.arange(m) / SR
    s = np.clip((t - hold) / release, 0, 1); c = 1 - depth * (1 - s * s * (3 - 2 * s)); a = n_(0.004); c[:a] = np.minimum(1, np.linspace(1, c[a], a))
    for x in times:
        i = n_(x)
        if 0 <= i < n: k = min(m, n - i); g[i:i + k] = np.minimum(g[i:i + k], c[:k])
    return g

_IR = {}
def _space(x, amt, rt=0.95, pre=0.016, seed=5):
    """a small bright plate, mixed under the dry signal: enough air that a synth line does not sound like a demo."""
    if not amt or not len(x): return x
    if (rt, pre, seed) not in _IR:
        r = _rng(seed, "plate"); L = n_(rt * 1.15); t = np.arange(L) / SR; h = np.zeros((L, 2))
        for f, k in ((900, 1.0), (3000, .72), (7000, .42)): b = _sos(r.standard_normal((L, 2)), "bandpass", [f * .45, min(f * 1.6, 15000)], 1); h += b * np.exp(-6.9 * t / (rt * k))[:, None]
        h *= np.minimum(1, t / .012)[:, None]; h = np.concatenate([np.zeros((n_(pre), 2)), h]); _IR[(rt, pre, seed)] = (h / np.sqrt((h ** 2).sum(0))).astype(np.float32)
    m = _sos(np.asarray(x).mean(1, keepdims=True), "highpass", 280, 1).astype(np.float32); return x + amt * signal.oaconvolve(m, _IR[(rt, pre, seed)], axes=0)[:len(x)].astype(np.float32)

def play(notes, seed=0, time_ms=5.0, vel=0.07, arch=0.16, legato=0.0):
    """phrase a flat list the way a player would: arched dynamics per phrase, weight on high, long and first notes, small timing drift."""
    ns = sorted(notes, key=lambda x: x.t); r = _rng(seed, "play"); out = []; ph = []; dr = 0.0
    for i, x in enumerate(ns):
        ph.append(x)
        if i + 1 == len(ns) or ns[i + 1].t - x.t - x.d > .12:
            P = np.array([y.p for y in ph]); m = P.mean(); sp = max(1.0, np.ptp(P))
            for k, y in enumerate(ph):
                u = k / max(1, len(ph) - 1); dr = .7 * dr + r.normal(0, 1) * time_ms * .7e-3; v = y.v * (1 + arch * (math.sin(math.pi * u) - .5) + arch * .8 * (y.p - m) / sp + (.05 if k == 0 else 0) + arch * .4 * min(1, y.d) - arch * .25 + r.normal(0, vel))
                nx = ph[k + 1].t if k + 1 < len(ph) else y.t + y.d; out.append(Note(max(0.0, y.t + dr), y.d + legato * max(0.0, nx - y.t - y.d), y.p, float(np.clip(v, .08, 1.0)), dict(y.art)))
            ph = []
    for a, b in zip(out, out[1:]):                                                                        # keep ties tied after the drift
        if abs(a.t + a.d - b.t) < .035 and a.p != b.p: a.d = max(.02, b.t - a.t)
    return out

# ============================================================ mono phrase engine
def _phrases(notes, gap):
    ns = sorted([x for x in notes if x.v > 0], key=lambda x: x.t); out = []
    for x in ns:
        if out and x.t - max(y.t + y.d for y in out[-1]) < gap: out[-1].append(x)
        else: out.append([x])
    return out
def _track(ph, T0, dur, sr, rng, glide, vib, drift, legato, vr=5.4, vd=0.22):
    """pitch at audio rate plus note on/off/retrigger tables for one phrase of a mono synth."""
    m = int(dur * CR) + 3; P = np.empty(m); P[:] = ph[0].p; on, off, ret, vel = [], [], [], []; prev = None; end = -1.0
    for k, x in enumerate(ph):
        nx = ph[k + 1].t if k + 1 < len(ph) else T0 + dur + 1; tied = prev is not None and x.t <= end + 0.015
        g = x.art.get("glide", glide if tied else 0.0); y = Note(x.t, x.d, x.p, x.v, {**x.art, "glide": g})
        i = int((x.t - T0) * CR); seg = pitch_curve(y, min(nx, T0 + dur) - x.t + 0.002, prev, rng, drift, vib=vib, vib_rate=vr, vib_delay=vd); j = min(m, i + len(seg)); P[i:j] = seg[:j - i]; P[j:] = seg[-1]
        on.append(int((x.t - T0) * sr)); off.append(int((min(x.t + x.d, nx + (0.02 if x.t + x.d >= nx - 0.015 else 0)) - T0) * sr)); ret.append(not (tied and legato)); vel.append(x.v); prev = x.p; end = x.t + x.d
    return _up(P, int(dur * sr), sr), _up(hz(P), int(dur * sr), sr), np.array(on), np.array(off), np.array(ret), np.array(vel, float)

_LEAD = dict(
    mono=dict(cutoff=760, res=.30, env=3.0, drive=1.8, sub=.20, glide=.05, vib=.17, amp=(.004, .5, .8, .10), fenv=(.003, .30, .46, .14), gain=.36),
    sync=dict(cutoff=5200, res=.12, env=.9, drive=1.5, sub=.07, glide=.04, vib=.2, amp=(.003, .4, .82, .1), fenv=(.006, .55, .22, .2), gain=.55),
    square=dict(cutoff=2300, res=.12, env=1.1, drive=1.1, sub=.06, glide=.03, vib=.16, amp=(.012, .3, .82, .12), fenv=(.02, .3, .5, .15), gain=.45),
    theremin=dict(cutoff=5000, res=0, env=0, drive=1.0, sub=0, glide=.13, vib=.32, amp=(.11, .4, .9, .2), fenv=(.1, .3, .8, .2), gain=.32),
    talkbox=dict(cutoff=6500, res=0, env=0, drive=1.9, sub=0, glide=.022, vib=.09, amp=(.008, .3, .9, .07), fenv=(.01, .3, .8, .1), gain=.43))
def lead(notes, length_s=None, seed=0, style="mono", cutoff=None, res=None, env=None, drive=None, sub=None, glide=None, vib=None, legato=True, width=0.5, air=0.012, space=0.16, gain=1.0):
    style = style.split("-")[0]; P = dict(_LEAD[style]); P.update({k: v for k, v in dict(cutoff=cutoff, res=res, env=env, drive=drive, sub=sub, glide=glide, vib=vib).items() if v is not None})
    T = _len(notes, length_s, 0.6); sr = SR * OS; bus = _Bus(T, sr); rl = P["amp"][3]
    for pi, ph in enumerate(_phrases(notes, rl * 1.5 + 0.1)):
        if ph[0].t >= T: continue
        T0 = ph[0].t; dur = min(T, max(x.t + x.d for x in ph) + rl * 1.7 + 0.03) - T0; r = _rng(seed, "lead", style, pi)
        pit, f, on, off, ret, vel = _track(ph, T0, dur, sr, r, P["glide"], P["vib"], 0.025, legato or style == "theremin", 5.7 if style == "theremin" else 5.4, 0.12 if style == "theremin" else 0.22)
        n = len(pit); fi = f / sr; E, V = _k_monoenv(n, on, off, ret, vel, *P["amp"], float(sr), 0.03 if style == "theremin" else 0.006); acc = np.clip((V - .3) / .7, 0, 1.2)
        F, _ = _k_monoenv(n, on, off, np.ones_like(ret), vel, *P["fenv"], float(sr), 0.006); w1, w2 = _slow(n, .7, r, sr), _slow(n, .31, r, sr); o = np.zeros(n)
        nz = r.standard_normal(n).astype(np.float32) * air; kt = 0.55 * (pit - 60) / 12
        if style == "mono":
            _k_saw(o, fi, r.random(), .46, _BLEP); _k_saw(o, fi * _exp2((7.5 + 2.5 * w1) / 1200), r.random(), .40, _BLEP); _k_pulse(o, fi * _exp2((-5 + 2 * w2) / 1200), .5 + .3 * np.sin(TAU * .47 * np.arange(n) / sr + r.random() * 6), r.random(), .24, _BLEP); _k_pulse(o, fi * .5 * 2 ** (-3 / 1200), .40 + .07 * w2, r.random(), P["sub"], _BLEP)
            fc = P["cutoff"] * _exp2(kt + P["env"] * F * (.40 + .72 * acc) + .30 * w2); y = _k_ladder((o + nz).astype(np.float32), fc, np.full(n, P["res"]), P["drive"] * .8, 4, float(sr)); y = y * 1.25
        elif style == "sync":
            ratio = 1.25 + 2.3 * F * (.4 + .6 * acc) + .28 * (1 + w2) + .1 * np.sin(TAU * .23 * np.arange(n) / sr); _k_sync(o, fi, ratio, 0.0, .6, _BLEP); _k_pulse(o, fi * .5, np.full(n, .5), 0.0, P["sub"], _BLEP)
            _k_saw(o, fi * 2 ** (5 / 1200), r.random(), .18, _BLEP); fc = P["cutoff"] * _exp2(.5 * kt + P["env"] * (F - .4) * (.5 + .5 * acc)); y = _k_ladder((o + nz).astype(np.float32), fc, np.full(n, P["res"]), P["drive"] * .7, 4, float(sr)) * 1.2
        elif style == "square":
            pw = .5 - .055 * (1 + np.sin(TAU * .31 * np.arange(n) / sr + r.random() * 6)); _k_pulse(o, fi, pw, r.random(), .55, _BLEP); _k_pulse(o, fi * 2 ** ((5 + 2 * w1) / 1200), pw[::-1].copy(), r.random(), .30, _BLEP); _k_tri(o, fi * .5, r.random(), P["sub"], _BLAMP)
            fc = P["cutoff"] * _exp2(kt + P["env"] * F * (.3 + .7 * acc) + .15 * w2); y = _k_ladder((o + nz).astype(np.float32), fc, np.full(n, P["res"]), P["drive"] * .7, 2, float(sr)) * 1.15
        elif style == "theremin":
            trem = 1 + .06 * _slow(n, 6.5, r, sr) + .09 * w2 + .05 * np.sin(TAU * 5.7 * np.arange(n) / sr) * np.clip(E - .5, 0, 1); lvl = (E * V * trem).astype(float); hh = np.minimum(1.0, 700 / f); A = lvl[None] * np.stack([np.ones(n), (.34 + .3 * lvl) * hh, (.16 + .26 * lvl) * hh, (.06 + .16 * lvl) * hh, .11 * lvl * hh, .06 * lvl * hh])
            q = np.zeros(n)
            for h in range(6): _k_sine(q, fi * (h + 1), h * .13, A[h] * .66, _SIN)
            y = np.tanh(q * 1.1) + nz * .12 * lvl
        else:
            y = _talk(ph, T0, f, fi, V, F, w1, w2, nz, r, P, sr)
        if style != "theremin": y = y * E * (.25 + .75 * V) * (1 + .02 * w1)
        bus.add(T0, np.asarray(y, np.float32) * np.concatenate([np.ones(max(0, n - 480)), np.linspace(1, 0, min(n, 480))]).astype(np.float32))
    m = _dec(bus.x[:, 0]); m = _sos(m, "highpass", 38, 1).astype(np.float32); x = np.stack([m, m], 1)
    if width and len(m):
        n = len(m); hp = _sos(m, "highpass", 260, 2).astype(np.float32); l = lfo(n, .43, "sine"); a = _k_vdel(hp, (9.0 + 1.1 * l) * SR / 1000, 0.0); b = _k_vdel(hp, (13.0 - 1.3 * l) * SR / 1000, 0.0); s = (a - b) * .5 * width; x[:, 0] += s; x[:, 1] -= s
    return _fin(_space(_shelf(x, 6500, -1.5), space), T, P["gain"] * gain)
def _talk(ph, T0, f, fi, V, F, w1, w2, nz, r, P, sr):
    n = len(f); o = np.zeros(n); _k_saw(o, fi, r.random(), .5, _BLEP); _k_pulse(o, fi * 2 ** (4 / 1200), .3 + .05 * w1, r.random(), .42, _BLEP); m = int(n / sr * CR) + 2; tr = np.zeros((4, m)); amp = np.ones(m); hiss = np.zeros(m); t = np.arange(m) / CR; cyc = "aoeai"
    tr[:] = np.array(VOWEL["a"])[:, None]
    for k, x in enumerate(ph):
        s = str(x.art.get("syl", cyc[k % 5])).lower(); vw = [c for c in s if c in VOWEL and c != "n"] or ["n" if "n" in s else "a"]; i = int((x.t - T0) * CR); L = max(1, int(x.d * CR)); c0 = s[0]
        tr[:, i:] = np.array(VOWEL[vw[0]])[:, None]
        if len(vw) > 1: tr[:, i + int(.5 * L):] = np.array(VOWEL[vw[-1]])[:, None]
        if c0 in "kgtdpbc": amp[max(0, i - 24):i + 4] = .22; hiss[max(0, i - 2):i + 14] = .20 if c0 in "ktpc" else .06
        elif c0 in "mnr": tr[:, max(0, i - 12):i + 45] = np.array(VOWEL["n"])[:, None]; amp[max(0, i - 12):i + 30] = .6
        elif c0 in "hsf": hiss[max(0, i - 40):i + 12] = .22; amp[max(0, i - 34):i + 6] = .35
        elif c0 in "yw": tr[:, i:i + 60] = np.array(VOWEL["i" if c0 == "y" else "u"])[:, None]
    k = np.hanning(91); k /= k.sum(); sm = lambda z, h: np.convolve(np.pad(z, len(h) // 2, "edge"), h, "valid")[:m]; k2 = np.hanning(15); k2 /= k2.sum()
    src = (o * _up(sm(amp, k2), n, sr) + _up(sm(hiss, k2), n, sr) * r.standard_normal(n) * .5 + nz).astype(np.float32); y = np.zeros(n); Q = (4.0, 7.0, 8.0, 9.0)
    for j in range(4):
        fc = _up(sm(tr[j], k), n, sr) * .93 * (1 + .02 * w2); y += (1.0, .95, .62, .36)[j] * _k_svf(src, fc, np.full(n, Q[j]), 1, float(sr))
    lo = _k_svf(src, np.full(n, 240.0), np.full(n, .7), 0, float(sr)); hi = _k_svf(src, np.full(n, 3600.0), np.full(n, .7), 2, float(sr))
    return np.tanh((y * 1.5 + .28 * lo + .10 * hi) * P["drive"]) * .8

# ============================================================ poly instruments
def _voices(notes, T):
    """(index, note, previous pitch) sorted by time, inside the render."""
    ns = sorted([x for x in notes if x.v > 0 and x.t < T], key=lambda x: (x.t, x.p)); prev = None; pt = None; lastp = {}
    for i, x in enumerate(ns): yield i, x, (ns[i - 1].p if i else None)
def pluck(notes, length_s=None, seed=0, bright=0.55, decay=0.32, sustain=0.0, body=0.5, chiff=0.35, spread=0.5, space=0.12, gain=1.0):
    T = _len(notes, length_s, decay * 2.5 + .3); sr = SR * OS; bus = _Bus(T, sr)
    for i, x, prev in _voices(notes, T):
        r = _rng(seed, "pluck", i); rel = max(.05, .45 * decay); dur = min(x.d + rel * 1.5, decay * 3.2 + .1 + (x.d if sustain else 0)); n = int(dur * sr); gate = int(x.d * sr)
        f = _up(hz(pitch_curve(x, dur, prev, r, .015)), n, sr); fi = f / sr; dt = r.normal(7, 1.5); pn = spread * (.55 if i % 2 else -.55) * r.uniform(.6, 1.1); y = np.empty((n, 2), np.float32); d2 = decay * r.uniform(.92, 1.08) * 2 ** (-(x.p - 60) / 42)
        fe = _k_env(n, n, .0015, d2 * .75, 0.02, .1, float(sr)); br = (.35 + .65 * x.v) * r.uniform(.93, 1.07); kt = 2 ** (.6 * (x.p - 60) / 12)
        fc = (150 + 90 * bright) * kt * _exp2((2.2 + 3.6 * bright) * br * fe.astype(float)); ae = _k_env(n, gate, .0012, d2 * 1.5, sustain, rel, float(sr)); a0 = r.random()
        for c, s in ((0, -1), (1, 1)):
            o = np.zeros(n); _k_saw(o, fi, a0, .5, _BLEP); _k_saw(o, fi * 2 ** (s * dt / 1200), r.random(), .42, _BLEP); _k_pulse(o, fi * (.5 if body >= .5 else 1), np.full(n, .34 + .1 * r.random()), a0, .26 * body, _BLEP)
            y[:, c] = _k_ladder(o.astype(np.float32), fc, np.full(n, .28 + .15 * x.v), 1.25, 4, float(sr))
        m = int(.012 * sr); ck = r.standard_normal((m, 2)) * np.exp(-np.arange(m) / (.0022 * sr))[:, None] * np.minimum(1, np.arange(m) / 40)[:, None]; y[:m] += (_sos(ck, "bandpass", [900, 7500], 1, sr) * chiff * .35 * x.v).astype(np.float32)[:len(y[:m])]
        if gate < n: k = min(n - gate, int(.02 * sr)); y[gate:gate + k] += (r.standard_normal((k, 2)) * np.hanning(k)[:, None] * .004 * chiff).astype(np.float32)
        a, b = _pan(pn); g = ae * x.v ** 1.3; y[:, 0] *= g * a; y[:, 1] *= g * b; y[-400:] *= np.linspace(1, 0, min(n, 400))[:, None][-len(y[-400:]):]; bus.add(x.t, y)
    x = _peak(chorus(_dec(bus.x), .38, .5, 4.2, .22), 240, .8, 2.0); return _fin(_space(np.tanh(x * 1.6) / 1.6, space), T, 1.05 * gain)
def supersaw_chords(notes, length_s=None, seed=0, voices=7, detune=28.0, mix=0.75, width=1.0, cutoff=9000.0, res=0.08, attack=0.004, decay=0.6, sustain=0.75, release=0.28, noise=0.05, sub=0.18, kicks=None, depth=0.85, gain=1.0):
    T = _len(notes, length_s, release * 2 + .2); bus = _Bus(T); ln = sorted({round(x.t, 3) for x in notes})
    for i, x, prev in _voices(notes, T):
        r = _rng(seed, "ss", i); dur = min(T - x.t, x.d + release * 1.4); n = int(dur * SR)
        if n < 32: continue
        f = _up(hz(pitch_curve(x, dur, prev, r, .02)), n, SR); y = supersaw(f, None, voices, detune * r.uniform(.94, 1.06), mix, width, int(r.integers(1 << 30))); e = _k_env(n, int(x.d * SR), attack, decay, sustain, release, float(SR)) * x.v ** 1.2
        y = _each(y, lambda c: _k_svf(c, f * .8, np.full(n, .7), 2, float(SR)))                       # JP-style tracking high-pass keeps the detune clean
        if sub: s = np.zeros(n); _k_sine(s, f / SR, 0.0, np.full(n, sub * 1.6), _SIN); y += s[:, None].astype(np.float32)
        if noise: y += (noise * r.standard_normal((n, 2)) * (_k_env(n, int(x.d * SR), .002, .12, .35, release, float(SR)))[:, None]).astype(np.float32)
        y *= e[:, None]; k = min(n, 300); y[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]; bus.add(x.t, y)
    x = bus.x; n = len(x); F = _path(cutoff, n, SR, log=True)
    if ln:                                                                                                 # each new chord opens the filter a touch
        t = np.arange(n) / SR; idx = np.clip(np.searchsorted(ln, t, "right") - 1, 0, None); F = F * 2 ** (.35 * np.exp(-np.maximum(0, t - np.asarray(ln)[idx]) / .16) + .10 * _slow(n, .4, _rng(seed, "ssf")))
    x = _each(x, lambda c: _k_svf(_k_svf(c, F, np.full(n, .62 + res * 2), 0, float(SR)), F * 1.35, np.full(n, .6), 0, float(SR))); x = np.tanh(x * .55) / .55
    if kicks is not None: x = x * pump(kicks, n / SR + .01, depth)[:n, None]
    return _fin(_shelf(x, 7500, 2.0), T, .29 * gain)
def _pad_env(n, x, a, r, rng, sr=SR): return _k_env(n, int(x.d * sr), a * rng.uniform(.85, 1.2), 1.0, .88, r * rng.uniform(.9, 1.15), float(sr)) * x.v
_GLASS = [(1, 1.0), (2, .5), (3, .26), (4.003, .30), (5.01, .10), (6.02, .14), (8.05, .11), (10.1, .05), (12.17, .05), (16.3, .025)]
def pad(notes, length_s=None, seed=0, style="warm", attack=None, release=None, cutoff=None, movement=1.0, width=1.0, vowel="a", gain=1.0):
    st = style.split("-")[0]; A, R = {"warm": (.55, 1.3), "glass": (.25, 2.0), "string": (.16, .7), "choir": (.35, .8), "frozen": (.9, 2.2)}[st]; A = A if attack is None else attack; R = R if release is None else release
    T = _len(notes, length_s, R * 1.6 + .1); bus = _Bus(T); N = len(bus.x); g0 = _rng(seed, "pad", st)
    if st == "frozen": return _frozen(notes, T, seed, A, R, movement, width, gain, cutoff)
    drift = [_slow(N, .13 * (1 + .3 * k), g0) * movement for k in range(4)]; GR = [np.zeros(N, np.float32) for _ in range(3)] if st == "choir" else None
    NZ = .010 * g0.standard_normal((2, N)) if st == "warm" else None
    for i, x, prev in _voices(notes, T):
        r = _rng(seed, "padv", st, i); dur = min(T - x.t, x.d + R * 1.6); n = int(dur * SR); i0 = n_(x.t); n = min(n, N - i0)
        if n < 64: continue
        Pc = pitch_curve(x, dur, prev, r, .035 * movement); P = _up(Pc, n, SR); f = _up(hz(Pc), n, SR); fi = f / SR; e = _pad_env(n, x, A, R, r); y = np.zeros((n, 2))
        if st == "warm":
            q = 200 / SR; m = int(n * q) + 3; ct = np.arange(m) / 200.0; j = np.minimum(n - 1, (ct * SR).astype(int)); bl = np.minimum(1, ct / (A * 2.6)) ** 1.4; Pq = P[j]                       # all modulation at 200 Hz
            for c in (0, 1):
                o = np.zeros(n); d = (1 if c else -1) * width; w = _slow(m, .45, r, 200)
                _k_saw(o, fi * _k_up(2 ** ((d * r.uniform(6, 9) + 2.5 * w) / 1200), n, q), r.random(), .46, _BLEP); _k_saw(o, fi * 2 ** (-d * r.uniform(3, 5) / 1200), r.random(), .26, _BLEP)
                _k_pulse(o, fi * 2 ** (d * 1.5 / 1200), _k_up(.5 + .26 * np.sin(TAU * (.33 + .09 * c) * ct + r.random() * 6), n, q), r.random(), .26, _BLEP); _k_sine(o, fi * .5 if x.p > 50 else fi, 0.0, np.full(n, .09), _SIN); o += NZ[c][i0:i0 + n]
                fc = _k_up((cutoff or 900) * 2 ** (.45 * (Pq - 60) / 12 + (1.5 * bl - .75) * (.35 + .65 * x.v) + .75 * drift[c][i0 + j] + .3 * w), n, q); y[:, c] = _k_ladder(o.astype(np.float32), fc, np.full(n, .24), 1.15, 4, float(SR)) * 1.35
            y *= e[:, None]
        elif st == "glass":
            K = [k for k in _GLASS if f.max() * k[0] < 17000]; m = int(n / SR * 200) + 3; ct = np.arange(m) / 200.0; ec = e[np.minimum(n - 1, (ct * SR).astype(int))]; E = np.empty((len(K), m))
            for h, (ra, am) in enumerate(K): E[h] = ((.5 + .5 * _slow(m, .35 + .16 * h, r, 200)) ** (1 + .5 * min(h, 4)) if h else .8 + .2 * _slow(m, .3, r, 200)) * ec * np.minimum(1, ct / max(.01, A * (.2 + .25 * h))) * am * .55
            pn = [_pan(width * r.uniform(-.9, .9) * min(1, h / 3)) for h in range(len(K))]; _k_parts(y, fi, np.array([k[0] for k in K]) * 2 ** (r.normal(0, 2.5, len(K)) / 1200), r.random(len(K)), np.array([q[0] for q in pn]), np.array([q[1] for q in pn]), E, 200 / SR, _SIN)
            q = min(n, SR * 3); at = np.exp(-ct / .5); o = np.zeros(n); _k_fm2(o[:q], fi[:q], 2, 7.0, 0, 0, at * x.v * .10, at * 1.3 * x.v, 200 / SR, 0.0, 0.0, 700.0, _SIN, 1.0); y += o[:, None]
        elif st == "string":
            o = np.zeros(n); ph = (P[0] * 7.123) % 1.0; oc = min(1.0, 2 ** (-(x.p - 62) / 14)); _k_saw(o, fi, ph, .36, _BLEP); _k_saw(o, fi * 2, ph * 2 % 1, .24 * oc, _BLEP); y += (o * e)[:, None]
        elif st == "choir":
            for s in range(6):
                det = r.normal(0, 9); q = Note(x.t, x.d, x.p, x.v, {**x.art, "vib": .24 * r.uniform(.4, 1.4), "vib_rate": r.uniform(4.6, 6.0), "vib_delay": r.uniform(.15, .7), "scoop": r.uniform(.15, .8), "scoop_time": r.uniform(.08, .26)}); i1 = min(n - 8, int(max(0, r.normal(.045, .03)) * SR))
                ff = _up(hz(pitch_curve(q, dur, None, r, .14)) * 2 ** (det / 1200) / SR, n, SR); o = np.zeros(n); _k_saw(o, ff, r.random(), .26, _BLEP); o *= (1 + .22 * _slow(n, 2.6, r)) * e; GR[s % 3][i0 + i1:i0 + n] += o[:n - i1].astype(np.float32)
            continue
        k = min(n, 480); y[-k:] *= np.linspace(1, 0, k)[:, None]; bus.add(x.t, y)
    x = bus.x; n = len(x)
    if st == "warm": x = chorus(x, .51, 1.7, 3.6, .55); x = _shelf(x, 5000, 2.0); g = .26
    elif st == "glass": x = chorus(x, .27, 2.0, 6.0, .35); g = .30
    elif st == "string":
        x = _peak(_sos(_sos(x, "highpass", 170, 1), "lowpass", cutoff or 3600, 2), 1700, .8, 2.5); x = phaser(ensemble(x, .8 + .5 * movement), .11 + .05 * movement, 350, 2400, .25, .75 * min(1, movement)); hiss = _sos(g0.standard_normal((n, 2)), "bandpass", [1200, 7000], 1) * .0012; x = x + hiss * np.minimum(1, np.abs(signal.lfilter([.0005], [1, -.9995], np.abs(x).mean(1)))[:, None] * 12); g = .25
    else:
        order = list(vowel); mv = np.clip((.5 + .5 * _slow(n, .16, g0) * movement) * (len(order) - 1), 0, len(order) - 1) if len(order) > 1 else None; x = np.zeros((n, 2))
        for k, (z, sc, pn) in enumerate(zip(GR, (.91, 1.0, 1.10), (-.75, .05, .75))):                      # three groups of singers, three sizes of throat
            lv = signal.lfilter([.0012], [1, -.9988], np.abs(z)); src = (_sos(z, "lowpass", 1500, 1) * 1.7 + lv * g0.standard_normal(n) * .55).astype(np.float32); y = .20 * _sos(src, "lowpass", 300, 1) + .035 * _sos(src, "highpass", 4000, 1); w = _slow(n, .9, g0)
            for j in range(4): fc = (_exp2(np.interp(mv, np.arange(len(order)), [math.log2(VOWEL[o][j]) for o in order])) if mv is not None else np.full(n, float(VOWEL[order[0]][j]))) * sc * (1 + .035 * w + .03 * drift[(j + k) % 4]); y = y + (1.0, .80, .55, .38)[j] * _k_svf(src, fc, np.full(n, (3.6, 6.0, 8.0, 9.0)[j]), 1, float(SR))
            a, b = _pan(pn * width); x[:, 0] += a * y; x[:, 1] += b * y
        x = _sos(chorus(x, .33, 1.0, 11.0, .25), "highpass", 95, 2); g = .32
    return _fin(_sos(x, "highpass", 35, 1), T, g * gain)
def _frozen(notes, T, seed, A, R, movement, width, gain, cutoff):
    """a chord held in ice: random-phase spectral frames, so nothing ever attacks or repeats."""
    W = 32768; H = W // 4; N = n_(T); F = N // H + 6; r = _rng(seed, "frozen"); out = np.zeros((max(N, F * H) + 2 * W, 2)); win = np.hanning(W + 1)[:W]; bins = W // 2 + 1; tf = (np.arange(F) * H + W / 2 - W) / SR; fr = np.arange(bins) * SR / W; ns = list(_voices(notes, T)); mags = []
    for i, x, _ in ns:
        q = _rng(seed, "fz", i); m = []; f0 = float(hz(x.p + (x.art.get("bend", [(0, 0)])[0][1])))
        for h in range(1, 25):
            ff = f0 * h * math.sqrt(1 + 1.2e-4 * h * h) * 2 ** (q.normal(0, 1.5) / 1200)
            if ff > 15000: break
            bw = 1.2 + .0016 * ff * (1 + h * .15); a = (1.0 / h ** 1.55) * (1.0 if h < 3 else q.uniform(.1, 1.2)) + (.10 * q.random() ** 3 if h > 6 else 0); lo, hi = np.searchsorted(fr, [ff - 5 * bw, ff + 5 * bw]); m.append((lo, hi, a * np.exp(-.5 * ((fr[lo:hi] - ff) / bw) ** 2) / math.sqrt(bw), q.uniform(.05, .3), q.random() * 6, h))
        mags.append(m)
    tilt = 1 / (1 + (fr / (cutoff or 5200)) ** 2); ice = np.exp(-.5 * (np.log2(np.maximum(fr, 1) / 7000) / .55) ** 2)
    for k in range(F):
        M = np.zeros(bins); lvl = 0.0
        for (i, x, _), m in zip(ns, mags):
            t = tf[k]; e = min(1, max(0, (t - x.t + .25) / A)) * min(1, max(0, 1 - (t - x.t - x.d) / R)); e = e * e * (3 - 2 * e) * x.v
            if e <= 0: continue
            lvl = max(lvl, e)
            for lo, hi, g, rt, p0, h in m: M[lo:hi] += e * g * (1 + .9 * movement * min(1, h / 3) * math.sin(TAU * rt * t + p0))
        if lvl <= 0: continue
        M *= tilt; sp = np.zeros(bins); j = r.integers(4000 * W // SR, 11000 * W // SR, 14); sp[j] = r.random(14) ** 3 * .5; M = M + lvl * (.0030 * ice + .10 * movement * sp * ice)
        ph = r.random((3, bins)) * TAU; s = k * H
        for c in (0, 1):
            z = np.exp(1j * ph[2]) * math.sqrt(1 - .75 * width) + np.exp(1j * ph[c]) * math.sqrt(.75 * width); out[s:s + W, c] += np.fft.irfft(M * z)[:W] * win
    x = out[W:W + N] * W * .026; return _fin(_sos(x, "highpass", 40, 1), T, gain)

_BELL = dict(dx=((1.0, 3.5, 1.0, 14.0), 2.4, 1.0), glass=((1.0, 2.76, 2.0, 5.40), 1.5, .8), toy=((1.0, 4.0, 3.0, 11.0), 1.1, .35), tubular=((1.0, 1.4, 2.0, 2.83), 3.0, 1.5), temple=((.5, 1.18, 1.0, 2.41), 3.4, 2.2))
def fm_bell(notes, length_s=None, seed=0, style="dx", index=1.0, decay=1.0, spread=0.6, strike=0.4, space=0.14, gain=1.0):
    ra, ix, dk = _BELL[style]; dk = dk * decay * 1.6; T = _len(notes, length_s, dk * 1.8); bus = _Bus(T)
    for i, x, prev in _voices(notes, T):
        r = _rng(seed, "bell", i); tl = dk * 2 ** (-(x.p - 72) / 30) * r.uniform(.93, 1.07); dur = min(T - x.t, tl * 2.3); v = x.v
        if dur < .003: continue
        fc_ = hz(pitch_curve(x, dur, prev, r)); ct = np.arange(len(fc_)) / CR; I = ix * index * (.25 + .95 * v ** 1.6) * min(1.0, (1500 / fc_[0]) ** .5) * r.uniform(.92, 1.08); sr = SR if fc_.max() * max(ra) * (I + 2) < 21000 else SR * OS; n = int(dur * sr); f = _up(fc_, n, sr) / sr
        A1, I1 = np.exp(-ct * 2.6 / tl), I * (np.exp(-ct * 5.5 / tl) * .8 + .2 * np.exp(-ct * 1.6 / tl)); A2, I2 = .42 * np.exp(-ct * 4.2 / tl), I * .55 * np.exp(-ct * 11 / tl); w1, w2 = 1 + r.normal(0, 4e-4), 1 + r.normal(0, 6e-4); y = np.zeros((n, 2)); o = np.zeros(n); _k_fm2(o, f, ra[0], ra[1] * w1, 0, 0, A1, I1, CR / sr, 0.0, 0.0, .0012 * sr, _SIN, 1.0)
        _k_fm2(o, f, ra[0] * 1.0017, ra[1] * w1, 0, 0, A1, I1 * .6, CR / sr, .3, 0.0, .0012 * sr, _SIN, .32); _k_fm2(o, f, ra[0] * .5, ra[0], 0, 0, np.exp(-ct * 1.7 / tl), I1 * .15, CR / sr, 0.0, 0.0, .004 * sr, _SIN, .09)
        for c in (0, 1): q = o.copy(); _k_fm2(q, f, ra[2], ra[3] * w2, (.35 if c else -.35) / sr, 0, A2, I2, CR / sr, 0.0, 0.0, .0012 * sr, _SIN, 1.0); y[:, c] = q
        if strike: m = min(n, int(.03 * sr)); y[:m] += _sos(r.standard_normal((m, 2)), "bandpass", [2500, 9000], 1, sr) * (np.exp(-np.arange(m) / (.004 * sr)) * np.minimum(1, np.arange(m) / 60) * strike * .16 * v)[:, None]
        k = min(n, 1500); y[-k:] *= np.linspace(1, 0, k)[:, None]; y = y if sr == SR else _dec(y.astype(np.float32)); a, b = _pan(spread * max(-1, min(1, (x.p - 74) / 24)) + x.art.get("pan", 0)); bus.add(x.t, y * [a, b], g=v ** 1.1)
    return _fin(_space(bus.x, space, 1.4), T, .19 * gain)
def fm_ep(notes, length_s=None, seed=0, tine=0.5, warmth=0.5, tremolo=0.35, trem_rate=4.6, chorus_mix=0.45, space=0.10, gain=1.0):
    T = _len(notes, length_s, .8); bus = _Bus(T); sr = SR
    for i, x, prev in _voices(notes, T):
        r = _rng(seed, "ep", i); rel = .16; dur = min(T - x.t, x.d + rel * 1.6); n = int(dur * sr)
        if n < 64: continue
        t = np.arange(min(n, 4000)) / sr; ct = np.arange(int(dur * CR) + 3) / CR; f = _up(hz(pitch_curve(x, dur, prev, r)), n, sr) / sr; f0 = f[0] * sr; v = x.v; dk = 3.4 * 2 ** (-(x.p - 60) / 22) * r.uniform(.93, 1.07); hi = min(1.0, (900 / f0) ** .7)
        g = _k_env(n, int(x.d * sr), .0005, 1, 1.0, rel, float(sr)); body = .84 * np.exp(-ct / dk) + .16 * np.exp(-ct / (dk * .16)); ib = (.14 + 1.25 * v ** 2.5) * (.55 + .7 * warmth) * hi * (np.exp(-ct / (dk * .28)) * .75 + .25 * np.exp(-ct / dk)); it = min((.35 + 1.5 * v ** 1.8) * min(1.0, (520 / f0) ** .5), max(0, 21000 / (14 * f0) - 1)) * np.exp(-ct / (dk * .10)); at = tine * (.06 + .29 * v ** 1.4) * (.90 * np.exp(-ct / (dk * .14)) + .10 * np.exp(-ct / (dk * .4)))
        y = np.zeros((n, 2)); st = CR / sr; ak = .003 * sr
        for c, s in ((0, -1), (1, 1)):
            o = np.zeros(n); _k_fm2(o, f, 1, 1, s * .06 / sr, 0, body, ib, st, 0.0, 0.0, ak, _SIN, .62); _k_fm2(o, f, 1, 14, -s * .3 / sr, s * 1.2 / sr, at, it, st, 0.0, 0.0, ak, _SIN, 1.0); _k_fm2(o, f, 1, 1, -s * r.uniform(.15, .45) / sr, .3 / sr, body, ib * 1.6, st, r.uniform(-.12, .12), 0.0, ak, _SIN, .20); y[:, c] = o
        m = min(n, int(.05 * sr)); th = np.sin(TAU * r.uniform(85, 120) * t[:m]) * np.exp(-t[:m] / .012) * .045 * v + _sos(r.standard_normal(m), "bandpass", [700, 3200], 1, sr) * np.exp(-t[:m] / .005) * .05 * v; y[:m] += th[:, None]; y *= g[:, None]
        j = int(x.d * sr)
        if j < n: k = min(n - j, int(.03 * sr)); y[j:j + k] += (_sos(r.standard_normal(k), "bandpass", [300, 1800], 1, sr) * np.hanning(k) * .016)[:, None]       # damper
        k = min(n, 800); y[-k:] *= np.linspace(1, 0, k)[:, None]; a, b = _pan(.35 * max(-1, min(1, (x.p - 62) / 24))); bus.add(x.t, y * [a, b], g=.35 + .65 * v)
    x = bus.x; x = np.tanh(x * .6) / .6; n = len(x)
    if tremolo: l = tremolo * .5 * np.sin(TAU * trem_rate * np.arange(n) / SR); x = x * np.stack([1 + l, 1 - l], 1)
    if chorus_mix: x = chorus(x, .62, 1.1, 5.0, chorus_mix)
    return _fin(_space(x, space), T, .25 * gain)
_BRASS = dict(jump=dict(a=.008, fa=.030, fd=.26, fs=.54, cut=560, env=4.1, res=.12, r=.16, det=9, g=.38), cs80=dict(a=.045, fa=.17, fd=1.1, fs=.62, cut=430, env=3.9, res=.20, r=.75, det=7, g=.60), fanfare=dict(a=.02, fa=.06, fd=.5, fs=.7, cut=430, env=3.5, res=.10, r=.12, det=5, g=.40))
def brass_synth(notes, length_s=None, seed=0, style="jump", bright=0.5, detune=None, width=0.8, rip=0.35, space=0.12, gain=1.0):
    S = _BRASS[style]; T = _len(notes, length_s, S["r"] * 2 + .1); sr = SR; bus = _Bus(T); det = S["det"] if detune is None else detune
    for i, x, prev in _voices(notes, T):
        r = _rng(seed, "brass", style, i); dur = min(T - x.t, x.d + S["r"] * 1.5); n = int(dur * sr)
        if n < 64: continue
        t = np.arange(n) / sr; art = dict(x.art); art.setdefault("scoop", rip * (.4 + .6 * x.v)); art.setdefault("scoop_time", .05); Pc = pitch_curve(Note(x.t, x.d, x.p, x.v, art), dur, prev, r, .03, vib=.12 if style != "jump" else 0, vib_delay=.45); P = _up(Pc, n, sr); fi = _up(hz(Pc) / sr, n, sr); gt = int(x.d * sr)
        fe = _k_env(n, gt, S["fa"] * r.uniform(.85, 1.15) * (1.35 - .5 * x.v), S["fd"], S["fs"], S["r"] * .8, float(sr)); ae = _k_env(n, gt, S["a"], .8, .85, S["r"], float(sr)); y = np.empty((n, 2))
        fc = S["cut"] * _exp2(.5 * (P - 60) / 12 + S["env"] * (.55 + .5 * bright) * fe * (.5 + .5 * x.v) + .12 * _slow(n, .8, r, sr)); br = r.standard_normal(n) * .02 * (1 + 2 * np.exp(-t / .03))
        for c, s in ((0, -1), (1, 1)):
            o = np.zeros(n); _k_saw(o, fi * 2 ** (s * det * r.uniform(.8, 1.2) / 1200), r.random(), .5, _BLEP); _k_saw(o, fi * 2 ** (-s * det * .45 / 1200), r.random(), .42, _BLEP)
            if style == "cs80": _k_pulse(o, fi, .5 + .2 * np.sin(TAU * .4 * t + s), r.random(), .25, _BLEP)
            y[:, c] = _k_ladder((o + br).astype(np.float32), fc, np.full(n, S["res"]), 1.35, 4, float(sr))
        y *= (ae * x.v ** .9)[:, None]; k = min(n, 600); y[-k:] *= np.linspace(1, 0, k)[:, None]; md = y.mean(1, keepdims=True); y = md + (y - md) * width; a, b = _pan(.25 * width * (1 if i % 2 else -1)); bus.add(x.t, y * [a, b])
    x = bus.x; x = np.tanh(x * .9) / .9; x = _peak(x, 1150, .9, 2.0)
    if style == "cs80": x = chorus(x, .45, 1.6, 4.5, .4)
    return _fin(_space(_sos(x, "highpass", 60, 1), space, 1.8 if style == "cs80" else .95), T, S["g"] * gain)

CHORDS = {"min": (0, 3, 7, 12), "min7": (0, 3, 7, 10), "min9": (0, 3, 7, 10, 14), "maj": (0, 4, 7, 12), "maj7": (0, 4, 7, 11), "maj9": (0, 4, 7, 11, 14), "7sus": (0, 5, 7, 10), "6/9": (0, 4, 7, 9, 14), "m6": (0, 3, 7, 9), "power": (-12, 0, 7, 12)}
def _stab_sample(style, chord, base, seed):
    sr = SR * OS; r = _rng(seed, "stab", style, tuple(chord)); D = {"rave": 1.1, "hoover": 2.2, "dub": 1.0, "organ": .9}[style]; n = int(D * sr); t = np.arange(n) / sr; y = np.zeros((n, 2))
    for c in chord:
        f = float(hz(base + c)); p0 = np.full(n, f)
        if style == "hoover": p0 = f * 2 ** ((-7 * np.exp(-t / .035) + .25 * np.sin(TAU * 6.1 * t) * np.clip(t * 3 - .5, 0, 1)) / 12)
        for ch_ in (0, 1):
            o = np.zeros(n); s = 1 if ch_ else -1
            if style == "rave":
                for k, (m, g) in enumerate(((1, .4), (2 ** (9 / 1200), .34), (2.0, .16), (.5, .22))): _k_saw(o, p0 / sr * m * 2 ** (s * r.uniform(1, 5) / 1200), r.random(), g, _BLEP)
                _k_pulse(o, p0 / sr, np.full(n, .5), r.random(), .25, _BLEP)
            elif style == "hoover":
                for m, g in ((1, .45), (2, .2), (.5, .4)): _k_pulse(o, p0 / sr * m * 2 ** (s * 7 / 1200), .5 + .38 * np.sin(TAU * (2.1 + .5 * m) * t + r.random() * 6), r.random(), g, _BLEP); _k_saw(o, p0 / sr * m * 2 ** (-s * 9 / 1200), r.random(), g * .7, _BLEP)
            elif style == "dub":
                _k_saw(o, p0 / sr * 2 ** (s * 6 / 1200), r.random(), .5, _BLEP); _k_pulse(o, p0 / sr, np.full(n, .35), r.random(), .3, _BLEP)
            else:
                for m, g in ((1, .7), (2, .45), (3, .30), (4, .22), (6, .08), (8, .08)): _k_sine(o, p0 / sr * m, r.random(), np.full(n, g * .7), _SIN)
            y[:, ch_] += o
    y /= math.sqrt(len(chord)); amp, fc, q = {"rave": (np.exp(-t / .30), 700 + 8200 * np.exp(-t / .13), .12), "hoover": (np.exp(-np.maximum(0, t - .9) / .3), np.full(n, 6500.0), .05), "dub": (np.exp(-t / .24), 260 + 1900 * np.exp(-t / .10), .42), "organ": (np.exp(-t / .5), np.full(n, 6000.0), 0.0)}[style]
    y = _each(y, lambda c: _k_ladder(c, fc, np.full(n, q), 1.5, 4, float(sr))) * (amp * np.minimum(1, t / .001))[:, None]; m = int(.006 * sr); y[:m] += r.standard_normal((m, 1)) * np.exp(-np.arange(m) / 90)[:, None] * .12; k = int(.02 * sr); y[-k:] *= np.linspace(1, 0, k)[:, None]
    return _dec(y.astype(np.float32))
def stab(notes, length_s=None, seed=0, chord="min7", style="rave", base=60, grit=0.5, tone=1.0, choke=True, gain=1.0):
    ch_ = CHORDS[chord] if isinstance(chord, str) else tuple(chord); T = _len(notes, length_s, .9); bus = _Bus(T); smp = _stab_sample(style, ch_, base, seed); lo = smp[::1]
    if grit: q = _sos(smp, "lowpass", 11000, 4); s12 = np.round(q * 900) / 900; lo = s12.astype(np.float32)
    ns = [x for _, x, _ in _voices(notes, T)]
    for i, x in enumerate(ns):
        r = _rng(seed, "stabn", i); end = x.d + .06
        if choke and i + 1 < len(ns) and ns[i + 1].t > x.t: end = min(end, ns[i + 1].t - x.t + .004)
        n = int(min(end, T - x.t) * SR)
        if n < 32: continue
        inc = 2.0 ** ((_up(pitch_curve(x, n / SR, None, r), n, SR) - base + r.normal(0, .015)) / 12); y = np.stack([_k_resamp(smp[:, c].copy(), inc, n, 0) for c in (0, 1)], 1)
        if grit: k = np.arange(n) // 2 * 2; g = np.stack([_k_resamp(lo[:, c].copy(), inc, n, 1) for c in (0, 1)], 1)[k]; y = y * (1 - grit) + grit * g           # 24 kHz / ~11-bit sampler grain
        fc = min(17000, 2200 * 2 ** (3.0 * x.v) * tone) * r.uniform(.94, 1.06); y = _sos(y, "lowpass", fc, 1); e = np.ones(n); g0 = min(n, int(x.d * SR)); e[g0:] = np.exp(-np.arange(n - g0) / (.016 * SR)); k = min(n, 180); e[-k:] *= np.linspace(1, 0, k); bus.add(x.t, y * (e * x.v)[:, None])
    x = np.tanh(bus.x * .9) / .9
    if style == "hoover": x = chorus(x, .9, 2.2, 5.0, .6)
    return _fin(_sos(x, "highpass", 70, 1), T, {"rave": .68, "hoover": .46, "dub": .88, "organ": .66}[style] * gain)

# ============================================================ transitions
def noise_riser(length_s, seed=0, lo=250.0, hi=9500.0, tone=0.35, root=None, semis=12, curve=2.0, pulse=0.0, gain=1.0):
    n = n_(length_s); r = _rng(seed, "riser"); t = np.arange(n) / SR; u = t / length_s; fc = lo * (hi / lo) ** (u ** 1.25); x = r.standard_normal((n, 2)).astype(np.float32); y = _each(x, lambda c: _k_svf(c, fc, .9 + 2.2 * u, 1, float(SR))) + .35 * _each(x, lambda c: _k_svf(c, fc * 1.8, np.full(n, .7), 2, float(SR))) * (u ** 2)[:, None]
    y *= (.55 * (1 - .35 * u))[:, None]
    if tone:
        f = hz((_p(root) if root is not None else 55) + semis * u ** 1.6) ; s = supersaw(f, None, 7, 18 + 30 * u.mean(), .8, 1.0, seed); s = _each(s, lambda c: _k_svf(c, np.minimum(16000, fc * 1.2 + 200), np.full(n, 1.0), 0, float(SR))); y = y + tone * s
    if pulse: rate = pulse * 2 ** np.floor(u * 3.999).clip(0, 3); ph = np.cumsum(rate) / SR % 1; y = y * (1 - .75 * np.clip(ph * 1.6, 0, 1) ** 1.5)[:, None]
    m = y.mean(1, keepdims=True); y = m + (y - m) * (.35 + 1.0 * u)[:, None]; y *= (u ** curve * .97 + .03 * np.minimum(1, t / .3))[:, None]; k = min(n, n_(.004)); y[-k:] *= np.linspace(1, 0, k)[:, None]
    return _fin(np.tanh(y * 1.1), length_s, .62 * gain)
def downlifter(length_s, seed=0, hi=9000.0, lo=180.0, tone=0.25, root=None, semis=-24, gain=1.0):
    n = n_(length_s); r = _rng(seed, "down"); t = np.arange(n) / SR; u = t / length_s; fc = hi * (lo / hi) ** (u ** .7); x = r.standard_normal((n, 2)).astype(np.float32); y = _each(x, lambda c: _k_svf(c, fc, np.full(n, 1.3), 1, float(SR))) * .8 + .25 * _each(x, lambda c: _k_svf(c, fc, np.full(n, .7), 0, float(SR)))
    if tone: f = hz((_p(root) if root is not None else 67) + semis * u ** .8); y = y + tone * _each(supersaw(f, None, 7, 30, .8, 1.0, seed), lambda c: _k_svf(c, fc, np.full(n, .8), 0, float(SR)))
    y *= (np.minimum(1, t / .003) * np.exp(-u * 3.6) * (1 - u) ** .7)[:, None]; return _fin(np.tanh(y), length_s, .68 * gain)
def impact(length_s=2.5, seed=0, root="G1", metal=0.35, size=1.0, gain=1.0):
    n = n_(length_s); r = _rng(seed, "impact"); t = np.arange(n) / SR; f0 = float(hz(_p(root))); f = f0 * (1 + 3.2 * np.exp(-t / .028) + .5 * np.exp(-t / .12)); s = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / (.38 * size)) * np.minimum(1, t / .0015); s = np.tanh(s * 1.9) * .75; x = r.standard_normal((n, 2))
    b = _each(x, lambda c: _k_svf(c, 220 + 7500 * np.exp(-t / .05), np.full(n, .7), 0, float(SR))) * (.55 * np.exp(-t / .055) + .22 * np.exp(-t / (.45 * size)))[:, None]
    tail = _sos(r.standard_normal((n, 2)), "bandpass", [120, 2600], 1) * (np.exp(-t / (.62 * size)) * np.minimum(1, t / .02))[:, None] * .16; y = s[:, None] + b + tail
    for k in range(9):
        fm_ = 180 * 2 ** (k * .47 + r.uniform(-.1, .1)); a, c = _pan(r.uniform(-.8, .8)); z = np.sin(TAU * fm_ * t + r.random() * 6) * np.exp(-t / (.6 * size * 2 ** (-k * .3))) * metal * .13 * np.minimum(1, t / .001); y[:, 0] += a * z; y[:, 1] += c * z
    y *= np.clip((length_s - t) / .25, 0, 1)[:, None]; return _fin(np.tanh(y * 1.15), length_s, .80 * gain)
def sub_drop(length_s=1.6, seed=0, start="G3", end="G0", curve=2.4, drive=1.6, gain=1.0):
    n = n_(length_s); t = np.arange(n) / SR; u = t / length_s; a, b = _p(start), _p(end); f = hz(b + (a - b) * (1 - u) ** curve); ph = TAU * np.cumsum(f) / SR; y = np.tanh(drive * (np.sin(ph) + .12 * np.sin(2 * ph))) * np.minimum(1, t / .004) * np.clip((1 - u) / .35, 0, 1) ** .8
    return _fin(np.stack([y, y], 1), length_s, .75 * gain)

# ============================================================ arpeggiator helper
def arp(grid, chords, pattern="up", rate=0.25, octaves=1, gate=0.8, vel=0.75, accent=0.2, accents=None, at=0.0, transpose=0, lo=None, hi=None, skip=0.0, seed=0, **art):
    """chord timeline -> list of Notes. chords: [(beat, dur_beats, 'G3 B3 D4' | [midi, ...]), ...] (THEME_CHORDS fits)."""
    r = _rng(seed, "arp"); out = []; k = 0; ac = accents or (1, 0, .4, 0)
    for b0, d, c in chords:
        P = sorted((_p(z) for z in (c.split() if isinstance(c, str) else c)))
        if lo is not None or hi is not None:
            L, H = (_p(lo) if lo is not None else 0), (_p(hi) if hi is not None else 127); P = sorted({q + 12 * o for q in P for o in range(-6, 7) if L <= q + 12 * o <= H}) or P
        P = [q + 12 * o for o in range(octaves) for q in P]; m = len(P); up = list(range(m))
        S = {"up": up, "down": up[::-1], "updown": up + up[-2:0:-1], "converge": [i // 2 if i % 2 == 0 else m - 1 - i // 2 for i in range(m)], "alberti": [0, m - 1, m // 2, m - 1]}.get(pattern) if isinstance(pattern, str) else list(pattern)
        for i in range(int(round(d / rate))):
            j = int(r.integers(m)) if pattern == "random" else S[(k if not isinstance(pattern, str) else i) % len(S)]; k += 1
            if j is None or (skip and r.random() < skip): continue
            q = P[j % m] + 12 * (j // m); out.append(grid.note(at + b0 + i * rate, rate * gate, q + transpose, min(1, vel + accent * ac[i % len(ac)] - accent * .4 + r.normal(0, .02)), **art))
    return out

# ============================================================ 2A03 chip
_DUTY = np.array([[0, 1, 0, 0, 0, 0, 0, 0], [0, 1, 1, 0, 0, 0, 0, 0], [0, 1, 1, 1, 1, 0, 0, 0], [1, 0, 0, 1, 1, 1, 1, 1]], float)
_TRI = np.array(list(range(15, -1, -1)) + list(range(16)), float)
_NPER = [4, 8, 16, 32, 64, 96, 128, 160, 202, 254, 380, 508, 762, 1016, 2034, 4068]
CPU = 1789773.0
def _w(f): return np.clip(np.round(7.5 + 7.5 * np.array([f(i / 32) for i in range(32)])), 0, 15)
_s = lambda x: math.sin(TAU * x)
CHIP_WAVES = dict(sine=_w(_s), bass=_w(lambda x: .8 * _s(x) + .35 * _s(2 * x) + .12 * _s(3 * x)), organ=_w(lambda x: .5 * _s(x) + .32 * _s(2 * x) + .28 * _s(4 * x)), bell=_w(lambda x: .5 * _s(x) + .3 * _s(5 * x) + .25 * _s(7 * x)), strings=_w(lambda x: (2 * x - 1) * .8 + .2 * _s(3 * x)), vox=_w(lambda x: .35 * _s(x) + .30 * _s(3 * x + .1) + .32 * _s(4 * x + .2) + .1 * _s(9 * x)), nasal=_w(lambda x: 1.0 if x < .1 else (-.2 if x < .5 else -.45)), saw=_w(lambda x: 1 - 2 * x), square=_w(lambda x: 1 if x < .5 else -1))
CHIP_INST = dict(
    lead=dict(vol=[13, 15, 15, 14, 13, 13, 12, 12, 12, 11, 11, 11, 10], duty=[2, 1], vib=.22, vib_delay=13, rel=[5, 3, 2, 1]),
    soft=dict(vol=[6, 9, 11, 12, 12, 11, 11, 10], duty=[0, 0, 1], vib=.18, vib_delay=15, rel=[6, 4, 3, 2, 1]),
    square=dict(vol=[14, 15, 14, 13, 12, 12, 11], duty=[2], vib=.2, vib_delay=14, rel=[5, 3, 1]),
    thin=dict(vol=[13, 14, 12, 11, 10, 10, 9], duty=[0], vib=.2, vib_delay=12, rel=[4, 2, 1]),
    pluck=dict(vol=[15, 13, 11, 9, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0], duty=[2, 1, 1, 0], vib=0, rel=[2, 1]),
    stab=dict(vol=[15, 15, 12, 9, 7, 5, 4, 3, 2, 1, 0], duty=[2, 2, 1], vib=0, rel=[1]),
    echo=dict(vol=[5, 6, 6, 5, 5, 4, 4, 4, 3], duty=[1], vib=.18, vib_delay=14, rel=[2, 1]),
    harp=dict(vol=[14, 12, 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0], duty=[0], vib=0, rel=[3, 2, 1]),
    wah=dict(vol=[12, 14, 14, 13, 13, 12], duty=[0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1], loop=True, vib=.2, vib_delay=12, rel=[5, 3, 1]),
    brass=dict(vol=[8, 11, 13, 15, 14, 13, 12], duty=[0, 1, 1, 2, 2, 1], vib=.18, vib_delay=16, rel=[5, 2], pitch=[-.5, -.2, 0]),
    bass=dict(vol=[15], duty=[2], vib=0, rel=[]), full=dict(vol=[15], duty=[2], vib=0, rel=[]))
_NZ = dict(hat=(0, [7, 4, 2, 1], [2, 1, 1, 1]), openhat=(0, [8, 7, 6, 6, 5, 4, 4, 3, 3, 2, 2, 1, 1], [2, 1]), snare=(0, [13, 12, 10, 8, 7, 6, 5, 4, 3, 2, 1, 1], [7, 5, 6, 4, 4, 5]), clap=(0, [12, 3, 13, 4, 14, 9, 6, 4, 2, 1], [5]), kick=(0, [13, 9, 5, 2], [11, 13, 14]),
           crash=(0, [15, 14, 13, 12, 12, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1], [3, 4, 3, 2]), shaker=(0, [3, 6, 4, 2, 1], [3, 2]), tick=(1, [9, 4, 1], [3, 2]), zap=(1, [13, 12, 11, 9, 8, 6, 5, 3, 2, 1], [2, 3, 4, 5, 6, 7, 8, 9]), tom=(0, [14, 12, 10, 8, 6, 4, 2], [9, 10, 11, 12]))
_TD = dict(kick=[(64, 1), (55, 1), (47, 1), (41, 1), (36, 1), (33, 1), (31, 1)], tom=[(62, 1), (58, 1), (55, 1), (52, 1), (50, 1), (48, 1), (46, 1)], snare=[(67, 1), (60, 1), (55, 1)])
def _seq(v, m, loop=False):
    v = np.asarray(v if isinstance(v, (list, tuple, np.ndarray)) else [v], float); i = np.arange(m); return v[i % len(v)] if loop else v[np.minimum(i, len(v) - 1)]
@njit(cache=True, fastmath=True)
def _k_apu(n, typ, gl, gr, ptr, T, per, vol, dut, rst, DU, TR, WV, mode, B, seed):
    """event-driven 2A03: every change of the mixed DAC level becomes one band-limited step. Times in samples."""
    C = len(typ); out = np.zeros((n + 40, 2)); seg = np.empty(C, np.int64); pos = np.zeros(C, np.int64); nxt = np.empty(C); lvl = np.zeros(C); sh = seed | 1; cur0 = 0.0; cur1 = 0.0
    for c in range(C): seg[c] = ptr[c] - 1; nxt[c] = 1e18
    while True:
        bt = 1e17; bc = -1; ev = 0
        for c in range(C):
            if seg[c] + 1 < ptr[c + 1] and T[seg[c] + 1] <= bt and T[seg[c] + 1] <= nxt[c]: bt = T[seg[c] + 1]; bc = c; ev = 1
            elif nxt[c] < bt: bt = nxt[c]; bc = c; ev = 0
        if bc < 0 or bt >= n: break
        c = bc; y = typ[c]
        if ev == 1:
            seg[c] += 1; s = seg[c]
            if rst[s] == 1 and y == 0: pos[c] = 0; nxt[c] = bt + per[s]
            elif nxt[c] > 1e17: nxt[c] = bt + per[s]
            elif nxt[c] - bt > per[s]: nxt[c] = bt + per[s]
            if vol[s] <= 0.0 and y != 1: nxt[c] = 1e18
            if vol[s] <= 0.0 and y == 1: nxt[c] = 1e18
        else:
            s = seg[c]; nxt[c] = bt + per[s]; pos[c] += 1
            if y == 2: fbk = (sh ^ (sh >> (6 if dut[s] == 1 else 1))) & 1; sh = (sh >> 1) | (fbk << 14)
        s = seg[c]; v = vol[s]
        if y == 0: lvl[c] = v * DU[int(dut[s]), pos[c] & 7]
        elif y == 1: lvl[c] = TR[pos[c] & 31]
        elif y == 2: lvl[c] = v * (1 - (sh & 1))
        else: lvl[c] = v * (WV[int(dut[s]), pos[c] & 31] - 7.5) / 15.0
        pl = pr = tl = tr = wl = wr = 0.0
        for k in range(C):
            q = lvl[k]
            if typ[k] == 0: pl += gl[k] * q; pr += gr[k] * q
            elif typ[k] == 1: tl += gl[k] * q / 8227.0; tr += gr[k] * q / 8227.0
            elif typ[k] == 2: tl += gl[k] * q / 12241.0; tr += gr[k] * q / 12241.0
            else: wl += gl[k] * q; wr += gr[k] * q
        a = wl * 0.0105; b = wr * 0.0105
        if mode == 1: a += 0.00752 * pl + 159.79 / 100 * 0.62 * tl * 100; b += 0.00752 * pr + 159.79 / 100 * 0.62 * tr * 100
        else:
            if pl > 0: a += 95.88 / (8128.0 / pl + 100.0)
            if pr > 0: b += 95.88 / (8128.0 / pr + 100.0)
            if tl > 0: a += 159.79 / (1.0 / tl + 100.0)
            if tr > 0: b += 159.79 / (1.0 / tr + 100.0)
        d0 = a - cur0; d1 = b - cur1
        if d0 != 0.0 or d1 != 0.0:
            i = int(math.ceil(bt)); x = (i - bt) * 256.0; h = int(x); h = 255 if h > 255 else h; w = x - h; lo = max(0, 16 - i)
            for k in range(lo, 32):
                j = i - 16 + k
                if j >= n + 40: break
                z = B[h, k] * (1 - w) + B[h + 1, k] * w; out[j, 0] += d0 * z; out[j, 1] += d1 * z
            cur0 = a; cur1 = b
    s0 = 0.0; s1 = 0.0
    for i in range(n): s0 += out[i, 0]; s1 += out[i, 1]; out[i, 0] = s0; out[i, 1] = s1
    return out[:n]
def _chip_track(kind, notes, T, fps, bits, clock, waves):
    """notes -> register writes (t, step period in samples, volume, duty/mode/wave, phase reset) at tracker frame rate."""
    ev = []; notes = sorted([x for x in notes if x.t < T and x.v > 0], key=lambda x: (x.t, -x.v)); fr = 1.0 / fps; cyc = SR / clock; prev = None
    q = (lambda v: v) if bits >= 4 else (lambda v: np.round(v / 15 * (2 ** bits - 1)) / (2 ** bits - 1) * 15); drums = [x for x in notes if kind == "tri" and x.art.get("drum")]; mel = [x for x in notes if not (kind == "tri" and x.art.get("drum"))]; ded = []
    for x in mel:
        if ded and abs(ded[-1].t - x.t) < 1e-4: continue
        ded.append(x)
    for i, x in enumerate(ded):
        nx = ded[i + 1].t if i + 1 < len(ded) else T; a = x.art
        if kind == "noise":
            md, vs, ps = _NZ[a.get("drum", "hat")]; vs = np.asarray(a.get("vol", vs), float); m = len(vs) if a.get("drum") or x.d < .1 else max(len(vs), int(x.d * fps)); t = x.t + np.arange(m) * fr; k = t < min(nx, T); pi = np.clip(_seq(a.get("noise", ps), m) + a.get("np", 0), 0, 15).astype(int)
            v = q(np.round(_seq(vs, m) * (.25 + .75 * x.v)))
            ev += [(tt, _NPER[pp] * cyc, vv, a.get("mode", md), 0) for tt, pp, vv in zip(t[k], pi[k], v[k])]; e = x.t + m * fr
            if e < min(nx, T): ev.append((e, _NPER[2] * cyc, 0.0, 0, 0))
            continue
        I = a.get("inst", {"pulse": "lead", "tri": "bass", "wave": "soft"}[kind]); I = dict(CHIP_INST[I]) if isinstance(I, str) else {**CHIP_INST["lead"], **I}; I.update({k: a[k] for k in ("duty", "vol", "rel", "pitch") if k in a})
        g = max(1, int(round(x.d * fps))); rel = list(I["rel"]) if kind != "tri" else []; m = g + len(rel); t = x.t + np.arange(m) * fr; j = np.arange(m); P = np.full(m, float(x.p))
        ar = a.get("arp");
        if ar: P += _seq(ar, m * 8, True)[(j // int(a.get("arp_rate", 1)))]
        gl = a.get("glide", 0)
        if gl and prev is not None: P += (prev - x.p) * np.clip(1 - j * fr / gl, 0, 1)
        if a.get("slide_from"): P += a["slide_from"] * np.clip(1 - j * fr / a.get("slide_time", .1), 0, 1)
        if a.get("scoop"): P -= a["scoop"] * np.clip(1 - j * fr / .1, 0, 1)
        if a.get("bend"): b = np.asarray(a["bend"], float); P += np.interp(j * fr / max(x.d, .02), b[:, 0], b[:, 1])
        if a.get("fall"): P -= a["fall"] * np.clip((j - .55 * g) / max(1, m - .55 * g), 0, 1)
        if "pitch" in I: P += _seq(I["pitch"], m)
        vb = a.get("vib", I.get("vib", 0) if x.d > .3 and not ar else 0)
        if vb: vd = a["vib_delay"] * fps if "vib_delay" in a else I.get("vib_delay", 12); P += vb * np.clip((j - vd) / 6, 0, 1) * np.sin(TAU * a.get("vib_rate", 6.0) * (j - vd) * fr)
        f = hz(P); v = _seq(I["vol"], m, I.get("loop", False) and len(np.atleast_1d(I["vol"])) > 6); sc = .15 + .85 * x.v
        if rel: v[g:] = np.minimum(np.asarray(rel, float), v[g - 1])
        v = q(np.maximum(np.round(v * sc), (v > 2) * 1.0)) if kind != "tri" else np.full(m, 15.0)
        if kind == "pulse": per = 2 * (np.clip(np.round(clock / (16 * f) - 1), 8, 2047) + 1); du = _seq(I["duty"], m, I.get("loop", False))
        elif kind == "tri": per = np.clip(np.round(clock / (32 * f) - 1), 2, 2047) + 1; du = np.zeros(m)
        else: per = clock / (32 * f) if a.get("fine", True) else np.round(clock / (32 * f)); du = np.full(m, float(waves.index(a.get("wave", "strings"))))
        k = t < min(nx, T); ev += [(tt, pp * cyc, vv, dd, int(jj == 0)) for tt, pp, vv, dd, jj in zip(t[k], per[k], v[k], du[k], j[k])]; e = x.t + m * fr if kind != "tri" else x.t + x.d
        if e < min(nx, T): ev = [z for z in ev if z[0] < e] if kind == "tri" else ev; ev.append((e, ev[-1][1], 0.0, ev[-1][3], 0))
        prev = x.p
    for x in drums:                                                                                         # a drum on the triangle steals the channel, then the bass comes back
        S = _TD.get(x.art["drum"]) or _TD["kick"]; m = len(S); e = x.t + m * fr; st = [z for z in ev if z[0] <= e]; back = st[-1] if st else None; ev = [z for z in ev if not (x.t - 1e-6 <= z[0] < e)]
        ev += [(x.t + k * fr, (np.clip(np.round(clock / (32 * float(hz(s[0] + x.art.get("tune", 0)))) - 1), 2, 2047) + 1) * cyc, 15.0, 0, 0) for k, s in enumerate(S)]; ev.append((e, back[1] if back else 1000 * cyc, back[2] if back else 0.0, 0, 0)); ev.sort(key=lambda z: z[0])
    ev.sort(key=lambda z: z[0]); return ev
def chip(channels, length_s=None, seed=0, pan=None, bits=4, fps=60.0, mixer="2a03", board="famicom", clock=CPU, waves=None, gain=1.0):
    WD = {**CHIP_WAVES, **(waves or {})}; wn = list(WD); alln = [x for v in channels.values() for x in v]; T = _len(alln, length_s, .25); kind = lambda c: "pulse" if c[0] == "p" else "tri" if c[0] == "t" else "noise" if c[0] == "n" else "wave"
    pan = {"p1": -.22, "p2": .22, "tri": 0, "noise": .05} if pan is None else pan; names = [c for c in channels if len(channels[c])]
    if not names: return np.zeros((n_(T), 2), np.float32)
    typ, gl, gr, ptr, E = [], [], [], [0], []
    for c in names:
        k = kind(c); ev = _chip_track(k, channels[c], T, fps, bits, clock, wn); a, b = _pan(pan.get(c, 0.0)); typ.append({"pulse": 0, "tri": 1, "noise": 2, "wave": 3}[k]); gl.append(a); gr.append(b); E += ev; ptr.append(len(E))
    if not E: return np.zeros((n_(T), 2), np.float32)
    A = np.array(E, float); lv = 2 ** bits - 1; TR = _TRI if bits >= 4 else np.round(_TRI / 15 * lv) / lv * 15; WV = np.array([np.asarray(WD[k], float) for k in wn]); WV = WV if bits >= 4 else np.round(WV / 15 * lv) / lv * 15; n = n_(T)
    x = _k_apu(n, np.array(typ), np.array(gl), np.array(gr), np.array(ptr), A[:, 0] * SR + 1e-7, A[:, 1], A[:, 2], A[:, 3], A[:, 4].astype(np.int64), _DUTY, _TRI if bits >= 4 else TR, WV, int(mixer == "linear"), _BLIP, int(_rng(seed, "lfsr").integers(1, 32767)))
    x = _sos(x - x[:1], "highpass", {"famicom": 37, "nes": 90, "clean": 12}[board], 1)
    if board != "clean": x = _sos(x, "lowpass", 14000, 1)
    return _fin(x, T, 1.55 * gain)
def chip_echo(notes, delay_s, vel=0.45, free=None, repeats=1, **art):
    """delayed quiet copies for the second pulse; notes that would land on `free` (its own part) are dropped."""
    out = []; F = sorted(free or [], key=lambda x: x.t)
    for k in range(1, repeats + 1):
        for x in notes:
            t = x.t + k * delay_s
            if any(t < y.t + y.d and y.t < t + x.d for y in F): continue
            out.append(Note(t, x.d, x.p, x.v * vel ** k, {**x.art, "duty": 1, **art}))
    return sorted(list(F) + out, key=lambda x: x.t)
def chip_drums(kick=(), snare=(), hat=(), openhat=(), other=(), vel=0.9):
    """times in seconds -> {'tri': [...], 'noise': [...]} ; merge tri with your bass. other: [(t, name[, vel]), ...]."""
    tr = [Note(t, .1, 40, vel, {"drum": "kick"}) for t in kick]; nz = [Note(t, .05, 60, vel * .8, {"drum": "kick"}) for t in kick] + [Note(t, .05, 60, vel, {"drum": "snare"}) for t in snare]; busy = {round(x.t, 3) for x in nz}
    for ts, nm, g in ((hat, "hat", .8), (openhat, "openhat", .85)): nz += [Note(t, .05, 60, vel * g, {"drum": nm}) for t in ts if round(t, 3) not in busy]
    nz += [Note(o[0], .05, 60, o[2] if len(o) > 2 else vel, {"drum": o[1]}) for o in other]; tr += [Note(t, .05, 40, vel, {"drum": "snare"}) for t in snare]; return {"tri": tr, "noise": sorted(nz, key=lambda x: x.t)}

# ============================================================ piezo
def _reson(x, modes, sr):
    y = np.zeros(len(x))
    for f, q, g in modes: b, a = signal.iirpeak(f, q, fs=sr); y += g * signal.lfilter(b, a, x)
    return y
def piezo(notes, length_s=None, seed=0, octave=2, decay=0.6, sustain=0.42, style="melody", timer_hz=1e6, body=1.0, room=0.22, size=1.0, gain=1.0):
    T = _len(notes, length_s, .5); sr = SR * OS; n = int(T * sr) + 8; drv = np.zeros(n); r = _rng(seed, "piezo"); ns = sorted([x for x in notes if x.t < T and x.v > 0], key=lambda x: x.t)
    for i, x in enumerate(ns):
        nx = ns[i + 1].t if i + 1 < len(ns) else T + 1; d = min(x.d, nx - x.t - .004) if style == "melody" else x.d; tail = .07 if style == "melody" else .004; dur = min(d + tail, nx - x.t, T - x.t)
        m = int(dur * sr)
        if m < 64: continue
        f = hz(_up(pitch_curve(x, dur, None, None), m, sr) + 12 * octave)
        if timer_hz: f = timer_hz / (2 * np.maximum(2, np.round(timer_hz / (2 * f))))                       # the microcontroller's integer half-period
        o = np.zeros(m); _k_pulse(o, f / sr, np.full(m, .5), 0.0, 1.0, _BLEP); t = np.arange(m) / sr; e = np.minimum(1, t / .0006)
        if style == "melody": e = e * (sustain + (1 - sustain) * np.exp(-t / (decay * .5))) * np.where(t < d, 1.0, np.exp(-(t - d) / .014))
        k = min(m, int(.0025 * sr)); e[-k:] *= np.linspace(1, 0, k); j = int(x.t * sr); drv[j:j + m] += (o * e * (.35 + .65 * x.v))[:n - j]
    z = 1 / size
    y = _reson(drv, ((2650 * z, 2.6, .62), (4150 * z, 4.0, 1.05), (6300 * z, 6.0, .50), (9100 * z, 8.0, .22), (1450 * z, 1.7, .34), (840 * z, 3.5, .14 * body), (410 * z, 4.0, .05 * body)), sr) + .05 * _sos(drv, "highpass", 1800 * z, 2, sr)
    y = np.tanh(y * 1.3) / 1.3; y = _dec(y.astype(np.float32)); y = _sos(_sos(y, "highpass", 320 * z, 2), "lowpass", 11000, 1)
    m = len(y); x = np.stack([y, y], 1)
    for dl, g, pn in ((.00115, .33, -.3), (.0041, .16, .7), (.0067, .13, -.8)):                              # worktop, tiles, cupboard
        k = n_(dl); a, b = _pan(pn); w = np.concatenate([np.zeros(k), y])[:m]; w = _sos(w, "lowpass", 5200, 1); x[:, 0] += g * a * w; x[:, 1] += g * b * w
    if room: L = n_(.42); t = np.arange(L) / SR; ir = _sos(r.standard_normal((L, 2)), "bandpass", [350, 6500], 1) * (np.exp(-t / .075) * np.minimum(1, t / .008))[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); x = x + room * signal.fftconvolve(x.mean(1, keepdims=True), ir, axes=0)[:m]
    return _fin(x, T, .42 * gain)

# ============================================================ the fridge
_HUM = [-7, 0, -9, -5, -13, -9, -10, -15, -19, -16, -22, -19, -25, -22]
def _phase(t, mains):
    """cycles of mains elapsed since absolute time 0 (closed form, so any two renders join)."""
    if np.isscalar(mains): return float(mains) * t
    P = np.asarray(mains, float); T, F = P[:, 0], P[:, 1]; acc = np.concatenate([[0], np.cumsum(np.diff(T) * (F[1:] + F[:-1]) / 2)]); i = np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 1); u = t - T[i]; j = np.minimum(i + 1, len(T) - 1); sl = np.where(j > i, (F[j] - F[i]) / np.maximum(T[j] - T[i], 1e-9), 0.0)
    ph = acc[i] + F[i] * u + .5 * sl * u * u; off = np.interp(0.0, T, F); base = float(np.interp(0, T, acc)) if T[0] <= 0 else 0.0
    return np.where(t < T[0], (t - T[0]) * F[0] + (T[0] * F[0] if T[0] > 0 else 0), ph + (T[0] * F[0] if T[0] > 0 else -base))
def _wander(t, rng, lo, hi, k=4):
    """slow random curve that is a pure function of absolute time."""
    f = np.exp(rng.uniform(math.log(lo), math.log(hi), k)); p = rng.random(k); return sum(np.sin(TAU * (a * t + b)) for a, b in zip(f, p)) / math.sqrt(k)
def _absnoise(t0n, n, seed, shape):
    """stationary shaped noise addressed by absolute sample number."""
    W, H = 4096, 2048; k0 = t0n // H - 1; k1 = (t0n + n) // H + 1; out = np.zeros(((k1 - k0 + 2) * H + W, 2)); w = np.sin(np.pi * (np.arange(W) + .5) / W); fr = np.fft.rfftfreq(W, 1 / SR); M = shape(np.maximum(fr, 1.0)); M[0] = 0
    for k in range(k0, k1 + 1):
        g = np.random.default_rng([seed & 0x7FFFFFFF, k + 1000]); s = (k - k0) * H; z = np.fft.irfft(M[:, None] * np.exp(1j * TAU * g.random((len(fr), 2))), axis=0); out[s:s + W] += z * w[:, None]
    a = t0n - k0 * H; x = out[a:a + n]; return x * math.sqrt(W / 2) / math.sqrt((M ** 2).mean() + 1e-20)
@njit(cache=True, fastmath=True)
def _k_hum(out, cyc, t, p1, p2, bt, bh, ga, gc, AM, FL, c0, T):
    """14 harmonics of the mains, each with a slightly slow twin, AM on a 200 Hz absolute-time grid."""
    n = len(cyc); m = AM.shape[1] - 2
    for i in range(n):
        x = t[i] * 200.0 - c0; j = min(m, max(0, int(x))); w = x - j; l = 0.0; r = 0.0
        for h in range(14):
            k = h + 1; am = AM[h, j] * (1 - w) + AM[h, j + 1] * w; e = _sn(k * cyc[i] + p1[h], T) * am; q = _sn(k * cyc[i] - bt[h] * t[i] + p2[h], T) * bh[h] * am; l += ga[h] * e + gc[h] * q; r += gc[h] * e + ga[h] * q
        f = FL[j] * (1 - w) + FL[j + 1] * w; out[i, 0] = l * f; out[i, 1] = r * f
def _hum_core(t, t0n, seed, cyc, harm):
    r = _rng(seed, "hum"); n = len(t); c0 = math.floor(t[0] * 200); ct = (c0 + np.arange(int((t[-1] - t[0]) * 200) + 4)) / 200.0; W = [_wander(ct, _rng(seed, "hw", k), .03, .22) for k in range(16)]; K = np.arange(1, 15)
    FL = 1 + .055 * np.sin(TAU * 6.3 * ct + 1) * (1 + .5 * W[14]) + .05 * _wander(ct, _rng(seed, "hw", 99), .6, 1.7); AM = np.stack([1 + (.10 + .02 * k) * W[k - 1] for k in K])
    for k, h in (harm or {}).items(): AM[k - 1] *= db(h) if np.isscalar(h) else db(np.interp(ct, *np.asarray(h, float).T))
    g = db(_HUM); q = r.uniform(-.5, .5, 14) * np.minimum(1, K / 5); P = np.array([_pan(z) for z in q]); x = np.empty((n, 2)); _k_hum(x, cyc, t, r.random(14), r.random(14), .11 + .035 * K + .05 * r.random(14), np.where(K > 1, .30, .12), g * P[:, 0], g * P[:, 1], AM, FL, float(c0), _SIN)
    hs = _absnoise(t0n, n, zlib.crc32(b"hiss") ^ int(seed), lambda f: 1 / (1 + (f / 900) ** 1.6) * (f / 90) / np.sqrt(1 + (f / 90) ** 2)); v = np.zeros(n); _k_sine(v, np.diff(cyc, prepend=cyc[0]), cyc[0] % 1.0, np.ones(n), _SIN); valve = .62 + .38 * np.maximum(0, v) ** 3
    return x * .40 + hs * (.020 * valve)[:, None]
_HUMRMS = 0.447
def fridge_hum(length_s, seed=0, mains=50.0, level=-36.0, t0=0.0, harm=None):
    n = n_(length_s); i0 = n_(t0); out = np.empty((n, 2), np.float32)
    for a in range(0, n, SR * 20):
        m = min(SR * 20, n - a); t = (i0 + a + np.arange(m)) / SR; out[a:a + m] = _hum_core(t, i0 + a, seed, _phase(t, mains), harm) * (db(level) / _HUMRMS)
    return out
def hum_stop(length_s=4.0, seed=0, mains=50.0, level=-36.0, t0=0.0, at=0.0, shudder=1.0, harm=None):
    n = n_(length_s); i0 = n_(t0); t = (i0 + np.arange(n)) / SR; u = np.maximum(0, np.arange(n) / SR - at); r = _rng(seed, "humstop"); f0 = float(mains) if np.isscalar(mains) else float(np.interp(t0 + at, *np.asarray(mains, float).T)); Td = 1.05
    sp = np.clip(1 - u / Td, 0, 1) ** 1.5; cyc0 = _phase(np.minimum(t, t0 + at), mains); cyc = cyc0 + np.cumsum(np.where(u > 0, f0 * sp, 0)) / SR
    e = np.where(u > 0, .22 + .78 * np.exp(-u / .030), 1.0) * np.clip(1 - u / (Td * .95), 0, 1) ** 1.2; x = _hum_core(t, i0, seed, cyc, harm) * e[:, None]                                       # the magnetic hum drops at once; the rotor coasts
    fm_ = f0 * sp; rs = 1 / np.sqrt((1 - (fm_ / 11.0) ** 2) ** 2 + (.42 * fm_ / 11.0) ** 2); ph = (cyc - cyc0); st = np.flatnonzero(np.diff(np.floor(ph)) > 0); y = np.zeros((n, 2)); m = n_(.16); q = np.arange(m) / SR                                    # strokes pass through the suspension's own resonance
    for j, i in enumerate(st):
        k = min(m, n - i); a = min(2.4, rs[i]) * r.uniform(.8, 1.2) * (.35 + .65 * min(1, u[i] / .15)); th = np.sin(TAU * r.uniform(58, 74) * q + .4) * np.exp(-q / .024) + .45 * np.sin(TAU * r.uniform(135, 170) * q) * np.exp(-q / .014) + .10 * np.sin(TAU * r.uniform(420, 520) * q) * np.exp(-q / .007); s = r.uniform(-.2, .2); y[i:i + k, 0] += (a * (1 - s) * th * np.minimum(1, q / .0015))[:k]; y[i:i + k, 1] += (a * (1 + s) * th * np.minimum(1, q / .0015))[:k]
    def hit(tt, modes, g, pn=0.0, nz=0.0):
        i = n_(at + tt); L = min(n - i, n_(.7))
        if i < 0 or L <= 0: return
        w = np.arange(L) / SR; z = sum(b * np.sin(TAU * f * w + r.random()) * np.exp(-w / d) for f, d, b in modes) * np.minimum(1, w / .0006)
        if nz: z = z + nz * _sos(r.standard_normal(L), "bandpass", [900, 5000], 1) * np.exp(-w / .003)
        a, b = _pan(pn); y[i:i + L, 0] += g * a * z; y[i:i + L, 1] += g * b * z
    hit(.002, ((2300, .0022, .5), (3900, .0015, .4), (900, .004, .4)), .55, .1, .8)                          # relay
    rock = (u[st[-1]] if len(st) else Td * .75) + .135
    hit(rock, ((47, .10, 1.0), (118, .055, .55), (236, .035, .28), (512, .018, .14), (1130, .010, .06)), 2.3, 0.0, .10)
    hit(rock + .155, ((43, .10, 1.0), (112, .05, .4), (330, .02, .14)), .95, -.08, .03); hit(rock + .33, ((41, .09, 1.0), (108, .04, .3)), .34, .05)
    gl = [(f * r.uniform(.98, 1.02), r.uniform(.003, .010), r.uniform(.3, 1.0)) for f in (2180, 2870, 3390, 4120, 4730, 5610, 6480, 7900)]
    for tt, g in ((.018, .050), (.047, .034), (.070, .024), (.088, .016), (.101, .010), (.111, .006), (.172, .018), (.196, .010)): hit(rock + tt * r.uniform(.94, 1.06), [gl[j] for j in r.choice(8, 5, False)], g * r.uniform(.8, 1.2), .45, 2.5)          # jars on the door shelf settling
    y = y * .20 * shudder; z = (x + y) * (db(level) / _HUMRMS); end = rock + 1.0; z *= (np.clip((end - u) / .35, 0, 1) ** 1.5)[:, None]; z[u >= end] = 0
    return z.astype(np.float32)
def kitchen_tone(length_s, seed=0, level=-58.0, t0=0.0, life=0.5):
    n = n_(length_s); i0 = n_(t0); t = (i0 + np.arange(n)) / SR; r = _rng(seed, "kitchen"); s = zlib.crc32(b"kitchen") ^ int(seed)
    def sh(f):
        m = 1 / (1 + (f / 140) ** 1.05) / np.sqrt(1 + (22 / f) ** 4) + .012 / (1 + (f / 6000) ** 2)
        for f0, q, g in ((41, 9, 1.4), (63, 10, 1.0), (88, 9, .7), (131, 8, .5), (212, 6, .3), (980, 2, .02), (2600, 2, .008)): m = m + g * m * np.exp(-.5 * ((f - f0) / (f0 / q)) ** 2)
        return m
    x = _absnoise(i0, n, s, sh) * (1 + .10 * _wander(t, r, .02, .12))[:, None]
    if life:                                                                                                # the city two streets away: a car now and then
        c = _absnoise(i0, n, s + 1, lambda f: np.exp(-.5 * (np.log2(f / 420) / .9) ** 2)); per = 31.0 + 9 * r.random()
        for k in range(int((t0 - 12) // per), int((t0 + length_s + 12) // per) + 1):
            g = np.random.default_rng([s & 0x7FFFFFFF, k + 5000]); tc = (k + g.uniform(.2, .8)) * per; w = g.uniform(2.2, 4.0); e = np.exp(-.5 * ((t - tc) / w) ** 2) * g.uniform(.3, 1.0) * life * .75
            if e.max() > 1e-4: pn = np.clip((t - tc) / (2.5 * w), -1, 1) * (1 if g.random() < .5 else -1); x[:, 0] += c[:, 0] * e * np.sqrt((1 - pn) / 2 + .15); x[:, 1] += c[:, 1] * e * np.sqrt((1 + pn) / 2 + .15)
    return (x * 1.3 * db(level)).astype(np.float32)

# ============================================================ self-test and demos
def _demos():
    g = Grid(104); th = play(g.seq(THEME), 3); T = g.sec(30); up = play([g.note(b, d * .97, q, .75) for b, d, c in THEME_CHORDS for q in c.split()[1:]], 2, vel=.05, arch=.05); c = Grid(148); mel = c.seq(THEME); cut = lambda ns, t: [x for x in ns if x.t < t]; f1 = lambda k: float(hz(k))
    def chip_theme():
        tri = [c.note(b + k * .5, .42, _p(ch_.split()[0]) + (12 if k % 2 else 0), .9) for b, d, ch_ in THEME_CHORDS for k in range(int(d * 2))]; d = chip_drums([c.sec(b) for b in (0, 1.5, 2, 4, 5.5, 6, 8, 9.5, 10, 12, 13.5, 14, 16, 17.5, 18, 20, 21.5, 22, 24, 25.5, 26)], [c.sec(b) for b in range(1, 28, 2)], [c.sec(b / 2) for b in range(56)], [c.sec(b + 3.5) for b in range(0, 28, 4)], [(c.sec(27 + k * .25), "snare", .5 + .12 * k) for k in range(4)])
        w = arp(c, THEME_CHORDS, "up", .25, lo="G4", hi="G5", vel=.45, inst="pluck", duty=0); own = [x for x in w if not any(y.t - .02 < x.t < y.t + y.d for y in mel)]
        return chip({"p1": mel, "p2": chip_echo(mel, c.sec(.75), free=own), "tri": tri + d["tri"], "noise": d["noise"], "w1": [Note(x.t, x.d, x.p - 12, .55, {"wave": "strings", "inst": "soft"}) for x in mel if x.d > .3]}, c.sec(30), 1)
    def chip_macros():
        b = Grid(150); n = [b.note(k, .9, q, .85, arp=a) for k, (q, a) in enumerate((("G4", [0, 4, 7]), ("G4", [0, 3, 7, 10]), ("C5", [0, 4, 7, 12]), ("D5", [0, 5, 7])))] + [b.note(4, 1.8, "G5", .9, slide_from=-12, slide_time=.2, inst="wah"), b.note(6, .9, "D5", .9, fall=12, inst="square"), b.note(7, .9, "B4", .9, scoop=2, duty=3)]
        d = chip_drums([b.sec(k) for k in range(8)], [b.sec(k + .5) for k in range(8)], other=[(b.sec(7.25), "zap"), (b.sec(7.5), "tom"), (b.sec(7.75), "clap")]); q = [Note(x.t + b.sec(8), x.d, x.p, x.v, x.art) for x in n]; r = [Note(x.t + b.sec(8), x.d, x.p, x.v, x.art) for x in d["tri"]]; z = [Note(x.t + b.sec(8), x.d, x.p, x.v, x.art) for x in d["noise"]]
        return np.concatenate([chip({"p1": n, **d}, b.sec(8), 1)] + [chip({"p1": n, **d}, b.sec(8), 1, bits=k, pan={}) for k in (2, 1)])
    def bed():
        h = Grid(126); K = [h.sec(b) for b in range(16)]; pr = [(b * 4, 4, x) for b, x in enumerate(("E2 G3 B3 D4 F#4", "C2 G3 B3 D4 E4", "G2 B3 D4 F#4 A4", "D2 A3 C4 E4 G4"))]; ch_ = [h.note(b + o, .45, q, .8) for b, d, x in pr for o in (0, .75, 1.5, 2.5, 3.25) for q in x.split()[1:]]; bs = [h.note(b + k * .5 + .25, .22, x.split()[0], .9) for b, d, x in pr for k in range(8)]; L = h.sec(18)
        k = silence(L)
        for t in K: k = place(k, sub_drop(.28, start="G3", end="G1", curve=6, drive=2.2), t)
        return fit(np.tanh(mixdown(_sos(supersaw_chords(ch_, L, 1, kicks=K, cutoff=[(0, 1500), (7.5, 14000)]), "highpass", 150), lead(bs, L, 2, cutoff=300, env=2.2, sub=.4, space=0, width=0) * 1.1, pluck(arp(h, pr, "up", .25, lo="G4", hi="G6", vel=.6), L, 3) * .6, k * 1.1)), L)
    def fx():
        y = place(silence(13), noise_riser(5, root="G2", pulse=2), 0); y = place(y, impact(), 5); y = place(y, sub_drop(), 7.2); return fit(place(y, downlifter(3.5), 9.2), 13)
    def stabs():
        h = Grid(130); r = [(0, .3, "E4"), (.75, .2, "E4", .6), (1.5, .3, "G4"), (2.75, .2, "D4", .7), (3.5, .3, "E4", .6)]; return np.concatenate([fit(stab(h.seq(r) + h.seq(r, 4), None, 1, style=x), h.sec(8)) for x in ("rave", "hoover", "dub", "organ")])
    def bells(): return np.concatenate([fit(fm_bell(cut(th, 4.6), None, 1, style=x), 6) * (np.linspace(1, 0, n_(6), dtype=np.float32)[:, None] ** .3) for x in ("dx", "glass", "toy")])
    def raw():
        n = SR; s = [osc(k, np.geomspace(55, 1760, n), ratio=np.linspace(1, 5, n)) for k in ("saw", "pulse", "tri", "sync")] + [wavetable(110, np.linspace(0, 1, n), k, n) for k in ("basic", "vox", "glass", "digital")] + [ladder(osc("saw", 55, n), np.geomspace(100, 9000, n), .8, 1.5)]; return np.concatenate([np.stack([x, x], 1) * .3 * adsr(n, .01, .1, 1, .05, n - 3000)[:, None] for x in s]).astype(np.float32)
    osaka = [(0, 50), (4, 50), (6.5, 60), (99, 60)]; D = {}
    D["osc"] = {"building_blocks": raw}
    D["lead"] = {f"theme_lead_{x}": (lambda x=x: lead(th, T, 1, style=x)) for x in _LEAD}
    D["pad"] = {f"theme_pad_{x}": (lambda x=x: pad(up, T + 2, 1, style=x, vowel="ao")) for x in ("warm", "glass", "string-machine", "choir-ish", "frozen")}
    D["poly"] = {"theme_pluck": lambda: pluck(th, T, 1), "bells_dx_glass_toy": bells, "chords_fm_ep": lambda: fm_ep(up, T, 1), "chords_brass_jump": lambda: brass_synth([Note(x.t, x.d * .4, x.p, x.v, x.art) for x in up], T, 1), "theme_brass_cs80": lambda: brass_synth(th, T + 1, 1, style="cs80"), "stabs_rave_hoover_dub_organ": stabs, "supersaw_mix": bed}
    D["fx"] = {"riser_impact_subdrop_downlifter": fx}
    D["chip"] = {"theme_chip": chip_theme, "chip_macros_then_2bit_1bit": chip_macros}
    D["piezo"] = {"theme_piezo": lambda: piezo(Grid(112).seq(THEME), Grid(112).sec(29), 1), "door_alarm": lambda: piezo([Note(.1 + k * .25 + j * 1.6, .12, 86, .9) for j in range(2) for k in range(3)], 3.4, octave=0, style="beep")}
    D["fridge"] = {"fridge_hum": lambda: fridge_hum(12, level=-20, harm={7: [(0, 0), (5, 0), (8, 9), (12, 9)]}), "fridge_osaka_50_to_60": lambda: fridge_hum(10, level=-20, mains=osaka), "hum_stop": lambda: np.concatenate([fridge_hum(6, level=-20), hum_stop(5, level=-20, t0=6)]), "kitchen_tone": lambda: kitchen_tone(15, level=-40)}
    return D
def _f0(x, lo, hi):
    """fundamental by autocorrelation, parabolic peak."""
    x = np.asarray(x, float) - np.mean(x); X = np.fft.rfft(x * np.hanning(len(x)), 4 * len(x)); r = np.fft.irfft(np.abs(X) ** 2); w = np.hanning(len(x)); W = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * len(x))) ** 2); r = r[:len(x) // 2] / W[:len(x) // 2]; a, b = int(SR / hi), int(SR / lo) + 2; seg = r[a:b]; k = a + int(np.argmax(seg > .97 * seg.max()))
    while k + 1 < b and r[k + 1] > r[k]: k += 1
    p_ = .5 * (r[k - 1] - r[k + 1]) / (r[k - 1] - 2 * r[k] + r[k + 1]); return SR / (k + p_)
def _checks():
    ok = True
    def t(name, c, info=""):
        nonlocal ok; ok &= bool(c); print(("  ok   " if c else "  FAIL ") + name, info, flush=True)
    one = [Note(.05, 1.2, 67, .85, {"vib": 0})]; m = lambda x, a=.5, d=.4: x[n_(a):n_(a + d)].mean(1); cents = lambda x, f: 1200 * math.log2(_f0(m(x), f * .72, f * 1.4) / f); G5 = float(hz(67))
    for nm, x, f, tol in [(f"lead {k}", lead(one, 1.5, style=k, sub=0), G5, 8) for k in _LEAD] + [("fm_ep", fm_ep(one, 1.5), G5, 5), ("brass", brass_synth(one, 1.5), G5, 9), ("chip pulse", chip({"p1": one}, 1.5), G5, 6), ("chip triangle", chip({"tri": one}, 1.5), G5, 6), ("chip wave", chip({"w1": one}, 1.5), G5, 2), ("piezo", piezo(one, 1.5), 4 * G5, 8), ("piezo exact", piezo(one, 1.5, timer_hz=0), 4 * G5, 2)]: e = cents(x, f); t(f"pitch {nm}", abs(e) <= tol, f"{e:+.1f} cents")
    x = lead([Note(0, 1.4, 60, .8, {"bend": [(0, 0), (.4, 0), (.5, 2), (1, 2)], "vib": 0})], 1.6, sub=0); e = 1200 * math.log2(_f0(m(x, .95, .3), 200, 420) / hz(62)); t("bend reaches +2", abs(e) < 8, f"{e:+.1f} cents")
    a = fridge_hum(3, t0=7.3); b = fridge_hum(9, t0=3.0)[n_(4.3):n_(7.3)]; t("hum is absolute-time", np.abs(a - b).max() < 1e-6); a = fridge_hum(2, t0=100); s = hum_stop(4, t0=102, at=.5); j = np.abs(np.diff(np.concatenate([a[-2000:], s[:2000]]), axis=0)).max(1); t("hum to hum_stop joint", j[1999] <= j.max() * .99 or j[1999] < 1.2 * np.sort(j)[-20]); t("hum_stop ends in digital zero", not s[n_(2.9):].any()); t("hum_stop has no step", np.abs(np.diff(s[n_(1.5):], axis=0)).max() < .02)
    F = np.abs(np.fft.rfft(fridge_hum(8)[:, 0] * np.hanning(n_(8)))); fr = np.fft.rfftfreq(n_(8), 1 / SR); pk = [fr[(fr > 50 * k - 6) & (fr < 50 * k + 6)][np.argmax(F[(fr > 50 * k - 6) & (fr < 50 * k + 6)])] for k in range(1, 15)]; t("14 harmonics of 50 Hz", all(abs(z - 50 * k) < .3 for k, z in enumerate(pk, 1)))
    same = [Note(0, .3, 60, .8), Note(.3, .3, 64, .8)]
    for nm, fn_ in (("lead", lead), ("pluck", pluck), ("pad", pad), ("supersaw_chords", supersaw_chords), ("stab", stab), ("fm_bell", fm_bell), ("piezo", piezo), ("chip", lambda n, l, s_: chip({"p1": n, "noise": n}, l, s_))): t(f"deterministic {nm}", np.array_equal(fn_(same, 1.0, 5), fn_(same, 1.0, 5)))
    pub = [k for k, v in globals().items() if callable(v) and getattr(v, "__module__", "") == __name__ and k[0] != "_"]; doc = __doc__ or ""; t("docstring lists every public function in under 120 lines", all(k + "(" in doc for k in pub) and doc.count("\n") <= 120, [k for k in pub if k + "(" not in doc]); return ok
def _save_demo(nm, x):
    """small Ogg files (the disk is tight); skipped, with a note, when it is nearly full."""
    import shutil, soundfile as sf
    from .core import WORK
    d = os.path.join(WORK, "out", "demo", "synth"); os.makedirs(d, exist_ok=True)
    if shutil.disk_usage(d).free < 6e7: print("       (disk nearly full: not saved)"); return
    with sf.SoundFile(os.path.join(d, nm + ".ogg"), "w", SR, 2, format="OGG", subtype="VORBIS") as o:
        for i in range(0, len(x), 16384): o.write(x[i:i + 16384])
def _main(names):
    import time
    D = _demos(); names = names or ["check"] + list(D); ok = True
    for g in names:
        if g == "check": print("checks"); ok &= _checks(); continue
        for nm, fn_ in D[g].items():
            t0 = time.process_time(); x = fn_(); pk = float(np.abs(x).max()); good = x.dtype == np.float32 and x.ndim == 2 and x.shape[1] == 2 and np.isfinite(x).all() and .005 < pk < 1.0; ok &= good
            print(("  ok   " if good else "  FAIL ") + f"{nm:34s} {len(x) / SR:5.1f} s  peak {pk:.3f}  rms {20 * math.log10(math.sqrt(float(np.mean(x ** 2))) + 1e-9):6.1f} dB  cpu {time.process_time() - t0:5.1f} s", flush=True); _save_demo(nm, x)
    print("ALL PASS" if ok else "SOME FAILED"); return 0 if ok else 1
if __name__ == "__main__": sys.exit(_main(sys.argv[1:]))
