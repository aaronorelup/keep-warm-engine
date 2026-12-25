"""kw.mouth: instruments made of a human mouth. Speech cut into playable syllables, drums done with the lips, a shout as a lead, a talking bass, a choir.
from kw import mouth as Mo

EVERYTHING WORKS WITHOUT A RECORDING: leave audio out and a made-up mouth (formants and shaped noise) is used. It sounds like a machine doing an
impression of a person. With audio= (a path, an array or a kw.voice Voice) the same calls play that person. A dry, close, single voice is best.
All audio is float32 (n,2) at 48 kHz. Instruments are fn(notes, length_s, ...) with t=0 at sample 0, level .16 like kw.voice; one-shots peak at .9 and start at sample 0.

QUICK START
  g = Grid(96, swing=.56)
  K = Mo.syllable_kit("line.wav", text="put the ket-tle on")          # or Mo.syllable_kit() for the made-up speaker
  print(K.names, K.pitches)                                            # what each key says, and the pitch it was said on
  x = K.play(K.write(g, "0 1 - 2 | 3x2 r4 ket+5 -", bars=2), g.sec(8) + 1)
  y = Mo.beatbox(g, {"kick": "X..x..x.", "snare": "....X...", "hat": "x.x.x.xx"}, bars=2)

SPEECH AS AN INSTRUMENT
  syllable_kit(audio=None, segs=None, text=None, lang="en", n=None) -> Kit      segs from V.syllables() if you have them; else they are found (text= helps a lot)
      .names  .pitches (MIDI, as spoken)  .segs  len(kit)     PRINT names AND segs ONCE: a wrong cut is the usual fault, and segs= / n= is the repair.
      .write(grid, order, at=0, bars=None, unit=.5, vel=.8) -> [Note]     the slice language of drums.brk:
            3 or a name = that syllable as it was spoken     name+5  3-7 = moved by semitones     3x4 = four times inside the step     r3 = backwards
            - or . = rest     _ = the syllable before goes on     | is ignored.  bars=: loop the text to that many 4/4 bars
      .play(notes, length_s, choke=True, pan=0, gate=1, seed=0, **sing)    art chop = number or name; art spoken=True = as spoken (p is ignored); art rev=True.
            Without spoken the syllable is SUNG on the note's pitch and length (V.sing arguments are accepted: formant, vib, keep=0 for chipmunk ...).
            The VOWEL starts on the note, so leave .2 s before the first one. A backwards syllable ENDS where its note ends. choke: a new one cuts the last.
      .hit(i, p=None, d=None, v=.8, rev=False) -> (audio, lead)     one syllable; its beat is `lead` seconds into the audio.
      .pieces(head=None) -> {name: [audio]}    the syllables as drum sounds for beatbox(kit=...). head=.07 keeps only the first 70 ms: speech becomes percussion.
      kw.voice.chops() is the sampler underneath; it has no as-spoken pitch, no backwards, no choke and no text language.
  babble(words="ba di gu la mo", pitch=50, rate=4, seed=0) -> (audio, segs)     a made-up speaker says nonsense, with exact syllable times.

DRUMS   all: seed= gives another take. audio= takes the colour of the breath and the consonants from a recording (segs as above).
  voice_kick(note="F1", punch=1, length=.2, plosive=1)      a spoken p and a chest note that falls to `note`; set it to the song's root. length = seconds to -20 dB.
  voice_snare(note="G3", snap=1, body=.7, length=.13, room=.2)      t and k at once, a hiss, a short barked "ah"
  breath_hat(kind="closed"|"ghost"|"pedal"|"open", bright=0, crisp=.5)      breath_hats(kind, n=6) -> n takes
  gasp_perc(tight=.12, rev=False)      a sharp breath in. rev=True swells into the beat: place it so that it ENDS there
  tongue_click(note="A5")      the hollow tock with the tongue; the note is the size of the mouth
  noises(audio=None, segs=None, takes=4) -> {"p": [mono, ...], "t": .., "k", "s", "sh", "ch", "ts", "f", "h", "b", "d", "g"}     V.perc() plays it. Consonants
      found in the recording come first, made ones fill the holes.
  mouth_kit(audio=None, segs=None, takes=4, seed=0, kick="F1", snare="G3", tom="A2") -> {piece: [audio, ...]}      kick snare rim hat ohat phat shaker click gasp tom
  beatbox(grid, rows, bars=1, at_beat=0, unit=.25, vel=.8, length_s=None, kit=None, human=1, one_mouth=True, seed=0, only=None, mute=None)
      rows and strings exactly as drums.groove (X accent, x, o ghost, O, 1..9, f flam, d t q rolls, . rest). kit = mouth_kit() or your own dict; mix them:
      kit={**Mo.mouth_kit(), **K.pieces(head=.09)}. one_mouth: a new sound cuts the last and a hat under a kick shrinks, because there is one mouth.
      human: slow drift, small errors, hats early, snares late, never the same take twice running. 0 = the grid.

TUNED VOICES
  voice_lead(notes, length_s, audio=None, purity=0, grit=.3, life=.6, octave=None, double=.2, seed=0, **sing)
      the longest loud held sound in the recording (a shout, a long vowel) as a monophonic lead. purity 0 = the raw throat .. 1 = clean and glassy, or a curve
      [(t, 0), (t, 1)]. grit = added roughness (see rasp). life = how much of the shouter's own pitch shake stays. Wants .3 s or more of held sound: shorter ones loop audibly. octave = level of a voice an octave down.
  shout(p=64, length=1.6, vowel="a", rough=.5, seed=0) -> audio      the made-up shout it uses when there is no recording.
  rasp(x, amount=.5, seed=0)      subharmonics and chaos locked to the pitch, on loud voiced sound only: .3 raw, .6 torn, 1 not human; a tuner may then read an octave low. Clean speech-to-text
      screams need it. On whole takes, one voice at a time.
  voice_bass(notes, length_s, audio=None, t0=0, formant=-1, sub=.6, drive=5, seed=0)      a bass that TALKS: the sentence keeps its own rhythm and starts at t0, the notes
      are only its pitches. Mono. Words that must land on notes: V.music_voice(.., "bassline"). Without words: V.vocal_bass.
  choir(chords, length_s, audio=None, segs=None, vowels="a", singers=3, attack=.35, release=.9, detune=9, vib=.14, breath=1, width=.9, seed=0)
      a pad of people from ONE voice: chords = [(t, d, ["F3", "A3", "C4"]), ...] or one Note list per part. Touching chords glide, nobody breathes in between.
      vowels = "a" or a path in time [(0, "u"), (5, "a")] (a i u e o ae er y m n). Dry: add F.reverb. Words in chords: V.harmonise.

LIMITS  Built by measurement: tuning, timing, spectrum and level were checked, nobody has listened yet. Ask for ears before a solo passage.
  Loudspeakers for a voice (PA, radio, phone, small speaker) are in kw.fx.  python -m kw.mouth runs the check.
"""
from __future__ import annotations
import math, re
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
from .core import SR, Note, Grid, hz, midi, n_, p as _p, fade, place, to_stereo
from . import voice as V, drums as D, fx as F

FP, HOP, TAU = V.FP, V.HOP, 2 * math.pi
F32 = np.float32

# ====================================================================================================== small tools
def _hp(x, f, o=2): return sosfilt(butter(o, f, "hp", fs=SR, output="sos"), x, axis=0)
def _lp(x, f, o=2): return sosfilt(butter(o, f, "lp", fs=SR, output="sos"), x, axis=0)
def _exp(n, tau, att=.0008): t = np.arange(n) / SR; return np.clip(t / att, 0, 1) * np.exp(-t / tau)
def _unit(x): return x / (np.abs(x).max() + 1e-12)
def _one(y, peak=.9, out=.008):
    """finish a one-shot: stereo, faded out, at its peak."""
    y = fade(to_stereo(y), 0, out); return (y / (np.abs(y).max() + 1e-12) * peak).astype(F32)
def _shaped(n, pts, rng):
    """white noise through a (Hz, dB) curve; unit rms."""
    m = max(n, 4096); X = np.fft.rfft(rng.standard_normal(m)); f = np.maximum(np.fft.rfftfreq(m, 1 / SR), 20)
    q = np.log([a for a, _ in pts]); y = np.fft.irfft(X * 10 ** (np.interp(np.log(f), q, [b for _, b in pts]) / 20), m)[:n]; return y / (y.std() + 1e-12)
def _wide(y, w):
    """a small side signal; the mono sum stays as it was."""
    d = np.pad(y, (n_(.009), 0))[:len(y)]; h = w * _hp(d, 600); return np.stack([y + h, y - h], 1)
def _rms(x): return float(np.sqrt(np.mean(np.square(x)) + 1e-20))
def _voice(audio, fmax=620.0): return V.analyse(audio, fmax=fmax)
def _segs(A, segs, text=None, lang="en", n=None):
    if segs is not None: return [s if isinstance(s, V.Seg) else V.Seg(*s) for s in segs]
    try: return V.syllables(A, text, lang, n, whisper=text is not None)
    except (ValueError, ZeroDivisionError):                                       # words stored beside the file in a script it cannot read: go by the sound
        if text is not None: raise
        return V.syllables(V.analyse(A.x), None, lang, n, whisper=False)

def _vox(mid, g, vowels="a", bank=None, formant=0.0, breath=.1, tilt=0.0, open_=.3, seed=0):
    """a held vowel on any pitch curve: mid (MIDI) and g (level) per 5 ms frame, vowels = "a" or [(t, "u"), (t, "a")]. Mono, (len(mid) - 2) frames long."""
    B = bank or V.builtin_vowels(); K = len(mid); keys = [(0.0, vowels)] if isinstance(vowels, str) else sorted(vowels); names = [V._path(v)[0] for _, v in keys]; rows = []
    for a, b in zip(names, names[1:]): rows += [(a, b, u / 8) for u in range(8)]
    rows += [(names[-1], names[-1], 0.0)] * 2
    L = np.array([B.L[a] if u == 0 else V._morph(B.L[a], B.F[a], B.L[b], B.F[b], u) for a, b, u in rows]); A = np.array([(1 - u) * B.A[a] + u * B.A[b] for a, b, u in rows])
    P = np.array([V._minph(l) for l in L]); F1 = np.array([(1 - u) * B.F[a][0] + u * B.F[b][0] for a, b, u in rows]); L, A, P = (z.astype(F32) for z in (L, A, P))
    q = np.interp(np.arange(K) * FP, [t for t, _ in keys], 8.0 * np.arange(len(keys))); rng = np.random.default_rng([seed, 41]); n = (K - 2) * HOP
    r = 2 ** (np.full(K, formant) / 12 + .008 * V._lp_noise(rng, K, 1.3)); f0 = np.clip(hz(mid), 22, 5000); tl = np.full(K, float(tilt)); g = np.asarray(g, float)
    h, ph = V._harm(n, f0, q, r, g, L, A, P, F1, breath, open_, tl, 17000.0, rng.uniform(0, TAU)); return h + V._noise(n, q, r, g, L, A, breath, tl, ph, rng)

# ====================================================================================================== a made-up mouth
_CONS = {   # spectrum (Hz, dB), decay s, attack s, click at the front
    "p": (((90, -10), (300, 0), (900, -1), (2500, -14), (8000, -26)), .011, .0004, .8), "b": (((90, -4), (250, 0), (700, -4), (2000, -20), (8000, -36)), .009, .0006, .5),
    "t": (((500, -34), (2500, -9), (4500, 0), (8000, 0), (15000, -10)), .009, .0003, .7), "d": (((300, -14), (2000, -5), (3500, 0), (6000, -6), (14000, -22)), .007, .0005, .5),
    "k": (((300, -26), (1200, -5), (1900, 0), (2600, -6), (5000, -15), (10000, -26)), .014, .0004, .6), "g": (((200, -14), (900, -4), (1600, 0), (2600, -10), (8000, -30)), .010, .0006, .4),
    "s": (((1500, -40), (4500, -9), (6500, 0), (9500, 0), (16000, -12)), .10, .018, 0), "sh": (((700, -36), (1900, -5), (2800, 0), (5000, -4), (9500, -18)), .10, .018, 0),
    "f": (((250, -20), (1500, -4), (7000, 0), (14000, -6)), .08, .015, 0), "h": (((200, -16), (700, 0), (1300, -3), (2700, -10), (7000, -24)), .07, .012, 0)}
_STOP = ("p", "b", "t", "d", "k", "g", "ts", "ch")
def _made(kind, rng):
    if kind in ("ts", "ch"):
        a, b = _made("t", rng), _made({"ts": "s", "ch": "sh"}[kind], rng); n = min(len(b), n_(.13)); y = b[n_(.012):][:n] * _exp(n_(1), .04, .001)[:n][:len(b[n_(.012):][:n])]; y = .8 * y; m = min(len(a), len(y)); y[:m] += a[:m]; return _unit(y) * .9
    pts, tau, att, click = _CONS[kind]; k = 2 ** rng.uniform(-.07, .07); tau *= rng.uniform(.88, 1.14); n = n_(min(.17, tau * 5.5 + .01))
    y = _shaped(n, [(f * k, d) for f, d in pts], rng)
    y = y * _exp(n, tau, att) if kind in _STOP else y * np.clip(np.arange(n) / SR / att, 0, 1) * np.sin(np.linspace(math.pi / 2, math.pi, n)) ** .7
    if click: m = n_(.0025); c = np.diff(np.exp(-np.arange(m + 1) / (.0005 * SR))); y[:m] += click * 2.5 * c / np.abs(c).max()       # the closure lets go
    if kind in "ptk": y += .16 * _shaped(n, _CONS["h"][0], rng) * _exp(n, .018, .004)
    return _unit(fade(y, 0, .006)) * .9
def noises(audio=None, segs=None, takes=4, seed=0):
    """consonants as one-shots, V.consonants() style: from the recording where it has them, made up where it does not."""
    out = {}
    if audio is not None: A = _voice(audio); out = {k: list(v) for k, v in V.consonants(A, _segs(A, segs)).items()}
    for i, k in enumerate(list(_CONS) + ["ts", "ch"]):
        if k not in out: r = np.random.default_rng([seed, i, 7]); out[k] = [_made(k, r) for _ in range(takes)]
    return out

def babble(words="ba di gu la mo", pitch=50, rate=4.0, seed=0, breath=.12):
    """a made-up speaker: consonant plus vowel, one word per syllable, with a spoken pitch line. Returns (audio, segs)."""
    W = words.split(); rng = np.random.default_rng([seed, 3]); t = .12; notes, segs, bits = [], [], []; N = noises(takes=2, seed=seed)
    P = [_p(x) for x in pitch] if isinstance(pitch, (list, tuple)) else [_p(pitch) + 3.0 - 6.0 * i / max(1, len(W) - 1) + rng.uniform(-2, 2) for i in range(len(W))]
    for i, w in enumerate(W):
        c = re.match("[^aeiou]*", w).group(); v = w[len(c):] or "a"; path = " ".join(V._path(v)); D_ = 1 / rate * rng.uniform(.9, 1.1); noisy = c in N
        lc = {"s": .10, "sh": .10, "f": .08, "h": .06}.get(c, .045 if noisy else .0); s = t; vs = t + lc; e = t + D_; ve = e - .02
        if noisy: x = N[c][i % 2]; m = min(len(x), n_(lc)) if c not in _STOP else len(x); bits.append((vs - lc if c not in _STOP else vs - .02, x[:m] * (.30 if c not in _STOP else .45)))
        if c in ("m", "n"): path = f"{c} {path}"
        elif c in ("l", "r", "w"): path = f"u {path}"
        elif c in ("y", "j") and not noisy: path = f"i {path}"
        notes.append(Note(vs, ve - vs, P[i % len(P)], .8 * rng.uniform(.9, 1.05), {"syl": path, "vib": 0, "bend": [(0, .8), (.35, .3), (1, -1.2)]})); segs.append(V.Seg(s, e, vs, ve, w, c, V._path(v)[0], i)); t = e
    y = V.osc(notes, t + .15, breath=breath, porta=.03, attack=.012, release=.02, jitter=1.2, seed=seed);
    for t0, x in bits: y = place(y, x * .5, t0)
    return y.astype(F32), segs

def rasp(x, amount=.5, seed=0):
    """what a strained throat adds: amplitude chaos locked to a fraction of the pitch, plus noise, on loud voiced sound only."""
    y = to_stereo(x).astype(np.float64); n = len(y)
    if amount <= 0 or not n or np.abs(y).max() < 1e-6: return y.astype(F32)
    A = _voice(y, 1100.0); on = A.f0 > 0
    if on.sum() < 6: return y.astype(F32)
    k = np.arange(len(on)); ks = np.arange(n) / HOP; f = np.interp(ks, k[on], A.f0[on]); m = y.mean(1); r = np.random.default_rng([seed, 19]); med = float(np.median(A.f0[on]))
    e = np.sqrt(np.maximum(_lp(m * m, 12, 1), 0)); g = np.clip(e / (np.percentile(e, 92) + 1e-9) * 1.3 - .25, 0, 1) * np.interp(ks, k, np.convolve(on * 1.0, np.ones(7) / 7, "same")); ph = TAU * np.cumsum(f) / SR; M = np.zeros(n)
    slow = lambda fc: np.interp(np.arange(n) / 240, np.arange(n // 240 + 3), V._lp_noise(r, n // 240 + 3, fc))
    for c, a in ((118, .62), (74, .55), (52, .4)): M += a * np.sin(ph / max(2, round(med / c)) + 1.9 * slow(7) + r.uniform(0, 6)) * np.clip(.65 + .5 * slow(2.5), 0, 1.3)
    z = sosfilt(butter(2, [45, 170], "bp", fs=SR, output="sos"), r.standard_normal(n)); M = np.tanh(.9 * (M + .55 * z / z.std())); s = _hp(y * (M * g * amount * 1.25)[:, None], 250)      # nothing new under 250 Hz
    y2 = F.saturate(y + s, "tube", 3 + 5 * amount, .7).astype(np.float64)[:n]; y2 *= V._lvl(y) / max(1e-9, V._lvl(y2)); pk = np.abs(y2).max(); return (y2 * min(1.0, .97 / pk) if pk > max(.97, np.abs(y).max()) else y2).astype(F32)

def shout(p=64, length=1.6, vowel="a", rough=.5, seed=0):
    """a made-up shout: a loud held vowel that jumps up, shakes and sags."""
    K = int(length / FP) + 2; t = np.arange(K) * FP; r = np.random.default_rng([seed, 23]); mid = _p(p) - 5 * np.exp(-t / .05) + .28 * V._lp_noise(r, K, 5) + .12 * V._lp_noise(r, K, 14) - 1.5 * np.clip((t - .8 * length) / (.2 * length), 0, 1)
    g = np.clip(t / .03, 0, 1) * np.clip((length - t) / .12, 0, 1) * (1 + .12 * V._lp_noise(r, K, 6)); y = _vox(mid, np.maximum(g, 0), vowel, None, 1.0, .35, 4.0, .4, seed); return rasp(to_stereo(_unit(y) * .7), rough, seed)

# ====================================================================================================== syllables as keys
class Kit:
    """what syllable_kit() returns; see the top of this file."""
    def __init__(s, A, segs):
        s.V, s.segs, s.names, s.pitches = A, segs, [], []; s._chops = V.Chops(A, segs); s._raw = {}
        for i, q in enumerate(segs):
            b = (q.syl or str(i)).lower(); k = 2; nm = b
            while nm in s.names: nm = f"{b}~{k}"; k += 1
            s.names.append(nm); f = A.f0[int(q[2] / FP):int(q[3] / FP) + 1]; f = f[f > 0]; s.pitches.append(round(float(midi(np.median(f))), 2) if len(f) else round(A.pitch, 2))
    def __len__(s): return len(s.segs)
    def index(s, i):
        if isinstance(i, str):
            if i.lower() in s.names: return s.names.index(i.lower())
            if not i.isdigit(): raise KeyError(f"syllable_kit: no syllable {i!r} in {s.names}")
        return int(i) % len(s.segs)
    def raw(s, i):
        """(mono, lead): the recording itself, at the common level; lead = seconds from its start to the vowel."""
        i = s.index(i)
        if i not in s._raw:
            q = s.segs[i]; a, b = max(0, n_(q[0] - .004)), min(len(s.V.x), n_(q[1])); x = s.V.x[a:b].copy(); v = s.V.x[n_(q[2]):max(n_(q[2]) + 480, n_(q[3]))]
            x *= min(.16 / max(1e-4, _rms(V._kw(v))), .95 / (np.abs(x).max() + 1e-9)); s._raw[i] = (fade(x, .003, .012), q[2] - a / SR)
        return s._raw[i]
    def hit(s, i, p=None, d=None, v=.8, rev=False, seed=0, **kw):
        i = s.index(i)
        if p is None:
            x, lead = s.raw(i); x = x * (v / .85) ** 1.5
            if d is not None and lead + d < len(x) / SR and not rev: x = fade(x[:n_(lead + d)], 0, .008)
            y = to_stereo(x)
        else:
            q = s.segs[i]; d_ = d or max(.05, q[3] - q[2]); y = s._chops.play([Note(.2, d_, _p(p), v, {"chop": i})], d_ + .42, seed=seed, **kw); e = np.flatnonzero(np.abs(y[:, 0]) > 1e-4); a = min(e[0], n_(.19)) if len(e) else 0; y = fade(y[a:(e[-1] + 1 if len(e) else None)], .001, .004); lead = .2 - a / SR
        if rev: y = fade(y[::-1], .004, .002); lead = len(y) / SR - (d if d is not None else 0)       # the consonant, now last, lands where the note ends
        return y.astype(F32), float(lead)
    def play(s, notes, length_s, choke=True, pan=0.0, gate=1.0, seed=0, **kw):
        n = n_(length_s); out = np.zeros((n, 2), np.float64); H = []
        for k, a in enumerate(sorted(notes, key=lambda a: a.t)):
            A = a.art or {}; i = A.get("chop", A.get("syl", k)); y, lead = s.hit(i, None if A.get("spoken") else a.p, max(.03, a.d * gate), a.v, bool(A.get("rev")), seed + k % 3, **kw)
            H.append((a.t, a.t - lead, y, float(np.clip(pan * (1 if k % 2 else -1) + A.get("pan", 0), -1, 1))))
        for k, (t, t0, y, pn) in enumerate(H):
            i = n_(t0)
            if choke:
                nx = [q[1] for q in H[k + 1:] if q[0] > t + .004]
                if nx: m = n_(min(nx) + .004) - i; y = fade(y[:max(m, 0)], 0, .006) if m < len(y) else y
            a = max(0, -i); m = min(len(y) - a, n - i - a)
            if m > 0: g = np.array([math.cos((pn + 1) * math.pi / 4), math.sin((pn + 1) * math.pi / 4)]) * math.sqrt(2); out[i + a:i + a + m] += y[a:a + m] * g
        return fade(_safe(out), .001, .004)
    def write(s, grid, order, at=0.0, bars=None, unit=.5, vel=.8):
        tok = order.replace("|", " ").split(); N = len(tok) if bars is None else int(round(bars * 4 / unit)); out = []; prev = None
        for i in range(N):
            tk = tok[i % len(tok)]; b = at + i * unit
            if tk in ("-", "."): prev = None; continue
            if tk == "_":
                if prev is not None: prev.d = grid.sec(b + unit) - prev.t
                continue
            m = re.fullmatch(r"(.+?)(?:x(\d))?([+-]\d+(?:\.\d+)?)?", tk); w, st, sh = m[1], int(m[2] or 1), m[3]; rev = False
            if w.lower() not in s.names and re.fullmatch(r"r\d+", w) or (w[:1] == "r" and w.lower() not in s.names and w[1:].lower() in s.names): rev, w = True, w[1:]
            j = s.index(w); t0, t1 = grid.sec(b), grid.sec(b + unit)
            for k in range(st):
                art = {"chop": j, **({"rev": True} if rev else {}), **({} if sh else {"spoken": True})}; prev = Note(t0 + (t1 - t0) * k / st, (t1 - t0) / st, s.pitches[j] + float(sh or 0), vel * (1 - .1 * (st - 1 - k)), art); out.append(prev)
        return out
    def pieces(s, head=None):
        o = {}
        for i, nm in enumerate(s.names): x, lead = s.raw(i); x = x if head is None else fade(x[:n_(head)], 0, min(.03, head / 2)); o[nm] = [_one(x, .9)]
        return o
def syllable_kit(audio=None, segs=None, text=None, lang="en", n=None):
    if audio is None: audio, segs = babble()
    A = _voice(audio); return Kit(A, _segs(A, segs, text, lang, n))

# ====================================================================================================== drums
_AIR = {}
def _air(audio, n, rng):
    """n samples of breath noise: the recording's own voiceless sound if it has 60 ms of it, whitened by three quarters; else made."""
    if audio is None: return _shaped(n, ((100, -12), (600, 0), (3000, 0), (9000, -3), (18000, -10)), rng)
    A = _voice(audio)
    if A.key not in _AIR:
        q = (A.f0 <= 0) & (A.db > np.percentile(A.db, 95) - 34); w = np.repeat(q, HOP)[:len(A.x)]; x = _hp(A.x[:len(w)], 250, 3)[w]
        if len(x) >= n_(.06): X = np.fft.rfft(x); m = np.abs(X); c = np.convolve(np.pad(m, 100, mode="edge"), np.ones(201) / 201, "valid"); x = np.fft.irfft(X / (c + 1e-6 * c.max()) ** .75, len(x)); x = x / (x.std() + 1e-12)
        _AIR[A.key] = x
    x = _AIR[A.key]
    if len(x) < n_(.06): return _air(None, n, rng)
    y = np.zeros(n + 960); i = 0                                                  # random pieces, cross-faded, so no hit repeats
    while i < n:
        L = min(len(x), n_(.05)); a = int(rng.integers(0, len(x) - L + 1)); s = x[a:a + L] * np.sin(np.linspace(0, math.pi, L)); m = min(L, len(y) - i); y[i:i + m] += s[:m]; i += L // 2
    y = y[L // 2:] if n < n_(.03) else y; y = np.resize(y, n) if len(y) < n else y[:n]; return y / (y.std() + 1e-12)
def _burst(kind, audio, segs, seed):
    N = _kitnoise(audio, segs); return N[kind][seed % len(N[kind])]
_KN = {}
def _kitnoise(audio, segs):
    k = None if audio is None else _voice(audio).key
    if k not in _KN: _KN[k] = noises(audio, segs, 6)
    return _KN[k]

def voice_kick(note="F1", punch=1.0, length=.2, plosive=1.0, vowel="o", audio=None, segs=None, seed=0):
    rng = np.random.default_rng([seed, 51]); m = _p(note) + rng.normal(0, .06); K = int(max(.25, length * 2.6) / FP) + 2; n = (K - 2) * HOP; T = np.arange(K) * FP; tau = length / 2.303
    f = lambda t: hz(m) * (1 + 4.6 * punch * np.exp(-t / .016) + 1.1 * np.exp(-t / .045)); t = np.arange(n) / SR; s = np.sin(TAU * np.cumsum(f(t)) / SR + .4)
    v = _unit(_lp(_vox(midi(f(T)), np.ones(K), vowel, _bank_of(audio, segs), -2, .1, seed=seed), 3200)); y = (s + .6 * v * _exp(n, .05, .001)) * _exp(n, tau, .0015); y = F.saturate(y * .8, "tube", 7, .8, .3)[:n].mean(1).astype(float); y = y / (np.abs(y).max() + 1e-12)
    for k, g in (("p", .9), ("k", .3)): b = _burst(k, audio, segs, seed); q = min(n, len(b)); y[:q] += plosive * g * b[:q] * _exp(q, .011, .0003)
    return _one(_lp(y, 13000), .95)
def voice_snare(note="G3", snap=1.0, body=.7, length=.13, room=.2, audio=None, segs=None, seed=0):
    rng = np.random.default_rng([seed, 52]); K = int(max(.2, length * 2.6) / FP) + 2; n = (K - 2) * HOP; T = np.arange(K) * FP; m = _p(note) + rng.normal(0, .15)
    y = body * _unit(_vox(m + 12 * np.log2(1 + .9 * np.exp(-T / .012)), np.ones(K), "a", _bank_of(audio, segs), 1, .4, 3, seed=seed)) * _exp(n, .045, .001)
    for k, g in (("t", .8), ("k", .7)): b = _burst(k, audio, segs, seed + 1); q = min(n, len(b)); y[:q] += snap * g * b[:q]
    a = _air(audio, n, rng); a = _hp(_lp(a, 12000, 1), 2200); y += .6 * snap * _unit(a) * _exp(n, length / 2.303, .002)
    y = F.saturate(F.eq(_wide(_hp(y, 140), .18), ("pk", float(hz(m)) * 1.1, 5 * body, .8)), "tube", 6, .7)[:n]
    if room: y = F.reverb(y, "room", room, 1, 0, .6, hp=300, tail=.18, seed=seed)
    return _one(y, .92, .02)
_HAT = {"closed": (.032, 6500, .7), "ghost": (.02, 6500, .35), "pedal": (.05, 5600, .55), "open": (.17, 5000, .7)}      # decay s, low edge Hz, peak
def breath_hat(kind="closed", bright=0.0, crisp=.5, audio=None, segs=None, seed=0):
    tau, lo, pk = _HAT[kind]; rng = np.random.default_rng([seed, 53]); tau *= rng.uniform(.9, 1.1); lo *= rng.uniform(.95, 1.05) * 2 ** (bright / 12); n = n_(tau * 5 + .02)
    s = _unit(_hp(_air(audio, n, rng), lo, 4)) * _exp(n, tau); t = _hp(_burst("t", audio, segs, seed), 4500, 3)
    if crisp: q = min(n, len(t)); s[:q] += crisp * _unit(t[:q]) * _exp(q, .006, .0003)
    s = F.eq(s, ("hs", 9000, 2 + bright), ("lp", 17000, 12))
    if kind == "open": s = _wide(s.mean(1).astype(float), .35)
    return _one(s, pk)
def breath_hats(kind="closed", n=6, seed=0, **kw): return [breath_hat(kind, seed=seed * 100 + i, **kw) for i in range(n)]
def gasp_perc(tight=.12, rev=False, audio=None, segs=None, seed=0):
    rng = np.random.default_rng([seed, 54]); n = n_(tight * 4); a = _air(audio, n, rng); B = _bank_of(audio, segs) or V.builtin_vowels(); L = B.L["a"]; f = np.arange(len(L)) * V.BINHZ
    X = np.fft.rfft(a, 2 * n); fr = np.fft.rfftfreq(2 * n, 1 / SR); s = np.fft.irfft(X * np.exp(.5 * np.interp(fr / 1.16, f, L - L.max())) * np.clip(fr / 500, 0, 1), 2 * n)[:n]      # breath in through an open mouth
    s = _unit(s) * _exp(n, tight, .006); s = F.saturate(F.eq(s, ("hs", 4500, 5), ("pk", 1100, 3, .9)), "tube", 6, .7)[:n].mean(1).astype(float); s = fade(s, 0, .02); y = _one(_wide(s, .25), .85); return np.ascontiguousarray(fade(y[::-1], .01, .002)) if rev else y
def tongue_click(note="A5", length=.035, seed=0):
    r = np.random.default_rng([seed, 55]); n = n_(length * 4); t = np.arange(n) / SR; f = float(hz(_p(note))) * 2 ** r.uniform(-.04, .04)
    y = np.sin(TAU * f * np.cumsum(1 + .35 * np.exp(-t / .006)) / SR) * _exp(n, length / 2.3, .0006) + .35 * np.sin(TAU * 2.63 * f * t) * _exp(n, .005); b = _made("t", r); q = min(n, len(b)); y[:q] += .25 * b[:q]; return _one(y, .85)
_BK = {}
def _bank_of(audio, segs):
    if audio is None: return None
    A = _voice(audio)
    if A.key not in _BK: _BK[A.key] = V.vowels(A, _segs(A, segs))
    return _BK[A.key]

def mouth_kit(audio=None, segs=None, takes=4, seed=0, kick="F1", snare="G3", tom="A2"):
    """piece -> takes, for beatbox(). Pass the kick's note to tune it."""
    k = dict(audio=audio, segs=segs); S = range(seed * 100, seed * 100 + takes); N = _kitnoise(audio, segs); take = lambda c, i: N[c][i % len(N[c])]
    return {"kick": [voice_kick(kick, seed=i, **k) for i in S], "snare": [voice_snare(snare, seed=i, **k) for i in S], "rim": [_one(take("k", i), .75) for i in S],
            "hat": [breath_hat("closed", seed=i, **k) for i in S], "phat": [breath_hat("pedal", seed=i, **k) for i in S], "ohat": [breath_hat("open", seed=i, **k) for i in S],
            "shaker": [_one(take("s", i), .4) for i in S], "click": [tongue_click(seed=i) for i in S], "gasp": [gasp_perc(seed=i, **k) for i in S], "tom": [voice_kick(tom, .35, .24, .5, "u", seed=i, **k) for i in S]}
_FEEL = {"hat": -.003, "phat": -.003, "shaker": -.004, "ohat": -.002, "snare": .005, "rim": .002, "tom": .002}      # seconds a mouth leans
_FIRST = {"kick": 3, "snare": 3, "tom": 2, "rim": 2}
_LEAD = {"shaker": .025}
def beatbox(grid, rows, bars=1, at_beat=0.0, unit=.25, vel=.8, length_s=None, kit=None, human=1.0, one_mouth=True, seed=0, only=None, mute=None):
    ev = D.groove(grid, rows, at_beat, bars, unit, vel); kit = kit or _default_kit(); L = length_s if length_s is not None else grid.sec(at_beat + bars * 4) + .8; r = np.random.default_rng([seed, 61]); H = []; last = {}; drift = 0.0
    miss = sorted({e[1] for e in ev} - set(kit))
    if miss: raise KeyError(f"beatbox: no {miss} in the kit; it has {sorted(kit)}")
    for t, piece, v, art in ev:
        drift = .85 * drift + r.normal(0, .0022); T = kit[piece]; c = [i for i in range(len(T)) if i != last.get(piece)] or [0]; i = last[piece] = int(c[r.integers(len(c))]) if human else (last.get(piece, -1) + 1) % len(T)
        dt = human * (_FEEL.get(piece, 0) + drift + float(np.clip(r.normal(0, .0025), -.006, .006))); x = to_stereo(T[i]).astype(np.float64); sp = 2 ** (human * r.normal(0, .22) / 12); g = v ** 1.35 * (1 + human * float(np.clip(r.normal(0, .06), -.15, .15)))
        if human: q = np.arange(0, len(x) - 1, sp); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c_]) for c_ in (0, 1)], 1)
        H.append([t, max(0.0, t + dt - _LEAD.get(piece, 0)), piece, x * g])
    H.sort(key=lambda h: h[1]); out = np.zeros((n_(L), 2));
    for k, (t, t0, piece, x) in enumerate(H):
        if one_mouth:
            same = [h for h in H[max(0, k - 6):k + 7] if abs(h[0] - t) < 1e-6 and h[2] != piece]
            if any(_FIRST.get(h[2], 1) > _FIRST.get(piece, 1) for h in same): x = fade(x[:n_(.03)], 0, .015) * .6              # said together: the small sound shrinks
            nx = next((h[1] for h in H[k + 1:] if h[0] > t + 1e-6), None)
            if nx is not None and nx - t0 < len(x) / SR: x = fade(x[:max(1, n_(nx - t0))], 0, .006)
        if (only and piece not in only) or (mute and piece in mute): continue
        i = n_(t0); m = min(len(x), len(out) - i)
        if m > 0: out[i:i + m] += x[:m]
    return fade(_safe(out * .62), 0, .004)              # a fixed gain, so stems of the same seed add up
_DK = {}
def _default_kit():
    if 0 not in _DK: _DK[0] = mouth_kit()
    return _DK[0]

# ====================================================================================================== tuned voices
def _held(A, tol=14.0):
    """(start, end) of the longest loud voiced stretch, in seconds."""
    q = (A.f0 > 0) & (A.db > np.percentile(A.db, 95) - tol); q = np.convolve(q, np.ones(7) / 7, "same") > .5; d = np.diff(np.concatenate([[0], q.astype(int), [0]])); a, b = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    if not len(a): raise ValueError("voice_lead: no held, voiced sound in this recording")
    i = int(np.argmax(b - a)); return a[i] * FP, b[i] * FP
def voice_lead(notes, length_s, audio=None, purity=0.0, grit=.3, life=.6, octave=None, double=.2, seed=0, level=.16, **kw):
    A = _voice(shout(seed=0) if audio is None else audio, 1100.0); a, b = _held(A); w = b - a; seg = V.Seg(a, b, a + min(.06, .2 * w), b - min(.05, .12 * w), "", "", "a"); i, j = int(seg[2] / FP), int(seg[3] / FP)
    m = midi(np.where(A.f0[i:j] > 0, A.f0[i:j], np.nan)); m = np.interp(np.arange(len(m)), np.flatnonzero(np.isfinite(m)), m[np.isfinite(m)]); u = np.arange(len(m)); m = m - np.polyval(np.polyfit(u, m, 1), u); sh = m - np.convolve(np.pad(m, 20, mode="edge"), np.ones(41) / 41, "valid"); sh *= min(1.0, .35 / (sh.std() + 1e-9)); sh = np.clip(np.concatenate([sh, sh[::-1]]), -1, 1); pos = 0; N = []      # the shaking of the voice
    for q in sorted(notes, key=lambda q: q.t):
        art = {k: v for k, v in (q.art or {}).items() if k not in ("syl", "chop")}; k = max(2, int(q.d / .02)); u = np.linspace(0, 1, k); s = life * sh[(pos + (u * q.d / FP).astype(int)) % len(sh)] * np.minimum(1, u * q.d / .05); s = s - s.mean(); pos += int(q.d / FP)
        if art.get("bend"): be = sorted(art["bend"]); s = s + np.interp(u, [x[0] for x in be], [x[1] for x in be])
        if life or art.get("bend"): art["bend"] = list(zip(u.tolist(), s.tolist()))
        N.append(Note(q.t, q.d, q.p, q.v, art))
    k = {**dict(vowel_only=True, inhale=0, vib=.3, scoop=.8, porta=.06, human=0, match=.35, presence=1.0, comp=.8, release=.07), **kw}; n = n_(length_s); t = np.arange(n) / SR
    pu = np.interp(t, *zip(*purity)) if isinstance(purity, (list, tuple)) else np.full(n, float(purity)); pu = np.clip(pu, 0, 1)[:, None]
    voice = lambda N, sd, **e: (V.sing(A, [seg] * len(N), N, length_s, method="world", breath=.35, jitter=1.3, seed=sd, **{**k, **e}) * np.cos(pu * math.pi / 2) if pu.min() < 1 else 0) + (V.sing(A, [seg] * len(N), N, length_s, method="world", breath=0, jitter=.15, seed=sd, **{**k, "tilt": 2.0, **e}) * np.sin(pu * math.pi / 2) if pu.max() > 0 else 0)
    y = np.asarray(voice(N, seed), np.float64)
    if grit: y = y + (rasp(y, min(1.0, grit * 1.2), seed) - y) * np.cos(pu * math.pi / 2)
    if double:
        for c, pn, d in ((-7, -.8, .013), (8, .8, .019)): z = V.sing(A, [seg] * len(N), N, length_s, method="world", breath=.2, seed=seed + 3 + int(pn > 0), detune=c, **k)[:, 0]; z = _hp(np.pad(z, (n_(d), 0))[:n].astype(float), 300); y += double * z[:, None] * np.array([math.cos((pn + 1) * math.pi / 4), math.sin((pn + 1) * math.pi / 4)]) * 1.414
    if octave: y += octave * V.sing(A, [seg] * len(N), [Note(q.t, q.d, q.p - 12, q.v, q.art) for q in N], length_s, method="world", seed=seed + 9, **k)
    y *= level / max(1e-6, V._lvl(y)); return fade(_safe(y), .001, .005)
def _safe(y, top=.95):
    """level first; only stray peaks are rounded."""
    pk = np.abs(y).max(); y = np.where(np.abs(y) > .75, np.sign(y) * (.75 + .2 * np.tanh((np.abs(y) - .75) / .2)), y) if pk > top else y; return np.asarray(y, F32)

def voice_bass(notes, length_s, audio=None, t0=0.0, formant=-1.0, sub=.6, drive=5.0, seed=0, level=.2):
    A = _voice(babble("la mo do gu na bi do ma", 48)[0] if audio is None else audio); n = n_(length_s); ns = sorted(notes, key=lambda q: q.t)
    if not ns: return np.zeros((n, 2), F32)
    y = V.hardtune(A, [Note(q.t - t0, q.d, q.p, q.v, q.art) for q in ns], .02, formant=formant, method="world", breath=.05, seed=seed)[:, 0].astype(float); x = np.zeros(n); i = n_(t0); a = max(0, -i); m = min(len(y) - a, n - i - a)
    if m > 0: x[i + a:i + a + m] = y[a:a + m]
    e = np.sqrt(np.maximum(0, sosfiltfilt(butter(1, 9, fs=SR, output="sos"), x * x))); e = np.clip(e / (np.percentile(e[e > e.max() * .1], 60) + 1e-9), 0, 1.15) if e.max() > 1e-6 else e       # the sub opens and shuts with the mouth
    v = F.saturate(_hp(x, 100, 3), "tube", drive, .85, .3)[:n].mean(1).astype(float); K = n // HOP + 2; f = hz(np.interp(np.arange(n) / HOP, np.arange(K), V.pitch_curve(ns, K, 0, .02, 0, 0, 5, 1, 0, 0))); f = np.where(f > 98, f / 2, f)
    s = np.sin(TAU * np.cumsum(f) / SR); s = (s + .12 * s ** 3) * e; y = v / max(1e-9, V._lvl(v)) + sub * 1.6 * s; y *= level / max(1e-6, V._lvl(y)); return fade(_safe(to_stereo(y)), .002, .01)

def choir(chords, length_s, audio=None, segs=None, vowels="a", singers=3, attack=.35, release=.9, detune=9.0, vib=.14, breath=1.0, width=.9, seed=0, level=.16, bank=None):
    parts = V._parts(chords); B = bank or _bank_of(audio, segs); n = n_(length_s); K = n // HOP + 3; T = np.arange(K) * FP; out = np.zeros((n, 2)); tot = len(parts) * singers; rng = np.random.default_rng([seed, 71]); idx = 0
    order = sorted(range(len(parts)), key=lambda i: np.mean([q.p for q in parts[i]]) if parts[i] else 0)
    for a in order:
        ns = sorted(parts[a], key=lambda q: q.t)
        for b in range(singers):
            if not ns: continue
            mid = np.full(K, float(_p(ns[0].p))); g = np.zeros(K); off = rng.uniform(-.02, .05); at = attack * rng.uniform(.7, 1.4); runs = []
            for q, z in zip(ns, [None] + ns):
                if z is not None: u = np.clip((T - q.t - off) / (rng.uniform(.06, .14) if q.t - z.t - z.d < .06 else .004), 0, 1); mid += (_p(q.p) - _p(z.p)) * u * u * (3 - 2 * u)      # everybody slides at their own moment
                if runs and q.t - runs[-1][1] < .06: runs[-1][1] = q.t + q.d
                else: runs.append([q.t, q.t + q.d, q.v])
            for t0, t1, v in runs: u = np.clip((T - t0 - off) / at, 0, 1); g = np.maximum(g, (v / .8) * u * u * (3 - 2 * u) * np.where(T < t1, 1, np.exp(-np.maximum(0, T - t1) / release * 3)) * (T >= t0 + min(off, 0)))
            r = rng.uniform(4.6, 5.9); mid = mid + vib * rng.uniform(.6, 1.3) * np.sin(TAU * r * T + 1.2 * V._lp_noise(rng, K, .4) + rng.uniform(0, 6)) * np.clip((T - ns[0].t - rng.uniform(.3, .8)) / .8, 0, 1) + rng.uniform(-1, 1) * detune / 100 + .03 * V._lp_noise(rng, K, .6)
            y = _vox(mid, np.maximum(0, g * (1 + .09 * V._lp_noise(rng, K, .8))), vowels, B, rng.uniform(-.9, 1.0) + (-1.5 if ns[0].p < 55 else 0), .15 * breath, -1.0, .4, seed * 100 + idx)[:n]; y = np.pad(y, (0, n - len(y))) / max(1e-9, V._lvl(y))
            pn = ((idx * .618) % 1 * 2 - 1) * width * (.4 if a == order[0] else 1); out += y[:, None] * np.array([math.cos((pn + 1) * math.pi / 4), math.sin((pn + 1) * math.pi / 4)]) * 1.414 / math.sqrt(tot); idx += 1
    out = F.eq(_hp(out, 90), ("hs", 6000, 2), ("pk", 300, -2, .7))[:n].astype(np.float64); out *= level / max(1e-9, V._lvl(out)); return fade(_safe(out), .001, .02)

# ====================================================================================================== check
def _check():
    import tempfile, time; V.CACHE = tempfile.mkdtemp(prefix="kw_mouth_"); t0 = time.time(); bad = []
    def ok(name, c, info=""): print(f"{'ok  ' if c else 'FAIL'} {time.time() - t0:5.1f}s  {name}  {info}", flush=True); bad.extend([] if c else [name])
    def sane(y, L=None): return y.dtype == F32 and y.ndim == 2 and y.shape[1] == 2 and np.isfinite(y).all() and .02 < np.abs(y).max() <= 1.0 and (L is None or len(y) == n_(L))
    def cen(y): S = np.abs(np.fft.rfft(np.asarray(y, float).reshape(len(y), -1).mean(1), 1 << 15)) ** 2; return float((S * np.fft.rfftfreq(1 << 15, 1 / SR)).sum() / S.sum())
    def peak(y, lo, hi): m = np.asarray(y, float); S = np.abs(np.fft.rfft(m * np.hanning(len(m)), 1 << 20)); f = np.fft.rfftfreq(1 << 20, 1 / SR); q = (f > lo) & (f < hi); return float(f[q][S[q].argmax()])
    def decay(y, dB): e = np.sqrt(np.maximum(_lp(np.asarray(y, float).mean(1) ** 2, 40, 1), 0)); k = int(e.argmax()); q = np.flatnonzero(e[k:] < e[k] * 10 ** (dB / 20)); return (q[0] if len(q) else len(e) - k) / SR
    rise = lambda y: int(np.argmax(np.abs(y).max(1) > .1 * np.abs(y).max())) / SR
    # ---- made-up mouth
    N = noises(); c = {k: cen(N[k][0]) for k in "pkts"}; y = V.perc([Note(.1 * i, .1, 60, .8, {"syl": k}) for i, k in enumerate(["p", "t", "k", "ch"])], 1.0, N); ok("noises: p < k < t < s in brightness, V.perc plays them", c["p"] < c["k"] < c["t"] < c["s"] and sane(y, 1.0), {k: round(v) for k, v in c.items()})
    x, S = babble(); A = V.analyse(x); vo = np.mean([(A.f0[int(s[2] / FP) + 3:int(s[3] / FP) - 2] > 0).mean() for s in S]); f = V.syllables(A, n=len(S)); e = np.median([abs(a[2] - b[2]) for a, b in zip(f, S)]); ok("babble: vowels are voiced; V.syllables finds them", sane(x) and vo > .9 and e < .06, f"voiced {vo:.2f}, vowel starts off by {e * 1000:.0f} ms (median)")
    s = V.osc([Note(.05, 1.4, 64, .8, {"vib": 0})], 1.6, jitter=0, breath=0); h = rasp(s, .6)
    def sub(y): m = y[n_(.5):n_(1.2)].mean(1); q = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); f0 = float(hz(64)); d = np.abs(f / f0 - np.round(f / f0)); w = (f > 300) & (f < 3000); return 10 * math.log10(q[w & (d > .25)].sum() / q[w].sum())
    ok("rasp: more sound between the harmonics, same level; amount 0 changes nothing", sane(h) and sane(shout()) and sub(s) + 3 < sub(rasp(s, .2)) < sub(h) and sub(h) > sub(s) + 9 and abs(20 * math.log10(V._lvl(h) / V._lvl(s))) < 1.5 and np.array_equal(rasp(s, 0), s), f"{sub(s):.1f} -> {sub(h):.1f} dB")
    # ---- syllable kit
    K = syllable_kit(x, S); g = Grid(120); y = K.play([Note(.5, .3, 57, .8, {"chop": "di"}), Note(1.0, .3, 60, .8, {"chop": 0})], 1.6); c = V.track(y, [Note(.5, .3, 57), Note(1.0, .3, 60)]); ok("kit: a syllable sung on a note", sane(y, 1.6) and np.nanmax(np.abs(c)) < 25, f"cents {np.round(c, 1)}")
    y = K.play([Note(.5, .3, 0, .8, {"chop": "gu", "spoken": True})], 1.2); B = V.analyse(y); v0 = np.flatnonzero(B.f0 > 0); i = K.index("gu"); on = v0[0] * FP; p_ = float(midi(np.median(B.f0[v0]))); ok("kit: as spoken, the vowel is on the beat", abs(on - .5) < .02 and abs(p_ - K.pitches[i]) < .6, f"vowel at {on:.3f} s, pitch {p_:.2f} (spoken {K.pitches[i]})")
    y, lead = K.hit(0, rev=True, d=.2); z, l2 = K.hit(0); ok("kit: backwards is the same sound the other way round", abs(len(y) - len(z)) < 5 and np.corrcoef(y[::-1][:len(z), 0], z[:len(y), 0])[0, 1] > .95 and abs(lead - (len(y) / SR - .2)) < 1e-6)
    a = K.play([Note(.3, .5, 50, .8, {"chop": 3}), Note(.42, .1, 57, .8, {"chop": 0})], 1.2); b = K.play([Note(.42, .1, 57, .8, {"chop": 0})], 1.2, seed=1); e = float(np.abs(a[n_(.46):] - b[n_(.46):]).max()); ok("kit: a new syllable cuts the last", e < 1e-4, f"rest {e:.1e}")
    y = K.play([Note(.3, .4, 0, 1.0, {"chop": k, "spoken": True, "pan": 1}) for k in range(5)], 1, choke=False); ok("kit: loud, hard to one side and on top of each other, still under full scale", sane(y, 1.0), f"peak {np.abs(y).max():.2f}")
    W = K.write(g, "0 1x2 - r2 | mo+5 _ 3 .", unit=.5); ok("kit: written as text", [w.art["chop"] for w in W] == [0, 1, 1, 2, 4, 3] and W[3].art.get("rev") and abs(W[4].p - K.pitches[4] - 5) < 1e-6 and abs(W[4].d - .5) < 1e-9 and "spoken" not in W[4].art and sane(K.play(W, 2.6), 2.6) and len(K.write(g, "0 1", bars=2)) == 16)
    # ---- drums
    y = voice_kick("F1", length=.2); f = peak(y[n_(.22):, 0], 30, 80); d = decay(y, -20); e = 1200 * math.log2(f / float(hz(29))); ok("kick: falls to its note, length holds", sane(y) and abs(e) < 40 and .12 < d < .28, f"{e:+.0f} cents, -20 dB after {d * 1000:.0f} ms, starts {rise(y) * 1000:.1f} ms in")
    sn = voice_snare(); q = _lp(sn.mean(1).astype(float), 400)[n_(.012):n_(.09)]; f = peak(q, 120, 320); ok("snare: a body on its note under a bright hiss", sane(sn) and abs(12 * math.log2(f / float(hz(55)))) < 2.5 and cen(sn) > 1500 and rise(sn) < .006, f"body {f:.0f} Hz, centre {cen(sn):.0f} Hz")
    H = {k: breath_hat(k) for k in _HAT}; d = {k: decay(v, -20) for k, v in H.items()}; T = breath_hats("closed", 4); ok("hats: bright, ghost < closed < pedal < open in length, takes differ", all(sane(v) and cen(v) > 6000 for v in H.values()) and d["ghost"] < d["closed"] < d["pedal"] < d["open"] and len({t[:900].tobytes() for t in T}) == 4, {k: round(v * 1000) for k, v in d.items()})
    a, b = gasp_perc(), gasp_perc(rev=True); ok("gasp: in at once, backwards into the end", sane(a) and sane(b) and np.abs(a).max(1).argmax() < len(a) * .2 and np.abs(b).max(1).argmax() > len(b) * .8); c = tongue_click(); f = peak(c[:, 0], 500, 2500); ok("tongue click: on its note", sane(c) and abs(12 * math.log2(f / float(hz(81)))) < 1.5, f"{f:.0f} Hz")
    rows = {"kick": "X.......X.......", "snare": "....X.......X...", "hat": "..x...x...x...x."}; y = beatbox(g, rows, 2, seed=3); z = beatbox(g, rows, 2, human=0)
    def errors(**k):                                              # piece by piece, so no tail hides an attack
        o = []
        for piece in rows:
            e = np.abs(beatbox(g, rows, 2, only={piece}, **k)).max(1)
            for i, c in enumerate(rows[piece] * 2):
                if c != ".": t = i * .125; a = max(0, n_(t - .03)); w = e[a:n_(t + .06)]; o.append((a + int(np.argmax(w > .1 * w.max()))) / SR - t)
        return np.array(o)
    a, b = errors(seed=3), errors(human=0); ok("beatbox: near the grid with human timing, on it without", sane(y) and sane(z) and len(a) == 16 and np.abs(a).max() < .02 and np.abs(b).max() < .003 and a[1:].std() > .001, f"errors {np.abs(a).max() * 1000:.1f} ms at most, spread {a[1:].std() * 1000:.1f} ms; human=0 {np.abs(b).max() * 1000:.1f} ms")
    r = {"kick": "X...X...", "hat": "xxxxxxxx"}; L = 2.8; full = beatbox(g, r, 1, length_s=L); parts = sum(beatbox(g, r, 1, length_s=L, only={k}).astype(float) for k in r); hats = beatbox(g, {"hat": "x"}, 1, human=1); u = [hats[n_(i * .125):n_(i * .125 + .1)].tobytes() for i in range(16)]
    ok("beatbox: stems add up, no two hits alike, same seed same audio", np.abs(full - parts).max() < 1e-4 and len(set(u)) == 16 and np.array_equal(full, beatbox(g, r, 1, length_s=L))); y = beatbox(g, {"kick": "X...", "di": "..x."}, 1, kit={**mouth_kit(takes=2), **K.pieces(head=.09)}); ok("beatbox: syllables as drums", sane(y))
    y = np.concatenate([voice_snare(audio=x, segs=S), breath_hat(audio=x, segs=S), voice_kick(audio=x, segs=S), gasp_perc(audio=x, segs=S)]); ok("drums: from a recording", sane(y) and len(noises(x, S)) >= 12)
    # ---- tuned voices
    M = [Note(.2, .6, 67, .8), Note(.8, .4, 70, .8), Note(1.4, .9, 62.5, .8)]; y = voice_lead(M, 2.6, seed=1); z = voice_lead(M, 2.6, purity=1, life=0, double=0); c, c2 = V.track(y, M), V.track(z, M)
    def shake(y): B = V.analyse(y, fmax=1100); q = midi(np.maximum(B.f0[int(1.55 / FP):int(1.8 / FP)], 1)); return float(np.std(np.diff(q)))
    ok("lead: in tune (62.5 too), purity takes the noise and the shake away", sane(y, 2.6) and sane(z, 2.6) and np.nanmax(np.abs(np.r_[c, c2])) < 35 and shake(z) < shake(y), f"cents {np.round(c, 1)} pure {np.round(c2, 1)}, shake {shake(y):.3f} -> {shake(z):.3f}")
    ns = [Note(0, 1, 36, .8), Note(1, 1.2, 31, .8)]; x2, _ = babble("la mo do gu na bi do ma", 48); y = voice_bass(ns, 2.6, x2, t0=.1); f = [peak(y[n_(a):n_(a + .8), 0], 28, 90) for a in (.15, 1.15)]; e = [1200 * math.log2(q / float(hz(m))) for q, m in zip(f, (36, 31))]
    E = lambda v: np.sqrt(np.maximum(0, sosfiltfilt(butter(1, 9, fs=SR, output="sos"), np.asarray(v, float) ** 2)))[::480]; q = np.zeros(n_(2.6)); q[n_(.1):n_(.1) + len(x2)] = x2[:n_(2.5), 0]; r = float(np.corrcoef(E(q), E(_hp(y[:, 0].astype(float), 150)))[0, 1]); ok("bass: notes in the lows, the sentence's own rhythm above", sane(y, 2.6) and max(map(abs, e)) < 25 and r > .6 and np.array_equal(y[:, 0], y[:, 1]), f"cents {np.round(e, 1)}, rhythm r = {r:.2f}")
    y = choir([(0, 2, ["F3", "A3", "C4"]), (2, 2, ["E3", "G3", "C4"])], 5, attack=.2); e = [1200 * math.log2(peak(y[n_(a):n_(a + 1.2), :].mean(1), float(hz(m)) * .97, float(hz(m)) * 1.03) / float(hz(m))) for a, m in ((.6, 53), (.6, 57), (.6, 60), (2.5, 52), (2.5, 55))]; lv = [V._lvl(y[n_(a):n_(a + .2)]) for a in (1.6, 1.95, 2.4)]; r = float(np.corrcoef(y[n_(.5):n_(4), 0], y[n_(.5):n_(4), 1])[0, 1])
    ok("choir: the chord is there, no hole at the change, wide", sane(y, 5.0) and max(map(abs, e)) < 25 and lv[1] > .6 * min(lv[0], lv[2]) and r < .9, f"cents {np.round(e, 1)}, levels {np.round(lv, 3)}, left/right {r:.2f}")
    a = choir([(0, 3, ["A3"])], 3, vowels=[(0, "u"), (2.5, "a")], attack=.05); u = [cen(_hp(a[n_(q):n_(q + .4)].mean(1).astype(float), 300)) for q in (.2, 2.4)]; b = choir([(0, 1, ["A3", "E4"])], 1.5, x, S); ok("choir: u opens to a; from a recorded voice", u[1] > 1.15 * u[0] and sane(b, 1.5), f"centre {u[0]:.0f} -> {u[1]:.0f} Hz")
    print("MOUTH OK" if not bad else f"FAILED: {bad}"); return bool(bad)
if __name__ == "__main__": raise SystemExit(_check())
