"""kw/fx.py: effects, rooms, ducking and dialogue chains.   from kw import fx as F

CONVENTIONS
  Audio in: mono or (n,2) at 48 kHz. Audio out: ALWAYS a new (n,2) float32, never in place. Deterministic (seed=).
  LENGTH: effects that ring on (delay, throws, dub, reverb, every voice chain) return input + tail, trimmed at -66 dB and faded.
      Pass tail=0 to keep the input length. Everything else returns exactly len(x). core.place / mixdown / fit accept any length.
  PATH = a number, or [(t_seconds, value[, shape]), ...], or an ndarray of len(x). shape bends the way to the NEXT point:
      'lin' (default) 'smooth' 'in' (slow start) 'out' (fast start) 'hold'. Two points at the same t = a jump. curve(path, n) renders one.
  TIME: beat(108, '1/8.') = dotted eighth in seconds; also '1/4' '1/16' '1/8t', or a number of beats: beat(108, 3).
  LEVEL: saturate, ott and all voice chains are level matched: turning them up changes colour, not volume.
  SPEED: most take 1-6 s per 2 minutes of audio; underwater, fridge_door, chorus and ott 6-20 s on a busy laptop. The first call after an edit of this file compiles (15-30 s).

EQ AND FILTERS
  eq(x, *bands, zero_phase=False)   bands: ('hp',f[,slope 6..48]) ('lp',f[,slope]) ('ls',f,dB[,q]) ('hs',f,dB[,q]) ('pk',f,dB[,q=1])
      ('notch',f[,q=8]) ('bp',lo,hi[,slope=24]).    F.eq(x, ('hp',35,24), ('pk',300,-3,1.2), ('hs',9000,2))
      zero_phase runs it twice (gains double, no phase shift).
  tilt(x, db=2, pivot=900)          + = brighter and thinner, - = darker and fatter.
  split(x, *freqs) -> [bands]       zero-phase 24 dB/oct bands that sum back to x exactly.    low, rest = F.split(x, 120)
  filt(x, kind='lp', fc=PATH Hz, reso=PATH 0..1, slope=24|12, drive=dB)   sweepable, click-free 'lp' 'hp' 'bp'.
      F.filt(x, 'lp', [(0,200),(8,18000,'in')], .5)     reso .5 sings, .9 nearly whistles.
  dyneq(x, f, thresh=3, ratio=3, q=1.2, max_db=8, attack=.004, release=.08, key=None, up=False)   cuts f only when it jumps thresh dB above
      its own usual level.   deess(x, amount=.6)

DYNAMICS   thresholds are dBFS; with rel=True they are dB relative to the part's own active level (use that when in doubt)
  comp(x, thresh=-18, ratio=3, attack=.01, release=.12, knee=6, makeup=0, mix=1, key=None, sc_hp=None, auto=True, rel=False, max_gr=30, gr=False)
      auto = slower release after long loud stretches. key = sidechain audio. gr=True returns (y, gain_dB).   F.comp(drums, 0, 4, .02, .08, rel=True)
  upcomp(x, thresh=-28, ratio=2, max_up=12, attack=.004, release=.08, floor=-60, mix=1, rel=False)   lifts the quiet detail; floor keeps noise down.
  multiband(x, xover=(120,2500), thresh=(0,0,0), ratio=(2,2,2), attack, release, gain, max_gr=12, up=(0,0,0), rel=True)   one entry per band.
  ott(x, amount=.5, time=1, tone=(low,mid,high dB))   3-band up+down squash. .15-.3 glues a synth, .5 is dubstep, 1 is a wall. Not on dialogue.
  transient(x, attack=4, sustain=0, speed=1, lo=None)   dB of extra snap / extra tail (negatives soften / dry out). lo=150 spares the lows.

SATURATION (8x oversampled: aliasing -74 dB at 1 kHz / +18 dB drive, foldback -65; hard foldback on very high notes does alias)
  saturate(x, kind='tube', drive=6, mix=1, bias=.25, match=True, os=None, lo=None)   drive in dB INTO full scale: a part peaking at .3 needs more.
      'tube' warm, even harmonics (2-8)  'tape' rounds the highs, small low bump (4-10)  'clip' hard edge for drums (3-9)
      'fold' sine folder: FM-ish bite (6-18)  'foldback' triangle folder: nasty (6-20).  lo=120 leaves the sub clean. bass: F.saturate(b,'tube',9,.4,lo=110)
  crush(x, bits=PATH, rate=PATH Hz, mix=1)   deliberate aliasing and steps. "Smaller": F.crush(x, [(0,8),(4,3)], [(0,16000),(4,3000)])

MODULATION AND STEREO
  chorus(x, rate=.55, depth=2.2 ms, base=11 ms, voices=3, mix=.45, lowcut=160)   flanger(x, rate=.18, depth=2.4, base=.4, fb=.5, mix=.5, stereo=.15, path=None)
  phaser(x, rate=.25, stages=6, lo=280, hi=2600, fb=.45, mix=.5, stereo=.2, path=None)      path 0..1 replaces the LFO in both.
  tremolo(x, rate=PATH Hz, depth=.5, shape='sine|tri|saw|square', stereo=0)   autopan(x, rate=PATH Hz, depth=.7, shape='sine', phase=0)
  pan(x, PATH -1..1)                equal power, unity in the centre (+3 dB at the sides, like core.place).
  width(x, amount=PATH 0..2)        0 mono, 1 as is, 2 wide. Only the side signal changes, so L+R is untouched. Mono input gets a made-up side.
  haas(x, ms=14, side=1, level=.7, safe=True)    safe: disappears cleanly in mono. safe=False is the classic, combs in mono.

DELAY
  delay(x, time=.375, fb=.45, mix=.3, pingpong=False, lp=4800, hp=180, drive=0, wow=0, duck_db=0, send=1, tail='auto', wet_only=False)
      time: seconds, PATH (moving it bends the pitch) or (left, right). fb and send are PATHs. lp/hp/drive sit inside the loop: each repeat darker.
      F.delay(x, F.beat(122,'1/8.'), .5, .35, pingpong=True, duck_db=6)
  throws(x, [(t0,t1[,dB]),...], time=.375, fb=.62, level=.6, pingpong=True, lp=3200, hp=350, drive=4, reverb_kind='plate', reverb_wet=.25)
      only the words inside the windows echo.   F.throws(line, [(2.9,3.6)], F.beat(108,'1/8.'))
  dub(x, time, fb=PATH .72, mix=.5, send=PATH 1, tail='auto')   spring reverb into a dark, saturating tape loop. fb over 1 howls, held by tape drive.

ROOMS (synthesised: image-source early reflections from real dimensions + per-band diffuse tail. No samples.)
  reverb(x, kind='hall', wet=.25, dry=1, predelay=0, decay=1, bright=0, flutter=1, hp=0, lp=0, mod=0, send=1, duck_db=0, width_=1, tail='auto', seed=0)
      wet 1 = as loud as the dry. wet, dry, send are PATHs. decay multiplies the RT60. Cut lows with hp=200 on anything with bass.
      kitchen .5 s small hard | bathroom_tile 1.6 s, bright, 18 ms flutter echo (flutter=0..2) | room .45 s drum room | hall 2.4 s
      stairwell 3.3 s, 87 ms flutter | arena 4 s with slaps | plate 2.4 s, dense, highs first | spring 2 s, chirping, dark above 4.5 kHz
      inside_fridge tiny, 300 Hz box and bottles ringing G6 D7 G7 | under_the_floor dull, joists at 64/97/146 Hz | water | box (3 cm speaker case)
      As an insert (the band IS in there): dry=0, wet=1.    ir(kind, decay, bright, flutter, seed) -> the impulse response, t=0 = direct sound.

THE FLAT
  fridge_door(x, open=PATH 0..1, reso=.2, closed_db=-5, closed_hz=480, box=.7)   0 = shut: muffled, boxy, nearly mono, 8 LU quieter. 1 = x, bit exact.
      Works as the DJ filter: F.fridge_door(mix, [(0,0),(8,1,'in')]). reso=.6 for a singing
      sweep. Keep the hum OUTSIDE it. A door needs its latch: put a door sound effect at the same t, or a fast swing alone can read as a DJ's trick.
  door([(t,'open'|'shut'|0..1),...], swing=.45, shut=.16, start=0) -> an open PATH that moves like a door.    F.fridge_door(x, F.door([(2,'open'),(9,'shut')]))
  underwater(x, depth=PATH 0..1, wobble=1, wet=.5, bubbles=.4)   0 = x exactly, .3 ears under, 1 = bottom of the bath: dark under 480 Hz, slow pitch
      sway (+-25 cents), gurgling notches, narrow, strings of bubbles (more while the depth moves; bubbles=0 for none).   [(0,0,'smooth'),(3,1)]

SIDECHAIN AND DUCKING
  sidechain(x, trig, depth=.75, attack=.004, hold=.02, release=.22, shape='s'|'exp'|'lin'|'late', band=None, curve_only=False)
      trig: [t, ...] or [(t, strength), ...] in seconds, or key audio (an ndarray). Fully down AT t. band=(0,130) ducks only the lows.
  duck(x, key, db=6, attack=.08, release=.45, band=None|'voice'|(lo,hi), hold=.3, full=0)   key = the dry voice stem at the same time origin.
      band='voice' dips 420-4200 Hz only, so kick, bass and air do not pump: db=8 there gives about 7 dB at 1-2 kHz, 0 at 60 Hz. full = extra broadband dB.
  activity(key) -> 0..1 "someone is talking" curve.

DIALOGUE   dry TTS in, stereo out with its own room, always at lufs= (default -20; far ones -22/-24; commentator -18). voice(x, 'pa', size='market')
  intimate(x, room=.10, warmth=1)                    the default two people in a kitchen: close, warm, a little tile.
  across_room(x, dist=.6, pan_=0, room='kitchen')    .2 one step back, 1 far wall. Works with room='bathroom_tile' or 'stairwell'.
  pa(x, size='stadium'|'hall'|'market', dirt=1, wet=1) horn speaker, 350-3500 Hz, slaps. wet=.5 when the words matter most.
  radio(x, band='am'|'fm', noise=1)                  am: narrow, mono, hiss, crackle. fm: big close host.
  commentator(x, crowd=.5, dirt=1)                   lip mic, 6 dB crest: stays on top of a full mix. crowd = how much stadium.
  appliance(x, room=.22, pan_=.25, dirt=1)           rice cooker's 3 cm speaker on the counter.     phone(x, dirt=1)  300-3400 Hz, 8 kHz mu-law.
  through_floor(x, clarity=.25)                      from the flat below. Muffled and distant; most words survive close listening, not a loud mix. clarity=.6 if they must be understood.
  bathroom(x, wet=.55, decay=.42)                    a small tiled room (RT .7 s) that keeps the words; decay=1 puts them in the bossa's full 1.6 s.

LOUDNESS   lufs(x)   level(x, target=-20)   truepeak(x)      (kw.mix has the full meters)
LIMITS   underwater and dyneq are not mono-exact. chorus and flanger comb a little in mono. PA and through_floor cost intelligibility: check lines by ear.
"""
from __future__ import annotations
import math, os
import numpy as np
from numba import njit
from scipy import signal as sg
from scipy.ndimage import uniform_filter1d
from . import core as K
SR = K.SR
F32 = np.float32

# =====================================================================================================================
# plumbing
# =====================================================================================================================
def _in(x):
    x = np.asarray(x)
    if x.ndim == 1: x = np.repeat(x[:, None], 2, 1)
    elif x.shape[1] == 1: x = np.repeat(x, 2, 1)
    return np.ascontiguousarray(x, dtype=F32)

def curve(path, n, log=False, smooth=0.0):
    """scalar | ndarray | [(t_s, value[, shape]), ...] -> float32 per-sample curve of n samples."""
    if isinstance(path, np.ndarray) and path.ndim == 1:
        a = path.astype(F32)
        if len(a) < n: a = np.concatenate([a, np.full(n - len(a), a[-1] if len(a) else 0, F32)])
        a = a[:n]
    elif np.isscalar(path): return np.full(n, path, F32)
    else:
        pts = [tuple(q) for q in path]
        v = np.array([float(q[1]) for q in pts]); t = np.array([float(q[0]) for q in pts]) * SR
        if log: v = np.log(np.maximum(v, 1e-6))
        a = np.empty(n, F32); idx = np.clip(np.round(t).astype(int), 0, n)
        a[:idx[0]] = v[0]
        for j in range(len(pts)):
            i0 = idx[j]; i1 = idx[j + 1] if j + 1 < len(pts) else n
            if i1 <= i0: continue
            if j + 1 == len(pts): a[i0:i1] = v[j]; continue
            sh = pts[j][2] if len(pts[j]) > 2 else "lin"
            u = (np.arange(i0, i1) - t[j]) / max(t[j + 1] - t[j], 1.0); u = np.clip(u, 0, 1)
            if sh == "smooth": u = u * u * (3 - 2 * u)
            elif sh == "in": u = u ** 2.5
            elif sh == "out": u = 1 - (1 - u) ** 2.5
            elif sh == "hold": u = np.zeros_like(u)
            a[i0:i1] = v[j] + (v[j + 1] - v[j]) * u
        if log: a = np.exp(a).astype(F32)
    if smooth > 0:
        w = max(1, int(smooth * SR))
        if w > 1: a = uniform_filter1d(uniform_filter1d(a, w, mode="nearest"), w, mode="nearest")
    return a.astype(F32)

def beat(bpm, div="1/8"):
    """note length in seconds: beat(108, '1/8.') dotted, '1/8t' triplet, '1/4', '1/16', or a number of beats."""
    if not isinstance(div, str): return 60.0 / bpm * float(div)
    m = 1.5 if div.endswith(".") else (2 / 3 if div.endswith("t") else 1.0); d = div.rstrip(".t").split("/")
    return 60.0 / bpm * 4 * float(d[0]) / float(d[1]) * m

@njit(cache=True)
def _sosrun(x, sos, rev):
    n, c = x.shape; m = sos.shape[0]; y = np.empty_like(x)
    for ch in range(c):
        z0 = np.zeros(m); z1 = np.zeros(m)
        for i in range(n):
            j = n - 1 - i if rev else i
            v = float(x[j, ch]) + 1e-18
            for s in range(m):
                o = sos[s, 0] * v + z0[s]
                z0[s] = sos[s, 1] * v - sos[s, 4] * o + z1[s]
                z1[s] = sos[s, 2] * v - sos[s, 5] * o
                v = o
            y[j, ch] = v
    return y

@njit(cache=True)
def _svf(x, fc, damp, mode, stages):
    """time-varying TPT state-variable filter. damp = 1/Q per sample of the LAST stage. mode 0 lp, 1 hp, 2 bp (unity peak)."""
    n, c = x.shape; y = np.empty_like(x); s1 = np.zeros((stages, c)); s2 = np.zeros((stages, c)); B = 8
    f = min(max(float(fc[0]), 8.0), 0.49 * 48000.0) if n else 100.0
    g = math.tan(math.pi * f / 48000.0); dg = 0.0
    for i in range(n):
        if i % B == 0:
            f = min(max(float(fc[min(i + B, n - 1)]), 8.0), 0.49 * 48000.0)
            dg = (math.tan(math.pi * f / 48000.0) - g) / B
        g += dg
        for ch in range(c):
            v = float(x[i, ch]) + 1e-18
            for s in range(stages):
                k = float(damp[i]) if s == stages - 1 else 1.8478
                a1 = 1.0 / (1.0 + g * (g + k)); v3 = v - s2[s, ch]
                b = a1 * (s1[s, ch] + g * v3); l = s2[s, ch] + g * b
                s1[s, ch] = 2 * b - s1[s, ch]; s2[s, ch] = 2 * l - s2[s, ch]
                if mode == 0: v = l
                elif mode == 1: v = v - k * b - l
                else: v = k * b
            y[i, ch] = v
    return y

@njit(cache=True)
def _dyn(det, thr, ratio, knee, att, rel, auto, rms, up, limit, floor):
    """level detector + static curve + attack/release smoothing, all in dB. Returns gain in dB (float32)."""
    n = det.shape[0]; g = np.empty(n, np.float32); sl = 1.0 - 1.0 / ratio
    ca = math.exp(-1.0 / max(att * 48000.0, 1.0)); cr = math.exp(-1.0 / max(rel * 48000.0, 1.0))
    cs_a = math.exp(-1.0 / (0.18 * 48000.0)); cs_r = math.exp(-1.0 / (max(rel * 5.0, 0.4) * 48000.0))
    cm = math.exp(-1.0 / max(rms * 48000.0, 1.0)); e = 0.0; f = 0.0; s = 0.0
    for i in range(n):
        v = float(det[i]); e = cm * e + (1.0 - cm) * v * v
        L = 10.0 * math.log10(e + 1e-14)
        if not up:
            o = L - thr
            if o <= -knee * 0.5: t = 0.0
            elif o < knee * 0.5: t = -sl * (o + knee * 0.5) ** 2 / (2.0 * knee + 1e-9)
            else: t = -sl * o
            t = max(t, -limit)
            f = ca * f + (1 - ca) * t if t < f else cr * f + (1 - cr) * t
            if auto:
                s = cs_a * s + (1 - cs_a) * t if t < s else cs_r * s + (1 - cs_r) * t
                g[i] = min(f, 0.8 * s)
            else: g[i] = f
        else:
            o = thr - L
            if o <= -knee * 0.5: t = 0.0
            elif o < knee * 0.5: t = sl * (o + knee * 0.5) ** 2 / (2.0 * knee + 1e-9)
            else: t = sl * o
            t = min(t, limit)
            if L < floor: t *= max(0.0, 1.0 - (floor - L) / 15.0)
            f = ca * f + (1 - ca) * t if t < f else cr * f + (1 - cr) * t
            g[i] = f
    return g

@njit(cache=True)
def _follow(d, att, rel):
    """peak follower on |d| (linear)."""
    n = d.shape[0]; o = np.empty(n, np.float32); e = 0.0
    ca = math.exp(-1.0 / max(att * 48000.0, 1.0)); cr = math.exp(-1.0 / max(rel * 48000.0, 1.0))
    for i in range(n):
        v = abs(float(d[i])) + 1e-9; c = ca if v > e else cr
        e = c * e + (1 - c) * v; o[i] = e
    return o

@njit(cache=True)
def _herm(b, p, n):
    i = int(math.floor(p)); f = p - i
    if i < 1 or i + 2 >= n: return 0.0
    a = float(b[i - 1]); c = float(b[i]); d = float(b[i + 1]); e = float(b[i + 2])
    c1 = 0.5 * (d - a); c2 = a - 2.5 * c + 2 * d - 0.5 * e; c3 = 0.5 * (e - a) + 1.5 * (c - d)
    return ((c3 * f + c2) * f + c1) * f + c

@njit(cache=True)
def _moddelay(x, d, fb):
    """x (n,c), d delay in samples (n,c); feedback soft-limited. Returns wet only."""
    n, c = x.shape; y = np.empty_like(x)
    for ch in range(c):
        b = np.zeros(n + 4, np.float32)
        for i in range(n):
            w = _herm(b, i + 1 - max(float(d[i, ch]), 2.0), i + 3) if i > 3 else 0.0
            b[i + 1] = x[i, ch] + (math.tanh(fb * w) if fb != 0.0 else 0.0); y[i, ch] = w
    return y

@njit(cache=True)
def _fbdelay(x, dl, dr, fb, cross, lpf, hpf, drive):
    """stereo delay, filter + tanh inside the loop. Returns wet only."""
    n = x.shape[0]; y = np.empty_like(x); N = n + 8
    bl = np.zeros(N, np.float32); br = np.zeros(N, np.float32)
    a = 1.0 - math.exp(-2 * math.pi * lpf / 48000.0); h = 1.0 - math.exp(-2 * math.pi * hpf / 48000.0)
    l1 = 0.0; l2 = 0.0; r1 = 0.0; r2 = 0.0; hl = 0.0; hr = 0.0; dv = 10.0 ** (drive / 20.0)
    for i in range(n):
        vl = _herm(bl, i + 1 - max(float(dl[i]), 4.0), i + 3) if i > 3 else 0.0
        vr = _herm(br, i + 1 - max(float(dr[i]), 4.0), i + 3) if i > 3 else 0.0
        l1 += a * (vl - l1) + 1e-20; l2 += a * (l1 - l2); hl += h * (l2 - hl); vl = l2 - hl
        r1 += a * (vr - r1) + 1e-20; r2 += a * (r1 - r2); hr += h * (r2 - hr); vr = r2 - hr
        vl = math.tanh(vl * dv) / dv; vr = math.tanh(vr * dv) / dv
        y[i, 0] = vl; y[i, 1] = vr; g = float(fb[i])
        bl[i + 1] = x[i, 0] + g * ((1 - cross) * vl + cross * vr)
        br[i + 1] = x[i, 1] + g * ((1 - cross) * vr + cross * vl)
    return y

@njit(cache=True)
def _phase(x, fc, stages, fb):
    n, c = x.shape; y = np.empty_like(x)
    for ch in range(c):
        z = np.zeros(stages); last = 0.0
        for i in range(n):
            t = math.tan(math.pi * min(float(fc[i, ch]), 20000.0) / 48000.0); a = (t - 1.0) / (t + 1.0)
            v = float(x[i, ch]) + math.tanh(fb * last) + 1e-18
            for s in range(stages):
                o = a * v + z[s]; z[s] = v - a * o; v = o
            last = v; y[i, ch] = v
    return y

@njit(cache=True)
def _gdb(x, g):
    n, c = x.shape; y = np.empty_like(x)
    for i in range(n):
        m = math.exp(0.1151292546 * float(g[i]))
        for ch in range(c): y[i, ch] = x[i, ch] * m
    return y

# ---- loudness (BS.1770-4) and true peak: shared with kw.mix
_KW = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1.0, -1.69065929318241, 0.73248077421585],
                [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621]])
def kblocks(x, hop=0.1):
    """K-weighted mean-square per 100 ms, summed over L and R."""
    y = _sosrun(_in(x), _KW, False); h = int(hop * SR); m = max(1, len(y) // h)
    if len(y) < h: y = np.concatenate([y, np.zeros((h - len(y), 2), F32)])
    return np.array([float(np.square(y[i * h:(i + 1) * h], dtype=np.float64).sum()) / h for i in range(m)])
def _lufs_blocks(b):
    if len(b) < 4: return -0.691 + 10 * np.log10(b.mean() + 1e-15)
    c = np.convolve(b, np.ones(4) / 4, "valid"); l = -0.691 + 10 * np.log10(c + 1e-15); s = c[l > -70]
    if not len(s): return -120.0
    s2 = s[(-0.691 + 10 * np.log10(s)) > -0.691 + 10 * np.log10(s.mean()) - 10]
    return float(-0.691 + 10 * np.log10(s2.mean()))
def lufs(x):
    """integrated loudness (LUFS). Clips under 1.5 s use their loudest 400 ms minus 1 dB so a grunt is levelled like a line."""
    b = kblocks(x)
    if len(b) < 15:
        c = np.convolve(b, np.ones(4) / 4, "valid") if len(b) >= 4 else np.array([b.mean()])
        return float(-0.691 + 10 * np.log10(c.max() + 1e-15) - 1.0)
    return _lufs_blocks(b)
def _tpfir():
    t = np.zeros((8, 16))
    for ph in range(8):
        for i in range(16):
            d = i - 7 - ph / 8.0; t[ph, i] = np.sinc(d) * np.i0(6.0 * math.sqrt(max(0.0, 1 - (d / 8.0) ** 2))) / np.i0(6.0)
        t[ph] /= t[ph].sum()
    return t.astype(F32)
_TPF = _tpfir()
@njit(cache=True, fastmath=True)
def _tpk(x, t, thr):
    """per-sample true-peak magnitude: max over channels and 8 points per sample; only refined near samples above thr."""
    n, c = x.shape; o = np.zeros(n, np.float32)
    for ch in range(c):
        b = np.zeros(n + 16, np.float32)
        for i in range(n): b[i + 7] = x[i, ch]
        for i in range(n):
            m = abs(b[i + 7])
            if max(max(m, abs(b[i + 8])), max(abs(b[i + 6]), abs(b[i + 9]))) > thr:
                for p in range(1, 8):
                    s = np.float32(0.0)
                    for j in range(16): s += b[i + j] * t[p, j]
                    m = max(m, abs(s))
            if m > o[i]: o[i] = m
    return o
def truepeak(x):
    """dBTP of the whole array (8x interpolation: reads the same as or a little above a 4x BS.1770 meter)."""
    x = _in(x); return float(20 * np.log10(_tpk(x, _TPF, .6 * float(np.abs(x).max())).max() + 1e-12)) if len(x) else -200.0
def level(x, target=-20.0):
    """scale x to an integrated loudness."""
    x = _in(x); l = lufs(x); return x if l < -90 else x * F32(10 ** ((target - l) / 20))

def _tailpad(x, s):
    return np.concatenate([x, np.zeros((max(0, K.n_(s)), 2), F32)]) if s > 0 else x
def _trim(y, nmin, floor=-66.0):
    """drop the silent end after nmin (floor relative to the peak), 30 ms fade."""
    a = np.abs(y).max(1); th = a.max() * 10 ** (floor / 20) if len(a) else 0
    k = np.nonzero(a > th)[0]; e = max(nmin, (k[-1] + int(.03 * SR)) if len(k) else 0); y = y[:min(e, len(y))].copy()
    return K.fade(y, 0, .03 if len(y) > nmin else .01)

# =====================================================================================================================
# EQ and filters
# =====================================================================================================================
def _rbj(kind, f, g=0.0, q=0.707):
    f = min(float(f), SR * .49); w = 2 * math.pi * f / SR; c, s = math.cos(w), math.sin(w); A = 10 ** (g / 40); al = s / (2 * q)
    if kind == "pk": b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == "ls":
        r = 2 * math.sqrt(A) * al; b = [A * ((A + 1) - (A - 1) * c + r), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - r)]
        a = [(A + 1) + (A - 1) * c + r, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - r]
    elif kind == "hs":
        r = 2 * math.sqrt(A) * al; b = [A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)]
        a = [(A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r]
    elif kind == "notch": b = [1, -2 * c, 1]; a = [1 + al, -2 * c, 1 - al]
    elif kind == "bp1": b = [al, 0, -al]; a = [1 + al, -2 * c, 1 - al]
    else: raise ValueError(kind)
    return np.array([b + a], float) / a[0]
def _design(bands):
    out = []
    for b in bands:
        k = b[0]
        if k in ("hp", "lp"):
            sl = b[2] if len(b) > 2 else 12; o = max(1, int(round(sl / 6)))
            out.append(sg.butter(o, min(b[1], SR * .49), "high" if k == "hp" else "low", fs=SR, output="sos"))
        elif k == "bp": sl = b[3] if len(b) > 3 else 24; o = max(1, int(round(sl / 6))); out += [sg.butter(o, b[1], "high", fs=SR, output="sos"), sg.butter(o, min(b[2], SR * .49), "low", fs=SR, output="sos")]
        elif k == "notch": out.append(_rbj("notch", b[1], 0, b[2] if len(b) > 2 else 8))
        else: out.append(_rbj(k, b[1], b[2], b[3] if len(b) > 3 else (1.0 if k == "pk" else .707)))
    return np.ascontiguousarray(np.vstack(out))
def eq(x, *bands, zero_phase=False):
    x = _in(x)
    if not bands: return x
    s = _design(bands)
    if zero_phase: return _sosrun(_sosrun(x, s, False), s, True)       # note: applies every gain twice
    return _sosrun(x, s, False)
def tilt(x, db=2.0, pivot=900.0): return eq(x, ("ls", pivot * .55, -db, .45), ("hs", pivot * 1.8, db, .45))
def split(x, *xo):
    """zero-phase 24 dB/oct bands that sum back to x exactly."""
    x = _in(x); out = []; rest = x
    for f in xo:
        s = sg.butter(2, f, "low", fs=SR, output="sos"); lo = _sosrun(_sosrun(rest, s, False), s, True); out.append(lo); rest = rest - lo
    return out + [rest]
def filt(x, kind="lp", fc=1000.0, reso=0.0, slope=24, drive=0.0):
    x = _in(x); n = len(x); f = curve(fc, n, log=True); r = curve(reso, n)
    if drive > 0: x = saturate(x, "tube", drive)
    damp = np.exp(np.log(.7654 if slope >= 24 else 1.4142) * (1 - r) + np.log(.09) * r).astype(F32)
    return _svf(x, f, damp, {"lp": 0, "hp": 1, "bp": 2}[kind], 2 if slope >= 24 else 1)
def _bandpart(x, lo, hi):
    """gentle (6 dB/oct) unity-peak band for x + (g-1)*band(x) dynamics: transparent when g = 1."""
    lo = max(lo, 15.0); hi = min(hi, 21000.0); s = [sg.butter(1, lo, "high", fs=SR, output="sos"), sg.butter(1, hi, "low", fs=SR, output="sos")]
    y = _sosrun(x, np.ascontiguousarray(np.vstack(s)), False); f0 = math.sqrt(lo * hi)
    g = 1 / math.sqrt((1 + (lo / f0) ** 2) * (1 + (f0 / hi) ** 2)); return y * F32(1 / g)
def _actdb(x):
    """RMS level of the loud 40 % of 50 ms blocks, dBFS (a level that ignores the gaps)."""
    m = np.square(np.abs(_in(x)).max(1).astype(float)); h = 2400
    if len(m) < h: return 10 * math.log10(m.mean() + 1e-14) if len(m) else -140.0
    b = m[:len(m) // h * h].reshape(-1, h).mean(1); b = b[b > b.max() * 1e-6] if b.max() > 0 else b
    return 10 * math.log10(np.sort(b)[-max(1, int(len(b) * .4)):].mean() + 1e-14)
def dyneq(x, f=3000.0, thresh=3.0, ratio=3.0, q=1.2, max_db=8.0, attack=.004, release=.08, key=None, up=False):
    x = _in(x); bp = _sosrun(x, _rbj("bp1", f, 0, q), False); d = bp if key is None else _sosrun(_in(key), _rbj("bp1", f, 0, q), False)
    ref = _actdb(d); g = _dyn(np.abs(d).max(1), ref + thresh, float(ratio), 6.0, attack, release, False, .003, bool(up), float(max_db), ref - 30.0)
    return x + bp * (np.exp(g * F32(.1151292546)) - 1)[:, None]
def deess(x, amount=.6): return dyneq(x, 7200, 1.0, 1 + 5 * amount, .9, 10 * amount, .0015, .05)

# =====================================================================================================================
# dynamics
# =====================================================================================================================
def _det(x, key, sc_hp):
    d = _in(x if key is None else key)
    if sc_hp: d = eq(d, ("hp", sc_hp, 12))
    d = np.abs(d).max(1); return d
def _fitk(d, n): return d[:n] if len(d) >= n else np.concatenate([d, np.zeros(n - len(d), F32)])
def comp(x, thresh=-18.0, ratio=3.0, attack=.01, release=.12, knee=6.0, makeup=0.0, mix=1.0, key=None, sc_hp=None, auto=True, rel=False, max_gr=30.0, gr=False):
    x = _in(x); th = thresh + (_actdb(x if key is None else key) if rel else 0)
    g = _dyn(_fitk(_det(x, key, sc_hp), len(x)), float(th), float(ratio), float(knee), float(attack), float(release), bool(auto), .002, False, float(max_gr), -90.0)
    y = _gdb(x, g + F32(makeup)); y = y if mix >= 1 else y * F32(mix) + x * F32(1 - mix)
    return (y, g) if gr else y
def upcomp(x, thresh=-28.0, ratio=2.0, max_up=12.0, attack=.004, release=.08, floor=-60.0, mix=1.0, rel=False):
    x = _in(x); a = _actdb(x) if rel else 0
    g = _dyn(_det(x, None, None), float(thresh + a), float(ratio), 8.0, float(attack), float(release), False, .004, True, float(max_up), float(floor + a))
    y = _gdb(x, g); return y if mix >= 1 else y * F32(mix) + x * F32(1 - mix)
def multiband(x, xover=(120, 2500), thresh=(0, 0, 0), ratio=(2, 2, 2), attack=(.03, .012, .004), release=(.18, .12, .08), gain=(0, 0, 0), max_gr=12.0, up=(0, 0, 0), rel=True):
    y = None
    for i, b in enumerate(split(x, *xover)):
        th = thresh[i] + (_actdb(b) if rel else 0); d = np.abs(b).max(1)
        g = _dyn(d, float(th), float(ratio[i]), 8.0, float(attack[i]), float(release[i]), True, .004, False, float(max_gr), -90.0)
        if up[i] > 0: g = g + _dyn(d, float(th - 8), 2.5, 10.0, float(attack[i]), float(release[i]), False, .006, True, float(up[i]), float(th - 45))
        b = _gdb(b, g + F32(gain[i])); y = b if y is None else y + b
    return y
def ott(x, amount=.5, time=1.0, tone=(0, 0, 0)):
    x = _in(x); l0 = _actdb(x)
    if l0 < -100 or amount <= 0: return x
    n = x * F32(10 ** ((-16 - l0) / 20)); t = time
    w = multiband(n, (100, 2500), (-3, -4, -3), (12, 12, 12), (.02 * t, .012 * t, .006 * t), (.14 * t, .12 * t, .09 * t), tone, 24.0, (14, 14, 12))
    w = w * F32(10 ** ((l0 - _actdb(w)) / 20)); y = x * F32(1 - amount) + w * F32(amount)
    return y * F32(10 ** ((l0 - _actdb(y)) / 20))
def transient(x, attack=4.0, sustain=0.0, speed=1.0, lo=None):
    x = _in(x)
    if lo: a, b = split(x, lo); return a + transient(b, attack, sustain, speed)
    d = np.abs(x).max(1); f1 = _follow(d, .0004, .03 * speed); f2 = _follow(d, .018 * speed, .03 * speed)
    s1 = _follow(d, .001, .012 * speed); s2 = _follow(d, .001, .22 * speed)
    at = np.clip(20 * np.log10((f1 + 1e-5) / (f2 + 1e-5)) / 9, 0, 1.2); su = np.clip(20 * np.log10((s2 + 1e-5) / (s1 + 1e-5)) / 12, 0, 1.2)
    g = uniform_filter1d((attack * at + sustain * su).astype(F32), 24); return _gdb(x, g)

# =====================================================================================================================
# saturation
# =====================================================================================================================
_KIND = {"tube": 0, "tape": 1, "clip": 2, "fold": 3, "foldback": 4, "soft": 5}
@njit(cache=True)
def _nl(v, kind, d, b):
    """waveshapers with unity slope at zero; d = drive (linear)."""
    if kind == 0: t = math.tanh(b); return (math.tanh(v * d + b) - t) / ((1 - t * t) * d)
    if kind == 1: u = v * d; return v / (1 + abs(u) ** 2.2) ** (1 / 2.2)
    if kind == 2: u = v * d; q = u * u; q = q * q * q; return v / (1 + q) ** (1 / 6.0)
    if kind == 3: return math.sin(v * d * math.pi / 2) / (d * math.pi / 2)
    if kind == 4: u = v * d - 1; u = u - 4 * math.floor(u / 4); return (abs(u - 2) - 1) / d
    a = abs(v) * d                                                             # 5: linear to b of the ceiling 1/d, then bends, never passes it
    if a <= b: return v
    o = (a - b) / (1 - b); w = (b + (1 - b) * o / math.sqrt(1 + o * o)) / d; return w if v > 0 else -w
def _osfir(os, T=24):
    k = (np.arange(T * os) - T * os / 2) / os; h = np.sinc(k) * np.i0(8.0 * np.sqrt(np.maximum(0, 1 - (2 * k / T) ** 2))) / np.i0(8.0); return (h / h.sum() * os).astype(F32)
@njit(cache=True, fastmath=True, nogil=True)
def _osshape(x, kind, d, b, os, h, T, thr):
    """one channel: y = x + down(shape(up(x)) - up(x)). Oversampled, linear phase, no latency; blocks that stay under thr pass untouched."""
    n = x.shape[0]; y = x.copy(); B = 1024; H = T // 2; g = np.empty((os, T), np.float32)
    for p in range(os):
        for j in range(T): g[p, j] = h[(T - 1 - j) * os + p]
    z = np.zeros(n + 4 * T + B, np.float32); z[2 * T:2 * T + n] = x; u = np.zeros((B + 2 * T) * os, np.float32)
    for a in range(0, n, B):
        pk = np.float32(0.0)
        for i in range(a, a + B + 4 * T): pk = max(pk, abs(z[i]))
        if pk <= thr: continue
        for i in range(B + 2 * T):                                             # u[os*i] sits on x[a - T + i]
            q = a + T + i - H + 1
            for p in range(os):
                s = np.float32(0.0)
                for j in range(T): s += z[q + j] * g[p, j]
                u[i * os + p] = _nl(float(s), kind, d, b) - s
        for i in range(min(B, n - a)):
            s = np.float32(0.0); o = (i + T) * os - H * os
            for k in range(T * os): s += u[o + k] * h[k]
            y[a + i] += s / os
    return y
def _osrun(x, kind, d=1.0, b=0.0, os=4, thr=0.0):
    from concurrent.futures import ThreadPoolExecutor
    x = _in(x); h = _osfir(os); f = lambda c: _osshape(np.ascontiguousarray(x[:, c]), _KIND[kind], float(d), float(b), os, h, 24, float(thr))
    if np.array_equal(x[:, 0], x[:, 1]): return np.repeat(f(0)[:, None], 2, 1)
    with ThreadPoolExecutor(2) as ex: return np.stack(list(ex.map(f, (0, 1))), 1)
def saturate(x, kind="tube", drive=6.0, mix=1.0, bias=.25, match=True, os=None, lo=None):
    x = _in(x)
    if lo: a, b = split(x, lo); return a + saturate(b, kind, drive, mix, bias, match, os)
    d = F32(10 ** (drive / 20)); osf = os or 8; v = x
    if kind == "tape": v = eq(x, ("hs", 4500, 5, .6))
    w = _osrun(v, kind, d, bias, osf)
    if kind == "tape": w = eq(w, ("hs", 4500, -5.5, .6), ("pk", 62, 1.2, .8), ("lp", 19000, 6))
    if kind == "tube": w = eq(w, ("hp", 8, 6))
    if match:
        a, b = float(np.sqrt(np.square(x, dtype=np.float64).mean())), float(np.sqrt(np.square(w, dtype=np.float64).mean())); w = w * F32(a / b if b > 1e-9 else 1)
    return w if mix >= 1 else w * F32(mix) + x * F32(1 - mix)
def crush(x, bits=8.0, rate=12000.0, mix=1.0):
    x = _in(x); n = len(x); b = curve(bits, n); r = np.minimum(curve(rate, n, log=True), SR); ph = np.floor(np.cumsum(r.astype(np.float64) / SR))
    idx = np.searchsorted(ph, ph, "left"); h = x[np.clip(idx, 0, n - 1)]; q = np.power(2.0, b[:, None] - 1).astype(F32)
    w = (np.floor(h * q) + F32(.5)) / q; w[np.abs(h).max(1) < 1e-5] = 0
    return w * F32(mix) + x * F32(1 - mix)

# =====================================================================================================================
# modulation and stereo
# =====================================================================================================================
def _lfo(rate, n, shape="sine", phase=0.0):
    ph = (np.cumsum(curve(rate, n).astype(np.float64)) / SR + phase) % 1.0
    if shape == "sine": return np.sin(2 * np.pi * ph).astype(F32)
    if shape == "tri": return (1 - 4 * np.abs((ph + .25) % 1 - .5)).astype(F32)
    if shape == "saw": o = 1 - 2 * ph
    elif shape == "square": o = np.where(ph < .5, 1.0, -1.0)
    else: raise ValueError(shape)
    return uniform_filter1d(o, 240, mode="nearest").astype(F32)
def chorus(x, rate=.55, depth=2.2, base=11.0, voices=3, mix=.45, lowcut=160.0, seed=0):
    x = _in(x); lo, hi = split(x, lowcut); n = len(x); wet = np.zeros_like(x); rng = np.random.default_rng(seed + 7); ms = SR / 1000
    for v in range(voices):
        ph = v / voices; r = rate * (1 + .23 * v); b = base * (1 + .31 * v) * ms; d = np.empty((n, 2), F32)
        for c in range(2): d[:, c] = b + depth * ms * (.8 * _lfo(r, n, "sine", ph + .25 * c + rng.uniform(0, .1)) + .2 * _lfo(r * 2.7, n, "sine", rng.uniform()))
        w = _moddelay(hi, d, 0.0); p = (v / (voices - 1) * 2 - 1) if voices > 1 else 0
        wet[:, 0] += w[:, 0] * F32(math.sqrt((1 - .8 * p) / 2 * 2)); wet[:, 1] += w[:, 1] * F32(math.sqrt((1 + .8 * p) / 2 * 2))
    return lo + hi * F32(math.sqrt(1 - mix * .6)) + wet * F32(mix / math.sqrt(voices) * 1.1)
def flanger(x, rate=.18, depth=2.4, base=.4, fb=.5, mix=.5, stereo=.15, path=None):
    x = _in(x); n = len(x); d = np.empty((n, 2), F32); ms = SR / 1000
    for c in range(2):
        u = (.5 + .5 * _lfo(rate, n, "sine", stereo * c)) if path is None else curve(path, n, smooth=.01)
        d[:, c] = (base + depth * u ** 2) * ms
    w = _moddelay(x, d, float(fb)); return x * F32(1 - mix * .5) + w * F32(mix * .9)
def phaser(x, rate=.25, stages=6, lo=280.0, hi=2600.0, fb=.45, mix=.5, stereo=.2, path=None):
    x = _in(x); n = len(x); f = np.empty((n, 2), F32)
    for c in range(2):
        u = (.5 + .5 * _lfo(rate, n, "sine", stereo * c)) if path is None else curve(path, n, smooth=.01)
        f[:, c] = lo * np.exp(np.log(hi / lo) * u)
    return x * F32(1 - mix) + _phase(x, f, int(stages), float(fb)) * F32(mix)
def pan(x, path=0.0):
    x = _in(x); p = np.clip(curve(path, len(x), smooth=.003), -1, 1); a = (p + 1) * F32(np.pi / 4)
    return np.stack([x[:, 0] * np.cos(a), x[:, 1] * np.sin(a)], 1) * F32(math.sqrt(2))
def autopan(x, rate=.5, depth=.7, shape="sine", phase=0.0): return pan(x, _lfo(rate, len(x), shape, phase) * F32(depth))
def tremolo(x, rate=5.0, depth=.5, shape="sine", stereo=0.0):
    x = _in(x); n = len(x); g = [1 - depth * (.5 - .5 * _lfo(rate, n, shape, stereo * c)) for c in range(2)]; return x * np.stack(g, 1).astype(F32)
def _decor(m, seed=0):
    """decorrelated copy of a mono signal: 24 ms velvet-noise convolution, flat-ish, no combing against the original."""
    rng = np.random.default_rng(seed + 31); L = int(.024 * SR); h = np.zeros(L, F32); k = 28; g = L / k
    for i in range(k): h[min(L - 1, int(i * g + rng.uniform(0, g)))] = rng.choice([-1, 1]) * math.exp(-3.2 * i / k)
    h /= np.sqrt((h ** 2).sum()); return sg.oaconvolve(m, h).astype(F32)[:len(m)]
def width(x, amount=1.3, lowcut=180.0, seed=0):
    x = _in(x); n = len(x); a = curve(amount, n, smooth=.003); m = (x[:, 0] + x[:, 1]) * F32(.5); s = (x[:, 0] - x[:, 1]) * F32(.5)
    if a.max() > 1.0 + 1e-6:
        es, em = float(np.square(s, dtype=float).mean()), float(np.square(m, dtype=float).mean())
        need = max(0.0, 1 - math.sqrt(es / (em + 1e-12)) / .25); S = np.stack([s, _decor(m, seed) * F32(.55 * need) if need > 0 else np.zeros(n, F32)], 1)
        S = S - split(S, lowcut)[0]; ov = np.maximum(a - 1, 0); s2 = s * np.minimum(a, 1) + S[:, 0] * ov + S[:, 1] * ov
    else: s2 = s * a
    return np.stack([m + s2, m - s2], 1)
def haas(x, ms=14.0, side=1, level=.7, safe=True, lowcut=200.0):
    x = _in(x); d = K.n_(ms / 1000); m = x.mean(1); h = np.concatenate([np.zeros(d, F32), m[:len(m) - d]]) if d < len(m) else np.zeros_like(m)
    h = eq(h, ("hp", lowcut, 12))[:, 0] * F32(level); y = x.copy(); r = 1 if side > 0 else 0
    if safe: y[:, r] += h; y[:, 1 - r] -= h; return y * F32(1 / math.sqrt(1 + level ** 2))
    y[:, r] = h / F32(level) * F32(level); return y

# =====================================================================================================================
# delay
# =====================================================================================================================
def _dl(time, n):
    if isinstance(time, tuple) and len(time) == 2 and np.isscalar(time[0]): return curve(time[0], n) * SR, curve(time[1], n) * SR
    t = curve(time, n, smooth=.02 if not np.isscalar(time) else 0) * SR; return t, t.copy()
def delay(x, time=.375, fb=.45, mix=.3, pingpong=False, lp=4800.0, hp=180.0, drive=0.0, wow=0.0, duck_db=0.0, send=1.0, tail="auto", wet_only=False, seed=0):
    x = _in(x); fbm = float(np.max(fb if np.isscalar(fb) else curve(fb, len(x)))); tm = float(np.max(curve(time, len(x)))) if not isinstance(time, tuple) else max(time)
    if tail == "auto": tail = min(12.0, tm * (1 + (math.log(1e-3) / math.log(min(max(fbm, .05), .93)))))
    s = _tailpad(x * curve(send, len(x), smooth=.004)[:, None] if not (np.isscalar(send) and send == 1) else x, tail); n = len(s); a, b = _dl(time, n)
    if wow > 0:
        w = wow * SR * .001; a = a + w * (_lfo(.7, n) + .35 * _lfo(4.3, n)); b = b + w * (_lfo(.7, n, "sine", .2) + .35 * _lfo(4.9, n))
    if pingpong: s = np.stack([s.mean(1), np.zeros(n, F32)], 1) * F32(1.2)
    w = _fbdelay(np.ascontiguousarray(s, F32), a.astype(F32), b.astype(F32), curve(fb, n), 1.0 if pingpong else 0.0, float(lp), float(max(hp, 5)), float(max(drive, -40)))
    if duck_db > 0: w = duck(w, x, duck_db, .01, .25)
    w = w * F32(mix)
    if not wet_only: w[:len(x)] += x
    return _trim(w, len(x)) if tail > 0 else K.fade(w, 0, .01)
def throws(x, times, time=.375, fb=.62, level=.6, pingpong=True, lp=3200.0, hp=350.0, drive=4.0, reverb_kind="plate", reverb_wet=.25, tail="auto", wet_only=False):
    x = _in(x); g = np.zeros(len(x), F32)
    for w in times:
        a, b = K.n_(w[0]), min(K.n_(w[1]), len(x)); v = 10 ** ((w[2] if len(w) > 2 else 0) / 20)
        if b > a: e = np.ones(b - a, F32) * F32(v); g[a:b] = np.maximum(g[a:b], K.fade(e, .008, .02))
    w = delay(x * g[:, None], time, fb, level, pingpong, lp, hp, drive, .15, 0, 1.0, tail, True)
    if reverb_wet > 0: w = reverb(w, reverb_kind, reverb_wet, tail=1.5 if tail == "auto" else 0)
    if wet_only: return w
    w = w.copy(); w[:len(x)] += x; return w
def dub(x, time=.375, fb=.72, mix=.5, send=1.0, tail="auto", wet_only=False):
    x = _in(x); s = reverb(x * curve(send, len(x), smooth=.004)[:, None], "spring", .35, tail=.6)
    w = delay(s, time, fb, mix, False, 2600.0, 260.0, 7.0, .35, 0.0, 1.0, tail, True)
    if not wet_only: w[:len(x)] += x
    return w

# =====================================================================================================================
# rooms: image-source early reflections + physically levelled diffuse tail, per octave band
# =====================================================================================================================
_FB = 125.0 * 2 ** (np.arange(15) / 2); _C = 343.0                                    # half-octave bands 125 Hz .. 16 kHz
def _hb(v, last=.62):
    """per-octave values 125..8k -> 15 half-octave values (log interpolation, 16 kHz extrapolated)."""
    v = np.array(v, float); return np.exp(np.interp(np.arange(15) / 2, np.arange(8), np.log(np.append(v, v[-1] * last))))
_SINC = np.stack([np.sinc(np.arange(16) - 7 - ph / 64) * np.kaiser(17, 5)[:16] for ph in range(65)]).astype(np.float64)
#        size (m)              rt60 per band 125..8k                          scatter flutter axis & gain  distance  early window
_ROOMS = {
 "kitchen":       ((3.5, 2.7, 2.45), (.42, .48, .52, .50, .44, .36, .26), .13, (1, .35), 1.1, .10),
 "bathroom_tile": ((3.15, 1.75, 2.4), (1.05, 1.40, 1.60, 1.64, 1.55, 1.25, .80), .05, (0, 1.0), .8, .12),
 "hall":          ((33., 21., 13.5), (2.9, 2.65, 2.45, 2.25, 1.9, 1.4, .8), .10, (0, 0.), 7.0, .24),
 "room":          ((6.4, 4.9, 3.1), (.50, .52, .50, .46, .42, .36, .28), .18, (0, 0.), 2.2, .10),
 "stairwell":     ((2.7, 5.4, 15.), (3.1, 3.5, 3.3, 2.9, 2.3, 1.6, .85), .07, (2, .8), 2.2, .22),
 "arena":         ((95., 62., 26.), (4.6, 4.4, 4.0, 3.5, 2.7, 1.7, .8), .12, (0, 0.), 22., .50),
 "inside_fridge": ((.58, .52, 1.32), (.16, .20, .24, .16, .12, .09, .07), .04, (0, .5), .3, .05),
 "under_the_floor": ((4.4, 3.6, 2.6), (.75, .65, .55, .45, .35, .28, .2), .15, (2, .2), 1.8, .10),
 "box":           ((.23, .26, .17), (.02, .022, .024, .024, .02, .016, .012), .03, (0, .3), .09, .02),
}
@njit(cache=True)
def _ism(L, s, r, ear, beta, bf, scat_t, nmax, nflut, faxis, famp, jit, seed, sinc):
    """out[band, n, 2]; ear: unit look vectors of two cardioids at r +- 8.5 cm."""
    nb = beta.shape[0]; out = np.zeros((nb, nflut + 32, 2)); np.random.seed(seed); C = 343.0; R = nmax / 48000.0 * C
    N = np.zeros(3, np.int64)
    for a in range(3): N[a] = int(math.ceil(R / (2 * L[a]))) + 1
    fN = int(math.ceil(nflut / 48000.0 * C / (2 * L[faxis]))) + 1
    for pas in range(2):
        nx = N.copy()
        if pas == 1:
            nx[:] = 0; nx[faxis] = fN
            if famp <= 0: break
        for ix in range(-nx[0], nx[0] + 1):
            for iy in range(-nx[1], nx[1] + 1):
                for iz in range(-nx[2], nx[2] + 1):
                    for q in range(8):
                        px = q & 1; py = (q >> 1) & 1; pz = (q >> 2) & 1
                        if pas == 1 and ((faxis != 0 and px) or (faxis != 1 and py) or (faxis != 2 and pz)): continue
                        o0 = abs(ix - px) + abs(ix); o1 = abs(iy - py) + abs(iy); o2 = abs(iz - pz) + abs(iz); order = o0 + o1 + o2
                        if order == 0: continue
                        X = (1 - 2 * px) * s[0] + 2 * ix * L[0]; Y = (1 - 2 * py) * s[1] + 2 * iy * L[1]; Z = (1 - 2 * pz) * s[2] + 2 * iz * L[2]
                        j = 1.0 + (np.random.random() - .5) * jit * min(order, 6) / 6.0 if pas == 0 else 1.0
                        for e in range(2):
                            dx = X - (r[0] + ear[e, 3]); dy = Y - (r[1] + ear[e, 4]); dz = Z - r[2]
                            d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-6
                            t = d * j / C * 48000.0
                            lim = nmax if pas == 0 else nflut
                            if t >= lim or (pas == 1 and t < nmax * .12): continue
                            dirg = .5 + .5 * (dx * ear[e, 0] + dy * ear[e, 1] + dz * ear[e, 2]) / d; dirg = max(dirg, .12)
                            sp = math.exp(-t / 48000.0 / scat_t * .5) if pas == 0 else famp * min(1.0, (t - nmax * .12) / (nmax * .3))
                            i0 = int(t); fr = int((t - i0) * 64 + .5)
                            for b in range(nb):
                                am = sp * dirg / d * beta[b] ** order if pas == 0 else sp * math.exp(-t / 48000.0 * bf[b])
                                for u in range(16):
                                    m = i0 + u - 7
                                    if m >= 0: out[b, m, e] += am * sinc[fr, u]
    return out
def _bandsum(B):
    """sum octave bands with zero-phase raised-cosine log-frequency filters that add to 1."""
    nb, n, c = B.shape; N = int(2 ** math.ceil(math.log2(n + 2400))); f = np.fft.rfftfreq(N, 1 / SR); lf = np.log2(np.maximum(f, 1) / 125.0) * (nb - 1) / 7; H = np.zeros((N // 2 + 1, c), complex)
    for b in range(nb):
        w = np.clip(1 - np.abs(lf - b), 0, 1); w = np.sin(np.pi / 2 * w) ** 2
        if b == 0: w[lf < 0] = 1
        if b == nb - 1: w[lf > b] = 1
        H += np.fft.rfft(B[b], N, axis=0) * w[:, None]
    return np.fft.irfft(H, N, axis=0)[:n]
def _norm_ir(h):
    """unity power gain for pink noise 100 Hz - 10 kHz, averaged over both channels."""
    N = int(2 ** math.ceil(math.log2(len(h)))); f = np.fft.rfftfreq(N, 1 / SR); P = (np.abs(np.fft.rfft(h, N, axis=0)) ** 2).mean(1)
    m = (f > 100) & (f < 10000); return h / math.sqrt((P[m] / f[m]).sum() / (1 / f[m]).sum())
def _tail_noise(rt, n, V, D, scat_t, rng, corr):
    t = np.arange(n) / SR; B = np.zeros((len(rt), n, 2)); base = math.sqrt(4 * math.pi * _C / V / SR * D)
    on = np.sqrt(1 - np.exp(-t / scat_t))
    for b, r in enumerate(rt):
        c = float(np.interp(b / 2, range(7), corr)); z = rng.standard_normal((n, 3)); e = base * np.exp(-6.9078 * t / r) * on
        B[b, :, 0] = (z[:, 0] * math.sqrt(1 - c) + z[:, 2] * math.sqrt(c)) * e; B[b, :, 1] = (z[:, 1] * math.sqrt(1 - c) + z[:, 2] * math.sqrt(c)) * e
    return B
_IR = {}
def ir(kind="hall", decay=1.0, bright=0.0, flutter=1.0, seed=0):
    key = (kind, round(float(decay), 3), round(float(bright), 3), round(float(flutter), 3), int(seed))
    if key in _IR: return _IR[key]
    rng = np.random.default_rng(1000 + seed)
    if kind in _ROOMS:
        (L, rt, scat, (fa, fg), dist, tw) = _ROOMS[kind]; L = np.array(L, float); rt = _hb(rt) * decay; fg = fg * flutter; V = L.prod(); S = 2 * (L[0] * L[1] + L[1] * L[2] + L[0] * L[2])
        beta = np.sqrt(np.exp(-.161 * V / (S * rt)))
        famp = fg * math.sqrt(4 * math.pi * _C / V / SR / 3) * math.sqrt(2 * L[fa] / _C * SR / 4)      # flutter level relative to the diffuse field
        r = L * np.array([.46, .44, .55]); a = .6; s = r + np.array([math.cos(a) * dist, math.sin(a) * dist * .55, .06 * dist]); s = np.clip(s, L * .06, L * .94)
        d = (s - r)[:2] / np.linalg.norm((s - r)[:2]); lft = np.array([-d[1], d[0]]); ear = np.zeros((2, 5)); an = math.radians(55); sp = min(.085, L.min() * .2)
        for e, sgn in ((0, 1), (1, -1)): v = d * math.cos(an) + sgn * lft * math.sin(an); ear[e] = [v[0], v[1], 0, sgn * lft[0] * sp, sgn * lft[1] * sp]
        mfp = 4 * V / S / _C; scat_t = mfp / max(-math.log(1 - scat), 1e-3); n = K.n_(max(rt.max() * 1.15, .06)); ne = min(K.n_(tw), n)
        E = _ism(L, s, r, ear, beta, 6.9078 / rt, scat_t, ne, n if fg > 0 else ne, fa, famp, .02 if kind != "inside_fridge" else .004, 77 + seed, _SINC)
        B = _tail_noise(rt, max(n, E.shape[1]), V, 1 / 3, scat_t, rng, [.85, .6, .3, .1, .05, 0, 0]); B[:, :E.shape[1]] += E
        d0 = np.linalg.norm(s - r) / _C * SR; h = _bandsum(B); k = max(0, int(d0) - 4); h = h[k:]                # t = 0 is the arrival of the direct sound
        if kind == "inside_fridge":
            t = np.arange(len(h)) / SR; pk = np.abs(h).max()
            for f, q, g in ((148, .11, .5), (296, .16, 1.), (330, .13, .7), (445, .09, .35), (612, .07, .25)):
                for c in range(2): h[:, c] += pk * g * .32 * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-6.9 * t / q)
            t = np.arange(K.n_(.6)) / SR; h = np.concatenate([h, np.zeros((max(0, len(t) - len(h)), 2))])
            for m, q, g, c in ((91, .45, .05, 0), (98, .55, .06, 1), (103, .33, .035, 0), (110, .28, .03, 1), (115.3, .2, .02, 0)):     # bottles, tuned to the hum: G6 D7 G7...
                v = pk * g * np.sin(2 * np.pi * K.hz(m) * t) * np.exp(-6.9 * t / q) * np.minimum(1, t / .0006); h[:len(t), c] += v; h[:len(t), 1 - c] += .45 * v
            h = _sosrun(h.astype(F32), _design([("hp", 70, 12), ("pk", 305, 5, 1.6), ("hs", 5000, -6)]), False)
        if kind == "under_the_floor": h = _sosrun(h.astype(F32), _design([("lp", 260, 12), ("lp", 900, 12), ("pk", 64, 4, 2.5), ("pk", 97, 5, 4), ("pk", 146, 4, 4), ("pk", 420, 5, 3), ("hp", 38, 12)]), False)
        if kind in ("kitchen", "bathroom_tile", "stairwell", "room"): h = _sosrun(h.astype(F32), _design([("hp", 90, 6)]), False)
    elif kind == "plate":
        rt = _hb([2.6, 2.9, 2.7, 2.35, 1.95, 1.5, 1.0], .75) * decay; n = K.n_(rt.max() * 1.1); B = _tail_noise(rt, n, 60., .5, .0015, rng, [.3, .15, .05, 0, 0, 0, 0]); h = _bandsum(B)
        N = int(2 ** math.ceil(math.log2(n + 4800))); f = np.fft.rfftfreq(N, 1 / SR); ph = 2 * np.pi * 2 * .19 * np.sqrt(np.maximum(f, 20))         # bending waves: highs first
        h = np.fft.irfft(np.fft.rfft(h, N, axis=0) * np.exp(-1j * ph)[:, None], N, axis=0)[:n]; h = _sosrun(h.astype(F32), _design([("hp", 140, 12), ("hs", 6000, 2.5), ("pk", 420, -1.5, .8)]), False)
    elif kind == "spring":
        n = K.n_(3.4 * decay); N = int(2 ** math.ceil(math.log2(n + 9600))); f = np.fft.rfftfreq(N, 1 / SR); H = np.zeros((N // 2 + 1, 2), complex); df = f[1]
        for T, fc, r0, gl, gr in ((.0355, 4300., .74, 1., .35), (.0412, 3850., .76, .4, 1.), (.0467, 4650., .71, .75, .7)):
            u = np.minimum(f / fc, .985); tau = T * (1 + .55 * (1 / np.sqrt(1 - u ** 2) - 1) + .35 * u ** 2); ph = 2 * np.pi * np.cumsum(tau) * df
            mag = 1 / (1 + (f / (fc * .93)) ** 24); r = r0 ** (1 / decay) * np.exp(-(f / 5200.) ** 2 * .25); acc = np.zeros(len(f), complex)
            for k in range(int(3.2 * decay / (2 * T))):
                bl = np.exp(1j * rng.standard_normal() * .4) if k else 1; acc += r ** k * np.exp(-1j * (2 * k + 1) * ph) * (-1) ** k * bl
            H[:, 0] += gl * acc * mag; H[:, 1] += gr * acc * mag
        h = np.fft.irfft(H, N, axis=0)[:n]; t = np.arange(n) / SR; hi = rng.standard_normal((n, 2)) * (np.exp(-t / .16) * (1 - np.exp(-t / .03)))[:, None]
        hi = _sosrun(hi.astype(F32), _design([("bp", 2500, 7000, 12)]), False); h = h / np.sqrt((h ** 2).sum()) + .10 * hi / np.sqrt((hi ** 2).sum())
        h = _sosrun(h.astype(F32), _design([("hp", 170, 12), ("pk", 2300, 2, 1)]), False)
    elif kind == "water":
        rt = _hb([2.6, 2.4, 2.0, 1.3, .7, .4, .25]) * decay; n = K.n_(3.0 * decay); h = _bandsum(_tail_noise(rt, n, 30., .5, .03, rng, [.3, .1, 0, 0, 0, 0, 0]))
    else: raise ValueError(f"no room '{kind}': {sorted(_ROOMS) + ['plate', 'spring', 'water']}")
    if bright: h = tilt(h.astype(F32), bright, 1500)
    h = _norm_ir(np.asarray(h, float)); e = np.cumsum((h ** 2).sum(1)[::-1])[::-1]; m = max(480, int(np.searchsorted(-e, -e[0] * 10 ** (-7.2)))); h = K.fade(h[:m], 0, min(.05, m / SR / 4)).astype(F32)
    if len(_IR) > 24: _IR.clear()
    _IR[key] = h; return h
def reverb(x, kind="hall", wet=.25, dry=1.0, predelay=0.0, decay=1.0, bright=0.0, flutter=1.0, hp=0.0, lp=0.0, mod=0.0, send=1.0, duck_db=0.0, width_=1.0, tail="auto", seed=0):
    x = _in(x); h = ir(kind, decay, bright, flutter, seed); n = len(x); s = x if (np.isscalar(send) and send == 1) else x * curve(send, n, smooth=.004)[:, None]
    b = ([("hp", hp, 12)] if hp else []) + ([("lp", lp, 12)] if lp else []); s = eq(s, *b) if b else s
    s = s * F32(.8) + s[:, ::-1] * F32(.2); pd = K.n_(predelay); w = np.zeros((n + pd + len(h) - 1, 2), F32)
    for c in range(2): w[pd:, c] = sg.oaconvolve(s[:, c], h[:, c]).astype(F32)
    if mod > 0:
        d = np.stack([(4 + 2.2 * mod * _lfo(.43, len(w)) + .7 * mod * _lfo(1.13, len(w), "sine", .3)), (4 + 2.2 * mod * _lfo(.51, len(w), "sine", .5) + .7 * mod * _lfo(.97, len(w)))], 1) * F32(SR / 1000); w = _moddelay(w, d.astype(F32), 0.0)
    if width_ != 1: w = width(w, width_)
    if duck_db > 0: w = duck(w, x, duck_db, .01, .3)
    w = w * (F32(wet) if np.isscalar(wet) else curve(wet, len(w), smooth=.004)[:, None])
    m = len(w) if tail == "auto" else n + K.n_(tail); w = w[:m] if len(w) >= m else _tailpad(w, (m - len(w)) / SR); w = w.copy()
    if not np.isscalar(dry) or dry != 0: k = min(n, len(w)); w[:k] += x[:k] * (F32(dry) if np.isscalar(dry) else curve(dry, n, smooth=.004)[:k, None])
    return _trim(w, n) if tail == "auto" else K.fade(w, 0, .01)

# =====================================================================================================================
# the flat: fridge door, underwater
# =====================================================================================================================
def door(events, swing=.45, shut=.16, start=0.0):
    """[(t, 'open'|'shut'|0..1), ...] -> an `open` path with a real door's motion: gasket gives, swings, or slams."""
    pts = [(0.0, start)]; cur = start
    for t, w in events:
        tgt = {"open": 1.0, "shut": 0.0}.get(w, w); t = max(t, pts[-1][0]); pts.append((t, cur))
        if tgt > cur: pts += ([(t + .04, cur + .10 * (tgt - cur), "smooth")] if cur < .05 else []) + [(t + swing, tgt)]
        else: pts[-1] = (t, cur, "in"); pts.append((t + shut, tgt))
        cur = tgt
    return pts
def fridge_door(x, open=0.0, reso=.2, closed_db=-5.0, closed_hz=480.0, box=.7, seed=0):
    x = _in(x); n = len(x); o = np.clip(curve(open, n, smooth=.004), 0, 1)
    if n == 0 or o.min() >= 1: return x.copy()
    fc = closed_hz * np.exp(np.log(21000. / closed_hz) * o ** .85); mid = 4 * o * (1 - o)
    damp = np.exp(np.log(.7654) * (1 - reso * mid) + np.log(.12) * reso * mid).astype(F32)
    b = reverb(x, "inside_fridge", 1.0, 0.0, tail=0) if box > 0 else x                                 # the band in the box
    bx = (F32(box) * (1 - o) ** 1.2)[:, None]; v = x * (1 - bx) + b * bx * F32(1.15)
    m = v.mean(1, keepdims=True); w = (.12 + .88 * np.sqrt(o))[:, None]; v = m + (v - m) * w
    lk = eq(x.mean(1), ("bp", 650, 2400, 6)); leak = lk * (F32(.16) * (1 - o) + F32(.14) * mid * (1 - o))[:, None]      # gasket hiss of the highs
    y = _svf(np.ascontiguousarray(v, F32), fc.astype(F32), damp, 0, 2) + leak
    y = eq(y, ("pk", 128, 3.5, 1.1), ("pk", 305, 3., 1.8)) * (1 - o)[:, None] + y * o[:, None]
    y = y * np.exp(F32(.1151292546 * closed_db) * (1 - o) ** 1.5)[:, None]
    k = np.clip((o - .8) / .2, 0, 1); k = (k * k * (3 - 2 * k))[:, None]; return np.where(k >= 1, x, x * k + y * (1 - k)).astype(F32)
def _bubbles(d, lev, seed):
    """rising bubbles (decaying, up-chirping sines, Minnaert style) in little strings; busier when the depth curve moves."""
    n = len(d); rng = np.random.default_rng(seed + 91); o = np.zeros((n, 2), F32); mv = np.abs(np.gradient(uniform_filter1d(d.astype(float), 4801, mode="nearest"))) * SR; T = 0.0
    while T < n / SR:
        i = min(n - 1, K.n_(T)); T += rng.exponential(1 / (1.3 + 5 * min(1.5, mv[i])))
        if d[i] < .15: continue
        f = rng.uniform(330, 900); pn = rng.uniform(-.7, .7); tt = K.n_(T)
        for j in range(rng.integers(2, 7)):
            f2 = f * rng.uniform(.85, 1.25) * (1 + .05 * j); m = K.n_(rng.uniform(.03, .075)); t = np.arange(m) / SR; y = np.sin(2 * np.pi * (f2 * t + f2 * 4.5 * t * t)) * np.exp(-t * 60) * np.sin(np.pi * np.minimum(.5, t / .010)) * np.minimum(1, (t[-1] - t) / .012) * rng.uniform(.3, 1) * lev * d[i]
            if tt + m < n: o[tt:tt + m, 0] += y * math.sqrt((1 - pn) / 2); o[tt:tt + m, 1] += y * math.sqrt((1 + pn) / 2)
            tt += K.n_(rng.uniform(.028, .085))
    return o
def underwater(x, depth=1.0, wobble=1.0, wet=.5, bubbles=.4, seed=0):
    x = _in(x); n = len(x); d = np.clip(curve(depth, n, smooth=.01), 0, 1)
    if n == 0 or d.max() <= 0: return x.copy()
    ms = SR / 1000; dl = np.stack([(9 + d * wobble * (3.4 * _lfo(.31, n) + 1.1 * _lfo(.83, n, "sine", .4))), (9 + d * wobble * (3.4 * _lfo(.31, n, "sine", .22) + 1.1 * _lfo(.71, n)))], 1) * F32(ms)
    a = K.n_(.009); v = _moddelay(np.concatenate([x[a:], np.zeros((a, 2), F32)])[:n], dl.astype(F32), 0.0)            # read ahead 9 ms, so no delay (and no comb) at the surface
    m = v.mean(1, keepdims=True); v = m + (v - m) * (1 - .55 * d)[:, None]
    lf = .6 * _lfo(.23, n, "sine", .1) + .4 * _lfo(.61, n); fc = 20000 * np.exp(np.log(480. / 20000) * d ** .6) * np.exp(.42 * d * wobble * lf)
    damp = np.exp(np.log(.7654) * (1 - .45 * d) + np.log(.12) * .45 * d).astype(F32); y = _svf(np.ascontiguousarray(v, F32), fc.astype(F32), damp, 0, 2)
    gl = np.stack([330 * np.exp(.55 * _lfo(.47, n, "sine", c * .3) + .25 * _lfo(1.7, n, "sine", c * .4)) for c in range(2)], 1).astype(F32); y = y + _phase(y, gl, 4, .55) * (F32(.55 * wobble) * d)[:, None]        # moving notches: the gurgle
    y = y + (eq(y, ("pk", 230, 2.5, .9), ("hp", 45, 12)) - y) * d[:, None]
    if wet > 0: r = reverb(y, "water", 1.0, 0.0, tail=0, hp=190, seed=seed); y = y * (1 - .25 * d)[:, None] + r * (F32(wet) * d)[:, None]
    if bubbles > 0: y = y + _bubbles(d, bubbles * 1.6 * 10 ** (max(_actdb(x), -45) / 20), seed)
    y = y * np.exp(F32(-.1151292546 * .5) * d)[:, None]; k = np.clip(d / .1, 0, 1); k = (k * k * (3 - 2 * k))[:, None]
    return np.where(k <= 0, x, x * (1 - k) + y * k).astype(F32)

# =====================================================================================================================
# sidechain and ducking
# =====================================================================================================================
def _sc_gain(trig, n, depth, attack, hold, release, shape):
    g = np.zeros(n, F32); a, h, r = max(2, K.n_(attack)), K.n_(hold), max(2, K.n_(release)); u = np.arange(r) / r
    rel = {"exp": (1 - u) ** 2.2, "lin": 1 - u, "s": .5 + .5 * np.cos(np.pi * u), "late": 1 - u ** 2.5}[shape]
    e = np.concatenate([.5 - .5 * np.cos(np.pi * np.arange(a) / a), np.ones(h), rel]).astype(F32)
    for q in trig:
        t, v = (q[0], q[1]) if isinstance(q, (tuple, list, np.ndarray)) else (q, 1.0); i = K.n_(float(t)) - a; j0 = max(0, -i); s = slice(max(0, i), min(n, i + len(e)))
        if s.stop > s.start: g[s] = np.maximum(g[s], e[j0:j0 + s.stop - s.start] * F32(v))
    return 1 - F32(depth) * np.clip(g, 0, 1)
def _keyenv(key, n, attack, release, lohi=None):
    k = _in(key); k = eq(k, ("bp", lohi[0], lohi[1], 12)) if lohi else k; d = _fitk(np.abs(k).max(1), n); e = _follow(d, .001, release); pk = np.percentile(e, 99.5) if e.max() > 0 else 1
    e = np.clip(e / (pk + 1e-9), 0, 1) ** .7; a = max(1, K.n_(attack)); e = np.concatenate([e[a // 2:], np.zeros(a // 2, F32)]); return uniform_filter1d(e.astype(F32), a)
def sidechain(x, trig, depth=.75, attack=.004, hold=.02, release=.22, shape="s", band=None, curve_only=False):
    x = _in(x); n = len(x)
    if isinstance(trig, np.ndarray) and trig.size > 0 and (trig.ndim == 2 and trig.shape[1] <= 2 and len(trig) > 4096 or trig.ndim == 1 and len(trig) > 4096): g = 1 - F32(depth) * _keyenv(trig, n, attack, release)
    else: g = _sc_gain(trig, n, depth, attack, hold, release, shape)
    if curve_only: return g
    if band is None: return x * g[:, None]
    lo, hi = band
    if lo and lo > 25: b = _bandpart(x, lo, hi); return x + b * (g - 1)[:, None]
    b = split(x, hi)[0]; return x + b * (g - 1)[:, None]
def activity(key, n=None, attack=.08, release=.45, hold=.3, floor=-26.0):
    """0..1 'someone is talking' curve from a dry voice stem; opens `attack` early, stays open over gaps shorter than `hold`."""
    k = eq(key, ("bp", 150, 6000, 12)); n = n or len(k); d = np.square(_fitk(np.abs(k).max(1), n)); e = 10 * np.log10(uniform_filter1d(d, 1440) + 1e-13); a = _actdb(k)
    if a < -90: return np.zeros(n, F32)
    s = np.clip((e - a - floor) / 10, 0, 1).astype(F32); h = max(3, K.n_(hold)); from scipy.ndimage import maximum_filter1d, minimum_filter1d
    s = minimum_filter1d(maximum_filter1d(s, h, mode="constant"), h, mode="nearest"); s = maximum_filter1d(s, 2 * K.n_(attack) + 1, mode="constant"); e = _follow(s, attack / 3, release / 3)
    return np.clip(uniform_filter1d(e, max(1, K.n_(attack / 2))), 0, 1)
def duck(x, key, db=6.0, attack=.08, release=.45, band=None, hold=.3, full=0.0):
    x = _in(x); a = activity(key, len(x), attack, release, hold)
    if band is None: return _gdb(x, a * F32(-db))
    if band == "voice": band = (420, 4200)
    b = _bandpart(x, *band); y = x + b * (np.exp(a * F32(-.1151292546 * db)) - 1)[:, None]
    return _gdb(y, a * F32(-full)) if full else y

# =====================================================================================================================
# dialogue: dry TTS in, stereo out, every chain comes back at the same loudness
# =====================================================================================================================
def _vin(x, hp=75.0, clean=True):
    x = _in(x).mean(1); x = level(x, -20.0); y = eq(x, ("hp", hp, 18)); y = K.fade(y, .004, .012)
    return deess(y, .5) if clean else y
def _dense(y, crest=8.0):
    """soft-clip to `crest` dB above the active level: the sound of a limiter that never rests."""
    y = _in(y); return _osrun(y, "soft", 10 ** (-(_actdb(y) + crest) / 20), .55, 4)
def _vout(y, lufs_, nmin, ref=None):
    y = _in(y); l = lufs(y[:ref] if ref else y); y = y * F32(10 ** ((lufs_ - l) / 20)); pk = np.abs(y).max()
    if pk > .97: y = _osrun(y, "soft", 1 / .97, .6, 4, .55)
    return _trim(y, nmin, -60)
def intimate(x, room=.10, warmth=1.0, lufs=-20.0):
    n = len(x); y = _vin(x); y = eq(y, ("pk", 145, 2.2 * warmth, .8), ("pk", 340, -2.5, 1.1), ("pk", 3400, 1.5, .8), ("hs", 9500, 2.5))
    y = comp(y, -24, 3, .006, .11, 8); y = upcomp(y, -34, 1.8, 6, floor=-58); y = saturate(y, "tube", 3, .5)
    return _vout(reverb(y, "kitchen", room, 1.0, hp=220, lp=7000), lufs, n, n)
def across_room(x, dist=.6, pan_=0.0, room="kitchen", lufs=-22.0):
    n = len(x); d = float(np.clip(dist, 0, 1)); y = _vin(x, 110 + 60 * d, False); y = eq(y, ("hs", 3500, -7 * d), ("pk", 1200, 1.5, .8), ("ls", 220, -4 * d)); y = comp(y, -22, 2, .01, .15)
    direct = pan(y, pan_ * .8); m = .5 + 4 * d; w = reverb(pan(y, pan_ * .3), room, .85, 0.0, lp=9000 - 4500 * d); w[:n] += direct * F32(min(1.0, (m / .6) ** -.65))        # small hard rooms: the room wins past half a metre
    w = eq(w, ("pk", 420, 2 * d, .9)); return _vout(w, lufs, n, n)
def pa(x, size="stadium", dirt=1.0, wet=1.0, lufs=-20.0):
    n = len(x); y = _vin(x, 200); y = eq(y, ("hs", 1400, 7, .6), ("bp", 380, 3400, 24)); y = comp(y, -30, 6, .003, .09, 6, 8)
    y = eq(y, ("pk", 640, 3, 2.5), ("pk", 1180, 6, 3.5), ("pk", 1650, -5, 4), ("pk", 2150, 5, 5), ("pk", 2950, 6, 6)); y = level(y, -14); y = saturate(y, "clip", 9 * dirt, .85) if dirt > 0 else y
    y = _dense(eq(y, ("bp", 350, 3500, 36)), 7); rs = np.random.default_rng(5)
    if size == "stadium": taps = ((0, 1., 0.), (.097, .34, -.8), (.151, .27, .85), (.243, .16, -.4), (.331, .10, .6)); kind, rw = "arena", .34
    else: taps = ((0, 1., -.25), (.019, .5, .7), (.037, .36, -.8), (.061, .2, .5)); kind, rw = "hall", (.28 if size == "hall" else .16)
    out = np.zeros((n + K.n_(.4), 2), F32)
    for i, (t, g, p) in enumerate(taps):
        v = y if i == 0 else eq(y, ("lp", 3100 - 380 * i, 12), ("pk", 900 * (1 + .25 * rs.uniform(-1, 1)), 3, 3)); out = K.place(out, v, t, g * (1 if i == 0 else wet), p)
    return _vout(reverb(out, kind, rw * wet, 1.0, predelay=.03, hp=300, lp=2800, decay=.8), lufs, n, n)
def radio(x, band="am", noise=1.0, lufs=-20.0, seed=0):
    n = len(x)
    if band == "fm":
        y = _vin(x, 55); y = eq(y, ("pk", 110, 5, .8), ("pk", 360, -3, 1), ("pk", 4600, 3, .8), ("hs", 9000, 3)); y = multiband(y, (160, 2800), (-6, -7, -7), (4, 4, 4), (.012, .005, .002), (.12, .09, .06), (1, 0, 2), 14)
        y = saturate(level(y, -14), "tube", 5, .8); y = eq(y, ("lp", 15000, 36)); y = reverb(chorus(y, .3, .6, 7, 2, .12, 400), "plate", .05, 1, .02, .45, hp=400); return _vout(y, lufs, n, n)
    y = _vin(x, 150); y = eq(y, ("bp", 170, 4300, 36), ("pk", 1900, 3, 1)); y = comp(y, -32, 8, .003, .12, 6, 10); y = saturate(level(y, -13), "tube", 9, 1.0, .45)
    rng = np.random.default_rng(seed); m = len(y); h = eq(rng.standard_normal((m, 1)).astype(F32), ("bp", 300, 4300, 12)) * F32(.03 * noise); ck = np.zeros((m, 1), F32); i = rng.integers(0, m, int(m / SR * 5)); ck[i, 0] = rng.standard_normal(len(i)) * .5 * noise; h = h * (1 + .5 * _lfo(.23, m, "sine", .7))[:, None] + eq(ck, ("bp", 600, 3800, 6))
    t = np.arange(m) / SR; hum = sum(a * np.sin(2 * np.pi * 100 * k * t + k) for k, a in ((1, .010), (2, .007), (3, .005))); y = y + h + (hum * noise).astype(F32)[:, None]
    fade_ = 1 + .10 * _lfo(.37, m) + .06 * _lfo(1.1, m, "sine", .3); y = phaser(y, .11, 2, 700, 2400, .0, .10, 0) * fade_[:, None]; y = eq(y, ("lp", 4400, 48), ("pk", 420, 2.5, 1)); return _vout(y.mean(1), lufs, n, n)
def commentator(x, crowd=.5, dirt=1.0, lufs=-18.0):
    n = len(x); y = _vin(x, 160); y = eq(y, ("bp", 210, 5600, 24), ("pk", 480, -3, 1), ("pk", 1550, 4.5, 1.2), ("pk", 2700, 4, 1.4)); y = comp(y, -32, 10, .002, .06, 6, 12, auto=False); y = upcomp(y, -26, 2.5, 8, floor=-48)
    y = saturate(level(y, -12), "tube", 7 * dirt, .9, .35); y = comp(y, -16, 8, .001, .05, 4, 2, auto=False); y = _dense(_dense(eq(y, ("bp", 230, 5200, 18)), 6.5), 6); y = delay(y, (.118, .161), .2, .08 * crowd, False, 2400, 500, tail="auto") if crowd > 0 else y
    return _vout(reverb(y, "arena", .07 * crowd, 1, .04, .6, hp=500, lp=3000), lufs, n, n)
def appliance(x, room=.22, pan_=.25, dirt=1.0, lufs=-22.0):
    n = len(x); y = _vin(x, 300); y = comp(y, -30, 6, .003, .08, 6, 8); y = level(y, -14); y = eq(y, ("lp", 5200, 36)); y = crush(y, 7.5, 13500, .85 * min(1, dirt)); y = saturate(y, "clip", 7 * dirt, .8) if dirt > 0 else y
    y = eq(y, ("bp", 620, 4900, 24), ("pk", 880, 6, 4), ("pk", 1500, -5, 2.5), ("pk", 2350, 5, 4), ("pk", 3700, 7, 5)); y = _dense(y, 8); y = reverb(y, "box", .6, .8); return _vout(reverb(pan(y, pan_), "kitchen", room, 1, hp=350), lufs, n, n)
def phone(x, dirt=1.0, lufs=-20.0):
    n = len(x); y = _vin(x, 200)[:, 0]; y = eq(y, ("bp", 320, 3300, 48), ("pk", 1700, 3, 1.2)); y = level(comp(y, -28, 5, .003, .08, 6, 6), -15)[:, 0]
    z = sg.resample_poly(y, 1, 6); mu = 255.; c = np.sign(z) * np.log1p(mu * np.minimum(np.abs(z), 1)) / np.log1p(mu); q = 2 ** (7 - 2.0 * dirt); c = np.round(c * q) / q; z = np.sign(c) * (np.expm1(np.abs(c) * np.log1p(mu))) / mu
    y = sg.resample_poly(z, 6, 1)[:n].astype(F32); y = eq(y, ("bp", 300, 3400, 36), ("pk", 950, 3, 3), ("pk", 2600, 4, 4)); return _vout(y, lufs, n, n)
def through_floor(x, clarity=.25, lufs=-24.0):
    n = len(x); y = _vin(x, 70, False); y = comp(y, -26, 3, .01, .12, 6, 4); w = reverb(y, "under_the_floor", 1.0, 0.0); w = level(w, -20); w = w.mean(1, keepdims=True) * F32(.7) + w * F32(.3)
    if clarity > 0: c = level(eq(y, ("bp", 180, 760, 18), ("pk", 520, 4, 2)), -20) * F32(.9 * clarity); w[:n] += c
    return _vout(w, lufs, n, n)
def bathroom(x, wet=.55, decay=.42, lufs=-20.0):
    n = len(x); y = _vin(x, 90); y = eq(y, ("pk", 300, -2, 1), ("hs", 8000, 1.5)); y = comp(y, -24, 2.5, .008, .12); return _vout(reverb(eq(y, ("pk", 185, 3, 4), ("pk", 236, 2.5, 5)), "bathroom_tile", wet, .8, 0, decay, 1.5, hp=130), lufs, n, n)
VOICES = {f.__name__: f for f in (intimate, across_room, pa, radio, commentator, appliance, phone, through_floor, bathroom)}
def voice(x, kind="intimate", **kw): return VOICES[kind](x, **kw)

# =====================================================================================================================
# test band (synthetic) and self-test:  python -m kw.fx
# =====================================================================================================================
def _saw(f, n, ph=0.0):
    """band-limited saw by PolyBLEP; f scalar or per-sample."""
    d = curve(f, n).astype(np.float64) / SR; p = (np.cumsum(d) + ph) % 1.0; y = 2 * p - 1
    a = p < d; t = p[a] / d[a]; y[a] -= t + t - t * t - 1; b = p > 1 - d; t = (p[b] - 1) / d[b]; y[b] -= t * t + t + t + 1; return y.astype(F32)
def _testband(bars=8, bpm=108, hum=True, seed=0):
    """kick, snare, hats, slap-ish bass, chords, 50 Hz hum: dict of stems, seconds. Material for demos, not an instrument."""
    G = K.Grid(bpm, swing=.54); rng = np.random.default_rng(seed); L = G.sec(bars * 4); n = K.n_(L); Z = lambda: np.zeros((n, 2), F32); o = {k: Z() for k in ("kick", "snare", "hats", "bass", "keys", "hum")}; kt = []
    t = np.arange(K.n_(.34)) / SR; kick = np.sin(2 * np.pi * (57 * t + 95 * .022 * (1 - np.exp(-t / .022)))) * np.exp(-t / .11) + .25 * eq(rng.standard_normal(len(t)), ("bp", 2500, 7000))[:, 0] * np.exp(-t / .004)
    t = np.arange(K.n_(.22)) / SR; sn = .55 * np.sin(2 * np.pi * 196 * t) * np.exp(-t / .045) + .5 * eq(rng.standard_normal(len(t)), ("bp", 900, 11000))[:, 0] * np.exp(-t / .06)
    for b in range(bars):
        for q, v in ((0, 1.), (1.5, .7), (2.25, .85)) if b % 2 else ((0, 1.), (2, .95)): T = G.sec(b * 4 + q); kt.append(T); o["kick"] = K.place(o["kick"], K.fade(kick * v, .0005, .02), T, .8)
        for q in (1, 3): o["snare"] = K.place(o["snare"], K.fade(sn, .0005, .02), G.sec(b * 4 + q), .55)
        for q in range(16):
            d = .03 + .05 * (q % 4 == 2); t = np.arange(K.n_(d * 3)) / SR; h = eq(rng.standard_normal((len(t), 1)), ("hp", 6500, 24), ("lp", 11500, 12)) * np.exp(-t / d)[:, None]; o["hats"] = K.place(o["hats"], K.fade(h, .0005, .01), G.sec(b * 4 + q / 4), .11 * (.5 + .5 * rng.random()), .3)
    for r in range(bars // 2):
        for N in G.seq(K.RIFF, at=r * 8):
            m = K.n_(N.d); t = np.arange(m) / SR; f = K.hz(N.p) * 2 ** (np.where(t < .06, N.art.get("slide_from", 0) * (1 - t / .06), 0) / 12); y = .8 * _saw(f, m) + .7 * np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, (m,))) / SR)
            y = filt(y, "lp", 180 + 2600 * N.v * np.exp(-t / .09), .35); o["bass"] = K.place(o["bass"], K.fade(y * np.exp(-t / .7)[:, None], .002, .012), N.t, .34 * N.v)
    for b in range(bars):
        c = K.ch("F3 A3 B3 E4") if b % 2 == 0 else K.ch("E3 G3 Bb3 D4")
        for q, d in ((.5, .3), (1.75, .5), (3, .7)):
            m = K.n_(d * 60 / bpm + .15); t = np.arange(m) / SR; y = np.zeros((m, 2), F32)
            for i, k in enumerate(c):
                for c2 in range(2): y[:, c2] += _saw(K.hz(k, 7 * (c2 * 2 - 1) + 3 * i), m, rng.random())
            y = filt(y, "lp", 500 + 3800 * np.exp(-t / .16), .1) * (np.exp(-t / .3))[:, None]; o["keys"] = K.place(o["keys"], K.fade(y, .002, .05), G.sec(b * 4 + q), .11)
    if hum: t = np.arange(n) / SR; o["hum"] = K.to_stereo(sum(a * np.sin(2 * np.pi * 50 * k * t + k) for k, a in ((1, .02), (2, .012), (3, .006), (4, .004), (6, .002), (7, .003))).astype(F32))
    return {k: K.fit(v, L) for k, v in o.items()}, L, kt
def _speech():
    """what the self-tests use as a voice: your own recording (KW_SPEECH=file), else a buzz through moving vowels, in syllables"""
    if os.environ.get("KW_SPEECH"): return K.load(os.path.abspath(os.environ["KW_SPEECH"]))
    n = 3 * SR; t = np.arange(n) / SR; r = np.random.default_rng(4); f = 118 * 2 ** (.18 * np.sin(2 * np.pi * .7 * t) + .05 * np.sin(2 * np.pi * 2.3 * t)); ph = np.cumsum(f) / SR
    src = 2 * (ph % 1) - 1 + .05 * r.normal(size=n); y = np.zeros(n)
    for a, b, g in ((300, 850, 1.), (900, 2100, .6), (2500, 2900, .3)):
        for q in range(4): c = a * (b / a) ** (q / 3); y += g * (.5 + .5 * np.cos(2 * np.pi * (1.3 * t - q / 4))) ** 2 * sg.sosfilt(sg.butter(2, [c * .92, c * 1.08], "band", fs=SR, output="sos"), src)
    y += .12 * sg.sosfilt(sg.butter(2, [4500, 9000], "band", fs=SR, output="sos"), r.normal(size=n)) * (np.sin(2 * np.pi * 4.2 * t) < -.8); y *= np.clip(1.6 * np.sin(np.pi * 4.2 * t) ** 2, 0, 1)
    return K.to_stereo((y / np.abs(y).max() * .7).astype(F32))
def _rt60(h, f=None):
    h = np.asarray(h, float)
    if f: h = sg.sosfiltfilt(sg.butter(3, [f / 1.41, f * 1.41], "band", fs=SR, output="sos"), h, axis=0)
    e = np.cumsum((h ** 2).sum(1)[::-1])[::-1]; d = 10 * np.log10(e / e[0] + 1e-15); return (np.argmax(d < -25) - np.argmax(d < -5)) / SR * 3
def _bdb(x, lo, hi):
    y = sg.sosfilt(sg.butter(4, [lo, hi], "band", fs=SR, output="sos"), _in(x).astype(float), axis=0); return 10 * math.log10((y ** 2).mean() + 1e-16)
def _alias(kind, f0=997.0, drive=18):
    t = np.arange(SR) / SR; y = saturate((.7 * np.sin(2 * np.pi * f0 * t)).astype(F32), kind, drive)[4800:4800 + 32768, 0]; S = np.abs(np.fft.rfft(y * np.blackman(32768))) ** 2
    f = np.fft.rfftfreq(32768, 1 / SR); m = np.abs(f - np.round(f / f0) * f0) < 14; return 10 * math.log10(S[~m & (f > 20) & (f < 19500)].sum() / S[m & (f > 20)].sum())
def _selftest(demo=True):
    import time; T0 = time.time(); ok = []
    def chk(n, c, v=""): print(("ok   " if c else "FAIL ") + n, v, flush=True); ok.append(bool(c))
    b, L, kt = _testband(6); hum = b.pop("hum"); m = K.mixdown(*b.values()); m *= F32(.5 / np.abs(m).max()); n = len(m); rng = np.random.default_rng(3)
    chk("split sums to x", np.abs(sum(split(m, 120, 2500)) - m).max() < 1e-6)
    chk("width, haas leave L+R alone", max(np.abs(width(m, 1.8).sum(1) - m.sum(1)).max(), np.abs(haas(m, level=1.).sum(1) * math.sqrt(2) - m.sum(1)).max()) < 1e-5)
    chk("fridge_door(1) and underwater(0) are bit exact", np.array_equal(fridge_door(m, 1.), m) and np.array_equal(underwater(m, 0.), m))
    a = {k: round(_alias(k), 1) for k in ("tube", "tape", "clip", "fold", "foldback")}; chk("aliasing at 1 kHz, +18 dB", max(a.values()) < -60, a)
    want = {"kitchen": .5, "bathroom_tile": 1.6, "hall": 2.4, "room": .45, "stairwell": 3., "arena": 3.7, "plate": 2.45, "spring": 2.}
    r = {k: round(_rt60(ir(k), 700), 2) for k in want}; chk("RT60 at 700 Hz", all(abs(r[k] / v - 1) < .25 for k, v in want.items()), r)
    h = ir("inside_fridge")[:, 0]; S = np.abs(np.fft.rfft(h * np.hanning(2 * len(h))[len(h):], 1 << 17)); f = np.fft.rfftfreq(1 << 17, 1 / SR); pk = lambda lo, hi: float(f[(f > lo) & (f < hi)][S[(f > lo) & (f < hi)].argmax()])
    chk("fridge box near 300 Hz, bottles on G6 and D7", 250 < pk(60, 1200) < 360 and abs(1200 * math.log2(pk(1500, 1720) / K.hz(91))) < 8 and abs(1200 * math.log2(pk(2300, 2520) / K.hz(98))) < 8, [round(pk(60, 1200)), round(pk(1500, 1720)), round(pk(2300, 2520))])
    d = fridge_door(m, 0.); dl = lufs(m) - lufs(d); hi = _bdb(m, 2000, 8000) - _bdb(d, 2000, 8000); chk("shut door: quieter and dull", 5 < dl < 14 and hi > 25, f"{dl:.1f} LU down, 2-8 kHz {hi:.0f} dB down")
    dv = fridge_door(m, door([(2, "open"), (6, "shut"), (7, "open")])); chk("door moves without clicks", np.abs(np.diff(dv, 2, axis=0)).max() < 1.15 * np.abs(np.diff(m, 2, axis=0)).max())
    uw = underwater(m, [(0, 0), (2, 1), (5, 1), (7, 0)]); hp = lambda z: np.abs(eq(z, ("hp", 6000, 48))[int(2.2 * SR):int(4.8 * SR)]).max(); chk("no clicks under water", hp(uw) < 1e-3, f"{20 * math.log10(hp(uw) + 1e-9):.0f} dBFS above 6 kHz at the bottom")
    s = (.3 * np.sin(2 * np.pi * float(K.hz(69)) * np.arange(4 * SR) / SR)).astype(F32); import parselmouth; q = parselmouth.Sound(underwater(s, 1., bubbles=0)[:, 0].astype(float), SR).to_pitch(.01, 200, 700).selected_array["frequency"]; q = 1200 * np.log2(q[q > 0] / K.hz(69))
    chk("underwater keeps the pitch centre", abs(q[20:-20].mean()) < 6 and np.percentile(np.abs(q[20:-20]), 95) < 35, f"mean {q[20:-20].mean():+.1f} cents, sway {np.percentile(np.abs(q[20:-20]), 95):.0f}")
    i = np.zeros((SR, 2), F32); i[100] = 1; e = delay(i, .25, .5, 1., pingpong=True, wet_only=True); p1 = np.abs(e[:, 0]).argmax(); p2 = np.abs(e[p1 + 6000:, 1]).argmax() + p1 + 6000; chk("delay lands on time, ping then pong", abs(p1 - 12100) < 8 and abs(p2 - 24100) < 16, (int(p1), int(p2)))
    g = sidechain(m, [1.0], .8, curve_only=True); chk("sidechain is down at the trigger", abs(g[SR] - .2) < .01 and g[SR - 600] == 1 and g[SR + int(.3 * SR)] == 1)
    v = _speech(); key = np.zeros((n, 2), F32); key = K.place(key, v, 4.)[:n]; dk = duck(m, key, 8, band="voice"); on = activity(key, n) > .95; z = lambda lo, hi: _bdb(dk[on], lo, hi) - _bdb(m[on], lo, hi)
    chk("duck: voice band dips, kick stays", z(900, 2200) < -5 and z(40, 110) > -.6, f"{z(900, 2200):.1f} dB at 1-2 kHz, {z(40, 110):.1f} dB at 40-110 Hz"); vo = {}
    for k in VOICES:
        y = voice(v, k); vo[k] = y; t = {"commentator": -18, "across_room": -22, "appliance": -22, "through_floor": -24}.get(k, -20); l = lufs(y[:len(v)]); chk("voice " + k, abs(l - t) < 1. and np.isfinite(y).all() and np.abs(y).max() < 1 and len(y) >= len(v), f"{l:.1f} LUFS, peak {np.abs(y).max():.2f}, {len(y) / SR:.1f} s")
    vo["pa market"] = pa(v, "market"); vo["pa hall"] = pa(v, "hall"); vo["radio fm"] = radio(v, "fm")
    chk("pa and phone are band limited", (cut := [_bdb(v, lo, 12000) - _bdb(v, 500, 3000) - _bdb(vo[k], lo, 12000) + _bdb(vo[k], 500, 3000) for k, lo in (("pa", 5500), ("phone", 5000))])[0] > 15 and cut[1] > 22, "top cut by %.0f and %.0f dB" % tuple(cut))
    fx_ = dict(ott=lambda: ott(m, .5), chorus=lambda: chorus(m), flanger=lambda: flanger(m), phaser=lambda: phaser(m), tremolo=lambda: tremolo(m), autopan=lambda: autopan(m), transient=lambda: transient(m), multiband=lambda: multiband(m), upcomp=lambda: upcomp(m), crush=lambda: crush(m, 6, 9000), dub=lambda: dub(m, .3), filt=lambda: filt(m, "bp", 900, .4), dyneq=lambda: dyneq(m), tape=lambda: saturate(m, "tape", 8), tilt=lambda: tilt(m, 3))
    bad = [k for k, f_ in fx_.items() if not (np.isfinite(y := f_()).all() and np.abs(y).max() < 2.5 and len(y) >= n and y.dtype == F32)]; chk("everything else: finite, sane, float32", not bad, bad)
    if demo:
        D = "out/demo/fx/"; K.save(D + "door.flac", fridge_door(m, door([(1.6, "open"), (5, "shut")])[:-1] + [(5.16, 0.), (7.5, 0., "in"), (11.5, 1.)])); K.save(D + "underwater.flac", underwater(m[:10 * SR], [(1.5, 0, "smooth"), (4.5, 1), (7, 1, "smooth"), (9, 0)]))
        K.save(D + "duck.flac", .6 * duck(m, key, 9, band="voice", full=1.)[int(2.5 * SR):10 * SR] + 1.3 * K.fit(K.place(np.zeros((n, 2), F32), vo["intimate"], 4.), L)[int(2.5 * SR):10 * SR]); K.save(D + "throw.flac", throws(vo["intimate"], [(2.9, 4.3)], beat(108, "1/8.")))
        hit = b["snare"][K.n_(60 / 108):][:K.n_(.25)] + .5 * b["keys"][K.n_(60 / 216):][:K.n_(.25)]; hit = K.fade(hit, .001, .02); K.save(D + "rooms.flac", np.concatenate([K.fade(K.fit(level(reverb(hit, k, .8), -25), 1.5), 0, .1) for k in ("kitchen", "bathroom_tile", "stairwell", "hall", "plate", "spring", "inside_fridge", "under_the_floor")]))
        K.save(D + "voices.flac", np.concatenate([K.fade(K.fit(vo[k][int((2.8 if k != "intimate" else 0) * SR):], 2.4 if k != "intimate" else 4.4), .02, .1) for k in vo]))
    print(f"{sum(ok)}/{len(ok)} passed in {time.time() - T0:.0f} s"); assert all(ok)
if __name__ == "__main__": _selftest()
