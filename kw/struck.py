"""struck.py: things you hit, pluck or rub, made of the modes they ring in. No recordings needed. And learn(): give it ONE recording of a stroke on anything, and it becomes an instrument.
kw.keys has the sampled marimba, vibraphone, glockenspiel and harp, kw.deep.bell the big soft bells, kw.machines the drum kits: this is the shelf of odd things beside them.

    from kw import struck as K
    x = K.toypiano([Note(0, .3, 84, .7), Note(.4, .3, 81, .6)], 3)
    pot = K.learn("my_saucepan.wav"); y = K.ring([Note(0, 2, 60), Note(1, .2, 67)], 4, pot)        # the saucepan as a tuned instrument; a hand stops it when the note ends

INSTRUMENTS   fn(notes, length_s, ..., seed=0) -> (n, 2)
  toypiano(clack=1, soft=.5, off=1, width=.7)     C5 to F7. Hammers on steel rods (overtones at 6.3, 17.5, 34.4 times the note), a small wooden box, keys that clack; every key out of tune by up to 25 cents in
                                           its own fixed way (off=0: none)
  musicbox(tick=1, width=.5)               about C4 to C8. Iron teeth plucked by pins; the same tooth again is stopped first by the next pin
  timpani()                                D2 to C4. art roll=True: a roll over the length of the note that grows from `from` (.3) to v
  talking(dirt=.3, bells=.35)              an hourglass drum squeezed under the arm, G2 to D4: strokes slide into each other when they are less than .75 s apart. Write the melody of a spoken line and it says the line. art slide_from
  iron(kind="bar", ring=1, rust=1)         "bar": a bar in its rail, thud, note, rattle; "pipe": a small hard knock on a damped pipe. Every stroke lands somewhere else on it
  glass(cold=0, width=.35, ringing=2.6)    a wet finger on the rim: swells for two fifths of the note, then sinks. One glass per pitch. cold 0..1 or [(t, x), ...]: a few cents sharp, thin, with the squeak of the finger
  boom(midi=35, v=1, length=3.2) -> (n,)   one stroke on the great drum of an orchestra, floor included. Place it with core.place
  chain(events, length_s, heavy=.5)        links falling on links. events (t, dur, how many a second, v[, pan or (pan0, pan1)[, "fall" "rise" "whip" "even"]])
  hands(claps, length_s, people=FOUR)      people clapping, each with their own hands. claps = [(t, v, how many), ...] or [(t, v, [0, 2]), ...]: the first ones of `people`, or these.
      people = [(hollow 0..1, size 0..1, pan, early or late s, scatter s, level), ...]; FOUR sit around a kitchen table: one is on time, one early, one drags, one claps low and late
ONE RECORDING -> AN INSTRUMENT
  learn(x, pitch=None, keep=48) -> a thing      x = a path or an array at 48 kHz: one stroke, dry, left to ring (.3 s at least, 3 s for anything that rings long). pitch = the note it sounds, MIDI or name;
      ALWAYS SAY IT, in the octave that really sounds: None takes the lowest strong mode, and of ten recorded mallet and harp strokes that was a wrong note four times. With the right pitch they played
      within .1 cent, with the wrong octave up to 59 cents off; kw.check.pitch tells. thing["err"] = share of the first .15 s it could not explain (under .1 is good, over .4 is mostly noise).
  ring(notes, length_s, thing, grip=1, bright=0, wood=1, width=.3) -> (n, 2)     thing = one, or a list (several recordings: the nearest pitch is taken, neighbours take turns)
      Loud is brighter, no stroke is quite the same, low notes ring longer than high ones, and a hand closes on it when the note ends (grip 1 firm, .4 lazy; art ring=True lets it ring). wood = how much of the bare knock.
  strike(thing, pitch, dur, v=.8, ...) -> (n,)      a single stroke

LIMITS  Skin, wood, metal, glass and plucked strings can be learned; wind, bows and voices can't (they are not left to ring). More than an octave away from the recording it stops being the same object.
Check: python -m kw.struck"""
from __future__ import annotations
import math
import numpy as np, numba as nb, scipy.signal as ss
from scipy.ndimage import gaussian_filter1d
from .core import SR, Note, hz, midi, n_, p as _p
F32 = np.float32
_so = lambda k, f, o=2: ss.butter(o, f, k, fs=SR, output="sos")
def _side(x, pan): return np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * math.sqrt(2)
def _add(out, x, t, pan=0.0):
    i = n_(t); x = _side(x, pan) if x.ndim == 1 else x
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), len(out) - i)
    if m > 0: out[i:i + m] += x[:m]
def _modes(f, a, t60, ph, n, contact):
    """struck modes; contact = seconds the two things touch (short = bright)"""
    q = np.arange(n) / SR; out = np.zeros(n)
    for fi, ai, ti, pi_ in zip(*map(np.asarray, (f, a, t60, ph))):
        if 18 <= fi <= 21000: m = min(n, n_(ti * 1.25)); out[:m] += ai / (1 + (fi * contact * 2.2) ** 2) * np.sin(2 * np.pi * fi * q[:m] + pi_) * np.exp(-6.91 * q[:m] / ti)
    k = max(7, n_(min(.0012, contact))); out[:k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** 2; return out

# ---------------------------------------------------------------- iron
_BEAM = np.array([1, 2.756, 5.404, 8.933, 13.344, 18.64])
def _pipe(m, v, r):
    f0 = float(hz(m)); n = n_(1.6); pos = np.abs(np.cos(np.pi * np.arange(1, 7) * (.12 + .16 * r.random()))); f = np.r_[f0 * _BEAM * (1 + r.normal(0, .0004, 6)), f0 * .5, f0 * 1.0035, f0 * 2.0 * (1 + r.normal(0, .001))]; a = np.r_[np.array([1, .75, .55, .36, .22, .12]) * (.45 + .55 * pos), .3, .45, .22]
    y = _modes(f, a, np.r_[.85, .42, .24, .14, .09, .06, .5, .8, .5], r.uniform(-.3, .3, 9), n, .00005 + .00016 * (1 - v)) + _modes(r.uniform(140, 620, 7), .17 * np.ones(7), .05 + .05 * r.random(7), r.uniform(0, 6, 7), n, .0006)
    k = n_(.004); y[:k] += .5 * v * r.normal(0, 1, k) * np.exp(-np.arange(k) / SR / .0008); return y * .3 * v ** 1.5
def _bar(m, v, r, ring=1.0, rust=1.0):
    f0 = float(hz(m)); n = n_(3.8 * ring); pos = np.abs(np.sin(np.pi * np.arange(1, 7) * (.1 + .3 * r.random()))); f = np.r_[f0 * _BEAM, f0 * 2 * (1 + r.normal(0, .002)), f0 * .502, f0 * _BEAM[1:4] * (1.006 + .004 * r.random(3))]; a = np.r_[np.array([1, .8, .62, .45, .3, .2]) * (.35 + .65 * pos), .4, .38, .3, .25, .2]
    y = _modes(f, a, np.r_[3., 1.9, 1.1, .7, .45, .3, 1.6, 1.4, 1.7, 1., .6] * ring, r.uniform(-.4, .4, len(f)), n, .0001 + .00035 * (1 - v)); rail = np.sort(r.uniform(70, 900, 16)); y += _modes(rail, .3 * (300 / (300 + rail)), (.25 + .5 * r.random(16)) * ring, r.uniform(0, 6, 16), n, .0014)        # the whole rail shudders
    e = np.exp(-np.arange(n) / SR / .16) * v; buzz = np.maximum(0, y * 1.6 - .35 * e) - np.maximum(0, -y * 1.6 - .5 * e); y = y + rust * .5 * ss.sosfilt(_so("hp", 1800), buzz); y[-240:] *= np.linspace(1, 0, 240); return y * .34 * v ** 1.4
def iron(notes, length_s, kind="bar", ring=1.0, rust=1.0, width=.4, seed=0):
    out = np.zeros((n_(length_s), 2)); r = np.random.default_rng(seed)
    for q in sorted(notes, key=lambda q: q.t): x = _bar(q.p, q.v, r, ring, rust) if kind == "bar" else _pipe(q.p, q.v, r); _add(out, x, q.t, width * np.clip((q.p - 60) / 24 + r.normal(0, .1), -1, 1))
    return out.astype(F32)

def chain(events, length_s, heavy=.5, seed=0):
    q = np.random.default_rng(7); lo = 950 / (1 + heavy) ** .8; L = []
    for _ in range(60): f = lo * np.exp(q.uniform(0, np.log(12), 9)); L.append(_modes(f, q.uniform(.3, 1, 9) * (f / lo) ** -.25, (.10 + .16 * q.random(9)) * (1 + .8 * heavy) * (lo * 2 / f) ** .4, q.uniform(0, 6, 9), n_(.35 + .2 * heavy), .00002 + .00005 * heavy) * .2)
    r = np.random.default_rng(seed); out = np.zeros((n_(length_s), 2))
    for ev in events:
        t, d, rate, v = ev[:4]; pan = ev[4] if len(ev) > 4 else (-.3, .3); pan = pan if isinstance(pan, tuple) else (pan, pan); sh = ev[5] if len(ev) > 5 else "fall"; k = max(1, int(rate * d))
        for x in (np.sort(r.random(k)) if sh != "whip" else r.random(k) ** 2.2): g = {"fall": (1 - x) ** .8, "rise": x ** 1.3, "whip": math.exp(-x * 3.), "even": .75}[sh] * r.uniform(.25, 1) * v; _add(out, L[int(r.integers(60))] * g, t + x * d, pan[0] + (pan[1] - pan[0]) * x + r.normal(0, .06))
        if sh == "whip": _add(out, _bar(47 + r.integers(5), v * .5, r, .25) * .6, t, pan[0])
    return out.astype(F32)

def musicbox(notes, length_s, tick=1.0, width=.5, seed=0):
    out = np.zeros((n_(length_s), 2)); r = np.random.default_rng(seed); N = sorted(notes, key=lambda q: q.t); nx = {}; again = {}
    for i in range(len(N) - 1, -1, -1): again[i] = nx.get(N[i].p, 1e9); nx[N[i].p] = N[i].t
    for i, q in enumerate(N):
        f0 = float(hz(q.p + r.normal(0, .012))); n = n_(1.5); y = _modes(np.array([1, 2.003, 3.01, 6.27, 6.31, 11.1, 17.55]) * f0, np.array([1, .34, .2, .3, .2, .1, .08]) * (1 + r.normal(0, .12, 7)) * np.r_[1, 1, 1, q.v, q.v, q.v, q.v], np.array([1.15, .7, .45, .22, .2, .1, .07]) * (880 / f0) ** .35, r.uniform(-.2, .2, 7), n, .00004)
        k = n_(.006); y[:k] += .16 * tick * np.diff(r.normal(0, 1, k) * np.exp(-np.arange(k) / SR / .0011), prepend=0); c = n_(max(.02, again[i] - q.t - .012))                # the pin lets go; the same tooth again: the next pin stops it first
        if c < n: y[c:] *= np.exp(-np.arange(n - c) / SR / .004)
        y[-240:] *= np.linspace(1, 0, 240); _add(out, y * .24 * q.v ** 1.3, q.t + r.normal(0, .0015), width * np.clip((q.p - 81) / 8, -1, 1))
    return out.astype(F32)

def toypiano(notes, length_s, clack=1.0, soft=.5, off=1.0, width=.7, seed=0):
    N = n_(length_s); out = np.zeros((N, 2)); r = np.random.default_rng(seed + 77); L = n_(2.2); t = np.arange(L) / SR; k = n_(.004)
    for q in sorted(notes, key=lambda q: q.t):
        K = np.random.default_rng(1805 + int(q.p)); cents, split, rg, m, ratio = K.normal(0, 9), K.uniform(.4, 1.6), np.exp(K.normal(0, .18)), np.exp(K.normal(0, .25, 4)), 1 + K.normal(0, .004, 4); f = float(hz(q.p + off * cents / 100)); y = np.zeros(L); v = float(np.clip(q.v, .05, 1.1)) * (1 + r.normal(0, .04))        # this key's own faults
        for i, (a, g, d) in enumerate(((1.0, 1.0, 1.15), (6.267, .34, .30), (17.55, .16, .07), (34.4, .07, .025))):
            w = f * a * (1 + off * (ratio[i] - 1))
            if w > 17000: continue
            ph = r.uniform(0, 2 * np.pi); y += g * m[i] * v ** (1.2 + .75 * i * soft) * .5 * (np.sin(2 * np.pi * (w - split / 2) * t + ph) + .8 * np.sin(2 * np.pi * (w + split / 2) * t + ph + .6)) * np.exp(-t / (d * rg * (1046 / f) ** .55)) * (1 - np.exp(-t / (.0009 / (1 + i))))
        ex = np.zeros(L); ex[:k] = r.normal(0, 1, k) * np.hanning(k) * v; c = np.zeros(L); up = n_(q.d + .02)
        for bf, bg, bd in ((236, .5, .035), (415, .8, .030), (690, 1.0, .022), (1180, .7, .015), (1930, .4, .010), (3100, .3, .006)): c += bg * ss.lfilter(*ss.iirpeak(bf * (1 + r.normal(0, .01)), bf * bd * 3.0, fs=SR), ex)
        y = y * .5 + clack * 1.1 * c
        if up + k < L: ex[:] = 0; ex[up:up + k] = r.normal(0, 1, k) * np.hanning(k) * .22 * v; y += clack * ss.lfilter(*ss.iirpeak(690, 14, fs=SR), ex)
        y[-480:] *= np.linspace(1, 0, 480); _add(out, y / math.sqrt(2), q.t, np.clip((q.p - 84) / 24, -1, 1) * width * .6)
    return (ss.sosfilt(_so("hp", 180), out, axis=0) * .5).astype(F32)

# ---------------------------------------------------------------- skins
def _kettle(m, v, r, long=1.0):
    f0 = float(hz(m)); n = n_(2.4 * long); q = np.arange(n) / SR; a = np.array([1, .72, .22, .42, .16, .26, .1, .14, .08]) * np.r_[1, np.full(8, .5 + .6 * v)] * (1 + r.normal(0, .12, 9)); ph = 2 * np.pi * f0 * np.cumsum(1 + .012 * v * np.exp(-q / .05)) / SR
    y = sum(ai * np.sin(ph * k + r.uniform(-.3, .3)) * np.exp(-6.91 * q / (ti * long * 1.6)) for ai, k, ti in zip(a, (1, 1.504, 1.742, 2., 2.245, 2.494, 2.8, 2.98, 3.46), (1.5, 1.2, .5, .9, .4, .7, .3, .4, .25))) + .5 * np.sin(ph * .84) * np.exp(-q / .07)
    y += ss.sosfilt(_so("bp", [180, 900 + 2600 * v ** 2]), r.normal(0, 1, n)) * np.exp(-q / .012) * (.8 + 1.2 * v); y[:48] *= np.linspace(0, 1, 48); y[-480:] *= np.linspace(1, 0, 480); return y * .26 * v ** 1.6
def timpani(notes, length_s, width=1.0, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((n_(length_s), 2))
    def put(t, m, v, long=1.): x = _kettle(m + r.normal(0, .02), v, r, long); w = width * np.clip((m - 45) / 30, -.6, .6); _add(out, np.stack([x * (1 - w), x * (1 + w)], 1), t + r.normal(0, .003))
    for q in sorted(notes, key=lambda q: q.t):
        a = q.art or {}
        if a.get("roll"):
            k = max(2, int(q.d * 13.5))
            for i in range(k): u = i / (k - 1); put(q.t + q.d * u, q.p, q.v * (a.get("from", .3) + (1 - a.get("from", .3)) * u ** 1.4) * r.uniform(.88, 1.05), .6)
        else: put(q.t, q.p, q.v)
    return out.astype(F32)
def boom(midi=35, v=1.0, length=3.2, seed=0):
    r = np.random.default_rng(seed); n = n_(length); q = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(float(hz(midi)) * (1 + .9 * np.exp(-q / .028))) / SR; y = np.sin(ph) * np.exp(-q / .75) + .35 * np.sin(1.59 * ph + 1) * np.exp(-q / .3) + .22 * np.sin(2.14 * ph) * np.exp(-q / .22)
    z = r.normal(0, 1, n); y += ss.sosfilt(_so("bp", [55, 420]), z) * np.exp(-q / .09) + .25 * ss.sosfilt(_so("bp", [900, 4200]), z) * np.exp(-q / .012); y[:60] *= np.linspace(0, 1, 60); y[-2400:] *= np.linspace(1, 0, 2400); return (np.tanh(y * v * 1.1) * .75).astype(F32)

def talking(notes, length_s, dirt=.3, bells=.35, seed=0):
    r = np.random.default_rng(seed); out = np.zeros(n_(length_s) + SR); N = sorted(notes, key=lambda q: q.t); s1, s2 = _so("band", [1300, 6500]), _so("high", 5200)
    for i, q in enumerate(N):
        t0 = q.t + r.normal(0, .004); a = N[i - 1] if i and q.t - N[i - 1].t < .75 else None; b = N[i + 1] if i + 1 < len(N) and N[i + 1].t - q.t < .75 else None; n = n_(min(.8, b.t - q.t + .05 if b else .8)); t = np.arange(n) / SR; v = q.v * r.uniform(.94, 1.04)
        c = np.full(n, q.p + r.normal(0, .06)) + .9 * v * np.exp(-t / .018)                                          # the blow itself stretches the skin
        if a is not None: c += np.clip(a.p - q.p, -5, 5) * .35 * np.exp(-(t / .028) ** 1.5)                           # the arm is still arriving
        if (q.art or {}).get("slide_from"): c += q.art["slide_from"] * np.exp(-(t / .05) ** 1.5)
        c = c + (b.p - q.p) * .8 * np.clip((t - (b.t - q.t) + .11) / .11, 0, 1) ** 1.6 if b is not None else c - 1.6 * np.clip((t - .16) / .5, 0, 1) ** 1.3        # and leaves early for the next word; the last word drops
        ph = 2 * np.pi * np.cumsum(hz(c)) / SR; y = sum(l * v ** (.35 * k) * r.uniform(.8, 1.2) * np.sin(w * ph + r.uniform(0, .6)) * np.exp(-6.9 * t / (T * (.8 + .4 * v))) for k, (w, l, T) in enumerate(zip((1.0, 1.51, 1.99, 2.44, 2.89, 3.41, 3.93, 4.6, 5.4, 6.3), (1., .42, .5, .2, .24, .12, .13, .07, .05, .04), (.62, .30, .34, .20, .19, .14, .12, .09, .07, .05))))
        y = (y + ss.sosfilt(s1, r.normal(size=n)) * np.exp(-t / .0045) * (1.3 * v ** 1.5) + ss.sosfilt(s2, r.normal(size=n)) * np.exp(-t / .05) * .05 * bells * v) * v ** 1.4; y[:24] *= np.linspace(0, 1, 24); m = min(n, n_(.02)); y[-m:] *= np.linspace(1, 0, m); y = (1 - dirt) * y + dirt * np.tanh(2.2 * y) / 1.6; j = n_(max(0, t0)); out[j:j + n] += y[:max(0, len(out) - j)] * .4
    return np.repeat(out[:n_(length_s), None], 2, 1).astype(F32)

# ---------------------------------------------------------------- hands
FOUR = ((.35, .45, -.18, .000, .0035, 1.0), (.7, .8, .42, -.009, .0050, .8), (.15, .2, -.55, .011, .0060, .7), (.9, 1., .08, .018, .0080, .62))
def _clap(hollow, size, v, r):
    """skin on skin (two or three contacts), the air pressed out of the cup between the palms, a small thump"""
    n = n_(.11); t = np.arange(n) / SR; x = np.zeros(n); f = (2050 - 900 * size) * (1 - .38 * hollow) * 2 ** r.normal(0, .06); q = 2.2 + 2.6 * hollow
    for i in range(2 + int(r.random() < .45)): d = int((0 if i == 0 else r.uniform(.0012, .0042) * i) * SR); x[d:] += [.55, 1., .5][i] * r.uniform(.8, 1.2) * np.exp(-t[:n - d] / (.0016 + .0012 * size)) * (1 - np.exp(-t[:n - d] / .00012)) * r.normal(0, 1, n - d)
    s = x + r.normal(0, 1, n) * np.exp(-t / (.010 + .012 * hollow)) * .16
    def res(f, q): w = 2 * np.pi * f / SR; a = np.exp(-w / (2 * q)); return ss.lfilter([1 - a, 0, -(1 - a) * .9], [1, -2 * a * np.cos(w), a * a], s)
    y = res(f, q) + .55 * res(f * r.uniform(1.75, 1.95), q * .8) + .20 * res(5200 * r.uniform(.9, 1.1), 1.2) + .35 * res(330 * (1.2 - .4 * size), 2.) * np.exp(-t / .012); y = ss.lfilter([1, -1], [1, -.985], y * np.exp(-t / (.020 + .020 * hollow))); b = .35 + .65 * v; y = ss.lfilter([b], [1, -(1 - b)], y); return y / (np.abs(y).max() + 1e-9) * v * .5 * np.minimum(1, (n - np.arange(n)) / 480)
def hands(claps, length_s, people=FOUR, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((n_(length_s), 2))
    for t, v, who in claps:
        for w in (range(min(int(who), len(people))) if np.isscalar(who) else who): h, s, pan, habit, sc, lv = people[w]; _add(out, _clap(h, s, float(np.clip(v * r.uniform(.88, 1.06), .05, 1.2)), r) * lv, max(0, t + habit + r.normal(0, sc)), pan)
    return out.astype(F32)

# ---------------------------------------------------------------- glass
def glass(notes, length_s, cold=0.0, width=.35, ringing=2.6, sharp=9.0, seed=0):
    out = np.zeros((n_(length_s), 2))
    for j, p0 in enumerate(sorted({q.p for q in notes})): out += _rim([q for q in notes if q.p == p0], p0, length_s, cold, seed + 31 * j, sharp, width, ringing)
    return out.astype(F32)
def _rim(S, p0, length_s, cold, seed, sharp, width, ringing):
    r = np.random.default_rng(seed + 5); N = n_(length_s); M = N // 48 + 2; t = np.arange(M) * 48 / SR; c = np.full(M, float(cold)) if np.isscalar(cold) else np.interp(t, [a for a, _ in cold], [b for _, b in cold]); ou = lambda tau, sd: gaussian_filter1d(r.normal(size=M + 8000), tau * 1000)[4000:4000 + M] * np.sqrt(2 * np.sqrt(np.pi) * tau * 1000) * sd; env = np.zeros(M)
    for q in S: a = .38 * q.d; u = t - q.t; e = np.where(u < 0, 0, np.where(u < a, np.sin(np.pi / 2 * np.clip(u / a, 0, 1)) ** 2, np.where(u < q.d, 1 - .72 * np.clip((u - a) / (q.d - a), 0, 1) ** 1.3, .28 * np.exp(-np.maximum(0, u - q.d) / ringing * 2.3)))); env = np.maximum(env, e * 10 ** ((q.v - 1) * 26 / 20))
    env = np.sqrt(gaussian_filter1d(env ** 2, 45)); finger = 1 + .13 * np.sin(2 * np.pi * np.cumsum(.62 + ou(3., .05)) * 48 / SR) + ou(.4, .035); f = float(hz(p0)) * 2 ** ((sharp * c + ou(2.5, 1.0)) / 1200); up = lambda x: np.interp(np.arange(N), np.arange(M) * 48, x); ph = 2 * np.pi * np.cumsum(up(f)) / SR; E = up(env * finger); C = up(c); Eb = up(np.clip(env, 1e-5, 1)); L, R = np.zeros(N), np.zeros(N)
    for k, lv, ex in ((1, 1., 0), (2, .052, .25), (3, .030, .5), (4, .011, .8), (5, .008, 1.)):       # louder = brighter; cold = the upper ones come forward
        g = lv * (1 + 1.6 * C * (k > 1)) * E * Eb ** ex; bt = 2 * np.pi * (.21 + .13 * k) * np.arange(N) / SR + r.uniform(0, 6); a = np.sin(k * ph); w = width * (1 if k > 1 else .55); L += g * (a * .8 + .2 * (1 + w) * np.sin(k * ph + bt)); R += g * (a * .8 + .2 * (1 - w) * np.sin(k * ph - bt * .83))
    fr = ss.sosfilt(_so("band", [1800, 6500]), r.normal(size=N)); near = ss.sosfilt(_so("band", [max(60, float(hz(p0)) * .93), float(hz(p0)) * 1.08], 1), r.normal(size=N)); air = E * (1 + .5 * np.sin(ph)) * fr * (.008 + .013 * C) + near / near.std() * E * .010; return np.stack([L + air, R + air * .8], 1) * .5

# ---------------------------------------------------------------- one recording -> an instrument
def _poles(x, fc, bw, T, thr, maxk):
    """matrix pencil in one narrow band: the band is brought down to a low rate, the poles of its Hankel matrix are the modes"""
    n = min(len(x), int(T * SR)); q = max(1, int(SR // (bw * 1.6))); y = np.convolve(x[:n] * np.exp(-2j * np.pi * fc * np.arange(n) / SR), ss.firwin(8 * q + 1, bw / 2 * 1.05, fs=SR), mode="same")[::q]; fs = SR / q; N = len(y)
    if N < 12 or np.abs(y).max() < 1e-12: return []
    U, s, V = np.linalg.svd(np.lib.stride_tricks.sliding_window_view(y, N // 2 + 1), full_matrices=False); V = V[:int(min(maxk, max(1, (s > s[0] * thr).sum())))].T; out = []
    for z in np.linalg.eigvals(np.linalg.pinv(V[:-1]) @ V[1:]):
        f = np.angle(z) * fs / 2 / np.pi; d = -np.log(abs(z) + 1e-12) * fs
        if abs(f) < bw / 2 and .05 < d < 1500: out.append((fc + f, d))
    return out
def _fit(x, P, T):
    n = min(len(x), int(T * SR)); t = np.arange(n) / SR; f = np.array([q[0] for q in P]); E = np.exp(-np.outer(t, [q[1] for q in P])); w = 2 * np.pi * np.outer(t, f); A = np.concatenate([E * np.cos(w), E * np.sin(w)], 1); G = A.T @ A; G[np.diag_indices_from(G)] += 1e-6 * np.trace(G) / len(G); c = np.linalg.solve(G, A.T @ x[:n]); k = len(P); return np.hypot(c[:k], c[k:]), np.arctan2(c[:k], c[k:]), A @ c

def learn(x, pitch=None, keep=48, fmin=60, fmax=16000):
    if isinstance(x, str):
        import soundfile as sf
        x, sr = sf.read(x, always_2d=True)
        if sr != SR: g = math.gcd(sr, SR); x = ss.resample_poly(x, SR // g, sr // g, axis=0)
    x = np.asarray(x, float); x = x.mean(1) if x.ndim == 2 else x; e = np.abs(x)
    if len(x) < n_(.1) or e.max() < 1e-5: raise ValueError("kw.struck.learn: the recording is empty or shorter than .1 s")
    x = x[max(0, int(np.argmax(e > e.max() * .08)) - 8):]; P = []; Q = []
    for fc in np.arange(fmin + 350, fmax, 560): P += _poles(x, fc, 700, .3 if fc < 4000 else .15, .012, 9)
    for f, d in sorted(P):                                                     # join twins from overlapping bands
        if Q and abs(f - Q[-1][0]) < max(3., .15 * d / np.pi): Q[-1] = min(Q[-1], (f, d), key=lambda z: z[1])
        else: Q.append((f, d))
    a, _, _ = _fit(x, Q, .12); Q = [Q[i] for i in np.sort(np.argsort(-a / np.sqrt(np.array([q[1] for q in Q]) + 3))[:keep])]
    for i, (f, d) in enumerate(Q):                                             # slow modes: a .3 s window can't tell 6 s from 9 s, so measure their decay again over seconds
        if d < 12 and len(x) > 2.0 * SR:
            n1 = int(min(3.5, len(x) / SR - .1) * SR); m = n_(.05); z = x[:n1] * np.exp(-2j * np.pi * f * np.arange(n1) / SR); e = np.abs(z[:n1 // m * m].reshape(-1, m) @ np.hanning(m)); te = (np.arange(len(e)) + .5) * m / SR; k = (te > .1) & (e > e.max() * .02)
            if k.sum() > 6: g = -np.polyfit(te[k], np.log(e[k]), 1)[0]; Q[i] = (f, g) if .15 < g < 40 else Q[i]
    a, ph, y = _fit(x, Q, .15); r = x[:len(y)] - y; k = min(n_(.04), len(r)); f = np.array([q[0] for q in Q]); d = np.array([q[1] for q in Q]); f1 = float(hz(_p(pitch))) if pitch is not None else None
    slow = np.flatnonzero((d < np.percentile(d, 60)) & (np.abs(f / f1 - 1) < .06 if f1 else True)); w = a / np.sqrt(d + 3); j = (slow[np.argmax(w[slow])] if f1 else slow[np.argmax(w[slow] > .2 * w[slow].max())]) if len(slow) else None
    m = dict(f=f, d=d, a=a, ph=ph, res=r[:k] * np.minimum(1, np.linspace(6, 0, k)), err=round(float((r ** 2).sum() / (x[:len(y)] ** 2).sum()), 3), f1=float(f[j]) if j is not None else f1 or float(f[np.argmax(a)])); m["pitch"] = round(float(midi(m["f1"])), 2)
    g = .1 / (np.sqrt((strike(m, m["pitch"], .3, .8, spot=0)[:5760] ** 2).mean()) + 1e-12); m["a"] = m["a"] * g; m["res"] = m["res"] * g; return m

@nb.njit(cache=True, fastmath=True)
def _sum(f, d, d2, a, ph, n, nd, out):
    for k in range(len(f)):
        w = 2 * np.pi * f[k] / 48000.; c, s = np.cos(w), np.sin(w); r1 = np.exp(-d[k] / 48000.); r2 = np.exp(-d2[k] / 48000.); re, im = a[k] * np.cos(ph[k]), a[k] * np.sin(ph[k])
        for i in range(n):
            out[i] += im
            if i >= nd: q = (i - nd) / 576.; q = 1. if q > 1 else q; r = r1 + (r2 - r1) * q * q * (3 - 2 * q)      # the hand closes in 12 ms, not at once
            else: r = r1
            re, im = r * (re * c - im * s), r * (re * s + im * c)
            if i > nd and abs(re) + abs(im) < 1e-7: break

def strike(m, pitch, dur, v=.8, ring=None, grip=1.0, bright=0.0, wood=1.0, spot=.06, rng=None):
    r = rng or np.random.default_rng(0); f0 = float(hz(_p(pitch))); q = f0 / m["f1"]; f = m["f"] * q; k = f < SR * .45; f = f[k]; d = m["d"][k] * q ** .7; a = m["a"][k] * (np.maximum(f, f0) / f0) ** ((5.5 * (v - .8) + bright) * .166)      # harder = shorter contact = more top
    a = a * 10 ** ((v - .8) * 20 / 20) * np.exp(r.normal(0, spot, len(f)) * (f > f0 * 1.3)); n = n_(ring or dur + .28); out = np.zeros(n); _sum(f, d, d + grip * (26. + 9. * np.sqrt(np.maximum(f, 1) / 300.) + f / 160.), a, m["ph"][k], n, n_(dur), out)
    if wood and len(m["res"]): z = m["res"] * wood * 10 ** ((v - .8) * 25 / 20) * (r.uniform(.8, 1.2) if spot else 1.); j = min(len(z), n); out[:j] += z[:j]
    z = min(n, 240); out[-z:] *= np.linspace(1, 0, z); return out

def ring(notes, length_s, thing, grip=1.0, bright=0.0, wood=1.0, width=.3, seed=0):
    T = thing if isinstance(thing, (list, tuple)) else [thing]; out = np.zeros((n_(length_s), 2)); r = np.random.default_rng(seed); mid = np.mean([q.p for q in notes]) if notes else 60; turn = 0
    for q in sorted(notes, key=lambda q: q.t):
        best = min(abs(m["pitch"] - q.p) for m in T); near = [m for m in T if abs(m["pitch"] - q.p) < best + 1.0]; m = near[turn % len(near)]; turn += 1; left = max(.05, length_s - q.t); let = (q.art or {}).get("ring"); slow = 7 / max(.05, float(m["d"].min()) * (float(hz(q.p)) / m["f1"]) ** .7)
        _add(out, strike(m, q.p, min(left, slow) if let else min(q.d, left), q.v, min(left, slow) if let else None, grip, bright, wood, rng=r), q.t, width * np.clip((q.p - mid) / 12, -1, 1))
    return out.astype(F32)

def _bell(p0=67, L=3.0):
    """a made-up bell with known modes, for the checks"""
    t = np.arange(n_(L)) / SR; f0 = float(hz(p0)); M = ((1., 1.2, .3), (2.41, 2., .22), (3.7, 4., .18), (5.13, 9., .12), (8.2, 25., .1)); return sum(a * np.sin(2 * np.pi * f0 * k * t + .3 * i) * np.exp(-d * t) for i, (k, d, a) in enumerate(M)) + np.random.default_rng(0).normal(0, .02, len(t)) * np.exp(-t / .004), M

def _selftest():
    from .check import clicks, pitch as cents
    ok = True; x, M = _bell(); m = learn(np.r_[np.zeros(4800), x], 67); f0 = float(hz(67)); e = [min(abs(1200 * np.log2(f / (f0 * k))) for f in m["f"]) for k, _, _ in M]; dd = [m["d"][np.argmin(abs(m["f"] - f0 * k))] / d for k, d, _ in M]; ok &= max(e) < 5 and .7 < min(dd) and max(dd) < 1.4 and m["err"] < .1; print(f"learn: {len(m['f'])} modes, unexplained {m['err']}, the five true ones within {max(e):.2f} cents, decay {min(dd):.2f} to {max(dd):.2f} of the truth")
    N = [Note(.2 + .7 * i, .45, q, .8) for i, q in enumerate((62, 67, 72, 74))]; y = ring(N, 3.4, m); c = [v for _, v in cents(y, N)]; ok &= max(map(abs, c)) < 5; h = np.abs(y[n_(.2 + .45 + .15):n_(.89)]).max(); a = np.abs(y[n_(.2):n_(.5)]).max(); ok &= h < .1 * a; print("ring: cents off", c, "; 150 ms after the hand", round(20 * np.log10(h / a)), "dB")
    for f, P, tol in ((toypiano, (72, 81, 88, 96), 30), (musicbox, (69, 76, 84, 93), 8), (timpani, (41, 45, 48, 53), 12), (glass, (69, 76, 81, 72), 6), (iron, (57, 62, 67, 72), 12), (talking, (48, 50, 55, 53), 200)):
        N = [Note(.2 + .9 * i, .8, q, .8) for i, q in enumerate(P)]; y = f(N, 5); c = [v for _, v in cents(y, N)]; z = np.abs(y).max(); good = np.isfinite(y).all() and y.shape == (n_(5), 2) and .03 < z < 1.2 and (tol > 100 or max(map(abs, c)) < tol); ok &= good; print(f"{f.__name__:9s} peak {z:.2f}, cents off {c}" + ("" if good else "  <-- "))
    y = timpani([Note(0, 1.5, 45, .9, {"roll": True})], 3); a = [np.abs(y[n_(t):n_(t + .4)]).max() for t in (0, 1.1)]; ok &= a[1] > 1.8 * a[0]; y = chain([(0, 1, 60, .8), (1, .5, 80, .7, 0, "whip")], 2.5); ok &= np.isfinite(y).all() and np.abs(y).max() > .02; b = boom(); ok &= .3 < np.abs(b).max() < 1; h = hands([(.2, .8, 4), (.7, .5, [1])], 1.2); k = np.flatnonzero(np.abs(h).max(1) > .05)[0] / SR; ok &= .16 < k < .24 and np.abs(h).max() < 1.2; print("roll grows", round(float(a[1] / a[0]), 1), "times; chain peak", round(float(np.abs(y).max()), 2), "; boom", round(float(np.abs(b).max()), 2)); print("STRUCK OK" if ok else "STRUCK FAILED"); return bool(ok)

if __name__ == "__main__":
    import sys
    sys.exit(not _selftest())
