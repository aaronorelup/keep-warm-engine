"""kw.mix: mixer, master and meters.   from kw import mix as M, fx as F

MIXER   sources -> chain -> hp/lp/width/pan/gain automation -> sends -> carve/duck/pump rules -> stem group chain -> mono lows -> mix + stems
  m = M.Mixer(length_s=None)
  m.add(name, x, gain=0 dB, pan=None, width=None, chain=(), sends=None, at=0 s, auto=None, stem=None)
      name 'stem:part', stem one of core.STEMS: drums bass harmony melody vocals dialogue synthvox fx. Several adds with one name are summed.
      chain: functions x -> y, in order.  sends: {'plate': -14 or PATH dB}.  auto: {'gain': PATH dB, 'pan': PATH -1..1, 'lp': PATH Hz, 'hp': PATH Hz,
      'reso': 0..1, 'width': PATH 0..2}. PATHs are [(t_seconds, value[, shape]), ...] in MIX time (at= is allowed for); see kw.fx.
  m.bus(name, chain, gain=0, stem='fx')        effect return, chain must be 100 % wet.
  m.group(stem, *chain)                        processing on a whole stem (glue on drums).
  m.carve(target='bass', key='drums:kick', times=None, db=7, hi=130, hold=.03, release=.10, eq_f=None)   only the bass's lows dip, only under the kick.
      No such source: the whole drums stem is used, kicks found by onsets(). times=[t,...] is better when you have the score.
  m.duck(target, by='dialogue', db=6, band='voice', attack=.08, release=.45, hold=.3, full=0)   makes room for speech without pumping.
  m.pump(target, times, depth=.75, release=.22, shape='s', band=None)                           house sidechain.
  y = m.render(peak=-6, lufs=None, mono_low=120, stems=True)     then m.stems {stem: audio} sums to y exactly (one common gain, m.gain dB).
      Hand movements over at lufs=-18 or peak=-6, unmastered. m.levels() prints each stem's loudness against the mix.
  Example
      m = M.Mixer(32).add('drums:kick', k).add('drums:top', t, sends={'plate': -18}).add('bass', b, gain=-2)
      m.add('harmony:clav', c, pan=-.3, auto={'gain': [(0,-12),(8,0)]}).add('fx:hum', hum).add('dialogue:P', F.intimate(line), at=6)
      m.bus('plate', lambda x: F.reverb(x, 'plate', 1, 0, predelay=.02, hp=250)).group('drums', lambda x: F.comp(x, 0, 2, .02, .1, rel=True))
      m.carve(times=kick_times).duck('harmony').duck('melody', db=4);  y = m.render()
  A MAINS HUM (kw.synth.fridge_hum): put it on its own source ('fx:hum'), never inside 'bass', never through fridge_door or a high-pass, or it will stop. The rules above touch
      only the target you name. A kick tuned near 50 Hz cancels against it now and then: keep the hum around -38 LUFS.

TOOLS
  carve(bass, kick=None, times=None, db=7, hi=130, ...)   onsets(drums) -> [(t, strength)] kicks from a drum stem (within 5 ms; misses soft ghost kicks).
  mono_below(x, 120)   ms(x, mid=(fn,...), side=(fn,...), side_db=0)   ride(x, [(t0,t1,lufs),...], xfade=.4) gain-rides sections, max +-12 dB.
  limiter(x, gain=0, tp=-1, lookahead=.005, release=.055, slow=.5, info=False)   true-peak, two-speed release.   softclip(x, ceiling=-1, knee=.5)

MASTER   20 Hz cut, mono lows, gentle EQ toward a reference curve (max 2.5 dB), 1.8:1 glue (max 3 dB, lows kept out of the detector), 4-band 1.5:1,
         oversampled soft clip, true-peak limiter. Loudness is solved, not guessed (+-0.15 LU), and the ceiling is measured.
  master(x, target_lufs=-10, tp=-1, style='club'|'pop'|'acoustic', eq=.4, glue=1, multi=1, clip=.5, low_mono=120, width=1, sections=None, info=False)
      Best: club/juke/bass music -9.5 with clip .7 | pop, house, garage -10.5 | bossa, gospel, quiet -12 style='acoustic' glue=.5 clip=.2.
      eq=0 when the balance is meant to be odd (chiptune, door shut). sections=[(t0,t1,lufs),...] sets the arc of a long record before the chain.
      Whole 21-minute record in one call: about 5 GB of memory, 2-3 minutes: run it in the background. It never adds more than 9 dB beyond the gain needed for the target.
  premaster(x, ...)   everything before the clipper, at -18 LUFS.

METERS
  report(x, ref='club'|'pop'|'acoustic', name='', quiet=False) -> dict, and prints: LUFS-I, max short-term, LRA, true peak, crest, PLR, octave balance,
      difference from the reference, stereo and low correlation, mono loss, and warnings. vs-ref numbers are ADVICE: generic curves, +-3 dB is normal.
  loudness(x) -> I S M LRA    bands(x) -> 10 octave levels    corr(x, lo, hi)    truepeak via F.truepeak(x)
LIMITS   vs-ref curves are generic, not measured from named records. onsets needs a kick with energy at 35-105 Hz.
SPEED    master: 4-9 s per minute of music on a busy laptop.
"""
from __future__ import annotations
import math, os, json
import numpy as np
from numba import njit
from . import core as K, fx as F
SR = K.SR
F32 = np.float32

# =====================================================================================================================
# meters
# =====================================================================================================================
REF = {  # octave-band energy relative to the total, dB (31 63 125 250 500 1k 2k 4k 8k 16k). Generic curves, +-3 dB is normal.
 "club":     (-13., -4.5, -5.5, -9.5, -11.5, -13., -14.5, -16.5, -19., -26.),
 "pop":      (-19., -7.5, -6.0, -8.0, -9.5, -11., -13., -15.5, -18.5, -25.),
 "acoustic": (-28., -12., -7.0, -6.0, -7.0, -10., -13.5, -17., -21.5, -29.),
}
BANDS = (31.5, 63., 125., 250., 500., 1000., 2000., 4000., 8000., 16000.)
def bands(x):
    """octave-band energy in dB relative to the total (10 bands, 31 Hz .. 16 kHz); Welch average, power of L and R summed."""
    x = F._in(x); N = 16384; w = np.hanning(N).astype(F32); P = np.zeros(N // 2 + 1); step = max(N // 2, len(x) // 1500)
    if len(x) < N: x = np.concatenate([x, np.zeros((N - len(x), 2), F32)])
    for i in range(0, len(x) - N + 1, step): P += (np.abs(np.fft.rfft(x[i:i + N] * w[:, None], axis=0)) ** 2).sum(1)
    f = np.fft.rfftfreq(N, 1 / SR); e = np.array([P[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].sum() for c in BANDS]) + 1e-20; return 10 * np.log10(e / e.sum())
def corr(x, lo=None, hi=None):
    x = F._in(x); b = ([("hp", lo, 24)] if lo else []) + ([("lp", hi, 24)] if hi else []); x = F.eq(x, *b) if b else x; x = x.astype(np.float64)
    return float((x[:, 0] * x[:, 1]).sum() / math.sqrt((x[:, 0] ** 2).sum() * (x[:, 1] ** 2).sum() + 1e-20))
def loudness(x):
    """LUFS: integrated, max short-term (3 s), max momentary (0.4 s), loudness range (LU)."""
    b = F.kblocks(x); L = lambda m: -0.691 + 10 * np.log10(np.convolve(b, np.ones(m) / m, "valid") + 1e-15) if len(b) >= m else np.array([-0.691 + 10 * math.log10(b.mean() + 1e-15)])
    st = L(30); mo = L(4); g = st[st > -70]; lra = 0.0
    if len(g) > 5: g = g[g > 10 * np.log10((10 ** (g / 10)).mean()) - 20]; lra = float(np.percentile(g, 95) - np.percentile(g, 10))
    return dict(I=F._lufs_blocks(b), S=float(st.max()), M=float(mo.max()), LRA=lra)
def report(x, ref="club", name="", quiet=False):
    x = F._in(x); l = loudness(x); tp = F.truepeak(x); pk = 20 * math.log10(np.abs(x).max() + 1e-12); rms = 10 * math.log10(np.square(x, dtype=np.float64).mean() + 1e-15)
    b = bands(x); d = b - np.array(REF[ref]); d = d - np.median(d[1:9]); m = x.mean(1); mono = 10 * math.log10((np.square(m, dtype=np.float64).mean() * 2 + 1e-15) / (np.square(x, dtype=np.float64).sum(1).mean() + 1e-15))
    r = dict(name=name, seconds=round(len(x) / SR, 2), lufs_i=round(l["I"], 2), lufs_s_max=round(l["S"], 2), lufs_m_max=round(l["M"], 2), lra=round(l["LRA"], 1), true_peak=round(tp, 2), sample_peak=round(pk, 2), crest=round(pk - rms, 1),
             plr=round(tp - l["I"], 1), bands={str(int(c)): round(float(v), 1) for c, v in zip(BANDS, b)}, vs_ref={str(int(c)): round(float(v), 1) for c, v in zip(BANDS, d)}, ref=ref, corr=round(corr(x), 2), corr_low=round(corr(x, None, 120), 2),
             mono_loss=round(mono, 1), dc=round(float(np.abs(x.mean(0, dtype=np.float64)).max()), 5))
    n = []; nm = {31.5: "sub", 63.: "sub/kick", 125.: "bass", 250.: "mud", 500.: "box", 1000.: "mid", 2000.: "bite", 4000.: "presence", 8000.: "air", 16000.: "top"}
    for c, v in zip(BANDS[1:9], d[1:9]):
        if abs(v) > 4.5: n.append(f"{'too much' if v > 0 else 'short of'} {nm[c]} ({int(c)} Hz {v:+.1f} dB vs {ref})")
    if tp > -.9: n.append(f"true peak {tp:.2f} dBTP over -1")
    if r["corr_low"] < .9: n.append("lows are not mono")
    if r["mono_loss"] < -2.5: n.append(f"loses {-mono:.1f} dB in mono")
    if r["crest"] < 7: n.append("crest under 7 dB: squashed")
    r["notes"] = n
    if not quiet:
        print(f"[{name or 'mix'}] {r['seconds']} s  I {r['lufs_i']}  S {r['lufs_s_max']}  LRA {r['lra']}  TP {r['true_peak']}  crest {r['crest']}  PLR {r['plr']}  corr {r['corr']} low {r['corr_low']}  mono {r['mono_loss']} dB")
        print("   band  " + " ".join(f"{int(c):>6d}" for c in BANDS)); print("   level " + " ".join(f"{v:6.1f}" for v in b)); print(f"   v{ref:5s}" + " ".join(f"{v:+6.1f}" for v in d)); [print("   ! " + s) for s in n]
    return r

# =====================================================================================================================
# mix tools
# =====================================================================================================================
def mono_below(x, f=120.0):
    """remove the side signal under f (zero phase); L+R is untouched."""
    x = F._in(x); s = (x[:, 0] - x[:, 1]) * F32(.5)
    if not np.any(s): return x
    lo = F.split(np.stack([s, s], 1), f)[0][:, 0]; return np.stack([x[:, 0] - lo, x[:, 1] + lo], 1)
def ms(x, mid=(), side=(), side_db=0.0):
    """process mid and side with separate chains (callables), then decode."""
    x = F._in(x); m = F._in((x[:, 0] + x[:, 1]) * F32(.5)); s = F._in((x[:, 0] - x[:, 1]) * F32(.5))
    for f in mid: m = f(m)
    for f in side: s = f(s)
    n = min(len(m), len(s)); s = s[:n, 0] * F32(10 ** (side_db / 20)); m = m[:n, 0]; return np.stack([m + s, m - s], 1)
def carve(bass, kick=None, times=None, db=7.0, hi=130.0, hold=.03, release=.10, eq_f=None):
    """get the bass out of the kick's way: only the band under `hi` dips, only while the kick speaks."""
    bass = F._in(bass); dep = 1 - 10 ** (-db / 20)
    if times is None and kick is None: return bass
    if times is None: times = onsets(kick)
    y = F.sidechain(bass, times, dep, .004, hold, release, "s", band=(0, hi)); return F.eq(y, ("pk", eq_f, -2.5, 1.4)) if eq_f else y
def onsets(x, lo=35.0, hi=105.0, gap=.09, thresh=.3):
    """kick times from a drum stem: [(t, strength), ...] from the rise of its low band, where the lows outweigh a snare's body."""
    y = F.eq(x, ("bp", lo, hi, 24)); z = F.eq(x, ("bp", 150, 420, 24)); e = F._follow(np.abs(y).max(1), .002, .045)[::48]; bo = F._follow(np.abs(z).max(1), .002, .045)[::48]
    l = np.log10(e + 1e-3 * (e.max() + 1e-9)); d = np.maximum(l[6:] - l[:-6], 0) * e[6:]
    if len(d) == 0 or d.max() <= 0: return []
    top = float(np.percentile(d[d > d.max() * .2], 80)); out = []; i = 0
    while i < len(d):
        if d[i] > thresh * top and d[i] == d[i:i + 25].max():
            j = min(i + 18, len(e) - 1)
            if e[i:j + 1].max() > .55 * bo[i:j + 1].max(): out.append((max(0, (i + 1) / 1000 - .004), float(min(1, d[i] / top) ** .5)))
            i += int(gap * 1000)
        else: i += 1
    return out

class Mixer:
    def __init__(s, length=None, seed=0): s.length = length; s.src = []; s.buses = {}; s.groups = {}; s.rules = []; s.seed = seed; s.stems = {}
    def add(s, name, x, gain=0.0, pan=None, width=None, chain=(), sends=None, at=0.0, auto=None, stem=None):
        st = stem or name.split(":")[0]
        if st not in K.STEMS: raise ValueError(f"stem '{st}' not in {K.STEMS}; name sources 'stem:part' or pass stem=")
        s.src.append(dict(name=name, stem=st, x=x, gain=gain, pan=pan, width=width, chain=chain if isinstance(chain, (list, tuple)) else (chain,), sends=sends or {}, at=at, auto=auto or {})); return s
    def bus(s, name, chain, gain=0.0, stem="fx"): s.buses[name] = (chain if isinstance(chain, (list, tuple)) else (chain,), gain, stem); return s
    def group(s, stem, *chain): s.groups[stem] = chain; return s
    def carve(s, target="bass", key="drums:kick", times=None, **kw): s.rules.append(("carve", target, key, times, kw)); return s
    def duck(s, target, by="dialogue", db=6.0, band="voice", **kw): s.rules.append(("duck", target, by, None, dict(db=db, band=band, **kw))); return s
    def pump(s, target, times, **kw): s.rules.append(("pump", target, None, times, kw)); return s
    def _match(s, pat, name, stem): return pat == name or pat == stem
    def render(s, peak=-6.0, lufs=None, mono_low=120.0, stems=True):
        done = {}; sends = {}; order = []; N = K.n_(s.length) if s.length else 0
        for q in s.src:
            y = F._in(q["x"]); a = q["auto"]
            for f in q["chain"]: y = F._in(f(y))
            n = len(y); off = lambda path: path if np.isscalar(path) or isinstance(path, np.ndarray) else [(p[0] - q["at"],) + tuple(p[1:]) for p in path]     # automation is written in movement time
            if "hp" in a: y = F.filt(y, "hp", F.curve(off(a["hp"]), n, log=True), 0, 12)
            if "lp" in a: y = F.filt(y, "lp", F.curve(off(a["lp"]), n, log=True), a.get("reso", 0), 24)
            if "width" in a: y = F.width(y, F.curve(off(a["width"]), n))
            elif q["width"] is not None: y = F.width(y, q["width"])
            p = a.get("pan", q["pan"])
            if p is not None: y = F.pan(y, F.curve(off(p), n) if not np.isscalar(p) else p)
            g = F32(10 ** (q["gain"] / 20))
            y = F._gdb(y, F.curve(off(a["gain"]), n, smooth=.004) + F32(q["gain"])) if "gain" in a else y * g
            nm = q["name"]; done[nm] = (K.place(done[nm][0], y, q["at"]) if nm in done else (K.place(np.zeros((0, 2), F32), y, q["at"]) if q["at"] else y), q["stem"])
            if nm not in order: order.append(nm)
            for b, db_ in q["sends"].items():
                v = F._gdb(y, F.curve(off(db_), n, smooth=.004)) if not np.isscalar(db_) else y * F32(10 ** (db_ / 20)); sends[b] = K.place(sends.get(b, np.zeros((0, 2), F32)), v, q["at"])
        for b, v in sends.items():
            if b not in s.buses: raise ValueError(f"send to unknown bus '{b}': call bus('{b}', chain) first")
            ch, g, st = s.buses[b]
            for f in ch: v = F._in(f(v))
            done["bus:" + b] = (v * F32(10 ** (g / 20)), st); order.append("bus:" + b)
        for kind, tgt, by, times, kw in s.rules:
            key = None
            if by is not None and times is None:
                ks = [done[n][0] for n in order if s._match(by, n, done[n][1])] or [done[n][0] for n in order if kind == "carve" and done[n][1] == "drums"]
                if not ks: print(f"Mixer: no source '{by}' to {kind} {tgt} with, rule skipped"); continue
                key = K.mixdown(*ks); times = onsets(key) if kind == "carve" else None
            for n in order:
                if s._match(tgt, n, done[n][1]) and not (by and s._match(by, n, done[n][1])):
                    x, st = done[n]; done[n] = ((carve(x, times=times, **kw) if kind == "carve" else F.duck(x, key, **kw) if kind == "duck" else F.sidechain(x, times, **kw)), st)
        N = N or max(len(v[0]) for v in done.values()); out = {}
        for st in K.STEMS:
            v = [done[n][0] for n in order if done[n][1] == st]
            if not v: continue
            y = np.zeros((N, 2), F32)
            for q in v: m = min(N, len(q)); y[:m] += q[:m]
            for f in s.groups.get(st, ()): y = K.fit(F._in(f(y)), N / SR)
            out[st] = mono_below(y, mono_low) if mono_low else y
        mix = np.zeros((N, 2), F32)
        for y in out.values(): mix += y
        g = 1.0
        if lufs is not None: g = 10 ** ((lufs - F.lufs(mix)) / 20)
        elif peak is not None: g = 10 ** (peak / 20) / max(float(np.abs(mix).max()), 1e-9)
        s.gain = 20 * math.log10(max(g, 1e-9)); mix *= F32(g)
        for k in out: out[k] *= F32(g)
        s.stems = out if stems else {}; return mix
    def levels(s):
        """each stem's loudness against the whole mix (LU). Common: drums -3..-5, bass -5..-8, harmony -9..-13, lead or voice -4..-7."""
        t = F.lufs(sum(s.stems.values())); r = {k: round(F.lufs(v) - t, 1) for k, v in s.stems.items()}; print("stems vs mix: " + "  ".join(f"{k} {v:+.1f}" for k, v in r.items())); return r

# =====================================================================================================================
# mastering
# =====================================================================================================================
@njit(cache=True)
def _limgain(tp, ceil, W, rel_fast, rel_slow):
    """look-ahead gain (linear): sliding minimum of the needed gain, two-speed release, then two boxcars. Never above the needed gain."""
    n = tp.shape[0]; H = W // 2; need = np.ones(n, np.float32)
    for i in range(n):
        v = float(tp[i])
        if i > 0: v = max(v, float(tp[i - 1]))                              # the inter-sample peak belongs to both neighbours
        if v > ceil: need[i] = ceil / v
    q = np.empty(n + 1, np.int64); a = 0; b = 0; m = np.empty(n, np.float32)   # monotonic queue, window i-H .. i+H
    j = 0
    for i in range(n):
        while j < n and j <= i + H:
            while b > a and need[q[b - 1]] >= need[j]: b -= 1
            q[b] = j; b += 1; j += 1
        while q[a] < i - H: a += 1
        m[i] = need[q[a]]
    cf = math.exp(-1.0 / (rel_fast * 48000.0)); cs = math.exp(-1.0 / (rel_slow * 48000.0)); ca = math.exp(-1.0 / (0.09 * 48000.0)); r = 0.0; s = 0.0
    for i in range(n):
        d = math.log(m[i]) if m[i] < 1.0 else 0.0
        s = ca * s + (1 - ca) * d if d < s else cs * s + (1 - cs) * d       # what the programme needs on average
        t = max(min(s * .6, 0.0), -1.0) if d > s * .6 else d
        r = d if d < r else min(cf * r + (1 - cf) * t, d); m[i] = math.exp(r)
    h1 = H // 2; h2 = H - h1; tmp = np.empty(n, np.float32)
    for h, src, dst in ((h1, m, tmp), (h2, tmp, m)):
        w = 2 * h + 1; acc = 0.0
        for k in range(-h, h + 1): acc += src[min(max(k, 0), n - 1)]
        for i in range(n):
            dst[i] = acc / w; acc += float(src[min(i + h + 1, n - 1)]) - float(src[max(i - h, 0)])
    return m
def limiter(x, gain=0.0, tp=-1.0, lookahead=.005, release=.055, slow=.5, info=False):
    """true-peak look-ahead limiter. gain dB is pushed into a ceiling of tp dBTP."""
    x = F._in(x) * F32(10 ** (gain / 20)); c = 10 ** ((tp - .06) / 20); g = _limgain(F._tpk(x, F._TPF, .6 * c), c, int(lookahead * SR), float(release), float(slow)); y = x * g[:, None]
    t = F.truepeak(y)
    if t > tp: y *= F32(10 ** ((tp - t - .01) / 20))
    return (y, 20 * np.log10(g)) if info else y
def softclip(x, ceiling=-1.0, knee=.5):
    """oversampled soft clip: linear up to (1-knee) of the ceiling, then bends; nothing passes the ceiling."""
    c = 10 ** (ceiling / 20); k = 1 - knee; return F._osrun(x, "soft", 1 / c, k, 4, .92 * c * k)
def _excerpt(x, total=60.0, block=5.0):
    """evenly spread blocks standing in for a long record while the loudness is solved."""
    if len(x) <= K.n_(total * 1.3): return x
    k = int(total / block); b = K.n_(block); st = np.linspace(0, len(x) - b, k).astype(int); return np.concatenate([K.fade(x[i:i + b], .01, .01) for i in st])
def premaster(x, style="club", eq=.4, glue=1.0, multi=1.0, low_mono=120.0, width=1.0):
    """everything before clip and limiter, at a fixed -18 LUFS operating level."""
    x = F.eq(x, ("hp", 20, 12)); x = mono_below(x, low_mono) if low_mono else x; x = F.level(x, -18.0)
    if width != 1: x = F.width(x, width, 250)
    if eq > 0:
        d = np.array(REF[style]) - bands(x); d -= np.median(d[1:9]); d = np.clip(d * eq, -2.5, 2.0); d[0] = min(d[0], 0); d = np.convolve(np.pad(d, 1, mode="edge"), [.25, .5, .25], "valid")
        x = F.eq(x, ("ls", 70, d[1], .6), ("pk", 125, d[2], .9), ("pk", 260, d[3], .9), ("pk", 520, d[4], .9), ("pk", 1050, d[5], .9), ("pk", 2100, d[6], .9), ("pk", 4200, d[7], .9), ("hs", 8500, d[8], .6))
    if glue > 0: x = F.comp(x, 0.5, 1 + .8 * glue, .03, .16, 10, 0, 1.0, None, 140, True, True, 3.0 * glue)
    if multi > 0: x = F.multiband(x, (110, 600, 4200), (3, 3, 3, 2), (1.5, 1.5, 1.5, 1.8), (.03, .02, .012, .004), (.2, .16, .12, .08), (0, 0, 0, 0), 2.5 * multi, (0, 0, 0, 0))
    return x
def master(x, target_lufs=-10.0, tp=-1.0, style="club", eq=.4, glue=1.0, multi=1.0, clip=.5, low_mono=120.0, width=1.0, sections=None, info=False):
    x = F._in(x)
    if sections: x = ride(x, sections)
    p = premaster(x, style, eq, glue, multi, low_mono, width); ex = _excerpt(p); lp = F._lufs_blocks(F.kblocks(p)); off = lp - F._lufs_blocks(F.kblocks(ex)); g = target_lufs - lp; c = tp + .3 + 4.0 * (1 - clip)                # the clipper takes what sticks out this far, the limiter the rest
    fin = lambda v, g_: limiter(softclip(v * F32(10 ** (g_ / 20)), c, .25), 0, tp) if clip > 0 else limiter(v, g_, tp)
    for _ in range(6):
        e = target_lufs - (F._lufs_blocks(F.kblocks(fin(ex, g))) + off); g += e * 1.15
        if abs(e) < .04: break
        if g > target_lufs - lp + 9: g = target_lufs - lp + 9; break
    y = fin(p, g); e = target_lufs - F._lufs_blocks(F.kblocks(y))
    if abs(e) > .15 and g + e < target_lufs - lp + 9: g += e * 1.1; y = fin(p, g)
    if info: return y, dict(gain=round(g, 2), lufs=round(F._lufs_blocks(F.kblocks(y)), 2), tp=round(F.truepeak(y), 2))
    return y
def ride(x, sections, xfade=.4, max_db=12.0):
    """[(t0, t1, lufs), ...]: gain-ride whole sections to their loudness with smooth joins; untouched time keeps its level."""
    x = F._in(x); n = len(x); g = np.zeros(n, F32)
    for t0, t1, l in sections:
        a, b = K.n_(t0), min(K.n_(t1), n); q = F._lufs_blocks(F.kblocks(x[a:b])) if b - a > SR // 2 else -99
        if q > -70: g[a:b] = np.clip(l - q, -max_db, max_db)
    return F._gdb(x, F.curve(g, n, smooth=xfade / 2))

# =====================================================================================================================
def _selftest(demo=True):
    import time, subprocess, re; T0 = time.time(); ok = []
    def chk(n, c, v=""): print(("ok   " if c else "FAIL ") + n, v, flush=True); ok.append(bool(c))
    b, L, kt = F._testband(6); dr = K.mixdown(b["kick"], b["snare"], b["hats"]); on = onsets(dr); err = [min(abs(o[0] - k) for o in on) for k in kt]
    chk("onsets finds the kicks", len(on) == len(kt) and max(err) < .006, f"{len(on)}/{len(kt)}, worst {1000 * max(err):.1f} ms")
    c = carve(b["bass"], times=kt); w = np.zeros(len(c), bool); [w.__setitem__(slice(K.n_(k), K.n_(k + .03)), True) for k in kt]; e = lambda x, lo, hi: F._bdb(x[w], lo, hi)
    lo_ = F.split(c, 90)[0][w]; lb = F.split(b["bass"], 90)[0][w]; chk("carve dips the bass's lows under the kick only", 10 * math.log10((lo_ ** 2).mean() / (lb ** 2).mean()) < -4 and np.abs((c - b["bass"])[:, 0] - F.split(c - b["bass"], 300)[0][:, 0]).max() < .02, f"{10 * math.log10((lo_ ** 2).mean() / (lb ** 2).mean()):.1f} dB")
    sp = F._speech(); m = Mixer(L).add("drums:kick", b["kick"]).add("drums:top", K.mixdown(b["snare"], b["hats"]), sends={"plate": -16}).add("bass:riff", F.saturate(b["bass"], "tube", 9, .4, lo=110), gain=1)
    m.add("harmony:keys", F.chorus(b["keys"]), gain=3, sends={"plate": -12}, auto={"gain": [(0, -8), (3, 0)], "pan": [(0, -.4), (6, .4)]}).add("fx:hum", b["hum"]).add("dialogue:P", F.intimate(sp), at=5, gain=3)
    m.bus("plate", lambda x: F.reverb(x, "plate", 1, 0, .02, hp=250)).group("drums", lambda x: F.comp(x, 0, 2, .02, .1, rel=True)).carve(times=kt).duck("harmony"); y = m.render(); m.levels()
    chk("stems sum to the mix", np.abs(sum(m.stems.values()) - y).max() < 1e-5); chk("mix headroom", abs(20 * math.log10(np.abs(y).max()) + 6) < .05)
    nz = np.random.default_rng(1).standard_normal((K.n_(6), 2)).astype(F32) * .1; q = Mixer(L).add("synthvox:a", nz, at=2, auto={"lp": [(0, 300), (4, 300), (4.5, 19000)], "hp": [(0, 30), (6, 30), (6.3, 4000)], "width": [(0, 0), (5, 0), (5.1, 1)], "gain": [(0, 0), (7, 0), (7.1, -20)]}).render(peak=None, mono_low=None)
    w_ = lambda a, b: q[K.n_(a):K.n_(b)]; h_ = lambda a, b: F._bdb(w_(a, b), 5000, 15000); chk("automation runs in mix time on a source placed late", not q[:K.n_(1.99)].any() and h_(2.5, 3.9) < h_(4.6, 5.9) - 40 and F._bdb(w_(6.4, 6.9), 100, 800) < F._bdb(w_(5.2, 5.9), 100, 800) - 20 and corr(w_(3, 4.9)) > .999 and abs(corr(w_(5.2, 5.9))) < .1 and -21 < h_(7.2, 7.9) - h_(6.4, 6.9) < -18.5)
    a_ = Mixer(L).add("drums", dr).add("bass", b["bass"]).carve(); a_.render(peak=None); chk("carve finds the kick inside a whole drum stem", np.abs(a_.stems["bass"] - mono_below(b["bass"])).max() > .02)
    hr = m.stems["fx"]; m0 = Mixer(L).add("fx:hum", b["hum"]).render(peak=None); m2 = Mixer(L).add("drums:kick", b["kick"]).add("bass", b["bass"]).add("fx:hum", b["hum"]).carve(times=kt); m2.render(peak=None); chk("the hum passes the mixer untouched", np.abs(m2.stems["fx"] - m0).max() < 1e-6 and np.abs(m0 - b["hum"]).max() < 1e-5)
    import pyloudnorm; pl = pyloudnorm.Meter(SR).integrated_loudness(y.astype(float)); chk("LUFS agrees with pyloudnorm", abs(pl - loudness(y)["I"]) < .1, f"{pl:.2f} vs {loudness(y)['I']:.2f}"); c0 = report(y, "club", "mix")["crest"]; out = {}
    for t, st, kw in ((-9.5, "club", dict(clip=.7)), (-12., "acoustic", dict(glue=.5, clip=.2))):
        t0 = time.time(); z, i = master(y, t, style=st, info=True, **kw); r = report(z, st, f"master {t:g}"); out[t] = z; sec = time.time() - t0; K.save(f"out/demo/mix/master_{abs(t):g}.flac", z)
        q = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(K.WORK, f"out/demo/mix/master_{abs(t):g}.flac"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary")[-1]
        fi, fp = float(re.search(r"I:\s+(-?[\d.]+)", q)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", q)[1]); chk(f"master {t:g}: loudness and ceiling, second opinion from ffmpeg", abs(r["lufs_i"] - t) < .2 and abs(fi - t) < .25 and r["true_peak"] <= -.99 and fp <= -.9, f"ffmpeg I {fi} TP {fp}; crest {c0} -> {r['crest']}; {sec:.0f} s")
        k = np.array([[np.abs(x[K.n_(a):K.n_(a + .02)]).max() / np.sqrt((x[K.n_(a):K.n_(a + .4)] ** 2).mean()) for a in kt[1:-1]] for x in (y, z)]); chk("  kicks still punch", 20 * np.log10(k[1] / k[0]).mean() > -6.5, f"attack over body {20 * np.log10(k[0]).mean():.1f} -> {20 * np.log10(k[1]).mean():.1f} dB")
        ry = np.sqrt(F.uniform_filter1d((y ** 2).sum(1).astype(float), 9600)); rz = np.sqrt(F.uniform_filter1d((z ** 2).sum(1).astype(float), 9600)); g = 20 * np.log10(rz[SR // 2:-SR // 2] / ry[SR // 2:-SR // 2]); chk("  no pumping", np.percentile(g, 95) - np.percentile(g, 5) < 4.5, f"200 ms gain moves {np.percentile(g, 95) - np.percentile(g, 5):.1f} dB (5-95 %)")
    lg = np.concatenate([.4 * y, y]); rd = ride(lg, [(0, L, -20), (L, 2 * L, -16)]); chk("ride sets sections", abs(F.lufs(rd[:int((L - 1) * SR)]) + 20) < 1. and abs(F.lufs(rd[int((L + 1) * SR):]) + 16) < 1.)
    if demo: K.save("out/demo/mix/unmastered.flac", y)
    print(f"{sum(ok)}/{len(ok)} passed in {time.time() - T0:.0f} s"); assert all(ok)
if __name__ == "__main__": _selftest()
