"""kw.strings: strings by physics. A solo steel-string guitar with all its percussive tricks, an acoustic bass, a fiddle; plus a bass that says words and a
bass that turns into another bass. Needs no recordings. This docstring is the API.

kw.keys has the nylon guitar and the funk guitars, kw.bass the electric and upright basses, kw.deep the low bowed strings: this module is for what they cannot do.
Every string is one real string for the whole part (stiff, lossy, solved 96 000 times a second over a fretboard it can strike). Fingers land on it, leave it and touch it
while it rings, a peg turns while it rings, so hammer-ons, harmonics and bends are not effects: they happen. The bridge then shakes a wooden body, and so do the hands.

QUICK START
  from kw.core import *; from kw import strings as G
  g = Grid(96)
  ns = g.seq([(0, 1, "D2", .8), (1, .5, "A3", .7), (1.5, .5, "B3", .7, {"tech": "ham"}), (2, 2, "D4", .8, {"tech": "harm"})])
  x = G.guitar(ns, g.sec(8), tuning="dadgad", hits=G.hits(g, {"thumb": "x...x...", "nails": "..x...x."}))        # (n,2) float32
  in a Song:  s.play("harmony-guitar", G.guitar, s.seq(rows), tuning="open_d", ring=True)

guitar(notes, length_s, tuning="standard", capo=0, inst="steel", nail=.5, spot=.13, ring=False, body=1, pickup=.3, squeak=.25, hits=None, human=.4, width=.5, seed=0, gain=1)
  tuning   standard drop_d dadgad open_d open_g open_c cgdgcd | six notes, lowest first: ("C2","G2","D3","G3","B3","E4"). Slack strings sound slack.
  capo     fret of the capo; open strings move up, notes are still written as they sound.      inst  "steel" | "bass" (acoustic bass guitar, E1 A1 D2 G2)
  nail     0 flesh .. 1 nail or pick.      spot  metres from the bridge: .05 thin and nasal, .13 normal, .2 round. Both may also be art keys of a note.
  ring     True: notes sound until their string is needed again (fingerpicking, open tunings). False: a note stops after its length.
  body / pickup   how much wood, how much of the bridge itself (dry, bright, forward).      squeak 0..1  finger noise on the wound strings when the hand moves
  hits     events from hits(), played on the same body.      human 0..1  timing within about 5 ms and a wandering right hand
  Strings are chosen for you, near the hand and not in use. art string=6..1 (6 = lowest, as players count) decides yourself. A pitch under the lowest string is an error.
  art tech
    pluck      the default                                    pop       pulled up and let go: it cracks on the frets
    slap       side of the thumb over the end of the neck, about twice as loud as a pluck at the same v
    ghost      a dead string, pitch hardly matters
    ham        no new pluck: a finger lands on, or leaves, the string of the note before. Up = hammer-on, down = pull-off. Write it right behind that note (gap under .15 s)
    tap        a finger of the picking hand hammers the fret, from silence. Two hands: write two lines of tap notes
    harm       natural harmonic; write the pitch you HEAR. Open string x 2 3 4 5 6 7 where one fits (string= to insist), else an artificial one an octave over a fretted note
    slapharm   the same harmonic, slapped on the frets instead of plucked
    scratch    a nail along the wound string for the length of the note; v = speed. p only chooses the string
  other art    slide_from (semitones, fret by fret, starts on the beat)   vib (semitones peak to peak) vib_rate vib_delay   bend [(0..1 of the note, semitones), ...]
               peg [(0..1, semitones), ...] turns the tuning peg while the string rings: works on open strings and harmonics, and the string STAYS there
               (later notes know it; turn it back with another peg)        mute 0..1 palm on the bridge
hits(grid, rows, at=0, unit=.25, vel=.8, meter="4/4", bars=None) -> events; bars None = one bar, or all of a Meter.     rows as in kw.machines.write, pieces thumb knuckle nails brush (kick snare hat shaker are read as those)
hit(kind="thumb", v=.8, seed=0) -> (n,2)       thumb on the top (the kick), knuckle on the lower side (the snare), nails on the side (a small rattle), brush over the wood
scratch(d=.4, v=.6, seed=0) -> (n,2)           the wound string alone
bowed(notes, length_s, force=.5, spot=.032, vib=.25, vib_rate=5.6, noise=.3, seed=0, width=.5, gain=1)    a violin, G3 and up
  one line, bowed: the string sticks and slips under a real friction curve. Notes that touch are slurred on one string, a gap is a new bow. art vib, bend, slide_from, bow=1 (new bow)
  force up = scratchier and brighter. It is one lonely player: fiddle tunes, drones, a sour solo. Sections and warm low strings: kw.deep.bow.
TUNINGS, open_strings(tuning, capo) -> [midi]     what is there to be played open; harmonics(tuning, capo) -> [(midi, string, n)] every natural harmonic up to the 7th

say(notes, length_s, words="wow yeah", voice=None, at=0, clear=.6, sibil=.5, sub=1, carrier="saw", formant=1, glide=0, seed=0, gain=1)
  a bass that talks. words: one word per note (art word="..." overrides), spelled as it sounds: vowels a e i o u A(cat) U(but), w y r l m n h, noises s S(sh) f t k p b d g.
  voice = any recording of speech (array) placed at `at` seconds: then the notes only give the pitch, and words are ignored. clear 0..1 how crisp, formant 1.2 = smaller mouth.
  carrier "saw" or audio of any bass playing the same notes. The low end under 120 Hz is a steady sine. kw.bass.growl wobbles; this one speaks.
turn(notes, length_s, a="finger", b="growl", curve=None, lowcut=170, res=3, gain=1)      one bass becomes another. Not a crossfade: the spectrum of a walks over to b.
  a, b: slap finger pick motown upright (kw.bass), growl reese sub acid organ, or audio of the same notes. curve [(t, 0..1)], a number, or "note" (every note turns).
  Under lowcut only a is heard, reshaped, so the bottom never cancels. For sounds that do not share their notes: kw.morph.

LIMITS   it is a close, dry, modelled guitar: put it in a room (kw.fx, kw.space). Strings do not make each other ring. A strummed chord: keys.strum makes the notes.
SPEED    about .15 s per string and second of music; silent strings cost nothing. The first call compiles for about 10 s.
Check:   python -m kw.strings"""
from __future__ import annotations
import math, sys
from functools import lru_cache
import numpy as np
from numba import njit
from scipy import signal as sg
from scipy.ndimage import uniform_filter1d
from .core import SR, Note, db, hz, midi, n_, p as _p
from .machines import _ceil, _drive, _edb, _fades, _modes, _noise, _rng, _shelf, flt, write as _write
F32 = np.float32; TAU = 2 * math.pi; FS = 2 * SR; CR = 16          # string rate, steps per control point
TUNINGS = {k: v.split() for k, v in dict(standard="E2 A2 D3 G3 B3 E4", drop_d="D2 A2 D3 G3 B3 E4", dadgad="D2 A2 D3 G3 A3 D4", open_d="D2 A2 D3 F#3 A3 D4", open_g="D2 G2 D3 G3 B3 D4", open_c="C2 G2 C3 G3 C4 E4", cgdgcd="C2 G2 D3 G3 C4 D4").items()}
# scale m, then per string: home pitch, kg/m, stiffness, seconds to -60 dB low / at 2.5 kHz; action slope, relief m, last wound string
_SET = dict(steel=dict(L=.648, s=[(40, .0093, 1.1e-4, 9, 2.2), (45, .0054, 8e-5, 9, 2.2), (50, .0037, 6e-5, 8, 2.1), (55, .00206, 4.5e-5, 7.5, 2.0), (59, .00101, 5e-5, 7, 1.9), (64, .000568, 2.8e-5, 6, 1.8)], act=.0068, rel=1.5e-4, wound=4),
            bass=dict(L=.864, s=[(28, .0163, 9e-5, 9, 1.0), (33, .0092, 7e-5, 9, 1.0), (38, .0052, 5.5e-5, 8, 1.0), (43, .0029, 4.5e-5, 8, 1.0)], act=.0066, rel=2e-4, wound=4),
            violin=dict(L=.328, s=[(55, .0028, 8e-5, 1.2, .25), (62, .0014, 6e-5, 1.2, .25), (69, .00078, 5e-5, 1.1, .25), (76, .00042, 4e-5, 1.0, .25)], act=.012, rel=1e-4, wound=0))

# =====================================================================================================================  the string
@njit(cache=True, fastmath=True)
def _run(N, h, kap, s1, s0, rho, steps, cc, ev, fx, fy, wf, nz, out):
    """explicit stiff lossy string. ev rows: start, end, kind, x, half width, target, ramp steps, shape, strength.  kind 0 a finger or nail holds the string at a height,
    1 a soft touch (friction; strength 1 swallows a wave whole, more reflects it), 2 pressed on a fret (silences what lies behind it), 3 a bow (target = its speed, strength = its force)"""
    k = 1.0 / FS; u = np.zeros(N + 1); up = np.zeros(N + 1); un = np.zeros(N + 1); M = ev.shape[0]; S = 16; act = np.full(S, -1, np.int64); W = np.zeros((S, 128)); I = np.zeros(S, np.int64); L = np.zeros(S, np.int64); ww = np.ones(S); y0 = np.zeros(S); nx = 0; m = (kap * k / (h * h)) ** 2; q = 2 * s1 * k / (h * h); n = 0; F = fx.shape[0]; lastv = 0.0
    while n < steps:
        while nx < M and ev[nx, 0] <= n:
            j = 0
            while j < S - 1 and act[j] >= 0: j += 1
            act[j] = nx; x, hw = ev[nx, 3], ev[nx, 4]
            if hw <= 1.0:
                x = min(max(x, 1.0), N - 1.001); i = int(x); I[j] = i; L[j] = 2; W[j, 0] = 1 - (x - i); W[j, 1] = x - i
            else:
                a = max(1, int(math.ceil(x - hw))); b = min(N - 1, int(math.floor(x + hw))); I[j] = a; L[j] = min(128, b - a + 1); t = 0.0
                for i in range(L[j]): W[j, i] = .5 + .5 * math.cos(math.pi * (a + i - x) / hw) + 1e-6; t += W[j, i]
                for i in range(L[j]): W[j, i] /= t
            t = 0.0; y = 0.0
            for i in range(L[j]): t += W[j, i] ** 2; y += W[j, i] * u[I[j] + i]
            ww[j] = t; y0[j] = y; nx += 1
        g = n / CR; gi = int(g); c = cc[gi] + (cc[gi + 1] - cc[gi]) * (g - gi); l = (c * k / h) ** 2; a = 1 / (1 + s0 * k); b = 1 - s0 * k
        for i in range(2, N - 1):
            d2 = u[i + 1] - 2 * u[i] + u[i - 1]; un[i] = (2 * u[i] - b * up[i] + l * d2 - m * (u[i + 2] - 4 * u[i + 1] + 6 * u[i] - 4 * u[i - 1] + u[i - 2]) + q * (d2 - up[i + 1] + 2 * up[i] - up[i - 1])) * a
        d2 = u[2] - 2 * u[1]; un[1] = (2 * u[1] - b * up[1] + l * d2 - m * (u[3] - 4 * u[2] + 5 * u[1]) + q * (d2 - up[2] + 2 * up[1])) * a
        d2 = u[N - 2] - 2 * u[N - 1]; un[N - 1] = (2 * u[N - 1] - b * up[N - 1] + l * d2 - m * (u[N - 3] - 4 * u[N - 2] + 5 * u[N - 1]) + q * (d2 - up[N - 2] + 2 * up[N - 1])) * a
        top = 0.0
        for j in range(S):
            e = act[j]
            if e < 0: continue
            if n >= ev[e, 1]: act[j] = -1; continue
            if ev[e, 2] == 2 and ev[e, 3] > top: top = ev[e, 3]
        for i in range(F):                                  # frets push one way only
            x = fx[i]
            if x <= top + .5: continue
            p = int(x); r = x - p; d = fy[i] - (1 - r) * un[p] - r * un[p + 1]
            if d > 0: d *= wf / ((1 - r) ** 2 + r * r); un[p] += d * (1 - r); un[p + 1] += d * r
        for j in range(S):
            e = act[j]
            if e < 0: continue
            i0 = I[j]; nw = L[j]; ty = ev[e, 2]; y = 0.0; r = min(1.0, (n + 1 - ev[e, 0]) / max(1.0, ev[e, 6])); r = r if ev[e, 7] == 0 else .5 - .5 * math.cos(math.pi * r)
            if ty == 1 or ty == 3:
                for i in range(nw): y += W[j, i] * (un[i0 + i] - up[i0 + i])
                if ty == 1: y *= -min(1.0, 2 * ev[e, 8] * r * ww[j]) / ww[j]
                else:                                       # stick while friction can hold the string, else slip with less friction the faster it goes
                    vb = ev[e, 5] * r * (1 + nz[n]); fb = ev[e, 8] * min(1.0, r * 3) * min(1.0, (ev[e, 1] - n) / 1500); G = k * ww[j] / (2 * rho * h); f = (vb - y / (2 * k)) / G; lim = fb * .8 if lastv == 0.0 else fb * (.3 + .5 / (1 + abs(lastv) / .1))
                    if abs(f) <= lim: lastv = 0.0
                    else: f = lim if f > 0 else -lim; lastv = vb - y / (2 * k) - G * f
                    y = f * k * k / (rho * h)
            else:
                for i in range(nw): y += W[j, i] * un[i0 + i]
                y = (y0[j] + (ev[e, 5] - y0[j]) * r - y) / ww[j]
                if ty == 2:
                    for i in range(1, i0): un[i] -= .06 * (un[i] - up[i])
            for i in range(nw): un[i0 + i] += W[j, i] * y
        out[n] = c * c * rho * un[N - 1] / h; t = up; up = u; u = un; un = t; n += 1
        if (n & 2047) == 0:                                 # asleep? jump to the next event
            t = 0.0; z = True
            for i in range(N + 1): t = max(t, abs(u[i] - up[i]))
            for j in range(S):
                if act[j] >= 0 and ev[act[j], 2] != 2: z = False
            if t < 1e-10 and z:
                e = steps if nx >= M else min(steps, int(ev[nx, 0]))
                for i in range(n, e): out[i] = out[n - 1]
                n = max(n, e)

class _String:
    """one string of an instrument: collects contacts and pitch, then renders the force on the bridge. Times in seconds, places in metres from the nut"""
    def __init__(s, inst, i, tuned, length_s, pre):
        D = _SET[inst]; s.D, s.L, s.pre, s.m0 = D, D["L"], pre, tuned; s.n = int((length_s + pre) * FS); home, s.rho, B, t1, t2 = D["s"][i]; s.B = B * 2 ** (-(tuned - home) / 6); s.t1, s.t2 = t1, t2
        s.ev, s.quiet = [], []; s.semi = np.zeros(s.n // CR + 3); s.ct = np.arange(len(s.semi)) * CR / FS - pre
    def x(s, fret): return s.L * (1 - 2 ** (-fret / 12))
    def low(s, x): return -(s.D["act"] * x + 1e-4)                                     # where a pressed string lies
    def rest(s, x, fret): xf = s.x(fret); return s.low(xf) * (s.L - x) / (s.L - xf) if fret else 0.0
    def add(s, t0, t1, kind, x, w, y=0.0, ramp=.001, cos=1, g=0.0): s.ev.append([max(0, (t0 + s.pre) * FS), (t1 + s.pre) * FS, kind, x, w, y, max(1, ramp * FS), cos, g])
    def fret(s, t0, t1, fret, ramp, cos=1): x = s.x(fret); s.add(t0, t1, 2, x - .002 * (s.L - x), 0, s.low(x), ramp, cos)    # set back a hair, as a saddle is, for the stiffness
    def bend(s, t0, t1, path, stay=False):
        a = np.array(path, float); q = (s.ct - t0) / max(t1 - t0, 1e-3); y = np.interp(q, a[:, 0], a[:, 1], left=0.0); m = (q >= 0) if stay else (q >= 0) & (q <= 1); s.semi[m] += y[m]
    def render(s, wf=.4, nz=None):
        k = 1 / FS; c0 = 2 * s.L * float(hz(s.m0)) / math.sqrt(1 + s.B); kap = c0 * s.L * math.sqrt(s.B) / math.pi; semi = sg.sosfiltfilt(sg.butter(1, 60, fs=FS / CR, output="sos"), s.semi) if s.semi.any() else s.semi; cc = c0 * 2 ** (semi / 12); cm = cc.max()
        s0 = 6.91 / s.t1; s1 = max(6.91 / s.t2 - s0, .1) / (TAU * 2500 / c0) ** 2; h = math.sqrt(.5 * (cm * cm * k * k + 4 * s1 * k + math.sqrt((cm * cm * k * k + 4 * s1 * k) ** 2 + 16 * kap * kap * k * k))) * 1.001; N = int(s.L / h); h = s.L / N
        ev = np.array(sorted(s.ev), float).reshape(-1, 9); ev[:, 3] /= h; ev[:, 4] /= h; f = np.array([s.x(j) for j in range(1, 21)]); out = np.zeros(s.n); _run(N, h, kap, s1, s0, s.rho, s.n, cc, ev, f / h, -(1.5 * s.D["act"] * f + s.D["rel"]), wf, np.zeros(1) if nz is None else nz, out)
        y = sg.sosfilt(sg.butter(2, 30, "high", fs=FS, output="sos"), out - out[0]); return sg.resample_poly(y, 1, 2)

# =====================================================================================================================  the body
_LOW = dict(steel=[(98, 22, .28, 1.7, .45, .12), (187, 28, .8, 1.1, .8, .2), (221, 26, .6, .55, .8, .3), (287, 24, .6, .3, .9, .5), (362, 26, .55, .2, 1, .6), (431, 28, .45, .15, 1, .8), (517, 28, .45, .1, 1, .9)],     # Hz, Q, then how well the bridge, thumb, knuckle, side reach it
            violin=[(276, 16, .8, 1, 1, 1), (410, 22, .4, 1, 1, 1), (448, 28, 1.0, 1, 1, 1), (538, 28, 1.1, 1, 1, 1), (690, 24, .5, 1, 1, 1)])
_LOW["bass"] = [(f * .72, *r) for f, *r in _LOW["steel"]]
@lru_cache(None)
def _body(kind, place):
    """what a push of 1 at `place` sounds like in front of the instrument, left and right, up to 10 kHz"""
    r = _rng("body", kind); low = _LOW[kind]; f, Q, g = [q[0] for q in low], [q[1] for q in low], [q[2 + place] for q in low]; hill = kind == "violin"
    while f[-1] < 10000:
        x = f[-1] + r.uniform(.4, 1.6) * min(70, 25 + f[-1] * .05); f.append(x); Q.append(r.uniform(22, 42)); a = r.lognormal(0, .4); o = math.log2(x / 600)
        g.append(a * ((.55 * 2 ** (-.12 * max(0, o)) * (1 + (1.6 * math.exp(-((math.log2(x / 2500)) / .5) ** 2) if hill else 0))) if place == 0 else .10 * 2 ** (-1.1 * o) if place == 1 else .75 * 2 ** (-.9 * max(0, o - .8)) if place == 2 else .9 * 2 ** (-.8 * max(0, o - 2.2))))
    f, Q, g = map(np.array, (f, Q, g)); n = n_(.45); s = r.choice([-1.0, 1.0], len(f)); out = []; w = np.clip(np.log2(f / 250) / 3, 0, 1)
    for c in (0, 1): out.append(_modes(n, f, g * s * (1 + w * .55 * r.standard_normal(len(f))), Q / (math.pi * f), np.full(len(f), math.pi / 2), float(SR)))
    y = np.stack(out); H = np.abs(np.fft.rfft(y, 1 << 16)); q = np.fft.rfftfreq(1 << 16, 1 / SR); return (y / H[:, (q > 90) & (q < 3000)].mean()).astype(F32)
def _wood(x, kind, place, width=.5):
    h = _body(kind, place); m = h.mean(0); return np.stack([sg.oaconvolve(x, m + (c - m) * 2 * width)[:len(x)] for c in h])
_HITS = dict(thumb="thumb", knuckle="knuckle", nails="nails", brush="brush", kick="thumb", tom="thumb", snare="knuckle", clap="knuckle", rim="knuckle", hat="nails", phat="nails", shaker="brush", ohat="brush")
def _push(kind, v, r):
    """the force of a hand on the wood -> (mono 48 kHz, place)"""
    def half(ms): n = max(3, n_(ms / 1000)); return np.sin(np.pi * (np.arange(n) + .5) / n)
    if kind == "thumb": a = half(5.5 - 2 * v); y = np.zeros(n_(.03)); y[:len(a)] = a; z = flt(_noise(n_(.012), r, 1)[0], "band", [900, 4000], 1) * np.exp(-np.arange(n_(.012)) / n_(.0025)); y[:len(z)] += .05 * v * z; return y * .145 * v ** 1.3, 1
    if kind == "knuckle": a = half(1.5 - .7 * v) + 0; y = np.zeros(n_(.02)); y[:len(a)] = a; return y * .7 * v ** 1.3, 2
    if kind == "nails":
        y = np.zeros(n_(.07)); t = 0.0
        for j in range(4): a = half(r.uniform(.12, .3)); i = n_(t); y[i:i + len(a)] += a * (.55 + .15 * j) * r.uniform(.8, 1.1); t += r.uniform(.007, .012) * (1.3 - .5 * v)
        return y * 1.1 * v ** 1.3, 3
    if kind == "brush": n = n_(.16); e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5; return flt(_noise(n, r, 1)[0], "band", [500, 7000], 1) * e * .7 * v ** 1.3, 3
    raise ValueError(f"hit: {kind!r}: thumb, knuckle, nails or brush")
def _scrape(d, v, r):
    """a nail over the windings: one tick per turn of wire, 2600 to the metre, the speed of a hand"""
    n = n_(d); q = np.linspace(0, 1, n); sp = (.12 + .5 * v) * (.55 + .45 * np.sin(np.pi * q) ** .7) * (1 + .12 * np.interp(q, np.linspace(0, 1, 9), r.standard_normal(9))); ph = np.cumsum(sp * 2600 / SR); k = np.nonzero(np.diff(np.floor(ph)) > 0)[0]
    y = np.zeros(n); y[k] = r.uniform(.4, 1, len(k)); y = flt(y, "high", 500, 1) + .25 * flt(_noise(n, r, 1)[0], "band", [1500, 9000], 1); y = y + .8 * flt(y, "band", [1700, 2300], 1); return _fades(y * np.sqrt(sp / sp.max()), .008, .03)
def hit(kind="thumb", v=.8, seed=0):
    """one hand on the guitar's wood -> (n,2)"""
    x, pl = _push(_HITS.get(kind, kind), v, _rng("hit", kind, seed)); return _ceil(_wood(np.pad(x, (0, n_(.4))), "steel", pl).T.astype(F32))
def scratch(d=.4, v=.6, seed=0): return _ceil((_wood(np.pad(_scrape(d, v, _rng("scr", seed)), (0, n_(.2))), "steel", 0) * (.3 + v)).T.astype(F32))
def hits(grid, rows, at=0.0, unit=.25, vel=.8, meter="4/4", bars=None, **k):
    """percussion for the body, written like drums"""
    from .machines import Meter
    return _write(grid, Meter(meter, bars), rows, at, unit, vel, **k)

# =====================================================================================================================  the player
def _open(tuning, capo, inst):
    T = ["E1", "A1", "D2", "G2"] if inst == "bass" and tuning == "standard" else TUNINGS[tuning] if isinstance(tuning, str) and tuning in TUNINGS else tuning
    if isinstance(T, str) or len(T) != len(_SET[inst]["s"]): raise ValueError(f"guitar: tuning {tuning!r}: one of {', '.join(TUNINGS)} or {len(_SET[inst]['s'])} notes, lowest first")
    return [float(_p(q)) + capo for q in T]
def open_strings(tuning="standard", capo=0, inst="steel"): return _open(tuning, capo, inst)
def harmonics(tuning="standard", capo=0, inst="steel"):
    O = _open(tuning, capo, inst); return sorted((round(o + 12 * math.log2(m), 2), len(O) - i, m) for i, o in enumerate(O) for m in range(2, 8))
def guitar(notes, length_s, tuning="standard", capo=0, inst="steel", nail=.5, spot=.13, ring=False, body=1.0, pickup=.3, squeak=.25, hits=None, human=.4, width=.5, seed=0, gain=1.0):
    """see the module docstring"""
    if inst not in ("steel", "bass"): raise ValueError("guitar: inst is 'steel' or 'bass'")
    O = _open(tuning, capo, inst); K = len(O); r = _rng("guitar", seed); pre = .06; D = _SET[inst]; S = [_String(inst, i, o, length_s, pre) for i, o in enumerate(O)]; N = n_(length_s); scale = 2 ** (-capo / 12)
    if capo:
        for s in S: s.L *= scale
    off = [0.0] * K; busy = [-9.0] * K; hand = 2.0; last = None; plan = []; extra = np.zeros(N + n_(.5))
    kind = lambda q: {"finger": "pluck", "pick": "pluck", "pull": "ham", "hammer": "ham", "slide": "pluck"}.get(q.art.get("tech", "pluck"), q.art.get("tech", "pluck")); todo = sorted([q for q in notes if q.t < length_s and q.d > 0], key=lambda q: (q.t, q.p))
    for z, a in enumerate(todo):
        A = a.art; tech = kind(a); after = z + 1                             # the pitches that will be hammered and pulled from this one
        while after < len(todo) and kind(todo[after]) == "ham" and "string" not in todo[after].art: after += 1
        reach = [a.p] + [q.p for q in todo[z + 1:after]]
        if tech not in ("pluck", "pop", "slap", "ghost", "ham", "tap", "harm", "slapharm", "scratch"): raise ValueError(f"guitar: unknown tech {tech!r}")
        if tech == "ham" and last is None: tech = "tap"
        want = K - int(A["string"]) if "string" in A else None; node = 0; fr = 0
        if want is not None and not 0 <= want < K: raise ValueError(f"guitar: string {A['string']}: 1 to {K}")
        if tech in ("harm", "slapharm"):
            C = [(m + (6 if busy[i] > a.t + .02 else 0), i, m) for i in range(K) for m in range(2, 8) if abs(O[i] + off[i] + 12 * math.log2(m) - a.p) < .35 and want in (None, i)]
            if C: _, i, node = min(C)
        if tech == "ham": last = next((q for q in reversed(plan) if q["i"] == want), last) if want is not None else last; i = last["i"]; fr = round(a.p - O[i] - off[i])
        elif tech == "scratch": i = want if want is not None else min(range(D["wound"]), key=lambda j: abs(O[j] - a.p))
        elif not node:
            q = a.p - 12 if tech in ("harm", "slapharm") else a.p; C = []
            for j in range(K):
                f = round(q - O[j] - off[j]); f = min(max(f, 0), 12) if tech == "ghost" else f
                if (tech == "tap") <= f <= 19 and want in (None, j) and (len(reach) == 1 or min(reach) - O[j] - off[j] > -.5 and max(reach) - O[j] - off[j] < 19.5): C.append((40 * (busy[j] > a.t + .02) + (abs(f - hand) * .5 if f else .6) + .25 * f + (6 if tech in ("harm", "slapharm") and f > 7 else 0), j, f))
            if not C and tech in ("harm", "slapharm"): raise ValueError(f"guitar: no harmonic sounds {a.p:.1f} at {a.t:.2f} s here; strings.harmonics(tuning, capo) lists them")
            if not C and tech == "tap": raise ValueError(f"guitar: nothing to tap for {a.p:.1f} at {a.t:.2f} s: a tap needs a fret above the open string")
            if not C: raise ValueError(f"guitar: {a.p:.1f} at {a.t:.2f} s (with what is hammered from it) is not on {'string ' + str(A['string']) if want is not None else 'any string'} of this tuning ({O[0]:.0f} to {O[-1] + 19:.0f})")
            _, i, fr = min(C); node = -2 if tech in ("harm", "slapharm") else 0
        if not 0 <= fr <= 20: raise ValueError(f"guitar: {a.p:.1f} at {a.t:.2f} s cannot be reached from the note before on the same string")
        true = O[i] + off[i] + (12 * math.log2(node) if node > 0 else fr + (12 if node == -2 else 0)); j = dict(i=i, fr=fr, node=node, tech=tech, a=a, t=a.t + (human * .0025 * float(np.clip(r.standard_normal(), -2, 2)) if human else 0), fix=0.0 if tech in ("ghost", "scratch") else a.p - true, sp=float(A.get("spot", spot)) + human * .008 * r.standard_normal(), jit=r.random())
        if A.get("peg"): off[i] += float(A["peg"][-1][1])
        if fr: hand += (min(fr, 12) - hand) * .5
        busy[i] = a.t + a.d; plan.append(j); last = j
    for i, s in enumerate(S):
        P = [q for q in plan if q["i"] == i]; prev = None
        for z, q in enumerate(P):
            a, t, fr, v, A = q["a"], q["t"], q["fr"], float(np.clip(q["a"].v, .03, 1)), q["a"].art; nx = P[z + 1] if z + 1 < len(P) else None; tech = q["tech"]; end = t + a.d
            if tech == "scratch": x = _scrape(a.d, v, r) * .7 * (.3 + v); k = n_(max(0, t)); extra[k:k + len(x)] += x[:len(extra) - k]; s.add(t, t + a.d, 1, s.L * .5, .03, g=.2); continue
            if ring: end = length_s + 1
            linked = nx is not None and nx["tech"] == "ham" and nx["t"] - end < .15; stop = end
            if nx is not None: stop = min(end, nx["t"] - .014) if not linked else (nx["t"] + nx["a"].d if nx["fr"] > fr else nx["t"] - .0045)
            stop = max(stop, t + .02); fe = stop                              # fe: until when the finger presses
            if fr and not linked:
                if nx is not None and nx["fr"] == fr and nx["t"] - stop < .4: fe = max(stop, nx["t"] - .003)
                else:                                                         # it lifts gently, or the string would snap back with a click
                    e = stop + .035 if nx is None else max(min(stop + .035, nx["t"] - .004), stop + .006); x = s.x(fr); s.add(stop, e, 0, x - .002 * (s.L - x), .006, 0.0, e - stop)
            xs = s.x(fr); Lv = s.L - xs; xp = s.L - min(q["sp"], Lv * .45); nl = float(np.clip(A.get("nail", nail) + 1.1 * (v - .7), 0, 1)); wid = (.032 - .029 * nl)
            mv = tech not in ("ham", "tap"); sf = int(round(A.get("slide_from", 0))) if fr else 0
            if fr and mv:                                                     # the finger is down before the string is struck
                if sf and 0 < fr + sf <= 20:
                    T = min(.03 + .02 * abs(sf), .3); steps = np.linspace(fr + sf, fr, abs(sf) + 1); tt = t + T * np.arange(1, abs(sf) + 1) / abs(sf); s.fret(t - .012, tt[0], fr + sf, .009)
                    for w in range(1, len(steps)): s.fret(tt[w - 1] - .002, tt[w] if w + 1 < len(steps) else fe, int(round(steps[w])), .002)
                else: s.fret(t - .012, fe, fr, .009)
            if sf: xp = s.L - min(q["sp"], (s.L - s.x(fr + sf)) * .45); fr0 = fr + sf
            else: fr0 = fr
            if tech in ("pluck", "pop", "ghost") or tech == "harm":
                amp = (.15 + 1.25 * v ** 1.4) * 1e-3 if tech != "pop" else (.9 + 2.4 * v ** 1.3) * 1e-3; amp *= 1 + human * .1 * (q["jit"] - .5); s.add(t - .008, t, 0, xp, max(wid, .001) if tech != "pop" else .010, s.rest(xp, fr0) + amp, .0075)
                if tech == "ghost": s.add(t - .012, t + .14, 1, s.L * .30, .035, g=1); s.add(t - .001, t + .14, 1, s.L * .43, .03, g=1); s.add(t - .001, t + .14, 1, s.L * .19, .02, g=1)
            if tech == "slap": s.quiet.append((t - .001, 1e9 if nx is None else nx["t"] - .001)); x = s.L - .19 * (s.L / .648); sp = .5 + 1.7 * v; dy = -(1.5 * s.D["act"] * x + 5e-4); s.add(t - .0004, t + .0055 - .002 * v, 0, x, .009, dy, abs(dy) / sp, 0)
            if q["node"]:                                                     # a fingertip rests on the node, then leaves
                Lh = s.L if q["node"] > 0 else Lv; m = abs(q["node"]); x = s.L - Lh * (1 - 1 / m)
                if tech == "slapharm": xh = x + .055 * Lh / m; sp = .6 + 1.6 * v; dy = -(1.5 * s.D["act"] * xh + 3e-4); s.add(t - .0004, t + .003, 0, xh, .006, dy, abs(dy) / sp, 0); s.add(t + .003, t + .075, 1, x, .006, g=.3)
                else: s.add(t - .01, t + .10, 1, x, .005, g=.3)
            if tech == "tap" or tech == "ham" and (prev is None or fr > prev["fr"]): sp = (.4 + 2.2 * v) * (1.4 if tech == "tap" else 1); s.fret(t - .0003, fe, fr, abs(s.low(xs)) / sp, 0); s.add(t, t + .012, 1, xs + .008, .008, g=.4 if tech == "ham" else .1)
            elif tech == "ham":                                               # pull-off: the leaving finger plucks, the lower one is already there
                if fr: s.fret(t - .012, fe, fr, .009)
                x = s.x(prev["fr"]); s.add(t - .005, t, 0, x, .012, s.rest(x, fr) + (.1 + .5 * v) * 1e-3, .0045)
            if A.get("mute"): s.add(t - .004, stop, 1, s.L - .03, .026, g=.01 + .6 * float(A["mute"]) ** 2)
            if not linked:                                                    # the hand stops the string, and is off it before the next note
                e = stop + .07 if nx is None else min(stop + .07, nx["t"] - .006)
                if e > stop: s.add(stop, e, 1, max(xs + .01, s.L * .12), .03, ramp=.025, g=.5); s.add(stop, e, 1, s.L - .16, .015, ramp=.025, g=.5)
            if q["fix"]: s.bend(t - .012, max(stop, t + .02), [(0, q["fix"]), (1, q["fix"])])
            if A.get("bend"): s.bend(t, t + a.d, A["bend"])
            if A.get("peg"): s.bend(t, t + a.d, A["peg"], True)
            if A.get("vib"): c = s.ct - t; dl = A.get("vib_delay", .18); m = (c > 0) & (c < a.d); s.semi[m] += (.5 * A["vib"] * np.clip((c - dl) / .25, 0, 1) * np.sin(TAU * A.get("vib_rate", 5.3) * c))[m]
            if squeak and prev is not None and i < D["wound"] and fr and prev["fr"] and abs(fr - prev["fr"]) >= 2 and mv and t - prev["t"] > .12 and r.random() < .8:
                dl = float(np.clip((t - prev["t"]) * .4, .05, .14)); x = _scrape(dl, .3 + .06 * abs(fr - prev["fr"]), r) * .22 * squeak; k = n_(max(0, t - .014 - dl)); extra[k:k + len(x)] += x[:len(extra) - k]
            prev = q
    F = np.zeros(N + n_(.5)); p = n_(pre)
    for s in S:
        if s.ev:
            y = s.render(); g = np.ones(len(y))
            for a, b in s.quiet: g[max(0, n_(a) + p):max(0, min(len(g), n_(min(b, length_s + 1)) + p))] = .48    # the thumb hits far harder than a finger plucks: keep both on one fader
            y = y * uniform_filter1d(g, 97); F[:min(len(F), len(y) - p)] += y[p:p + len(F)]
    F = F * .10 * (2.0 if inst == "bass" else 1) + extra * .3; x = _shelf(_wood(F, inst, 0, width), 1800, 8) * body; dry = sg.sosfilt(sg.butter(1, 100, "high", fs=SR, output="sos"), F); dry = flt(dry, "low", 9000, 1); x = _shelf(x + dry * pickup * 1.4, 130, 0 if inst == "bass" else -5, "low")
    if hits:
        B = {}
        for e in hits:
            if e[0] >= length_s: continue
            y, pl = _push(_HITS.get(e[1], e[1]), float(np.clip(e[2], .03, 1)), r); k = n_(max(0, e[0])); b = B.setdefault(pl, np.zeros(N + n_(.5))); b[k:k + len(y)] += y[:len(b) - k]
        for pl, b in B.items(): x = x + _wood(b, inst, pl, width)
    x = _ceil((x[:, :N].T * gain).astype(F32), .95, .75); return np.ascontiguousarray(_fades(x.T, 0, .008).T, F32)

def bowed(notes, length_s, force=.5, spot=.032, vib=.25, vib_rate=5.6, noise=.3, seed=0, width=.5, gain=1.0):
    """see the module docstring"""
    body = "violin"
    D = _SET[body]; r = _rng("bow", seed); pre = .05; O = [q[0] for q in D["s"]]; S = [_String(body, i, o, length_s, pre) for i, o in enumerate(O)]; N = n_(length_s); ns = sorted([q for q in notes if q.t < length_s and q.d > 0], key=lambda q: q.t); groups = []
    for q in ns:
        g = groups[-1] if groups else None; e = g[-1].t + g[-1].d if g else -9
        if q.p < O[0] - .5: raise ValueError(f"bowed: {q.p:.1f} at {q.t:.2f} s is under the lowest string of the {body}")
        if g and q.t - e < .03 and not q.art.get("bow"): g.append(q)
        else: groups.append([q])
    side = 1
    for z, g in enumerate(groups):
        lo = min(q.p for q in g); i = max(j for j, o in enumerate(O) if o <= lo + .5); s = S[i]; t0 = g[0].t; t1 = max(q.t + q.d for q in g)
        if z + 1 < len(groups): t1 = min(t1, groups[z + 1][0].t - .004)
        t1 = max(t1, t0 + .04); v = float(np.clip(np.mean([q.v for q in g]), .05, 1)); fr = [int(round(q.p - s.m0)) for q in g]; vb = side * (.036 + .2 * v); side = -side; sh = min(fr) if fr else 0; Lv = s.L - s.x(sum(fr) / len(fr))
        s.add(t0 - .004, t1, 3, s.L - spot * (Lv / s.L) ** .8, .004, vb, .05, 1, (.35 + .55 * force) * (.2 + v) * (s.rho / .0008) ** .35)
        for w, q in enumerate(g):
            e = g[w + 1].t if w + 1 < len(g) else t1 + .05
            if fr[w]: s.fret(q.t - (.01 if w == 0 else .002), e + (.004 if w + 1 < len(g) else 0), min(fr[w], 24), .006)
            # a firm bow drags the pitch down up high; a player hears it and leans up
            lean = (.35 + .55 * force) ** 2 / 39 * float(np.clip((q.p - 60) * .3, 0, 9)); s.bend(q.t - .01, e, [(0, q.p - s.m0 - fr[w] + lean)] * 2); d = max(e - q.t, .02); sf = q.art.get("slide_from")
            if sf: s.bend(q.t, q.t + min(.12, d), [(0, sf), (.3, sf), (1, 0)])
            if q.art.get("bend"): s.bend(q.t, q.t + q.d, q.art["bend"])
            c = s.ct - q.t; m = (c > 0) & (c < d); dp = q.art.get("vib", vib); s.semi[m] += (.5 * dp * np.clip((c - min(.2, d * .3)) / .25, 0, 1) * np.sin(TAU * vib_rate * c * (1 + .03 * np.sin(1.7 * c + z))))[m]
    F = np.zeros(N + n_(.3)); p = n_(pre)
    for s in S:
        if s.ev: y = s.render(nz=noise * .12 * flt(r.standard_normal(s.n), "low", 5000, 1)); F[:min(len(F), len(y) - p)] += y[p:p + len(F)]
    x = _wood(F, body, 0, width)[:, :N] * .27 * gain; return np.ascontiguousarray(_fades(_ceil(x.T.astype(F32), .95, .75).T, 0, .02).T, F32)

# =====================================================================================================================  basses that talk and turn
_VOW = dict(a=(730, 1090, 2440, 0, -4, -12), e=(530, 1840, 2480, 0, -7, -10), i=(280, 2250, 2950, 0, -10, -12), o=(500, 850, 2400, 0, -5, -20), u=(310, 800, 2240, 0, -10, -26), w=(290, 640, 2200, -2, -14, -30), y=(265, 2200, 3000, -3, -12, -14), r=(470, 1250, 1650, 0, -4, -7),
            l=(360, 1100, 2600, -2, -12, -14), m=(240, 1050, 2200, -6, -24, -30), n=(260, 1500, 2500, -6, -22, -26), h=(600, 1300, 2500, -8, -10, -14), A=(690, 1700, 2450, 0, -5, -9), U=(620, 1190, 2400, 0, -6, -14))          # F1 F2 F3 and their dB
_HISS = dict(s=(6500, .09, 1), S=(3000, .09, 1), f=(5000, .07, .45), t=(5200, .035, 1), k=(2200, .04, 1), p=(900, .03, .8), b=(500, .02, .5), d=(4000, .02, .5), g=(1800, .025, .5))      # noise centre, seconds, level; the stops shut the mouth first
def _bands(x, ce, N):
    """raised-cosine bands on a log scale that add back up to x"""
    n = x.shape[-1]; fr = np.fft.rfftfreq(N, 1 / SR); X = np.fft.rfft(x, N); lf = np.log2(np.maximum(fr, 1)); lc = np.log2(ce); pos = np.interp(lf, lc, np.arange(len(ce)))
    for i in range(len(ce)): yield i, np.fft.irfft(X * np.cos(np.pi / 2 * np.clip(np.abs(pos - i), 0, 1)) ** 2, N)[..., :n]
def _env(z, f): return np.sqrt(np.maximum(sg.sosfiltfilt(sg.butter(1, f, fs=SR, output="sos"), z * z), 0) + 1e-12)
def _speak(ns, words, ce, n, form):
    """what a mouth saying the words does to every band -> (bands, n at 1 kHz), hiss (n at 48 kHz)"""
    m = n * 1000 // SR + 2; E = np.full((len(ce), m), 1e-4); r = _rng("say"); hiss = np.zeros(n)
    for w, q in enumerate(ns):
        W = str(q.art.get("word", words[w % len(words)] if words else "a")); bad = [c for c in W if c not in _VOW and c not in _HISS]
        if bad or not W: raise ValueError(f"say: {W!r}: letters {''.join(_VOW)} and {''.join(_HISS)}")
        fix = sum(_HISS[c][1] + (.03 if c in "tkpbdg" else 0) for c in W if c in _HISS); vo = [c for c in W if c in _VOW]; wt = {c: 2.4 if c in "aeiouAU" else 1.0 for c in vo}; room = max(q.d - fix, q.d * .4); k = min(1, (q.d - room) / fix) if fix else 1; un = room / max(sum(wt[c] for c in vo), 1); t = q.t; F = []; T = []
        for c in W:
            if c in _VOW: F.append(_VOW[c]); T.append((t + un * wt[c] * .5)); t += un * wt[c]
            else:
                f, d, g = _HISS[c]; shut = .03 * k if c in "tkpbdg" else 0; a, b = n_(t), min(n, n_(t + shut + d * k)); i = min(n, n_(t + shut))
                if b > i + 8: z = flt(_noise(b - i, r, 1)[0], "band", [f * .7, min(f * 1.8, 16000)], 1); hiss[i:b] += z / (np.abs(z).max() + 1e-9) * g * q.v * (np.sin(np.pi * np.linspace(0, 1, b - i)) if not shut else np.exp(-np.linspace(0, 4, b - i)))
                T.append(None); F.append((t, t + shut + d * k)); t += shut + d * k
        P = [(a, b) for a, b in zip(T, F) if a is not None]; tt = np.arange(m) / 1000; on = (tt >= q.t) & (tt < q.t + q.d)
        if P:
            a = np.array([z[1] for z in P], float); x = np.array([z[0] for z in P]); f = np.array([np.exp(np.interp(tt[on], x, np.log(a[:, j]))) for j in range(3)]) * form; g = np.array([10 ** (np.interp(tt[on], x, a[:, 3 + j]) / 20) for j in range(3)]); bw = (.17, .12, .11); e = np.full((len(ce), on.sum()), .006)
            for j in range(3): e += g[j] * (1, 1.5, 1.6)[j] / (1 + ((ce[:, None] / f[j] - f[j] / ce[:, None]) / bw[j] / 2) ** 2)
            for a_, b_ in zip(T, F):
                if a_ is None: e *= np.where((tt[on] >= b_[0]) & (tt[on] < b_[1]), .03, 1)
            E[:, on] = e * q.v
    return np.array([np.convolve(np.pad(e, 6, "edge"), np.hanning(15)[1:-1] / 7, "same")[6:-6] for e in E]), hiss
def _line(notes, length_s, glide):
    from . import bass as B
    return B._Line(notes, length_s, glide, .004, .03)
def _finish(y, L, sub, gain, top=120):
    """mono sine under 120 Hz, the voice above it, a soft ceiling"""
    n = L.N; f = np.where(L.f > 116, L.f / 2, L.f); ph = TAU * np.cumsum(f) / SR; g = L.env * (.4 + .6 * L.v); s = (np.sin(ph) + .15 * np.sin(2 * ph + .3)) * g; y = sg.sosfiltfilt(sg.butter(2, top, "high", fs=SR, output="sos"), y, axis=-1); on = L.env > .5
    lv = lambda z: math.sqrt(float((z[..., on] ** 2).mean()) + 1e-12) if on.any() else 1.0
    return _ceil(((y * .13 / lv(y) + s * .16 * sub / lv(s)) * gain).T.astype(F32), .95, .7)
def say(notes, length_s, words="wow yeah", voice=None, at=0.0, clear=.6, sibil=.5, sub=1.0, carrier="saw", formant=1.0, glide=0.0, seed=0, gain=1.0):
    """see the module docstring"""
    from . import synth as S
    n = n_(length_s); ns = sorted([q for q in notes if q.t < length_s and q.d > 0], key=lambda q: q.t)
    if not ns: return np.zeros((n, 2), F32)
    L = _line(ns, length_s, glide); r = _rng("say", seed); ce = 120 * 2.0 ** (np.arange(28) / 4); ce = ce[ce < 13000]; N = int(2 ** math.ceil(math.log2(n + 4096)))
    if isinstance(carrier, str): c = S.osc("saw", L.f * 2 ** (.04 / 12)) + .8 * S.osc("saw", L.f * 2 ** (-.05 / 12), phase=.5) + .10 * r.standard_normal(n)
    else: c = np.asarray(carrier, float); c = c.mean(1) if c.ndim == 2 else c; c = np.pad(c[:n], (0, max(0, n - len(c))))
    if voice is not None:
        v = np.asarray(voice, float); v = v.mean(1) if v.ndim == 2 else v; V = np.zeros(n); i = n_(at); v = v[:max(0, n - i)]; V[i:i + len(v)] = v; V /= np.sqrt((v[np.abs(v) > .02 * np.abs(v).max()] ** 2).mean()) + 1e-9 if len(v) and np.abs(v).max() > 0 else 1; f = 14 + 34 * clear; E = [_env(b, min(f, ce[k] / 4)) for k, b in _bands(V, ce, N)]; hiss = flt(V, "high", 5200, 4) * .5
    else: e, hiss = _speak(ns, words.split() if isinstance(words, str) else list(words), ce, n, formant); x = np.arange(n) / SR * 1000; E = [np.interp(x, np.arange(len(q)), q) for q in e]
    y = np.zeros(n); pw = .8 + .45 * clear
    for k, b in _bands(c, ce, N):
        if ce[k] >= 110: y += b / (_env(b, 18) + 1e-3 * np.abs(c).max()) * E[k] ** pw
    y = y * L.env; on = L.env > .5; y = y / (math.sqrt((y[on] ** 2).mean()) + 1e-9) * .5; y = _drive(y, 1.0)[0]; y = y + sibil * 1.6 * hiss; w = flt(y, "high", 900, 1); d = n_(.009); q = np.roll(w, d); q[:d] = 0
    return _finish(np.stack([y + .22 * q, y - .22 * q]), L, sub, gain)
def _bass(name, notes, length_s):
    from . import bass as B
    if name in ("slap", "finger", "pick", "motown"): return B.electric(notes, length_s, name)
    f = dict(upright=B.upright, growl=B.growl, reese=B.reese, sub=B.sub, acid=B.acid, organ=B.organ_bass).get(name)
    if f is None: raise ValueError(f"turn: no bass {name!r}: slap finger pick motown upright growl reese sub acid organ, or audio")
    return f(notes, length_s)
def turn(notes, length_s, a="finger", b="growl", curve=None, lowcut=170.0, res=3, gain=1.0):
    """see the module docstring"""
    n = n_(length_s); X = []
    for z in (a, b): z = _bass(z, notes, length_s) if isinstance(z, str) else np.asarray(z, float); z = np.stack([z, z], 1) if z.ndim == 1 else z; X.append(np.pad(z[:n].astype(float), ((0, max(0, n - len(z))), (0, 0))).T)
    t = np.arange(n) / SR
    if curve is None: curve = [(0, 0), (length_s, 1)]
    if isinstance(curve, str):
        if curve != "note": raise ValueError("turn: curve is a number, [(seconds, 0..1), ...] or 'note'")
        c = np.zeros(n)
        for q in sorted(notes, key=lambda q: q.t): i, j = n_(q.t), min(n, n_(q.t + q.d)); c[i:j] = np.linspace(0, 1, max(0, j - i)); c[j:] = 1
        c = sg.sosfiltfilt(sg.butter(1, 40, fs=SR, output="sos"), c)
    else: c = np.full(n, float(curve)) if np.isscalar(curve) else np.interp(t, [q[0] for q in curve], [q[1] for q in curve])
    c = np.clip(c, 0, 1); m = np.clip((c - .25) / .5, 0, 1); m = m * m * (3 - 2 * m); wa, wb = np.cos(m * np.pi / 2), np.sin(m * np.pi / 2); N = int(2 ** math.ceil(math.log2(n + 4096))); ce = np.r_[30.0, 60 * 2.0 ** (np.arange(8 * res + 1) / res)]; ce = ce[ce < 16000]; out = np.zeros((2, n))
    for (i, x), (_, y) in zip(_bands(X[0], ce, N), _bands(X[1], ce, N)):
        f = float(np.clip(ce[i] / 6, 9, 45)); E = lambda z: np.sqrt(np.maximum(sg.sosfiltfilt(sg.butter(1, f, fs=SR, output="sos"), (z ** 2).mean(0)), 0) + 1e-9); q = np.clip(np.log(E(y) / E(x)), -3.2, 3.2); u = x * np.exp(q * c); out += u if ce[i] < lowcut else u * wa + y * np.exp(-q * (1 - c)) * wb
    return _ceil((out.T * gain).astype(F32), .95, .75)

# =====================================================================================================================  check
def _selftest():
    import time
    t00 = time.time(); bad = []
    def ok(name, c, v=""): print(f"[{time.time() - t00:5.1f}s] {'ok  ' if c else 'FAIL'} {name} {v}", flush=True); bad.extend([] if c else [name])
    def sane(x, sec=None): return x.ndim == 2 and x.shape[1] == 2 and x.dtype == F32 and bool(np.isfinite(x).all()) and .005 < float(np.abs(x).max()) <= .951 and (sec is None or len(x) == n_(sec))
    def spec(x, a, b): z = np.asarray(x, float).mean(1)[n_(a):n_(b)]; return np.fft.rfftfreq(1 << 20, 1 / SR), np.abs(np.fft.rfft(z * np.hanning(len(z)), 1 << 20))
    def cents(x, m, a=.15, b=1.0, r=1.5): f, S = spec(x, a, b); t = float(hz(m)); q = (f > t * 2 ** (-r / 12)) & (f < t * 2 ** (r / 12)); return 1200 * math.log2(f[q][S[q].argmax()] / t)
    def lvl(x, m, a=.15, b=1.0): f, S = spec(x, a, b); t = float(hz(m)); q = (f > t * .97) & (f < t * 1.03); return 20 * math.log10(S[q].max() + 1e-12)
    rms = lambda x, a, b: math.sqrt(float((x[n_(a):n_(b)] ** 2).mean()) + 1e-20); N = lambda p, d=1.5, v=.8, **k: Note(.1, d, _p(p), v, k); cen = lambda x: (lambda f, S: float((f * S ** 2).sum() / (S ** 2).sum()))(*spec(x, 0, len(x) / SR))
    guitar([N("E3", .1)], .3); X = lambda ns, L=2.0, **k: guitar(ns, L, human=0, **k)
    hi = lambda x: 10 * math.log10(float((flt(x.mean(1), "high", 2500) ** 2).sum() / (x ** 2).sum()))
    c = {}
    for q in "E2 F2 A2 C3 E3 A3 D4 G4 C5 E5".split(): x = X([N(q)]); c[q] = round(cents(x, _p(q), .2, 1.2), 1); bad.extend([] if sane(x, 2.0) else [q])
    ok("plucked notes in tune (cents)", max(map(abs, c.values())) < 10, c)
    c = [round(cents(X([N(_p(n) + f, string=s)]), _p(n) + f, .2, 1.2), 1) for s, n in ((6, "E2"), (4, "D3"), (1, "E4")) for f in (0, 3, 7, 12, 17)]; ok("low, middle and high string up to fret 17 (cents)", max(map(abs, c)) < 10, c)
    x = X([N("G3", 1.0)], 2.0); ok("a note stops after its length, ring=True lets it sound", rms(x, 1.35, 1.6) < .06 * rms(X([N("G3", 1.0)], 2.0, ring=True), 1.35, 1.6)); a, b = X([N("E2", v=.3)]), X([N("E2", v=1.0)]); ok("velocity: louder and brighter", rms(b, .1, .5) > 2.5 * rms(a, .1, .5) and hi(b) > hi(a) + 3, f"{hi(a):.0f} and {hi(b):.0f} dB above 2.5 kHz"); a, b = hi(X([N("E2")], nail=0)), hi(X([N("E2")], nail=1)); ok("nail brighter than flesh", b > a + 5, f"{a:.0f} and {b:.0f} dB above 2.5 kHz")
    x = flt(X([N("E3", 1.0), Note(1.2, .3, _p("G3"), .8, {"string": 4})]).mean(1), "high", 2500); a, b = np.abs(x[n_(.1):n_(.3)]).max(), np.abs(x[n_(1.102):n_(1.18)]).max(); ok("the finger leaves the string without a click", b < .2 * a, round(float(b / a), 3))
    # left hand and tapping
    on = lambda x, a: rms(x, a + .002, a + .03) / rms(x, a - .035, a - .005)
    for nm, p, q in (("hammer-on", "A3", "B3"), ("pull-off", "B3", "A3"), ("pull-off to the open string", "A3", "G3")):
        x = X([Note(.1, .5, _p(p), .8), Note(.6, .9, _p(q), .8, {"tech": "ham"})]); y = X([Note(.1, .5, _p(p), .8), Note(.6, .9, _p(q), .8)]); a, b = cents(x, _p(p), .2, .58), cents(x, _p(q), .66, 1.4); f = lambda z: float((flt(z.mean(1), "high", 3000)[n_(.59):n_(.62)] ** 2).mean()); ok(f"{nm}: right pitches", max(abs(a), abs(b)) < 12 and rms(x, .7, 1.0) > .1 * rms(y, .7, 1.0), f"{a:.1f} {b:.1f} cents, {20 * math.log10(rms(x, .7, 1.0) / rms(y, .7, 1.0)):.1f} dB to a new pluck, attack above 3 kHz {10 * math.log10(f(x) / f(y)):.1f} dB")
    x = X([N("E4", tech="tap", string=2)]); ok("tap from silence", sane(x) and abs(cents(x, 64)) < 10 and rms(x, .15, .5) > .1 * rms(X([N("E4", string=2)]), .15, .5), f"{cents(x, 64):.1f} cents, {20 * math.log10(rms(x, .15, .5) / rms(X([N('E4', string=2)]), .15, .5)):.1f} dB to a pluck")
    # harmonics
    for nm in ("harm", "slapharm"):
        for p, s, m in (("E3", 6, 2), ("D5", 4, 4), ("D5", 3, 3)): x = X([N(p, tech=nm, string=s)]); o = _p(p) - 12 * math.log2(m); d = lvl(x, _p(p), .25) - lvl(x, o, .25); ok(f"{nm}: partial {m} of string {s} sounds, not the open string", sane(x) and d > 15 and abs(cents(x, o + 12 * math.log2(m))) < 10, f"{d:.0f} dB over the fundamental, {cents(x, o + 12 * math.log2(m)):.1f} cents")
    x = X([N("A#4", tech="harm")]); ok("an artificial harmonic where no natural one fits", lvl(x, _p("A#4")) - lvl(x, _p("A#3")) > 15 and abs(cents(x, _p("A#4"))) < 10, round(lvl(x, _p("A#4")) - lvl(x, _p("A#3"))))
    # right hand noise
    hf = lambda x: float((flt(x.mean(1), "high", 2500)[n_(.09):n_(.2)] ** 2).sum() / (x.mean(1)[n_(.09):n_(.2)] ** 2).sum()); a, b, c = X([N("E2")]), X([N("E2", tech="slap")]), X([N("E2", v=1, tech="pop")]); ok("slap and pop crack on the frets", sane(b) and sane(c) and hf(b) > 1.3 * hf(a) and hf(c) > 1.3 * hf(a) and abs(cents(b, 40)) < 10, [round(q, 4) for q in (hf(a), hf(b), hf(c))])
    x = X([N("E2", tech="ghost")]); y = X([N("E2")]); ok("ghost is dead, mute is short", rms(x, .3, .6) < .1 * rms(y, .3, .6) and rms(X([N("E2", mute=.6)]), .6, 1) < .4 * rms(y, .6, 1), (round(rms(x, .3, .6) / rms(y, .3, .6), 3), round(rms(X([N("E2", mute=.6)]), .6, 1) / rms(y, .6, 1), 3)))
    H = {k: hit(k) for k in ("thumb", "knuckle", "nails", "brush")}; q = {k: round(cen(x)) for k, x in H.items()}; ok("body: thumb darker than knuckle darker than nails (Hz)", all(map(sane, H.values())) and q["thumb"] * 1.5 < q["knuckle"] < q["nails"] / 1.5, q); x = scratch(.4); f, S = spec(x, .05, .35); k = (f > 300) & (f < 8000); fl = lambda S: float(np.exp(np.log(S[k] ** 2 + 1e-20).mean()) / (S[k] ** 2).mean()); ok("scratch is noise, not a note", sane(x) and fl(S) > 20 * fl(spec(X([N("E3")]), .15, .45)[1]), (round(fl(S), 3), round(fl(spec(X([N("E3")]), .15, .45)[1]), 5)))
    # pegs, tunings
    x = X([Note(.1, 2.4, _p("E2"), .8, {"peg": [(0, 0), (.3, 0), (.6, -2), (1, -2)]}), Note(2.7, 1.2, _p("D2"), .8), Note(4.0, 1.2, _p("E2"), .8)], 5.4); c = [cents(x, 40, .15, .8), cents(x, 38, 1.7, 2.45), cents(x, 38, 2.8, 3.8), cents(x, 40, 4.1, 5.1)]; ok("a peg turned while the string rings: two semitones down, and it stays (cents)", max(map(abs, c)) < 10, np.round(c, 1))
    x = X([N("E4", 1.8, bend=[(0, 0), (.4, 0), (.5, 2), (1, 2)], string=2)]); ok("bend a whole tone", abs(cents(x, 66, 1.1, 1.8)) < 10, round(cents(x, 66, 1.1, 1.8), 1))
    for t in ("dadgad", "open_c"): o = open_strings(t); x = X([Note(.1 + 1.2 * i, 1.0, q, .8) for i, q in enumerate(o)], 7.4, tuning=t); c = [cents(x, q, .2 + 1.2 * i, 1.05 + 1.2 * i) for i, q in enumerate(o)]; ok(f"{t}: six open strings (cents)", max(map(abs, c)) < 10, np.round(c, 1))
    x = X([N("G2")], capo=3); ok("capo 3: the low string is a G", abs(cents(x, 43)) < 10 and open_strings("standard", 3)[0] == 43); x = X([N("A1")], inst="bass"); ok("acoustic bass", sane(x) and abs(cents(x, 33)) < 10, round(cents(x, 33), 1)); x = X([N("A3", 1.2, slide_from=-2)]); ok("slide arrives", abs(cents(x, 57, .4, 1.2)) < 12, round(cents(x, 57, .4, 1.2), 1))
    from .core import Grid
    from .machines import Meter
    g = Grid(110); m = Meter("7/8:2+2+3", 4); ns = [Note(g.sec(m.start(b) + k * .5), g.sec(.5), _p(q), .75, {} if k % 3 else {"tech": "slap"}) for b in range(4) for k, q in enumerate("D2 A3 D4 F#4 D2 A3 D4".split())]; hh = hits(g, {"thumb": "@", "nails": "..x."}, meter="7/8:2+2+3", bars=4); L = g.sec(m.total); t = time.time(); x = guitar(ns, L, "open_d", ring=True, hits=hh, seed=3); t = time.time() - t; ok("a part in 7/8 with body percussion", sane(x, L), f"{L:.1f} s of music in {t:.1f} s, peak {np.abs(x).max():.2f}"); ok("same seed, same guitar", np.array_equal(x, guitar(ns, L, "open_d", ring=True, hits=hh, seed=3)))
    y = guitar(ns, L, "open_d", ring=True, hits=hh, seed=3, gain=.4) / .4; ok("that part, slaps and thumbs and all, stays under the soft ceiling", float((np.abs(y) > .71).mean()) < .002 and np.abs(y).max() < 1.05, f"peak {np.abs(y).max():.2f} before it, {100 * float((np.abs(y) > .71).mean()):.2f} % above the knee"); ok("hits: a Meter keeps its own length", len({e[0] for e in hits(g, {"thumb": "@first"}, meter=m)}) == 4)
    a, b, c = (X([N(q, tech=k)], inst="bass") for q, k in (("E1", "pluck"), ("E1", "slap"), ("G2", "pop"))); ok("acoustic bass: slap and pop, in tune, the slap cracks", all(map(sane, (a, b, c))) and abs(cents(b, 28)) < 12 and abs(cents(c, 43)) < 12 and hf(b) > 1.3 * hf(a), (round(cents(b, 28), 1), round(cents(c, 43), 1), [round(hf(q), 4) for q in (a, b, c)]))
    x = X([N("C4")], capo=3); ok("a fretted note over a capo", abs(cents(x, 60)) < 10, round(cents(x, 60), 1)); ok("harmonics() lists what guitar plays", (64.0, 6, 4) in harmonics() and (50, 6, 2) in harmonics("dadgad") and len(harmonics()) == 36)
    chord = [Note(.1 + .01 * i, 1.5, _p(q), 1.0) for i, q in enumerate("E2 B2 E3 G#3 B3 E4".split())]; x = X(chord); ok("a full chord at full force does not clip", sane(x) and float((np.abs(x) > .94).mean()) < .001, round(float(np.abs(x).max()), 2))
    # bow
    bowed([N("A4", .1)], .3); c = {}
    for q in "G3 B3 D4 A4 C5 E5 A5".split(): x = bowed([N(q, 1.6)], 2.0, vib=0); c[q] = round(cents(x, _p(q), .4, 1.6), 1); bad.extend([] if sane(x, 2.0) else [f"bow {q}"])
    ok("bowed notes in tune (cents)", max(map(abs, c.values())) < 15, c); x = bowed([N("A4", 1.6)], 2.0, vib=0); q = [round(rms(y, .28, .4) / rms(y, 1.2, 1.6), 2) for y in (bowed([Note(.1, 1.6, m, v)], 2.0, vib=0) for m in (55, 62, 69, 76, 83) for v in (.3, .6, .95))]; ok("bow: speaks within .2 s and holds, soft or loud, low or high", .75 < min(q) and max(q) < 1.35, q); f, S = spec(x, .5, 1.5); h = [S[(f > 440 * k * .98) & (f < 440 * k * 1.02)].max() for k in range(1, 9)]; ok("bow: a full row of harmonics", min(h) > .003 * max(h), np.round(20 * np.log10(np.array(h) / max(h))))
    # say, turn
    ns = [Note(0, 1.0, _p("E1"), .9), Note(1.0, 1.0, _p("G1"), .9)]; x = say(ns, 2.1, "a i"); en = lambda x, lo, hi, a, b: (lambda f, S: 10 * math.log10((S[(f > lo) & (f < hi)] ** 2).sum()))(*spec(x, a, b)); d = (en(x, 850, 1300, .2, .8) - en(x, 1900, 2600, .2, .8)) - (en(x, 850, 1300, 1.2, 1.8) - en(x, 1900, 2600, 1.2, 1.8)); ok("say: 'a' and 'i' have their own mouths, the bass its notes", sane(x) and d > 12 and max(abs(cents(x, _p("E1"), .1, .95)), abs(cents(x, _p("G1"), 1.1, 1.95))) < 10, f"{d:.0f} dB apart")
    x = say([Note(0, 1.0, 28, .9)], 1.1, "sa"); ok("say: s is hiss before the vowel", en(x, 5000, 12000, 0, .08) > en(x, 5000, 12000, .4, .48) + 6); r = _rng("v"); v = flt(r.standard_normal(2 * SR), "band", [300, 3000]) * (np.sin(TAU * 2 * np.arange(2 * SR) / SR) > 0); x = say([Note(0, 2, 33, .9)], 2.0, voice=v); e = lambda z: np.sqrt(np.convolve(flt(np.asarray(z, float), "high", 400) ** 2, np.ones(960) / 960, "same"))[::480]; q = float(np.corrcoef(e(v), e(x.mean(1)))[0, 1]); ok("say: follows a voice", sane(x) and q > .8, round(q, 2))
    from . import bass as B
    ns = [Note(i * .5, .45, 33 + (0, 3, 5, 7)[i % 4], .85) for i in range(8)]; A, C = B.reese(ns, 4.0), B.organ_bass(ns, 4.0); bn = 60 * 2 ** np.arange(0, 8, .5); pr = lambda x, a, b: (lambda f, S: np.array([10 * math.log10((S[(f >= q) & (f < q * 1.42)] ** 2).mean() + 1e-12) for q in bn]))(*spec(x, a, b)); dist = lambda x, y, a, b: float(np.abs(pr(x, a, b) - pr(y, a, b)).mean())
    x = turn(ns, 4.0, A, C); d = [round(q, 1) for q in (dist(x, A, 0, .5), dist(x, C, 0, .5), dist(x, A, 3.5, 4), dist(x, C, 3.5, 4))]; z = turn(ns, 4.0, A, C, .5); lo = lambda x: rms(flt(x.T, "low", 110).T, 0, 4); ok("turn: starts as a, ends as b, no hole in the bass half-way", sane(x, 4.0) and d[0] < .5 * d[1] and d[3] < .5 * d[2] and lo(z) > .6 * min(lo(A), lo(C)), (d, round(lo(z) / min(lo(A), lo(C)), 2)))
    print("strings OK" if not bad else f"FAILED: {bad}"); return not bad
if __name__ == "__main__": sys.exit(0 if _selftest() else 1)
