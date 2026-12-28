"""kw.keys: keyboards, mallets, guitars, harp, plus chord voicing and comping. Everything lands on core.hz().

Every instrument:  fn(notes, length_s, seed=0, **p) -> (n,2) float32, 48 kHz, t=0 at sample 0. Notes: kw.core.Note (seconds, midi, vel).
  Pass length_s = tail(notes, 2.0) so the last note can ring (tail comes from kw.sampler, re-exported here).
  Levels: a busy part at vel .7 lands at -18..-22 LUFS (marimba -15), peaks under .75; a fast peak tamer is built in and level=dB
  trims after it. Velocity changes the TIMBRE as well as the level: .3 is soft and dark, .6 normal, .9+ barks. Play with it; a part at one velocity sounds like MIDI.
  pedal=[(down_s, up_s), ...] sustain pedal (rhodes, wurli, piano, vibes); pedal_on(grid, change_beats, end_beat) builds it.
  wah= (rhodes, wurli, clav, funkgtr, funkmute): 'auto' follows the playing | 0..1 parked | [(t, 0..1), ...] | ('lfo', hz) | f(t).
  art keys on any sampled note: vib, bend, slide_from, scoop, fall, pan, plus 'bright' (dB), 'decay' (s), 'rel' (s), 'gain' (dB).

KEYBOARDS
  rhodes(trem=.35, rate=5.4, drive=.15, bell=0, chorus=0, noise=.3, wah=None)   Mark I. trem = stereo suitcase pan 0..1 (number or
      path); drive 0..1 (0 clean, .15 warm, .3 barks on chords, .6 fuzzes); bell -1..1 tine sparkle; chorus 0..1. Range 29-96, best 40-88.
  wurli(trem=.3, rate=5.6, drive=.35, bell=0, wah=None)   EP200, mono tremolo, reedy bite. Range 33-92.
  piano(bright=.5, felt=0, kind='grand', pedal=None, width=.8, air=.15)   kind 'grand' (Steinway) | 'upright' (home Kawai) | 'cp80'
      (electric grand: disco, city pop). bright 0..1 (.8 for house stabs). felt 0..1 switches to a close felted upright, 2 a.m. quiet.
  clav(wah=None, mute=0, pickup='both', tone=.6, drive=.25, comp=.6, keyoff=.7, phaser=0)   modelled D6. pickup 'bridge' thin and
      snappy, 'neck' fat, 'both', 'thin' (out of phase, nasal). mute 0..1 = the slider (.3 = tight, .7 = plucky). Short d (.05-.12 s)
      IS the funk: the key-off clack is part of the sound. art tech 'ghost' = muted tap, 'mute' = muted note. Best 41-84.
  organ(drawbars='888000000', leslie='slow', perc=None, vib=None, click=.5, drive=.3, decay=None)   tonewheel + rotary speaker.
      leslie 'slow' | 'fast' | 'stop' | 'off' | [(t, 'fast'), ...] with real spin-up and spin-down. drawbars may be [(t, '888...'), ...].
      perc '3 fast' | '2 fast' | '3 slow soft'; vib 'C3' 'C2' 'V3'. decay=.25 = percussive house-organ stab / organ bass.
      Presets: jazz '888000000' perc='3 fast' vib='C3'; gospel full '888888888' drive .5; soft '808000004'; garage '800800000' decay=.3.
  rotary(x, speed='slow', drive=.2)   the same speaker for any other sound (guitar, vibes, voice).
MALLETS, HARP, BOX   (marimba, glock, harp and musicbox ring freely: d is ignored unless art ring=False)
  vibes(motor=4.6, depth=.45, mallet='medium', pedal=None)   mallet 'soft' | 'medium' | 'hard' | 'bow'; motor in Hz (0 = off) or a path.
      Without pedal the bar is damped at the end of d. Sounding range 53-89.
  marimba(hard=.4)   41-96; art tech 'roll' turns a long note into a tremolo (roll(note, rate=13) does it by hand).
  glock(hard=.5)  79-108.   harp(bright=.5, ring=True)  28-101.   musicbox(age=.4, mech=.3, box=.6)  modelled, 70-103; age detunes
      the comb, mech is the clockwork noise (0 for a clean tone).
GUITARS
  nylon(noise=.4, bright=.5, air=.3, body=.5)   classical guitar, 40-83, three real dynamics. noise = squeaks, thumps. tech 'thumb',
      'nail', 'mute'. art vib .15-.3 on long melody notes; slide_from=-1 or -2 for a slid note.
  funkgtr(wah=None, mute=0, pickup='quack', squash=.6, amp=.3, bright=.5, double=False, strum=.014)   Strat chords. Feed it from
      comp(..., style='funk', updown=True); 's' in the rhythm = scratch. double=True = two real takes, left and right. pickup 'quack' | 'bridge'.
  funkmute(wah=None, tune="tail")   single-string muted funk line, 40-71, always short. tune="heard": in tune from its first moment.
  strum(chord, t, d, v, spread=.018, dir='down') -> Notes.   bossa(grid, chords, at=0, vel=.62) -> Notes: thumb + fingers, 2-bar pattern.
  gliss(p0, p1, t, d, scale, root) -> Notes for harp/marimba/vibes runs (scale = pitch classes above root; default G major).

HARMONY
  Symbols: maj7 maj9 6 6/9 m7 m9 m11 m6 m6/9 mMaj7 7 9 11 13 13b9 7b9 7#9 7#11 13#11 7b13 7alt 9sus 13sus sus2 dim dim7 m7b5 maj7#11
      add9 aug 5, any slash bass ('Cmaj7/G').  Chord(sym) -> .root .bass .third .fifth .seventh .ext .tones()
  voice(sym, style='rootless', near=62, low=None, high=None, n=None, bass=False) -> [midi]
  lead([sym, ...], style, low=52, high=76, near=None, n=None, start=None, bass=False) -> [[midi], ...]   best voice leading over the
      WHOLE progression (dynamic programming; start = previous voicing). Styles:
      rootless (3 7 9 13, jazz left hand) | spread (two hands, root or slash bass at the bottom; use low=36, high=79) | drop2 (strings,
      horns, vibes) | cluster (seconds: Rhodes, voices) | triad | shell | funk (3-note guitar/clav grips; low=57, high=79) | quartal.
  bass_note(sym, near=40) -> midi     timeline('Gmaj9 | Em9 A7 | % | N.C.', beats_per_bar=4, at=0) -> [(beat, dur, sym), ...]
  comp(grid, chords, rhythm='x.......', style='rootless', low=54, high=77, vel=.72, step=.25, gate=.55, push=True, strum=0,
       updown=False, human=.005, hv=.06, bass=False, n=None, at=0, seed=0, beats=None, tech=None, voicings=None) -> [Note]
      chords: a bar string as above, or [(beat, dur, 'Gmaj9' | 'G3 B3 D4' | [55, 59]), ...] (THEME_CHORDS works as is).
      rhythm: one character per step, repeated to the end; spaces and | are ignored.  X accent, x normal, o soft, g ghost tap,
      s scratch (S loud), m muted, '-' holds the previous hit, '.' rest.  A held hit within half a beat before a change plays the NEXT
      chord (push). updown = alternate pick strokes. human = timing sd in s, hv = velocity sd.
  clav_groove(grid, chords, stabs='X..x..X...x.X...', ghosts='..g.gg.g.g.g.g.g', low=55, high=74, vel=.85) -> two-hand clavinet Notes.

EXAMPLES
  g = Grid(108, swing=.55); L = 12
  a = clav(clav_groove(g, "G9 | C9 | G9 | F9 G9"), L, wah='auto', pickup='neck')
  b = funkgtr(comp(g, "G9 | C9", "X.sx.sX.s.xsX.sx", "funk", 57, 79, updown=True, beats=16), L, double=True)
  c = rhodes(comp(g, THEME_CHORDS, "x---..o-x-..g.x-", "rootless", strum=.012), tail(...), trem=.4, drive=.25)
  d = nylon(bossa(Grid(132), "Abmaj9 | Dbm6/9 | Abmaj9 | Eb13sus"), L);   e = organ(notes, L, leslie=[(0, 'slow'), (6, 'fast')])

LIMITS (honest)
  Speed: 2-minute parts of 700-1,800 notes took 7-25 s on the busy laptop (vibes slowest, funkgtr double=True 14 s). Two parts share one set of samples in memory.
  Clav, organ and music box are models: strong in a mix, less convincing alone and exposed for long. Rhodes, wurli, pianos, mallets, harp,
  nylon and strat are recordings. Wurli, CP80, marimba, vibes, glock and harp have ONE take per layer: fast repeats of one key
  alternate with a neighbour's sample, but vary velocity too. Nylon and strat have several takes. The strat is even within about 6 dB from key to key.
  Vibes and high Rhodes (above C5) are close to a sine, so alone they can read as a music box: voice them below D5, use trem/motor.
  The grand is close and warm; for a modern pop piano use bright=.75-.9. Tails past length_s are cut (15 ms fade).
  Chords below about E3 in rootless style get muddy next to the bass: keep low >= 52. No legato between notes except glide/slide_from.
"""
from __future__ import annotations
import os
os.environ.setdefault("NUMBA_NUM_THREADS", "3")
import math, re, itertools, functools
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, resample_poly, fftconvolve
from .core import SR, HOME, missing, Note, Grid, hz, midi, db, n_, p, to_stereo, fit
from .sampler import Bank, sinc_read, tail, pitch_curve

# ====================================================================== harmony
_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def _pc(s): return (_PC[s[0].upper()] + s.count("#") - s[1:].count("b")) % 12

class Chord:
    """parsed symbol: root, bass (pitch classes), third, fifth, seventh, ext (semitones above the root; None = absent), kind."""
    def __init__(c, sym):
        c.sym = sym; s = sym.strip().replace("♭", "b").replace("♯", "#").replace("Δ", "maj7").replace("ø", "m7b5").replace("°", "dim").replace("(", "").replace(")", "").replace(",", "").replace(" ", "")
        m = re.match(r"^([A-G][#b]?)(.*)$", s)
        if not m: raise ValueError(f"chord symbol not understood: {sym!r}")
        c.root = _pc(m[1]); b = m[2]; c.bass = c.root; mb = re.match(r"^(.*)/([A-G][#b]?)$", b)
        if mb: b, c.bass = mb[1], _pc(mb[2])
        c.third, c.fifth, c.seventh, ext, full = 4, 7, None, set(), b
        mods = re.findall(r"(?:add|omit|no)\d+|sus[24]?|alt|[#b](?:5|9|11|13)", re.sub(r"^(maj|M|mM|m|min|dim|aug|\+|-)*", "", b)); core = b
        for x in mods: core = core.replace(x, "", 1)
        core = core.replace("mMaj", "mM").replace("mmaj", "mM").replace("minmaj", "mM").replace("min", "m").replace("-", "m")
        num = lambda t: int(re.sub(r"\D", "", t) or 0); n = num(core.replace("6/9", "69")); c.kind = "maj"
        def stack(k):
            if k >= 9: ext.add(14)
            if k == 11: ext.add(17)
            if k == 13: ext.add(21)
        if core.startswith("mM"): c.third, c.seventh, c.kind = 3, 11, "mM"; stack(n)
        elif core.startswith("maj") or core.startswith("M"):
            if n in (6, 69): c.seventh = 9
            elif n: c.seventh = 11
            if n == 69: ext.add(14)
            elif n: stack(n)
        elif core.startswith("dim"): c.third, c.fifth, c.kind = 3, 6, "dim"; c.seventh = 9 if n == 7 else None
        elif core.startswith("aug") or core.startswith("+"): c.fifth = 8; c.seventh = 10 if n == 7 else None
        elif core.startswith("m"):
            c.third, c.kind = 3, "min"
            if n in (6, 69): c.seventh = 9
            elif n: c.seventh = 10
            if n == 69: ext.add(14)
            elif n: stack(n)
        elif n in (6, 69): c.seventh = 9; ext |= {14} if n == 69 else set()
        elif n == 5: c.third = None; c.kind = "power"
        elif n: c.seventh, c.kind = 10, "dom"; stack(n)
        elif core: raise ValueError(f"chord symbol not understood: {sym!r} (left over {core!r})")
        if c.kind == "dom" and n == 11: c.third = None
        for x in mods:
            if x in ("sus", "sus4"): c.third = 5; c.kind = "sus" if c.kind in ("dom", "sus") else c.kind; ext.discard(17)
            elif x == "sus2": c.third = 2
            elif x == "alt": c.fifth = None; ext -= {14}; ext |= {13, 15, 20}
            elif x == "b5": c.fifth = 6
            elif x == "#5": c.fifth = 8
            elif x == "b9": ext.discard(14); ext.add(13)
            elif x == "#9": ext.discard(14); ext.add(15)
            elif x == "#11": ext.discard(17); ext.add(18)
            elif x == "b13": ext.discard(21); ext.add(20)
            elif x == "add9": ext.add(14)
            elif x == "add11": ext.add(17)
            elif x.startswith(("omit", "no")):
                if x.endswith("3"): c.third = None
                if x.endswith("5"): c.fifth = None
        c.ext = sorted(ext)
    def tones(c):
        """all pitch classes, root first."""
        return [(c.root + x) % 12 for x in [0, c.third, c.fifth, c.seventh, *c.ext] if x is not None]
    def essential(c, n=4, root=False):
        """the n most telling intervals: third, seventh, colours, then fifth, then root."""
        o = [c.third, c.seventh]; cols = sorted(c.ext, key=lambda e: {13: 0, 15: 1, 18: 0, 20: 1, 21: 1, 14: 2, 17: 2}[e])
        o += cols
        if c.kind == "sus": o = [c.third, c.seventh, 14 if 13 not in c.ext else 13] + [e for e in cols if e not in (13, 14)]
        if c.fifth is not None: o.append(c.fifth)
        o.append(0); r = []
        for x in o:
            if x is not None and x % 12 not in [y % 12 for y in r]: r.append(x)
        r = r[:n]
        if root and 0 not in r: r = [0] + r[:max(1, n - 1)]
        return [x % 12 for x in r]

@functools.lru_cache(4096)
def _candidates(sym, style, low, high, n):
    c = Chord(sym); out = set(); R = c.root
    def closed(pcs):                                      # all rotations in close position, every octave that fits
        k = len(pcs); s = sorted(set(q % 12 for q in pcs))
        for i in range(len(s)):
            o = s[i:] + [q + 12 for q in s[:i]]
            for oc in range(1, 9):
                v = [q + 12 * oc for q in o]
                yield v
    ab = lambda iv: [(R + x) % 12 for x in iv]
    if c.kind == "power": it = ([r, r + 7, r + 12] for r in range(24, 96) if r % 12 == R)
    elif style == "triad":
        iv = [0, c.third if c.third is not None else 7, c.fifth if c.fifth is not None else 8 if 20 in c.ext else 6]; it = closed(ab(iv))
    elif style in ("rootless", "cluster", "drop2"):
        k = n or 4; iv = c.essential(k, root=False)
        if len(iv) < 3: iv = [x for x in (0, c.third, c.fifth) if x is not None]
        it = closed(ab(iv))
        if style == "drop2": it = (sorted([v[-2] - 12] + v[:-2] + [v[-1]]) for v in list(it) if len(v) >= 3)
        if style == "cluster":
            iv = c.essential(k, root=c.kind not in ("dom", "sus") and 14 in c.ext or c.seventh == 9); L = list(closed(ab(iv))); sp = min(v[-1] - v[0] for v in L); it = [v for v in L if v[-1] - v[0] <= sp + 1]
    elif style == "funk":                                 # three-note grips on the top strings, 2..7 semitones between neighbours
        iv = c.essential(4); it = (list(v) for q in itertools.combinations(ab(iv), n or 3) if len({c.third, c.seventh} & {(x - R) % 12 for x in q}) for v in closed(list(q)) if all(2 <= b - a <= 7 for a, b in zip(v, v[1:])))
    elif style == "shell":
        it = ([r, r + a] + ([r + b] if b else []) for r in range(24, 90) if r % 12 == R for a, b in [((c.third or 7), (c.seventh or 12)), ((c.seventh or c.fifth or 7), (c.third or 7) + 12)])
    elif style == "spread":                               # two hands: root (or slash bass) low, seventh or fifth, then third and colours above
        k = n or 5; up = [x for x in c.essential(k, root=False)]; L = []
        for r in range(28, 60):
            if r % 12 != c.bass: continue
            for lh in {(c.seventh or c.fifth or 7), c.fifth if c.fifth is not None else 8 if 20 in c.ext else (c.seventh or 7)}:
                a = r + ((R - c.bass) % 12 if c.bass != R else 0) + lh
                if a - r > 16: a -= 12
                if a - r < 6: a += 12
                rest = [x for x in up if (R + x) % 12 != a % 12][:max(2, k - 2)]
                for v in closed(ab(rest)):
                    if a + 2 < v[0] < a + 11: L.append([r, a] + v)
        it = L
    elif style == "quartal":
        pcs = set(c.tones()) | ({(R + 2) % 12, (R + 5) % 12} if c.kind in ("min", "sus") else {(R + 2) % 12, (R + 9) % 12} if c.kind == "maj" else set()); L = []
        for b in range(30, 90):
            v = [b]
            for _ in range((n or 4) - 1):
                nx = [v[-1] + d for d in (5, 6, 4) if (v[-1] + d) % 12 in pcs]
                if not nx: break
                v.append(nx[0])
            if b % 12 in pcs and len(v) == (n or 4) and any((R + (c.third or 7)) % 12 == q % 12 or (c.seventh and (R + c.seventh) % 12 == q % 12) for q in v): L.append(v)
        it = L
    else: raise ValueError("style must be rootless, spread, drop2, cluster, triad, shell, funk or quartal")
    for v in it:
        v = tuple(int(x) for x in sorted(set(v)))
        if v and v[0] >= low and v[-1] <= high: out.add(v)
    return sorted(out), c

def _ugly(v, c, style):
    """cost of a voicing on its own: mud in the bass, minor ninths, a semitone on top."""
    e = 0.0
    for a, b in zip(v, v[1:]):
        if a < 48 and b - a < 7: e += (7 - (b - a)) * .9
        elif a < 54 and b - a < 3: e += 2.5
    for a, b in itertools.combinations(v, 2):
        if (b - a) in (13, 25) and not ((b - c.root) % 12 == 1): e += 4
    if len(v) > 2 and v[-1] - v[-2] == 1: e += 3
    if style == "cluster": e -= .4 * sum(1 for a, b in zip(v, v[1:]) if b - a <= 2)
    return e

def _move(a, b):
    x, y = (a, b) if len(a) <= len(b) else (b, a); k = len(y) - len(x)
    best = min(sum(abs(u - w) for u, w in zip(x, y[i:i + len(x)])) for i in range(k + 1)); return best + .8 * abs(a[-1] - b[-1]) + 1.5 * k

def voice(chord_symbol, style="rootless", near=62, low=None, high=None, n=None, bass=False):
    lo = low if low is not None else (28 if style == "spread" else near - 14); hi = high if high is not None else (near + 22 if style == "spread" else near + 14)
    cand, c = _candidates(chord_symbol, style, lo, hi, n)
    if not cand: cand, c = _candidates(chord_symbol, style, 24, 100, n)
    if not cand: cand, c = _candidates(chord_symbol, "triad", 24, 100, n)
    v = min(cand, key=lambda v: abs(np.mean(v) - near) + _ugly(v, c, style)); return ([bass_note(chord_symbol)] if bass else []) + list(v)

def lead(list_of_symbols, style="rootless", low=52, high=76, near=None, n=None, start=None, bass=False):
    S = list(list_of_symbols); near = (low + high) / 2 if near is None else near; C = []
    for s in S:
        cand, c = _candidates(s, style, low, high, n)
        if not cand: cand, c = _candidates(s, style, low - 7, high + 7, n)
        if not cand: cand, c = _candidates(s, "triad", low - 7, high + 7, n)
        if not cand: raise ValueError(f"no {style} voicing of {s} between {low} and {high}")
        cost = np.array([_ugly(v, c, style) + .35 * abs(np.mean(v) - near) for v in cand]); C.append((cand, cost))
    D = C[0][1].copy(); B = []
    if start is not None: D = D + np.array([_move(tuple(start), v) for v in C[0][0]])
    for (pc, _), (cc, ck) in zip(C, C[1:]):
        M = np.array([[_move(a, b) for a in pc] for b in cc]) + D[None, :]; B.append(M.argmin(1)); D = M.min(1) + ck
    i = int(D.argmin()); path = [i]
    for b in reversed(B): i = int(b[i]); path.append(i)
    out = [list(C[k][0][i]) for k, i in enumerate(reversed(path))]
    return [[bass_note(s)] + v for s, v in zip(S, out)] if bass else out

def bass_note(chord_symbol, near=40):
    b = Chord(chord_symbol).bass; return int(b + 12 * round((near - b) / 12))

def timeline(chords, beats_per_bar=4, at=0.0):
    """'Gmaj9 | Em9 A7 | % | N.C.' -> [(beat, dur, symbol or None)]; a list of tuples passes through."""
    if not isinstance(chords, str): return [(b + at, d, s) for b, d, s in chords]
    out, last = [], None
    for i, bar in enumerate([b.strip() for b in chords.strip().strip("|").split("|")]):
        q = bar.split() or ["%"]
        for j, s in enumerate(q):
            s = last if s == "%" else None if s.upper() in ("N.C.", "NC", "-") else s; last = s; out.append((at + (i + j / len(q)) * beats_per_bar, beats_per_bar / len(q), s))
    return out

def comp(grid, chords, rhythm="x.......", style="rootless", low=54, high=77, vel=.72, step=.25, gate=.55, push=True, strum=0.0, updown=False, human=.005, hv=.06, bass=False,
         top=.06, n=None, at=0.0, near=None, seed=0, beats=None, tech=None, voicings=None):
    rng = np.random.default_rng(seed); tl = timeline(chords, at=at); syms = [s for _, _, s in tl]; ok = [i for i, s in enumerate(syms) if s is not None]
    if voicings is None:
        sy = [syms[i] for i in ok]; V = {}
        if sy and all(isinstance(s, str) and re.match(r"^[A-G][#b]?(?!\d\s)", s) and " " not in s for s in sy): V = dict(zip(ok, lead(sy, style, low, high, near, n)))
        else: V = {i: [p(x) for x in syms[i].split()] if isinstance(syms[i], str) else [p(x) for x in syms[i]] for i in ok}
    else: V = {i: list(voicings[k % len(voicings)]) for k, i in enumerate(ok)}
    r = [c for c in rhythm if c not in " |\n"]; end = beats + at if beats else max(b + d for b, d, _ in tl); nst = int(round((end - at) / step)); cells = [r[i % len(r)] for i in range(nst)]; out = []
    def at_beat(b):
        for i, (cb, cd, _) in enumerate(tl):
            if cb - 1e-6 <= b < cb + cd - 1e-6: return i
        return None
    i = 0
    walk = 0.0
    while i < nst:
        c = cells[i]
        if c in ".-~_": i += 1; continue
        j = i + 1
        while j < nst and cells[j] in "-~_": j += 1
        b0, held = at + i * step, j - i > 1; k = at_beat(b0); b1 = at + j * step
        if push and held and k is not None and k + 1 < len(tl) and tl[k + 1][0] - b0 <= .5 + 1e-6 and tl[k + 1][0] < b1 - 1e-6: k += 1
        i = j
        if k is None or k not in V: continue
        v = V[k]; nx = next((q for q in range(k + 1, len(tl)) if q in V and tl[q][0] < b1 - 1e-6 and syms[q] != syms[k]), None)
        if held and nx is not None and not (push and tl[nx][0] - b0 <= .5): b1 = min(b1, tl[nx][0])
        t0 = grid.sec(b0); d = (grid.sec(b1, swing=False) - grid.sec(b0, swing=False)) * (.97 if held else gate); t0 += rng.normal(0, human); lv = {"X": 1.0, "x": .82, "o": .62, "g": .34, "s": .6, "S": .85, "m": .7}.get(c, .8) * vel / .82
        walk = .8 * walk + rng.normal(0, hv * .45); lv *= (1 + (walk + rng.normal(0, hv * .7) + (0 if not hv else .03 if abs(b0 - round(b0)) < 1e-6 else -.02 if abs(2 * b0 - round(2 * b0)) < 1e-6 else -.05)))
        art = {"strum": len(out)}
        if tech: art["tech"] = tech
        if c == "g": d = min(d, .055); v = v[len(v) // 3:len(v) // 3 + 2]; art["tech"] = "ghost"
        if c in "sS": art["tech"] = "scratch"; v = v[-1:]; d = min(d, .08)
        if c == "m": art["tech"] = "mute"
        up = updown and int(round(b0 / step)) % 2 == 1; order = v[::-1] if up else v
        if bass and c not in "gsS" and isinstance(syms[k], str): order = [bass_note(syms[k])] + list(order)
        for q, m in enumerate(order):
            tt = t0 + q * strum / max(1, len(order) - 1) + (abs(rng.normal(0, .0022)) if human else 0); vv = lv + (top if m == max(v) else -.03) + rng.normal(0, hv) * vel
            out.append(Note(max(0.0, tt), max(.02, d - (tt - t0)), float(m), float(np.clip(vv, .05, 1)), {**art, **({"up": 1} if up else {})}))
    return out

def strum(chord, t, d, v=.7, spread=.018, dir="down", seed=0, **art):
    """one strummed chord (list of midis or 'C3 G3 E4') -> Notes. dir 'down' = low to high."""
    rng = np.random.default_rng(seed); q = sorted(p(x) for x in (chord.split() if isinstance(chord, str) else chord)); q = q[::-1] if dir == "up" else q; k = len(q); out = []
    for i, m in enumerate(q):
        dt = spread * (i / max(1, k - 1)) ** .85 + abs(rng.normal(0, .0012)); out.append(Note(t + dt, max(.03, d - dt), float(m), float(np.clip(v * (.92 + .1 * i / k) + rng.normal(0, .03), .05, 1)), {"strum": int(t * 1000), **({"up": 1} if dir == "up" else {}), **art}))
    return out

def pedal_on(grid, change_beats, end_beat, lag=.07):
    """legato pedalling: up at every chord change, down again just after. -> spans for piano/rhodes/vibes/harp(pedal=...)."""
    b = sorted(change_beats) + [end_beat]; return [(grid.sec(a, swing=False) + lag, grid.sec(c, swing=False) + .02) for a, c in zip(b, b[1:])]

def bossa(grid, chords, at=0.0, vel=.62, low=52, high=72, seed=0, human=.006, bass_near=43):
    """Joao Gilberto style nylon guitar: thumb on 1 and 3 (root, fifth), three fingers on the two-bar syncopation. -> Notes for nylon()."""
    tl = timeline(chords, at=at); rng = np.random.default_rng(seed); sy = [s for _, _, s in tl if s]; V = iter(lead(sy, "rootless", low, high, n=3)); out = []; end = max(b + d for b, d, _ in tl); vo = [(b, d, s, next(V) if s else None) for b, d, s in tl]
    def ch(b): return next(((cb, cd, s, v) for cb, cd, s, v in vo if cb - 1e-6 <= b < cb + cd - 1e-6 and s), None)
    b = at
    while b < end - 1e-6:                                 # thumb
        c = ch(b)
        if c:
            r = bass_note(c[2], bass_near); q = Chord(c[2]); f = r + (q.fifth or 7) if (b - c[0]) % 4 >= 2 else r
            if f > 52: f -= 12
            if f < 40: f += 12
            out.append(Note(max(0, grid.sec(b) + rng.normal(0, human)), (grid.sec(b + 1.9, swing=False) - grid.sec(b, swing=False)), float(f), float(np.clip(vel * (1.0 if f == r else .86) + rng.normal(0, .03), .1, 1)), {"tech": "thumb"}))
        b += 2
    pat = [(0, 1.5), (1.5, 1.0), (3.0, .5), (3.5, 1.5), (5.0, 1.5), (6.5, .9), (7.5, .5)]; nb = int(math.ceil((end - at) / 8))
    for k in range(nb):
        for o, d in pat:
            b = at + 8 * k + o; nxt = ch(b + .5) if (b * 2) % 2 == 1 and b + .5 < end else None; c = nxt or ch(b)
            if b >= end - 1e-6 or not c: continue
            t0 = max(0, grid.sec(b) + rng.normal(0, human)); dd = (grid.sec(b + d, swing=False) - grid.sec(b, swing=False)) * .92; acc = {0: 1.0, 1.5: 1.12, 3.0: .82, 3.5: 1.15, 5.0: .92, 6.5: 1.08, 7.5: .85}[o] * (1 + rng.normal(0, .07))
            for i, m in enumerate(c[3]): out.append(Note(t0 + i * .003 + abs(rng.normal(0, .0025)), dd, float(m), float(np.clip(vel * .82 * acc * (1 + .1 * (i == len(c[3]) - 1)) + rng.normal(0, .035), .08, 1)), {"tech": "finger"}))
    return sorted(out, key=lambda q: q.t)

def gliss(p0, p1, t, d, scale=(0, 2, 4, 5, 7, 9, 11), root=7, v=.55, ring=2.5, curve=1.0, seed=0):
    """harp/marimba run through a scale (pitch classes relative to `root`) from p0 to p1. -> Notes."""
    rng = np.random.default_rng(seed); a, b = sorted((p(p0), p(p1))); q = [m for m in range(int(a), int(b) + 1) if (m - root) % 12 in scale]; q = q if p(p1) >= p(p0) else q[::-1]; k = len(q)
    return [Note(t + d * (i / max(1, k - 1)) ** curve + rng.normal(0, .002) * (i > 0), ring, float(m), float(np.clip(v * (.75 + .35 * i / k) + rng.normal(0, .03), .05, 1)), {}) for i, m in enumerate(q)]

def clav_groove(grid, chords, stabs="X..x..X...x.X...", ghosts="..g.gg.g.g.g.g.g", at=0.0, low=55, high=74, vel=.85, ghost_note=None, seed=0, human=.004, style="funk"):
    """two-hand clavinet part: right hand plays `stabs`, left hand fills the 16ths with muted taps on the root. -> Notes for clav()."""
    a = comp(grid, chords, stabs, style, low, high, vel=vel, gate=.62, human=human, seed=seed, at=at); rng = np.random.default_rng(seed + 1); tl = timeline(chords, at=at); g = [c for c in ghosts if c not in " |"]; end = max(b + d for b, d, _ in tl); i = 0
    while at + i * .25 < end - 1e-6:
        b = at + i * .25; s = next((s for cb, cd, s in tl if cb - 1e-6 <= b < cb + cd - 1e-6), None); c = g[i % len(g)]; i += 1
        if s is None or c in ".-": continue
        r = ghost_note or bass_note(s, 45); hit = c in "xX"; q = Chord(s); m = r + (int(rng.choice([0, 0, 12, 12, (q.seventh or 10)])) if not hit else 0)
        a.append(Note(max(0, grid.sec(b) + rng.normal(0, human)), .1 if hit else .032, float(m), float(np.clip((.8 if hit else .4) * vel / .85 + rng.normal(0, .06), .1, 1)), {} if hit else {"tech": "ghost"}))
    return sorted(a, key=lambda q: q.t)

# ====================================================================== small DSP kit
def _bq(kind, f, g=0.0, q=.707):
    A = 10 ** (g / 40); w = 2 * math.pi * min(f, SR * .47) / SR; c, s = math.cos(w), math.sin(w); a = s / (2 * q)
    if kind == "peak": b, d = [1 + a * A, -2 * c, 1 - a * A], [1 + a / A, -2 * c, 1 - a / A]
    elif kind in ("low", "high"):
        k = 2 * math.sqrt(A) * a; z = 1 if kind == "low" else -1
        b = [A * ((A + 1) - z * (A - 1) * c + k), z * 2 * A * ((A - 1) - z * (A + 1) * c), A * ((A + 1) - z * (A - 1) * c - k)]; d = [(A + 1) + z * (A - 1) * c + k, -z * 2 * ((A - 1) + z * (A + 1) * c), (A + 1) + z * (A - 1) * c - k]
    return np.array([[b[0] / d[0], b[1] / d[0], b[2] / d[0], 1, d[1] / d[0], d[2] / d[0]]])
def _eq(x, *bands):
    """bands: ('hp', f) ('lp', f) ('peak', f, dB, q) ('low'|'high' shelf, f, dB)."""
    s = []
    for b in bands:
        if b[0] in ("hp", "lp"): s.append(butter(b[2] if len(b) > 2 else 2, min(b[1], SR * .47), "high" if b[0] == "hp" else "low", fs=SR, output="sos"))
        elif abs(b[2]) > .05: s.append(_bq(*b))
    return sosfilt(np.vstack(s), x, axis=0).astype(np.float32) if s else x

def _sat(x, amt, asym=.15, os2=2):
    """tube-like saturation, 2x oversampled; amt 0..1. Low levels pass at unity gain."""
    if amt <= 0: return x
    k = 1 + 9 * amt ** 1.5; y = resample_poly(x, os2, 1, axis=0); b = asym * amt; y = (np.tanh(k * y + b) - math.tanh(b)) / (k * (1 - math.tanh(b) ** 2)) * (1 + (k - 1) * .42); y = resample_poly(y, 1, os2, axis=0)[:len(x)]
    return lfilter([1, -1], [1, -.9995], y, axis=0).astype(np.float32)

@njit(cache=True, fastmath=True)
def _cgain(d, thr, ratio, ka, kr, knee):
    g = np.empty(d.shape[0], np.float32); e = 0.0
    for i in range(d.shape[0]):
        a = d[i]; e += (ka if a > e else kr) * (a - e); l = 20 * math.log10(e + 1e-9) - thr
        r = 0.0 if l < -knee else (l + knee) ** 2 / (4 * knee) if l < knee else l
        g[i] = 10 ** (-r * (1 - 1 / ratio) / 20)
    return g
def _compress(x, thr=-20.0, ratio=3.0, att=.004, rel=.09, knee=5.0, makeup=0.0):
    d = np.abs(x).max(1) if x.ndim > 1 else np.abs(x); g = _cgain(d.astype(np.float64), thr, ratio, 1 - math.exp(-1 / (att * SR)), 1 - math.exp(-1 / (rel * SR)), knee) * 10 ** (makeup / 20)
    return (x * (g[:, None] if x.ndim > 1 else g)).astype(np.float32)

def _ctrl(path, n, default=0.0):
    """constant, [(t, value), ...], array or callable(t array) -> control signal of n samples."""
    if path is None: return np.full(n, default, np.float32)
    if np.isscalar(path): return np.full(n, float(path), np.float32)
    t = np.arange(n) / SR
    if callable(path): return np.asarray(path(t), np.float32)
    a = np.asarray(path, float)
    if a.ndim == 2: return np.interp(t, a[:, 0], a[:, 1]).astype(np.float32)
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(a)), a).astype(np.float32)

@njit(cache=True, fastmath=True)
def _svf(x, f, q, mixb, mixl, dry):
    o = np.empty_like(x); a = 0.0; b = 0.0
    for i in range(x.shape[0]):
        g = math.tan(math.pi * f[i] / SR); k = 1 / q[i]; a1 = 1 / (1 + g * (g + k)); v3 = x[i] - b; v1 = a1 * (a + g * v3); v2 = b + g * v1; a = 2 * v1 - a; b = 2 * v2 - b
        o[i] = mixb * k * v1 + mixl * v2 + dry * x[i]
    return o
def _wah(x, spec, n, lo=380.0, hi=2100.0, q=4.5, mix=1.0):
    """spec: 'auto' (follows the playing), a number 0..1 (parked pedal), [(t, 0..1), ...], callable, or ('lfo', hz[, phase 0..1])."""
    mono = x if x.ndim == 1 else x.mean(1)
    if isinstance(spec, str):
        e = np.abs(mono).astype(np.float64); s = _cgain(e, -200.0, 1.0, 0, 0, 1.0) * 0; a, r = 1 - math.exp(-1 / (.006 * SR)), 1 - math.exp(-1 / (.11 * SR)); s = _follow(e, a, r); pk = np.percentile(s[s > s.max() * .02], 92) if s.max() > 0 else 1; c = np.clip(s / (pk + 1e-9), 0, 1.15) ** .8 * .92 + .04
    elif isinstance(spec, tuple) and spec and spec[0] == "lfo": c = .5 - .5 * np.cos(2 * np.pi * (np.arange(n) / SR * spec[1] + (spec[2] if len(spec) > 2 else 0)))
    else: c = _ctrl(spec, n)
    c = np.clip(lfilter([1 - math.exp(-1 / (.006 * SR))], [1, -math.exp(-1 / (.006 * SR))], c), 0, 1.2); f = lo * (hi / lo) ** c
    w = lambda m: _svf(m.astype(np.float64), f.astype(np.float64), np.full(n, q), 2.3, .22, .10).astype(np.float32)
    y = w(mono) if x.ndim == 1 else np.stack([w(x[:, 0]), w(x[:, 1])], 1); return (1 - mix) * x + mix * y
@njit(cache=True, fastmath=True)
def _follow(d, a, r):
    o = np.empty_like(d); e = 0.0
    for i in range(d.shape[0]): e += (a if d[i] > e else r) * (d[i] - e); o[i] = e
    return o

@functools.lru_cache(16)
def _room(size, bright, seed):
    """short stereo room/body impulse: a few early taps and a fast diffuse decay."""
    r = np.random.default_rng(seed); n = int(SR * (.05 + .55 * size)); t = np.arange(n) / SR; h = np.zeros((n, 2))
    for c in range(2):
        for k in range(9): i = int((.0011 + .022 * size * (k + r.random()) / 5) * SR); h[min(i, n - 1), c] += (.75 ** k) * r.choice([-1, 1]) * .8
        h[:, c] += r.normal(0, 1, n) * np.exp(-t / (.02 + .10 * size)) * .055 * np.clip(t / .004, 0, 1)
    h = sosfilt(butter(1, [180, 2500 + 7000 * bright], "band", fs=SR, output="sos"), h, axis=0); return (h / np.sqrt((h ** 2).sum(0)).mean()).astype(np.float32)
def _air(x, amt, size=.3, bright=.5, seed=5):
    if amt <= 0: return x
    m = x.mean(1); h = _room(size, bright, seed); w = np.stack([fftconvolve(m, h[:, c])[:len(x)] for c in range(2)], 1); return (x * (1 - .25 * amt) + amt * .8 * w).astype(np.float32)

def _bus(x, length_s, gain_db=0.0, level=0.0):
    """calibrated gain, a fast peak tamer like the desk compressor every one of these is recorded through, then the caller's level."""
    x = np.nan_to_num(x[:n_(length_s)] * 10 ** (gain_db / 20)).astype(np.float32); x = x if x.ndim == 2 else to_stereo(x); return (_compress(x, -10.5, 3.5, .0007, .13, 6) * 10 ** (level / 20)).astype(np.float32)

@functools.lru_cache(None)
def bank(name):
    """the raw sample banks: rhodes wurli cp80 pianet grand upright vibes_soft vibes_hard vibes_bow marimba glock harp nylon strat funkmute scratch."""
    I = "instruments/"; N = r"(?P<note>[A-G]#?\d)"
    if name == "rhodes": return Bank.sfz(I + "keys/rhodes/_jRhodes3d-mono-no-xfade-flac.sfz")
    if name == "wurli": return Bank.sfz(I + "keys/greg/Wurlitzer EP200/Wurlitzer EP200.sfz")
    if name == "cp80": return Bank.sfz(I + "keys/greg/CP80/CP80.sfz")
    if name == "pianet": return Bank.sfz(I + "keys/greg/Pianet T/Pianet T.sfz")
    if name == "grand": return Bank.files(I + "keys/splendid/Samples/*.flac", r"^(?P<layer>PP|MP|Mf|FF) (?P<note>[A-G]#?-?\d)", ["PP", "MP", "Mf", "FF"], octave=1, name="grand")
    if name == "upright":
        b = Bank.sfz(I + "keys/upright/UprightPianoKW-20220221.sfz")
        for r in b.reg: r.ls = r.le = -1
        return b
    if name == "vibes_soft": return Bank.files(I + "mallets/Vibraphone/Soft Mallets/*.flac", "_" + N + r"_(?P<layer>v\d)", ["v1", "v2"], mode="bar", octave=1)
    if name == "vibes_hard": return Bank.files(I + "mallets/Vibraphone/Hard Mallets/*.flac", "_" + N + r"_(?P<layer>v\d)", ["v2", "v3"], mode="bar", octave=1)
    if name == "vibes_bow": return Bank.files(I + "mallets/Vibraphone/Bowed/*.flac", "_" + N, mode="bar", octave=1)
    if name == "marimba": return Bank.files(I + "mallets/Marimba/*.flac", "_" + N + "_(?P<layer>loud|med)", ["med", "loud"], mode="bar", octave=1, ring=True)
    if name == "glock": return Bank.files(I + "mallets/Glockenspiel/*.flac", "_(?P<layer>loud|medium|soft)_" + N, ["soft", "loud"], mode="bar", octave=1, ring=True)
    if name == "glock2": return Bank.files(I + "mallets/Glockenspiel/*.flac", "_(?P<layer>loud|medium|soft)_" + N, ["medium"], mode="bar", octave=1, ring=True, name="glock_medium")
    if name == "harp": return Bank.files(I + "mallets/harp/*.flac", "_" + N + r"_(?P<layer>mf|f)\d", ["mf", "f"])
    if name == "nylon": return Bank.files(I + "guitar/nylon/*.flac", r"^s\d_" + N + "_(?P<layer>pp|mf|ff)", ["pp", "mf", "ff"], hush=14)
    if name == "strat": return Bank.files(I + "guitar/strat/*.flac", "^" + N + r"_s\d_(?P<layer>soft_)?0?(?P<rr>\d)", ["soft_", ""], name="strat") if False else Bank.sfz(I + "guitar/strat/EGuitarFSBS-direct bridge 20220911.sfz")
    if name == "funkmute": return Bank.sfz(I + "guitar/funky/Damiens funky guitar.sfz")
    if name == "funkmute_heard": return _by_ear(Bank.sfz(I + "guitar/funky/Damiens funky guitar.sfz"))
    raise KeyError(name)

# ====================================================================== electric pianos
def _trem(x, depth, rate, stereo=1.0, shape=1.4, phase=0.0):
    if depth is None or (np.isscalar(depth) and depth <= 0): return x
    n = len(x); r = _ctrl(rate, n); ph = 2 * np.pi * (np.cumsum(r) / SR + phase); d = _ctrl(depth, n); l = np.tanh(shape * np.sin(ph)) / math.tanh(shape); a = 1 - d * (.5 - .5 * l); b = 1 - d * (.5 + .5 * l * (2 * stereo - 1) if stereo != 1 else .5 + .5 * l)
    if stereo == 0: b = a
    return (x * np.stack([a, b], 1) * (1 + .35 * d[:, None])).astype(np.float32)

def _chorus(x, amt, rate=.6, ms=6.0, depth=1.6):
    if amt <= 0: return x
    n = len(x); m = x.mean(1); t = np.arange(n); o = []
    for c in range(2):
        d = (ms + depth * (np.sin(2 * np.pi * rate * t / SR + c * np.pi * .9) + .25 * np.sin(2 * np.pi * rate * 3.7 * t / SR + c * 2.1))) * SR / 1000; o.append(sinc_read(m, t - d))
    return (x * (1 - .3 * amt) + .72 * amt * np.stack(o, 1)).astype(np.float32)

def rhodes(notes, length_s, seed=0, trem=.35, rate=5.4, drive=.15, bell=0.0, chorus=0.0, noise=.3, pedal=None, dyn=22.0, level=0.0, wah=None):
    x = bank("rhodes").render(notes, length_s, seed, rel=.10, dyn=dyn, pedal=pedal, spread=.18, attack=.0006, touch=3.5, vtilt=9, bright=2.0 + bell * 6, bark=.22 + .7 * drive)
    x = x + _thumps(notes, length_s, seed + 9, noise * .5, 150, 900)
    x = _eq(x, ("hp", 55), ("low", 180, -1.5), ("peak", 420, -1.0, .8), ("peak", 2100, 3.5 + 2 * bell, .7), ("high", 6500, 4 * bell), ("lp", 13500, 1))
    x = _sat(x * 1.1, drive, .8) / 1.1 if drive > 0 else x
    if wah is not None: x = _wah(x, wah, len(x))
    return _bus(_chorus(_trem(x, trem, rate), chorus), length_s, -1.0, level)

def wurli(notes, length_s, seed=0, trem=.3, rate=5.6, drive=.35, bell=0.0, noise=.4, pedal=None, dyn=22.0, level=0.0, wah=None, width=.25):
    x = bank("wurli").render(notes, length_s, seed, rel=.055, dyn=dyn, pedal=pedal, spread=.12, attack=.0005, touch=4, vtilt=8, bright=bell * 6)
    x = x + _thumps(notes, length_s, seed + 9, noise * .5, 220, 1300)
    x = _sat(x * 1.7, drive, .8) / 1.7 if drive > 0 else x
    x = _eq(x, ("hp", 90), ("peak", 260, 1.0, .9), ("peak", 900, 1.5, .8), ("peak", 2600, 2.0 + 2 * bell, 1.0), ("lp", 6800, 2))
    if wah is not None: x = _wah(x, wah, len(x))
    x = _trem(x, trem, rate, 0, 1.0); return _bus(_air(x, width, .16, .45, 21), length_s, -3.5, level)

def _thumps(notes, length_s, seed, amt, f0, f1):
    """key and hammer mechanics: a soft knock at each onset, a softer one at each release."""
    n = n_(length_s); o = np.zeros((n + SR, 2), np.float32)
    if amt <= 0: return o[:n]
    r = np.random.default_rng(seed); L = n_(.05); t = np.arange(L) / SR; bankn = []
    for k in range(12): w = r.normal(0, 1, (L, 1)) * np.exp(-t / r.uniform(.005, .011))[:, None] + .8 * (np.sin(2 * np.pi * r.uniform(90, 170) * t) * np.exp(-t / .012))[:, None]; bankn.append(w * np.clip(t / .0008, 0, 1)[:, None])
    bankn = [sosfilt(butter(1, [f0, f1], "band", fs=SR, output="sos"), w, axis=0) for w in bankn]
    for q in notes:
        for tt, g in ((q.t, .35 + .65 * q.v), (q.t + q.d, .28)):
            i = n_(tt)
            if 0 <= i < n: w = bankn[int(r.integers(12))]; pn = np.clip((q.p - 62) / 60, -.5, .5); o[i:i + L] += (w * np.array([1 - pn, 1 + pn]) * g * amt * .010 * r.uniform(.6, 1.3)).astype(np.float32)
    return o[:n]

# ====================================================================== pianos
def piano(notes, length_s, seed=0, bright=.5, felt=0.0, kind="grand", pedal=None, width=.8, noise=.35, dyn=30.0, air=.15, level=0.0):
    if felt > 0:
        x = bank("upright").render([Note(q.t, q.d, q.p, .16 + q.v * .5, q.art) for q in notes], length_s, seed, rel=.10, dyn=20, pedal=pedal, bright=-9 * felt + (bright - .5) * 8, touch=6, attack=.001 + .005 * felt, start=.0015 * felt, width=width * .8, vtilt=8)
        x = x + _thumps(notes, length_s, seed + 5, (1.0 + 1.6 * felt) * noise, 70, 700); x = _eq(x, ("hp", 45), ("low", 160, 2.0 * felt), ("peak", 350, 1.0, .8), ("lp", 9000 - 5200 * felt, 1), ("high", 3000, -5 * felt)); return _bus(_air(x, .15 + air, .3, .4, 31), length_s, 4.5, level)
    if kind == "upright": x = bank("upright").render(notes, length_s, seed, rel=.09, dyn=dyn, pedal=pedal, bright=(bright - .5) * 12 + 1, touch=5, vtilt=12, width=width)
    elif kind == "cp80": x = _chorus(bank("cp80").render(notes, length_s, seed, rel=.10, dyn=dyn, pedal=pedal, bright=(bright - .5) * 12, touch=5, vtilt=9, spread=.3), .35)
    else: x = bank("grand").render(notes, length_s, seed, rel=.13, dyn=dyn, pedal=pedal, bright=(bright - .5) * 12 + 1.5, touch=4, vtilt=16, width=width, choke=.06)
    x = x + _thumps(notes, length_s, seed + 5, noise * .6, 80, 900); b = (bright - .5) * 2
    if kind != "cp80" and pedal: x = x + _sympathetic(x, .05)
    x = _eq(x, ("hp", 35), ("low", 150, -1.5 * max(0, b)), ("peak", 320, -1.5 * max(0, b), .8), ("peak", 3200, 1.5 * b, .8), ("high", 7000, 2.0 * b + 1))
    return _bus(_air(x, air, .35, .6, 33), length_s, -2.2 + (1.0 if kind == "cp80" else 0), level)

def _sympathetic(x, amt):
    """undamped strings answering: a diffuse dark halo, only used with the pedal."""
    r = np.random.default_rng(77); n = int(1.6 * SR); t = np.arange(n) / SR; h = r.normal(0, 1, (n, 2)) * (np.exp(-t / .45) * np.clip(t / .03, 0, 1))[:, None]; h = sosfilt(butter(1, [110, 2200], "band", fs=SR, output="sos"), h, axis=0); h /= np.sqrt((h ** 2).sum(0)).mean()
    return amt * 3 * np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in range(2)], 1).astype(np.float32)

# ====================================================================== clavinet (modal string model)
@njit(cache=True, fastmath=True)
def _modes(out, i0, frac, amp, w, ph, sig, sigr, nhold, nrel, natt):
    """sum of decaying partials with a two-stage decay; control-rate free complex recursion."""
    N = min(out.shape[0] - i0, nhold + nrel)
    for k in range(amp.shape[0]):
        if abs(amp[k]) < 1e-7: continue
        cr = math.cos(w[k]) * math.exp(-sig[k]); ci = math.sin(w[k]) * math.exp(-sig[k]); cr2 = math.cos(w[k]) * math.exp(-sigr[k]); ci2 = math.sin(w[k]) * math.exp(-sigr[k])
        a = ph[k] + w[k] * (1 - frac); x = amp[k] * math.cos(a); y = amp[k] * math.sin(a); mag = abs(amp[k])
        for n in range(N):
            e = 1.0 if n >= natt else .5 - .5 * math.cos(math.pi * (n + .5) / natt)
            out[i0 + n] += x * e
            if n < nhold: x, y = x * cr - y * ci, x * ci + y * cr
            else: x, y = x * cr2 - y * ci2, x * ci2 + y * cr2
            if (n & 255) == 0 and x * x + y * y < 1e-13: break

def _nexts(ns):
    """for each note (sorted by time) the time the same key is struck next, or None."""
    d, o = {}, []
    for q in reversed(ns): o.append(d.get(round(q.p))); d[round(q.p)] = q.t
    return o[::-1]

_PICK = {"bridge": (1.0, 0.0), "neck": (0.0, 1.0), "both": (.75, .75), "thin": (1.0, -.8)}
def _clav_strings(notes, length_s, seed, pickup, mute, keyoff):
    n = n_(length_s); out = np.zeros(n + 8, np.float64); rng = np.random.default_rng(seed); wb, wn = _PICK[pickup]; ns = sorted(notes, key=lambda q: (q.t, q.p)); nxs = _nexts(ns)
    st = np.random.default_rng(4242); kv = st.normal(0, 1, (128, 6))        # every string of the instrument keeps its own small character
    for q, nx in zip(ns, nxs):
        if q.t >= length_s or q.v <= 0: continue
        a = q.art or {}; gh = a.get("tech") == "ghost"; m = min(1.0, max(a.get("mute", mute), .62 if gh else 0, .8 if a.get("tech") == "mute" else 0)); v = float(np.clip(q.v, .03, 1)); kk = kv[int(np.clip(round(q.p), 0, 127))]
        f0 = float(hz(q.p, rng.normal(0, 1.2) + kk[0] * 1.5)); B = 1.1e-4 * (f0 / 200) ** 1.15 * 1.6; K = int(min(130, 15000 / f0, 400)); k = np.arange(1, K + 1); f = f0 * k * np.sqrt(1 + B * k * k); f0c = f[0]; f = f * f0 / f0c; k = k[f < 17000]; f = f[f < 17000]
        z = (q.p - 29) / 59; rb = .085 + .085 * z + .004 * kk[1]; rn = .20 + .13 * z + .006 * kk[2]
        comb = wb * np.sin(k * np.pi * rb) + wn * np.sin(k * np.pi * rn) * .85
        fc = (1100 + 5200 * v ** 1.35) * (1 - .55 * m) * (.75 + .5 * min(1, max(0, z))); hard = 1 / (1 + (f / fc) ** 2) ** 1.05        # rubber tip: softer blows round the step
        res = 1 / np.sqrt((1 - (f / 5200) ** 2) ** 2 + (f / 5200 / 1.1) ** 2)                                                        # pickup coil resonance
        amp = comb * hard * res / (1 + .0 * k) * (1 + .10 * rng.normal(0, 1, len(k)) * np.clip(k / 6, .2, 1)); amp *= f0 ** .12
        t1 = 1.45 * 2 ** (-(q.p - 36) / 21); sg = 1.0 / t1 + .55 * (f / 1000) ** 1.35 + (m ** 1.5) * (26 + 60 * (f / 1500) ** .8); rl = 85 + .055 * f; tt = q.t; i = tt * SR; i0 = int(i)
        d = q.d if nx is None else min(q.d, max(.004, nx - q.t - .001)); d = min(d, .034) if gh else d; nh = n_(d); g = .085 * (v ** 1.25 + .02) * (1 + .03 * rng.normal()); ph = np.full(len(k), -np.pi / 2) + rng.normal(0, .06, len(k)) * np.clip(k / 8, 0, 1)
        _modes(out, i0, i - i0, g * amp, 2 * np.pi * f / SR, ph, sg / SR, (sg + rl) / SR, nh, n_(.12), 10)
        b2 = slice(0, min(10, len(k)))                                                                                             # second polarisation: slow beating in the first partials
        _modes(out, i0, i - i0, .22 * g * amp[b2], 2 * np.pi * (f[b2] + .35 + .12 * abs(kk[3]) + .1 * k[b2]) / SR, ph[b2] + .8, sg[b2] * .6 / SR, (sg[b2] + rl[b2]) / SR, nh, n_(.12), 60)
        if keyoff > 0 and tt + d < length_s:                                                                                        # tangent lets go: the whole string, wool and all, speaks for a moment
            kr = np.arange(1, 15); fr = f0 * .79 * kr; ar = keyoff * g * (.55 + .45 * (1 - v)) * np.exp(-d / 2.2) * .9 * (wb * np.sin(kr * np.pi * rb * .8) + wn * np.sin(kr * np.pi * rn * .8)) / (1 + (fr / 1500) ** 2) * (1 - .5 * m)
            j = (tt + d) * SR; _modes(out, int(j), j - int(j), ar, 2 * np.pi * fr / SR, rng.uniform(0, 6.28, 14) * .5, np.full(14, 62.0 / SR) + fr * .02 / SR, np.full(14, 99.0 / SR), n_(.09), 1, 24)
    nz = rng.normal(0, 1, n); L = n_(.012); t = np.arange(L) / SR; e = np.exp(-t / .0022) * np.clip(t / .0004, 0, 1); bp = sosfilt(butter(2, [900, 5200], "band", fs=SR, output="sos"), nz)
    for q in ns:                                                                                                                   # wood and rubber: the tick of the key
        i = n_(q.t)
        if i + L < n: out[i:i + L] += bp[i:i + L] * e * .030 * q.v
    return out[:n]

def clav(notes, length_s, seed=0, wah=None, mute=0.0, pickup="both", tone=.6, drive=.25, comp=.6, keyoff=.7, phaser=0.0, width=.2, level=0.0, wahq=4.5):
    x = _clav_strings(notes, length_s, seed, pickup, mute, keyoff).astype(np.float32); n = len(x)
    x = _eq(x, ("hp", 75), ("low", 330, 5.5 - 4 * tone), ("peak", 1500, 2.5 * tone, .7), ("high", 3800, -11 + 14 * tone), ("lp", 10500, 1)); body = _eq(x, ("lp", 420, 1)) if wah is not None else 0
    x = _compress(x, -19, 1 + 3 * comp, .006, .10, 6, 4.5 * comp) if comp > 0 else x
    if wah is not None: x = _wah(x, wah, n, q=wahq) + .45 * body
    x = _sat(x * 2.2, drive, .5) / 2.2 if drive > 0 else x
    if phaser > 0: x = _phase(x, phaser)
    x = _eq(x, ("lp", 8800, 1)); return _bus(_air(to_stereo(x), width, .12, .6, 41), length_s, -1.5, level)

@njit(cache=True, fastmath=True)
def _ap(x, f, stages, fb):
    o = np.empty_like(x); z = np.zeros(stages); l = 0.0
    for i in range(x.shape[0]):
        g = math.tan(math.pi * f[i] / SR); a = (g - 1) / (g + 1); s = x[i] + fb * l
        for k in range(stages): y = a * s + z[k]; z[k] = s - a * y; s = y
        l = s; o[i] = s
    return o
def _phase(x, amt, rate=.45, fb=.35):
    t = np.arange(len(x)) / SR; f = 320 * 2 ** (1.5 + 1.5 * np.sin(2 * np.pi * rate * t)); return (x + amt * _ap(x.astype(np.float64), f, 4, fb)).astype(np.float32) / (1 + .5 * amt)

# ====================================================================== tonewheel organ and rotary speaker
_DB = [-12, 7, 0, 12, 19, 24, 28, 31, 36]
@njit(cache=True, fastmath=True)
def _wheel(out, a, b, ra, rb, g, w, ph, h2, h3, da):
    """one contact: wheel w (rad/sample, free-running phase ph) switched on at a, off at b with ramps ra, rb; da = decay per sample."""
    n = out.shape[0]; e1 = min(n, b + rb); s = max(0, a)
    if s >= e1: return
    c = math.cos(w); d = math.sin(w); x = math.cos(ph + w * s); y = math.sin(ph + w * s); dec = 1.0; lk = math.exp(-da)
    for i in range(s, e1):
        e = 1.0
        if i - a < ra: e = (i - a + .5) / ra
        if i >= b: e *= 1 - (i - b + .5) / rb
        out[i] += g * e * dec * (y + h2 * 2 * x * y + h3 * y * (3 - 4 * y * y)); dec *= lk
        x, y = x * c - y * d, x * d + y * c

@njit(cache=True, fastmath=True)
def _dly(x, d):
    o = np.zeros_like(x); n = x.shape[0]
    for i in range(n):
        q = i - d[i]; k = int(math.floor(q)); f = q - k
        if k >= 1 and k + 2 < n:
            a, b, c, e = x[k - 1], x[k], x[k + 1], x[k + 2]; o[i] = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - e + f * (3 * (b - c) + e - a)))
    return o

@njit(cache=True)
def _rotor(target, ku, kd):
    o = np.empty_like(target); v = target[0]; ph = 0.0
    for i in range(target.shape[0]): v += (ku if target[i] > v else kd) * (target[i] - v); ph += 2 * math.pi * v / SR; o[i] = ph
    return o

def rotary(x, speed="slow", mics=.8, drive=.2, horn=1.0, drum=1.0, seed=0):
    x = np.asarray(x, np.float32); m = x if x.ndim == 1 else x.mean(1); n = len(m)
    if drive > 0: m = _sat(m * .9, drive, .4) / .9
    sp = {"slow": 0, "fast": 1, "stop": 2, "brake": 2}; tab_h, tab_d = np.array([.80, 6.65, 0.0]), np.array([.67, 5.75, 0.0]); idx = np.zeros(n, int)
    if isinstance(speed, str): idx[:] = sp[speed]
    else:
        for t, s in sorted(speed): idx[max(0, n_(t)):] = sp[s]
    ph, pd = _rotor(tab_h[idx], 1 / (.55 * SR), 1 / (.75 * SR)), _rotor(tab_d[idx], 1 / (2.6 * SR), 1 / (1.9 * SR)) * -1
    lo = sosfilt(butter(4, 800, "low", fs=SR, output="sos"), m); hi = sosfilt(butter(4, 800, "high", fs=SR, output="sos"), m); hi = _eq(hi.astype(np.float32), ("peak", 2600, 5.0, .7), ("high", 3800, 3.0), ("lp", 7000, 2)).astype(np.float64); lo = _eq(lo.astype(np.float32), ("hp", 45), ("lp", 1400, 1)).astype(np.float64)
    hd = sosfilt(butter(1, 1700, "low", fs=SR, output="sos"), hi); lp = sosfilt(butter(1, 260, "low", fs=SR, output="sos"), lo); out = np.zeros((n, 2)); an = math.pi / 2 * mics
    for c, th in enumerate((-an, an)):
        for tap, (dl, ga, off) in enumerate(((0.0, 1.0, 0.0), (.0031, .30, 2.3), (.0063, .20, -1.7), (.0117, .11, 3.6))):
            q = ph + th + off; cs = np.cos(q); d = (.0009 + dl + (.00042 * (1 - cs))) * SR; y, yd = _dly(hi, d), _dly(hd, d); face = .5 + .5 * cs; out[:, c] += horn * ga * ((.30 + .70 * face ** 1.3) * (y - yd) + (.62 + .38 * face) * yd)
        for dl, ga, off in ((0.0, 1.0, 0.0), (.0052, .25, 1.9)):
            q = pd + th + off; cs = np.cos(q); d = (.0012 + dl + .00016 * (1 - cs)) * SR; y, yl = _dly(lo, d), _dly(lp, d); out[:, c] += drum * ga * (yl * (.93 + .07 * cs) + (y - yl) * (.62 + .38 * cs))
    r = np.random.default_rng(seed); w = sosfilt(butter(1, [120, 900], "band", fs=SR, output="sos"), r.normal(0, 1, n)) * .00035
    return (out * 1.05 + (w * (1 + .5 * np.cos(ph)))[:, None] * min(1, np.abs(m).max() * 20)).astype(np.float32)

def organ(notes, length_s, seed=0, drawbars="888000000", leslie="slow", perc=None, vib=None, click=.5, drive=.3, leak=.3, decay=None, level=0.0):
    lsp = leslie; n = n_(length_s); out = np.zeros(n + 64); rng = np.random.default_rng(seed); ph = np.random.default_rng(91).uniform(0, 2 * np.pi, 160)
    spans = [(0.0, drawbars)] if isinstance(drawbars, str) else sorted(drawbars); ns = sorted([q for q in notes if q.t < length_s and q.v > 0], key=lambda q: q.t)
    def con(m, a, b, g, fast=False, da=0.0, tun=0.0):
        while m > 114: m -= 12
        while m < 24: m += 12
        k = int(round(m)); w = 2 * np.pi * float(hz(m)) / SR; ra = max(3, int((.0011 - .0009 * click) * SR)); lowb = max(0, (44 - k) / 20); tr = g * (1.0 if k < 84 else 10 ** (-(k - 84) * .12 / 20)) * (1 - .1 * lowb)
        _wheel(out, int(a * SR), int(b * SR), ra, max(8, ra * 2), tr, w, ph[k], .02 + .07 * lowb, .010 + .09 * lowb, da)
    held = []; P = None
    if perc: s = str(perc) if perc is not True else "3 fast"; P = (19 if "2" not in s else 12, .22 if "slow" not in s else .85, .9 if "soft" not in s else .5)
    for q in ns:
        reg = [s for t, s in spans if t <= q.t + 1e-6][-1:] or [spans[0][1]]; dbs = [int(c) for c in reg[0] if c.isdigit()]; b = q.t + q.d; e = .11 * (.62 + .45 * q.v) / math.sqrt(max(4, sum((10 ** ((d - 8) * 3 / 20)) ** 2 for d in dbs if d)) / 2.2); spread = .0055 * (1.25 - q.v); da = 1 / (decay * SR) if decay else 0.0
        for k, d in enumerate(dbs[:9]):
            if d == 0 or (P and k == 8): continue
            con(q.p + _DB[k], q.t + rng.uniform(0, spread), b + rng.uniform(0, .004), e * 10 ** ((d - 8) * 3 / 20), da=da * (1 + .25 * k))
        held = [h for h in held if h > q.t + .004]
        if P and (not held or q.t - P_t < .02): con(q.p + P[0], q.t + rng.uniform(0, .002), min(b, q.t + 7 * P[1]), e * 1.5 * P[2], da=1 / (P[1] * SR)); P_t = q.t if not held else P_t
        held.append(b)
        if click > 0:
            i = n_(q.t); L = n_(.006)
            if i + L < n: tt = np.arange(L) / SR; out[i:i + L] += rng.normal(0, 1, L) * np.exp(-tt / .0011) * .018 * click * e / .08 * rng.uniform(.5, 1.4)
    act = np.zeros(n)
    for q in ns: act[n_(q.t):n_(q.t + q.d)] = 1
    if leak > 0 and len(ns):
        act = lfilter([.004], [1, -.996], act); mid = sorted({int(round(q.p)) + h for q in ns for h in (1, -1, 13, 6)})[:24]; t = np.arange(n); lk = sum(np.sin(2 * np.pi * float(hz(m)) / SR * t + ph[m % 160]) for m in mid[::3]) * .0011 + rng.normal(0, 1, n) * .0009; out[:n] += leak * act * lk
    x = out[:n]; x = sosfilt(butter(1, 7000, "low", fs=SR, output="sos"), x)
    if vib:
        dep = {"1": .33, "2": .62, "3": 1.0}[str(vib)[-1]]; t = np.arange(n) / SR; tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * 6.9 * t)); y = _dly(x, (.0006 + .00052 * dep * tri) * SR); x = .62 * (x + y) if str(vib)[0].upper() == "C" else y
    x = x.astype(np.float32)
    if lsp in (None, "off"): return _bus(to_stereo(_sat(x * 2, drive, .4) / 2), length_s, -6.5, level)
    return _bus(rotary(x, lsp, drive=drive, seed=seed), length_s, -6.5, level)

# ====================================================================== mallets, music box, harp
def vibes(notes, length_s, seed=0, motor=4.6, depth=.45, mallet="medium", pedal=None, bright=0.0, width=.8, air=.12, dyn=22.0, level=0.0):
    if mallet == "bow": x = bank("vibes_bow").render(notes, length_s, seed, rel=.35, dyn=12, pedal=pedal, bright=bright, width=width, attack=.03, rr="off")
    else:
        b, br = ("vibes_hard", -2.0) if mallet == "hard" else ("vibes_soft", -1.5 if mallet == "soft" else 1.5); x = bank(b).render(notes, length_s, seed, rel=.16, dyn=dyn, pedal=pedal, bright=br + bright, touch=4, vtilt=8, velmap=lambda v: v ** .6, width=width, choke=.12, rr="auto"); x = x + _thumps(notes, length_s, seed + 4, .22 if mallet == "hard" else .30, 140, 1000)       # yarn on aluminium
    if motor:
        n = len(x); r = _ctrl(motor, n); ph = 2 * np.pi * np.cumsum(r) / SR; lo = sosfiltfilt(butter(2, 1600, "low", fs=SR, output="sos"), x, axis=0) if n > 100 else x; hi = x - lo; w = np.clip(r / 1.0, 0, 1); s = lambda o: .5 - .5 * np.cos(ph + o)
        am = np.stack([1 - depth * w * s(0) ** 1.2, 1 - depth * w * s(.7) ** 1.2], 1); ah = 1 - .35 * depth * w * s(.3); x = (lo * am + hi * ah[:, None]) * (1 + .3 * depth)
    return _bus(_air(_eq(x.astype(np.float32), ("hp", 110), ("low", 420, 2.0), ("high", 5000, 1.0)), air, .35, .6, 51), length_s, -4.5, level)

def roll(note, rate=13.0, swell=.15, seed=0):
    """a mallet roll: one long Note -> alternating strikes. For marimba, vibes, glock."""
    r = np.random.default_rng(seed); out = []; t = 0.0; k = 0
    while t < note.d - .02: u = t / note.d; out.append(Note(note.t + t, .2, note.p, float(np.clip(note.v * (.8 + swell * math.sin(math.pi * u) - .07 * (k % 2)) + r.normal(0, .025), .05, 1)), dict(note.art))); t += (1 / rate) * (1 + r.normal(0, .06)) * (1.06 if k % 2 else .94); k += 1
    return out

def marimba(notes, length_s, seed=0, hard=.4, width=.65, air=.18, dyn=24.0, level=0.0):
    ns = [w for q in notes for w in (roll(q, seed=seed) if (q.art or {}).get("tech") == "roll" else [q])]
    x = bank("marimba").render(ns, length_s, seed, dyn=dyn, bright=-3 + 9 * hard, touch=4, vtilt=8, width=width, choke=.02, velmap=lambda v: v ** (1 - .8 * hard)); return _bus(_air(_eq(x, ("hp", 60), ("peak", 420, -1.0, .8)), air, .3, .5, 53), length_s, 2.0, level)

def glock(notes, length_s, seed=0, hard=.5, width=.7, air=.15, dyn=22.0, level=0.0):
    x = bank("glock2" if hard > .7 else "glock").render(notes, length_s, seed, dyn=dyn, bright=-4 + 7 * hard, touch=3, vtilt=8, width=width, choke=.05, attack=.0004); return _bus(_air(_eq(x, ("hp", 350)), air, .4, .8, 55), length_s, -4.0, level)

def harp(notes, length_s, seed=0, bright=.5, width=.9, ring=True, air=.15, dyn=22.0, level=0.0):
    x = bank("harp").render(notes, length_s, seed, rel=.35, ring=ring, dyn=dyn, bright=(bright - .5) * 12, touch=5, vtilt=11, width=width, choke=.05); return _bus(_air(_eq(x, ("hp", 45), ("peak", 300, -1, .8)), air, .4, .5, 57), length_s, -1.0, level)

def musicbox(notes, length_s, seed=0, age=.4, mech=.3, box=.6, width=.6, dyn=14.0, level=0.0):
    n = n_(length_s); L = np.zeros(n + 8); R = np.zeros(n + 8); rng = np.random.default_rng(seed); ch = np.random.default_rng(777).normal(0, 1, (128, 6)); ns = sorted(notes, key=lambda q: q.t)
    for q, nx in zip(ns, _nexts(ns)):
        if q.t >= length_s or q.v <= 0: continue
        c = ch[int(np.clip(round(q.p), 0, 127))]; f0 = float(hz(q.p, c[0] * 5 * age)); rat = np.array([1, 1.0009 + .0006 * abs(c[1]), 2.0, 3.02, 6.27 * (1 + .02 * c[2]), 11.3 * (1 + .03 * c[3]), 17.55 * (1 + .02 * c[4])]); g = 10 ** (dyn * (math.log10(max(q.v, .05))) / 20) * .17 * (1 + .12 * c[5] * age)
        am = np.array([1, .28, .05, .028, .42, .12, .10]) * np.array([1, 1, 1, 1, .15 + 1.2 * q.v, 1.4 * q.v ** 1.5, 1.4 * q.v ** 2]); f = f0 * rat; T = 1.15 * 2 ** (-(q.p - 84) / 20); sg = np.array([1 / T, .75 / T, 3 / T, 4 / T, 9 / T ** .5, 22, 34]) + f / 16000; ok = f < 19000; d = 9.0 if nx is None else nx - q.t - .012
        pn = np.clip((q.p - 84) / 30, -1, 1) * width; i = q.t * SR; i0 = int(i); tmp = np.zeros(min(n - i0, n_(min(d + .02, 6 * T + .3))) + 8)
        _modes(tmp, 0, i - i0, g * am[ok], 2 * np.pi * f[ok] / SR, np.full(int(ok.sum()), -np.pi / 2), sg[ok] / SR, np.full(int(ok.sum()), 260.0 / SR), n_(d), n_(.02), 14)
        tk = n_(.016); u = np.arange(tk) / SR; tick = rng.normal(0, 1, tk) * np.exp(-u / .0016) * np.clip(u / .0003, 0, 1) * .05 * g / .17 * (.5 + .5 * q.v)
        a, b = math.cos((pn + 1) * np.pi / 4), math.sin((pn + 1) * np.pi / 4); e = min(len(tmp), n - i0); L[i0:i0 + e] += 1.2 * a * tmp[:e]; R[i0:i0 + e] += 1.2 * b * tmp[:e]; j = max(0, i0 - n_(.0005)); w = min(tk, n - j); L[j:j + w] += tick[:w] * a; R[j:j + w] += tick[:w] * b
        if nx is not None and d > .06:                       # the damper wire touches the ringing tooth just before it is plucked again
            j = n_(q.t + d - .01); w = min(tk, n - j)
            if w > 0: bz = rng.normal(0, 1, w) * np.exp(-np.arange(w) / SR / .004) * .012 * g / .17; L[j:j + w] += bz; R[j:j + w] += bz
    x = np.stack([L[:n], R[:n]], 1).astype(np.float32)
    if mech > 0:
        t = np.arange(n) / SR; r = rng.normal(0, 1, n); gov = sosfilt(butter(2, [1800, 6500], "band", fs=SR, output="sos"), r) * (.6 + .4 * np.sin(2 * np.pi * 23 * t + .6 * np.sin(2 * np.pi * .7 * t))) * .0022; low = sosfilt(butter(2, [150, 420], "band", fs=SR, output="sos"), r) * .0016; fd = np.clip(np.minimum(t, length_s - t) / .4, 0, 1); x += (mech * (gov + low) * fd)[:, None].astype(np.float32)
    b = _eq(x, ("peak", 520, 6 * box, 1.4), ("peak", 1150, 5 * box, 1.8), ("peak", 2300, 3 * box, 1.5), ("hp", 260), ("lp", 13000, 1)); return _bus(_air(b, .12 + .22 * box, .14, .5, 59), length_s, -4.0, level)

# ====================================================================== guitars
def _squeaks(notes, length_s, seed, amt):
    """left-hand finger noise: a short rising or falling rub when the hand moves on the wound strings."""
    n = n_(length_s); o = np.zeros(n, np.float32)
    if amt <= 0: return o
    r = np.random.default_rng(seed); ws = sorted([q for q in notes if q.p < 59], key=lambda q: q.t); last = None
    for q in ws:
        if last is not None and abs(q.p - last.p) >= 2 and .05 < q.t - last.t < 3 and r.random() < .55:
            d = r.uniform(.05, .13); L = n_(d); i = n_(q.t) - L - n_(.012); s = np.sign(q.p - last.p)
            if i > 0 and i + L < n:
                t = np.arange(L) / L; fc = r.uniform(1100, 1900) * 2 ** (s * .45 * t); w = r.normal(0, 1, L); y = _svf(w, fc, np.full(L, 9.0), 1.0, 0.0, .06) + .35 * _svf(w, np.minimum(fc * 2.02, 9000), np.full(L, 10.0), 1.0, 0.0, 0.0); o[i:i + L] += (y * np.sin(np.pi * t) ** 1.3 * r.uniform(.4, 1) * .010 * amt).astype(np.float32)
        last = q
    return o

def nylon(notes, length_s, seed=0, noise=.4, bright=.5, air=.3, body=.5, width=.5, dyn=22.0, level=0.0):
    ns = []
    for q in notes:
        a = dict(q.art or {}); te = a.get("tech")
        if te == "thumb": a["bright"] = a.get("bright", 0) - 4
        elif te == "nail": a["bright"] = a.get("bright", 0) + 3
        elif te in ("mute", "ghost"): a["decay"] = .06 if te == "mute" else .03; a["bright"] = a.get("bright", 0) - 7
        a["gain"] = a.get("gain", 0.0) + float(np.interp(q.p, [40, 44, 77, 82], [4.0, 0, 0, 5.5])); a.setdefault("pluck", .045 * q.v); ns.append(Note(q.t, q.d, q.p, q.v, a))
    x = bank("nylon").render(ns, length_s, seed, rel=.055, dyn=dyn, bright=(bright - .5) * 12, touch=4, vtilt=7, spread=.10, choke=.012); m = x + (_squeaks(ns, length_s, seed + 3, noise) + 0)[:, None]
    m = m + _thumps(ns, length_s, seed + 7, noise * .55, 130, 1500); m = _eq(m, ("hp", 62), ("peak", 105, 3.0 * body, 1.6), ("peak", 215, 2.2 * body, 1.5), ("peak", 480, -1.5, 1.2), ("peak", 2800, 1.0, .8), ("high", 7000, 1.5)); return _bus(_air(m, air * (.6 + width), .3, .55, 61), length_s, -0.5, level)

def _by_ear(b, t0=.025, t1=.14):
    """tunes each recording of a bank by the pitch of its first moment instead of its tail: a hard-plucked muted string starts sharp, and a short note is over before it settles."""
    import parselmouth
    from .sampler import load_raw
    for r in b.reg:
        x, sr = load_raw(r.path); c = r.cal; f = c["f0"]; p = parselmouth.Sound(x.mean(1).astype(float)[int(c["on"]):][:int((t1 + .02) * sr)], sr).to_pitch_ac(time_step=.005, pitch_floor=max(55, f * .7), pitch_ceiling=f * 1.45, voicing_threshold=.25)
        t = p.xs(); v = p.selected_array["frequency"]; v = v[(t > t0) & (t < t1) & (v > 0)]
        if len(v) > 3 and abs(1200 * math.log2(np.median(v) / f)) < 100: r.cal = {**c, "f0": float(np.median(v))}
        r.cal = {**r.cal, "key": 69 + 12 * math.log2(r.cal["f0"] / 440.0)}
    return b

def _tau_strat(q):
    o = max([m for m in (40, 45, 50, 55, 59, 64) if m <= q.p + .5] or [40]); return .052 / (2 * .648 * float(hz(o)))

@functools.lru_cache(1)
def _scratches():
    import glob, soundfile as sf
    out = []
    for f in sorted(glob.glob(os.path.join(HOME, "instruments/guitar/mutes/mute_strings*.flac"))):
        x, r = sf.read(f, dtype="float32"); x = x if x.ndim == 1 else x[:, 0]; x = sosfilt(butter(2, 240, 'high', fs=SR, output='sos'), resample_poly(x, 160, 147)).astype(np.float32); pk = np.abs(x).max(); on = int(np.argmax(np.abs(x) > .05 * pk)); x = x[max(0, on - 40):][:n_(.3)]; x = x * np.exp(-np.arange(len(x)) / SR / .09); e = np.sqrt(np.mean(x[:n_(.06)] ** 2)) + .12 * np.abs(x).max(); out.append((x / e * .13 * np.clip(np.arange(len(x)) / 24, 0, 1)).astype(np.float32))
    return out

def _gtr_pass(notes, length_s, seed, pickup, mute, jitter, spread):
    rng = np.random.default_rng(seed); ns, scr, hits = [], [], {}; grp = {}
    for q in notes: grp.setdefault((q.art or {}).get("strum", round(q.t, 2)), []).append(q)
    late = {}
    for g in grp.values():                                  # a pick needs time to cross the strings
        if len(g) > 1 and max(q.t for q in g) - min(q.t for q in g) < .6 * spread:
            up = any((q.art or {}).get("up") for q in g); w = spread * rng.uniform(.75, 1.25) * (.8 if up else 1.0)
            for i, q in enumerate(sorted(g, key=lambda q: -q.p if up else q.p)): late[id(q)] = min(z.t for z in g) + w * i / (len(g) - 1) - q.t
    for q in notes:
        a = dict(q.art or {}); te = a.get("tech"); dt = (rng.normal(0, jitter) if jitter else 0) + late.get(id(q), 0); t = max(0, q.t + dt)
        if te in ("scratch", "ghost"): scr.append((t, q.v * (1 if te == "scratch" else .6), a.get("up", 0))); continue
        mm = max(a.get("mute", mute), .75 if te == "mute" else 0)
        if mm > 0: a["decay"] = .42 * (1 - mm) ** 2 + .035; a["bright"] = a.get("bright", 0) - 9 * mm
        if a.get("up"): a["bright"] = a.get("bright", 0) + 1.2
        a.setdefault("rel", .016); a.setdefault("pluck", .10 * q.v); ns.append(Note(t, q.d, q.p, q.v, a)); key = a.get("strum", round(t, 2)); hits.setdefault(key, (t, q.v, a.get("up", 0), t + q.d))
    x = bank("strat").render(ns, length_s, seed, rel=.012, dyn=18, touch=3, vtilt=5, choke=.006, comb=_tau_strat if pickup == "quack" else None, combmix=.85, human=1.2).mean(1) if ns else np.zeros(n_(length_s), np.float32)
    S = _scratches(); n = len(x)
    def add(t, g, up, br=1.0):
        w = S[int(rng.integers(len(S)))]; w = sinc_read(w, np.arange(0, len(w) - 40, 1.0) * float(2 ** (rng.normal(0, .8) / 12)) * (1.09 if up else 1.0)); w = np.nan_to_num(w); i = max(0, n_(t)); L = min(len(w), n - i)
        if L > 0: x[i:i + L] += w[:L] * g
    for t, v, up in scr: add(t, 1.15 * v, up)
    for t, v, up, off in hits.values(): add(t - .004, (.34 if not up else .24) * v, up); add(off, .13 * v, up)        # pick across the strings; fretting hand lifting
    return x

def funkgtr(notes, length_s, seed=0, wah=None, mute=0.0, pickup="quack", squash=.6, amp=.3, bright=.5, double=False, width=.2, phaser=0.0, strum=.014, level=0.0):
    def one(sd, jit):
        x = _gtr_pass(notes, length_s, sd, pickup, mute, jit, strum) * .5; x = _eq(x.astype(np.float32), ("hp", 105), ("peak", 300, -.5, .8), ("peak", 900, -1.0, 1.0)); x = _compress(x, -24, 1 + 4 * squash, .005, .085, 6, 7 * squash)
        if wah is not None: x = _wah(x, wah, len(x), 420, 2600, 4.0)
        if phaser > 0: x = _phase(x, phaser)
        cab = _eq(_sat(x * 3, amp, .7) / 3, ("hp", 95), ("peak", 130, 2.5, 1.2), ("peak", 520, -2.0, .8), ("peak", 2700, 3.0, .9), ("lp", 5200, 4)); di = _eq((.55 * np.tanh(x / .55)).astype(np.float32), ("hp", 200), ("peak", 3500, 2.0, .7), ("high", 6500, 3.0))      # open-back combo in the room, plus the desk
        return _eq((.35 + .9 * amp) * cab + (.75 - .6 * amp) * di, ("low", 380, 2.5), ("high", 4200, 12 * (bright - .45)), ("lp", 10500, 1))
    if double: a, b = one(seed, 0), one(seed + 101, .006); m = min(len(a), len(b)); x = np.stack([a[:m] + .12 * b[:m], b[:m] + .12 * a[:m]], 1) * .9
    else: x = to_stereo(one(seed, 0))
    return _bus(_air(x, width, .14, .7, 63), length_s, 2.0, level)

def funkmute(notes, length_s, seed=0, wah=None, amp=.3, width=.15, level=0.0, tune="tail"):
    """single-note muted funk line guitar (chicken pickin'), E2..B4. Every note is short, whatever its d.
    tune: "tail" trusts the settled string, so short notes sound sharp, as muted strings do; "heard" tunes the first moment instead (for a line that doubles something in tune)."""
    x = bank("funkmute" if tune == "tail" else "funkmute_heard").render(notes, length_s, seed, rel=.02, dyn=14, touch=3).mean(1).astype(np.float32); x = _compress(_eq(x, ("hp", 110), ("peak", 350, -2, .8)), -22, 3.5, .004, .08, 6, 4)
    if wah is not None: x = _wah(x, wah, len(x), 420, 2600, 4.0)
    x = _sat(x * 2, amp, .5) / 2; return _bus(_air(to_stereo(_eq(x, ("high", 4000, 2.5), ("lp", 8500, 1))), width, .14, .7, 65), length_s, -2.5, level)

if __name__ == "__main__":
    import sys, time
    from .core import save, fade, mixdown
    T0 = time.time(); bad = []; D = "out/demo/keys/"
    def check(name, x, notes=None, bar=False, tol=9.0, pk=1.0):
        a = float(np.abs(x).max()); ok = np.isfinite(x).all() and .03 < a < pk and x.dtype == np.float32; e = []
        for q in notes or []:
            s = x[n_(q.t + .05):n_(q.t + min(q.d, .7))].mean(1); N = 1 << 17; S = np.abs(np.fft.rfft(s * np.hanning(len(s)), N)); f = float(hz(q.p)); b = []
            for k in ((1,) if bar else (1, 2, 3)):
                lo, hi = int(f * k * .955 * N / SR), int(f * k * 1.047 * N / SR); i = lo + int(np.argmax(S[lo:hi])); u, v, w = np.log(S[i - 1:i + 2] + 1e-12); b.append((S[i], 1200 * math.log2((i + .5 * (u - w) / (u - 2 * v + w)) * SR / N / f / k)))
            e.append(max(b)[1])
        w = max(e, key=abs) if e else 0.0; ok = ok and abs(w) < tol; bad.extend([] if ok else [name]); print(f"{'ok ' if ok else 'BAD'} {name:12s} peak {a:.2f}  {f'worst pitch {w:+.1f} cents' if e else 'pitch not measured'}  {time.time() - T0:5.1f} s", flush=True)
    for s in "Gmaj9 Em9 E7b9 Cmaj9 D13sus Ab13#11 Cm6/9 Am9 D13b9 C6/9 Fmaj7#11 G7alt Dbm6 Bm7b5 Bdim7 Gadd9 D/F# Cmaj7/G Am7/D CmMaj7 C#m11 G5 F#dim Emaj7 G9sus Bb7#9 Caug".split():
        c = Chord(s); al = set(c.tones())
        for st in ("rootless", "spread", "drop2", "cluster", "triad", "shell", "funk"): v = voice(s, st); assert v == sorted(v) and {int(m) % 12 for m in v} <= al | {c.bass}, (s, st, v)
        assert bass_note(s) % 12 == c.bass
    P = lead(["Gmaj9", "Em9", "Cmaj9", "D13sus", "Em9", "Cm6/9", "Am9", "D13b9"], low=55, high=79); assert max(abs(a[-1] - b[-1]) for a, b in zip(P, P[1:])) <= 5
    sc = lambda ks, d=.55, v=.7: [Note(i * d, d * .9, float(k), v) for i, k in enumerate(ks)]
    mid = sc((45, 52, 60, 67, 74, 81)); hi = sc((79, 84, 91, 96, 101)); L = 4.0
    check("rhodes", rhodes(mid, L, trem=0), mid); check("wurli", wurli(mid, L, trem=0), mid); check("grand", piano(mid, L), mid); check("felt", piano(mid, L, felt=.7), mid); check("cp80", piano(mid, L, kind="cp80"), mid)
    check("clav", clav(mid, L), mid); check("organ", organ(mid, L, leslie="off"), mid); check("vibes", vibes(mid[2:], L, motor=0), mid[2:], True); check("marimba", marimba(mid, L), mid, True); check("glock", glock(hi, L), hi, True)
    check("musicbox", musicbox(hi[:4], L, age=0), hi[:4], True); check("harp", harp(mid, L), mid); check("nylon", nylon(mid[:5], L, noise=0), mid[:5]); check("funkgtr", funkgtr(mid, L), mid)
    def demo(name, x): check("demo " + name, x); save(D + name + ".wav", x)
    g = Grid(108, swing=.55, seed=1); C1 = "G9 | C9"; L = 5.0
    demo("clav", clav(clav_groove(g, C1, low=58, high=77, seed=3), L, 1, wah="auto", pickup="neck")); demo("funkgtr", funkgtr(comp(g, C1, "X.sx.sX.s.xsX.sx", "funk", 59, 81, updown=True, gate=.6, seed=4), L, 2, double=True))
    g = Grid(92, swing=.58); C2 = "Gmaj9 | Cm6/9"; m = [g.note(b_, d, q, v) for b_, d, q, v in [(2.5, .5, "D4", .6), (3, .5, "G4", .7), (3.5, 2, "B4", .8), (6.5, 1.5, "D5", .85)]]
    demo("rhodes", rhodes(comp(g, C2, "x---..o-x-..g.x-", low=50, high=67, seed=3, strum=.012) + m, 6, 5, trem=.45, drive=.2))
    demo("organ", organ(comp(g, C2, "x-----------x-x-", "drop2", 52, 76, seed=2), 6, 1, drawbars="888600004", perc="3 fast", vib="C3", leslie=[(0, "slow"), (2.6, "fast")]))
    demo("piano", piano(comp(g, C2, "x-------o---x---", "spread", 36, 79, vel=.6, seed=2, strum=.02, push=False) + m, 6, 4, pedal=pedal_on(g, [0, 4], 8)))
    g = Grid(132); demo("nylon", nylon(bossa(g, "Abmaj9 | Dbm6/9 | Abmaj9", seed=2), 6, 3)); demo("marimba", marimba([g.note(i * .5, .25, q, .55 + .3 * (i % 4 == 0)) for i, q in enumerate("G3 D4 G4 B4 D4 G4 B4 D5 C3 G3 C4 Eb4 G3 C4 Eb4 G4".split())], 5, 4))
    g = Grid(122, swing=.55); V = [Note(q.t, .5, q.p, q.v) for q in comp(g, "Ebmaj9 | Cm9", "x..x..x...x..x..", "drop2", 53, 74, seed=1)]; demo("vibes", vibes(V, 5.5, 1, pedal=pedal_on(g, [0, 4], 8)))
    print("seconds", round(time.time() - T0, 1)); assert not bad, bad; print("ALL OK")
