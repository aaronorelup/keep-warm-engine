"""morph: any sound becomes something else. Time and pitch apart, a recording as an instrument.   from kw import morph as Mf

CONVENTIONS   Audio in: mono or (n,2) at 48 kHz. Out: a new (n,2) float32. Times in SECONDS. Notes: "G4", 67 or 67.3 (core.p), tuned by KW_A4.
  PATH = a number or [(t_seconds, value[, shape]), ...], as in kw.fx. A pitch PATH holds notes: [(0, "E4"), (.3, "G4", "smooth")].
  Outputs stay near the level of the source; Osc and Grain notes come out at a fixed, moderate level.

TIME AND PITCH    mode "music" (a mix, chords) | "drums" | "voice" (one speaker or singer, nothing else playing) | "smooth" (pads, no care for attacks)
  stretch(x, factor, mode="music")          2 = twice as long, pitch stays. Best .7 to 1.5; use stems beyond that.
      mode="wash" is the ambient one (4x to 200x: a word becomes weather); window=.25 s, .08 grainy, .6 still.
  pitch_shift(x, semis, mode="music", formant=False)    length stays. formant=True keeps the vowel or the body where it was (voices, basses).
  warp(x, src, dst, mode="music")           bend time: source second src[i] lands on output second dst[i]. Attacks are copied, only what lies between them
      is stretched, so hits stay sharp. Quantise speech, make a loop limp. mode="tape" lets the pitch go along. Tempo of a whole song: kw.decks.conform.
  hpss(x) -> (tonal, hits)                  what rings and what strikes, two arrays that add back to x. Chords without their drums, or only the snap of a loop.
  pitch_of(x) -> (midi, confidence 0..1)    works from about 12 ms.    attacks(x) -> seconds of the hits. In a dense mix it misses soft ones.

A RECORDING AS AN INSTRUMENT    which one: `tune` for a chop that stays itself | `Grain` when the vowel should stand still while the note moves (talking bass, a choir
                                of one word) | `Osc` for a synth made of a few milliseconds | `resonate` for things without pitch (a door, a clap, breath, a drum loop)
  tune(x, note, mode="auto", formant=False, flat=1, keep_time=True)     puts any fragment on a note. flat 0..1 = how dead its pitch line becomes.
      mode flat | shift (keeps its melody, moves the middle) | tape (speed only, for chops) | ring (resonate). auto: flat if it has a pitch, else ring.
  o = Osc(x, at=None, frames=8, span=.12, cycles=1, ms=None)            at = seconds (None: the steadiest place). cycles 2 to 4 keep the roughness; ms forces a window on noise.
      o.play(note | pitch PATH, dur, env=(.004,.25,.8,.03), scan=1, vib=0, frm=None, glide=.05, unison=1, detune=12, width=.7, gain=0)
      env = attack, decay, sustain level, release. scan = how far through the source the note travels. Leads: unison 5.
  g = Grain(x, at=None, span=.2, ms=None);  g.play(note, dur, env, scan=1, size=2, formant=0, frm, glide, vib, width, gain)
      size 1 buzzy, 2 natural, 4 hollow. scan=-1 there and back = a talking bass:  Mf.Grain(word).play("F1", .4, scan=-1)
  oscillator_from(x, note, dur, at=None, **k)   grain_note(x, note, dur, at=None, **k)     one note of each. Keep the object when you play many.
  resonate(x, note | [notes], decay=.35, bright=.6, mix=1)              rings tuned strings with x: a slammed door plays D minor. Longer than x by the ring.
  resynth_melody(notes, length_s, fragments, mode="flat", pick="cycle", gate=1, glide=0, sustain=True, **k)     an instrument like any other in kw:
      s.play("melody-words", Mf.resynth_melody, s.seq([(0, 1, "G4"), (1, .5, "E4")]), fragments=[word1, word2], mode="formant")
      mode tape (chops, brightest) | flat | formant (words stay human) | osc | grain. pick cycle | nearest (smallest shift) | random | [indices].
  microloop(x, dur, start=.12, to="A4", src=None, ramp=.7, back=False, pitch=0)     a loop of `start` s shrinks until it IS the note `to`, and holds it.
      `to` may be seconds. to > start slows a note down into a rhythm; back=True goes there and returns. (kw.glitch.roll with land= is the fill version, tied to the grid.)

ONE SOUND INTO ANOTHER
  morph(a, b, amount=None, mode="glide", size=4096)     amount PATH 0 = a .. 1 = b; None = over the whole length (the shorter of the two).
      glide: every partial slides to its new place (a shout becomes a chord) | blend: colours cross, no slide | vocode: a's notes with b's mouth.
  scrub(x, path, shape="hand")              drag the tape over the head: [(out_s, source_s), ...]. The level falls with the speed, so stops and turns are silent. "lin" = no easing.
  packet_loss(x, loss=.25, ms=20, conceal="robot", burst=.5, codec=None, seed=0)    a bad call. conceal robot (the last pitch period buzzes on) | repeat | silence |
      rush (hangs, then catches up). codec=3400 for an old phone.

LIMITS  stretch beyond 1.5x or 5 semitones on a full mix sounds processed. "voice" is for one voice. glide keeps the loudest partials in place but smears attacks.
  tape mode of resynth_melody can sit up to a semitone off when the fragment itself glides: use flat, formant, osc or grain when tuning matters.
  Already elsewhere: grain clouds, freezes and smears (kw.glitch: grains, freeze, smear), wavefolding (kw.fx.saturate kind="fold"), sung words (kw.voice).
SPEED  stretch, warp, pitch_shift and hpss take blocks: a four-minute song needs about a minute and 2 GB. morph does not: use it on up to a minute.
`python -m kw.morph` measures all of it."""
from __future__ import annotations
import math
import numpy as np
from numba import njit
from scipy import signal as sg
from . import core as K, fx as F
from .core import SR, Note, hz, db, n_, to_stereo
from .glitch import _read, _TAB, _W, _OS, onsets, freeze as _freeze
F32, C64, PI = np.float32, np.complex64, math.pi
__all__ = ["stretch", "pitch_shift", "warp", "hpss", "pitch_of", "attacks", "tune", "Osc", "Grain", "oscillator_from", "grain_note", "resonate", "resynth_melody", "microloop", "morph", "scrub", "packet_loss"]

# =====================================================================================================================
# kernels
# =====================================================================================================================
@njit(cache=True, fastmath=True)
def _k_grains(x, out, E, tab, W, OS):
    """rows of E: start, length, source position, speed, gain left, gain right, fade in, fade out (samples, fractional). Hann fades, band-limited reading."""
    n = x.shape[0]; N = out.shape[0]
    for e in range(E.shape[0]):
        t0, ln, p0, r, gl, gr, fa, fb = E[e]; c = 1.0 if abs(r) <= 1 else 1.0 / min(abs(r), 40.0); h = W / c
        for i in range(max(0, int(math.ceil(t0))), min(N, int(math.ceil(t0 + ln)))):
            u = i - t0; p = p0 + r * u; w = 1.0
            if u < fa: w *= 0.5 - 0.5 * math.cos(math.pi * u / fa)
            if ln - u < fb: w *= 0.5 - 0.5 * math.cos(math.pi * (ln - u) / fb)
            k0 = int(math.floor(p))
            if abs(r) == 1.0 and p == k0:
                if 0 <= k0 < n: out[i, 0] += x[k0, 0] * w * gl; out[i, 1] += x[k0, 1] * w * gr
                continue
            a = 0.0; b = 0.0
            for k in range(max(0, int(math.ceil(p - h))), min(n - 1, int(math.floor(p + h))) + 1):
                d = abs(k - p) * c * OS; j = int(d)
                if j > W * OS: continue
                g = tab[j] + (tab[j + 1] - tab[j]) * (d - j); a += x[k, 0] * g; b += x[k, 1] * g
            out[i, 0] += a * c * w * gl; out[i, 1] += b * c * w * gr

@njit(cache=True, fastmath=True)
def _k_ola(Z, w, H, k0, out, s):
    """add windowed frames Z (frames, channels, N) into out (n, channels); s collects the window energy."""
    N = Z.shape[2]; n = out.shape[0]
    for k in range(Z.shape[0]):
        o = (k0 + k) * H
        for i in range(min(N, n - o)):
            s[o + i] += w[i] * w[i]
            for c in range(Z.shape[1]): out[o + i, c] += Z[k, c, i] * w[i]

@njit(cache=True, fastmath=True)
def _k_lock(X, Xp, reset, last):
    """identity phase locking: every spectral peak carries its neighbourhood with one rotation shared by both channels, so the stereo image survives.
    X, Xp (frames, channels, bins): spectra at the wanted place and one hop earlier. last = the previous output frame."""
    nf, C, B = X.shape; Y = np.empty_like(X); m = np.empty(B, np.float32); pk = np.empty(B, np.int64)
    for k in range(nf):
        if reset[k]: Y[k] = X[k]; last = Y[k]; continue
        for b in range(B):
            s = 0.0
            for c in range(C): s += X[k, c, b].real ** 2 + X[k, c, b].imag ** 2
            m[b] = s
        n = 0
        for b in range(2, B - 2):
            if m[b] > m[b - 1] and m[b] >= m[b + 1] and m[b] > m[b - 2] and m[b] >= m[b + 2]: pk[n] = b; n += 1
        if n == 0: pk[0] = B // 2; n = 1
        lo = 0
        for i in range(n):
            p = pk[i]
            if i == n - 1: hi = B
            else:
                hi = p + 1; v = m[hi]
                for b in range(p + 1, pk[i + 1]):
                    if m[b] < v: v = m[b]; hi = b
            z = 0j
            for c in range(C): z += last[c, p] * np.conj(Xp[k, c, p])
            a = abs(z); r = z / a if a > 1e-20 else 1 + 0j
            for c in range(C):
                for b in range(lo, hi): Y[k, c, b] = X[k, c, b] * r
            lo = hi
        last = Y[k]
    return Y

@njit(cache=True, fastmath=True)
def _k_wsola(x, m, tau, n, N, H, S):
    """tau: wanted source position of every output hop; takes the frame within +-S that continues the last one best (one voice, no phase smear)."""
    y = np.zeros((n + 2 * N, 2), np.float32); L = x.shape[0]; prev = 0; w = np.empty(N, np.float32)
    for i in range(N): w[i] = 0.5 - 0.5 * math.cos(2 * math.pi * i / N)
    for k in range(len(tau)):
        a = int(tau[k]); best = a
        if k:
            nat = prev + H; bv = -1e18
            for step in (8, 1):
                c0 = a if step == 8 else best; r = S if step == 8 else 8
                for d in range(-r, r + 1, step):
                    c = c0 + d
                    if c < 0 or c + N >= L or nat + N >= L or nat < 0: continue
                    s = 0.0; e = 1e-9
                    for i in range(0, N, 4 if step == 8 else 2): s += m[c + i] * m[nat + i]; e += m[c + i] ** 2
                    v = s / e ** 0.5
                    if v > bv: bv = v; best = c
        prev = best
        for i in range(N):
            j = best + i; o = k * H + i
            if 0 <= j < L and o < y.shape[0]: y[o, 0] += x[j, 0] * w[i]; y[o, 1] += x[j, 1] * w[i]
    return y

@njit(cache=True, fastmath=True)
def _k_olamap(x, c, N, H, n):
    """plain overlap-add of short frames centred at c[k]: for hits and noise."""
    y = np.zeros((n, 2), np.float32); L = x.shape[0]; w = np.empty(N, np.float32)
    for i in range(N): w[i] = (0.5 - 0.5 * math.cos(2 * math.pi * i / N)) * 2 * H / N
    for k in range(len(c)):
        for i in range(N):
            o = k * H - N + i; j = c[k] - N // 2 + i
            if 0 <= o < n and 0 <= j < L: y[o, 0] += x[j, 0] * w[i]; y[o, 1] += x[j, 1] * w[i]
    return y

@njit(cache=True)
def _k_seg(m, B, lo, hi, ce):
    n = 0; b = 0; lo[0] = 0
    while b < B - 1:
        p = b
        while p + 1 < B and m[p + 1] >= m[p]: p += 1
        v = p
        while v + 1 < B and m[v + 1] < m[v]: v += 1
        lo[n] = b; hi[n] = v + 1 if v + 1 < B else B; ce[n] = p; n += 1; b = v + 1
        if v == p: b = p + 1
    if n: hi[n - 1] = B
    return n

@njit(cache=True)
def _k_transport(XA, XB, WA, WB, mix, H):
    """optimal transport of spectral mass from A to B: partials travel, they do not crossfade (after Henderson and Solomon 2019)."""
    nf, C, B = XA.shape; Y = np.zeros_like(XA); lo = np.empty((2, B), np.int64); hi = lo.copy(); ce = lo.copy(); ma = np.empty(B); mb = np.empty(B); ph = np.zeros(B); amp = np.empty(B); nxt = np.empty(B); M = np.zeros((2, B)); D = C - 1
    for k in range(nf):
        g = mix[k]; sa = 0.0; sb = 0.0
        for b in range(B):
            ma[b] = math.sqrt(abs(XA[k, 0, b]) ** 2 + abs(XA[k, D, b]) ** 2); mb[b] = math.sqrt(abs(XB[k, 0, b]) ** 2 + abs(XB[k, D, b]) ** 2); sa += ma[b]; sb += mb[b]
        if sa < 1e-6 or sb < 1e-6:
            for c in range(C):
                for b in range(B): Y[k, c, b] = XA[k, c, b] * (1 - g) + XB[k, c, b] * g
            continue
        na = _k_seg(ma, B, lo[0], hi[0], ce[0]); nb = _k_seg(mb, B, lo[1], hi[1], ce[1])
        if g <= 0.0:                                                         # a untouched, but its phases are remembered, so the glide starts without a seam
            for i in range(na):
                z = XA[k, 0, ce[0, i]] + XA[k, D, ce[0, i]]; v = np.angle(z) + WA[k, ce[0, i]] * H / 2
                for b in range(lo[0, i], hi[0, i]): ph[b] = v
            Y[k] = XA[k]; continue
        for i in range(na): M[0, i] = ma[lo[0, i]:hi[0, i]].sum() / sa
        for i in range(nb): M[1, i] = mb[lo[1, i]:hi[1, i]].sum() / sb
        amp[:] = 0; nxt[:] = 0; i = 0; j = 0; ra = M[0, 0]; rb = M[1, 0]
        while i < na and j < nb:
            q = min(ra, rb)
            if q > 1e-9:
                a, b = ce[0, i], ce[1, j]; t = int(round((1 - g) * a + g * b)); w = (1 - g) * WA[k, a] + g * WB[k, b]; cp = ph[t] + w * H / 2; nx = cp + w * H / 2
                for s in range(2):
                    X = XA if s == 0 else XB; ctr = a if s == 0 else b; sc = (1 - g) * q / M[0, i] if s == 0 else g * q / M[1, j]
                    l = lo[0, i] if s == 0 else lo[1, j]; h = hi[0, i] if s == 0 else hi[1, j]; z = X[k, 0, ctr] + X[k, D, ctr]
                    if abs(z) < 1e-12: z = X[k, 0, ctr] + 1e-12
                    rot = np.exp(1j * cp) * np.conj(z) / abs(z) * (1.0 if (t - ctr) % 2 == 0 else -1.0)
                    for u in range(l, h):
                        o = u + t - ctr
                        if 0 <= o < B:
                            for c in range(C): Y[k, c, o] += X[k, c, u] * rot * sc
                            v = ma[u] * sc if s == 0 else mb[u] * sc
                            if v > amp[o]: amp[o] = v; nxt[o] = nx
            ra -= q; rb -= q
            if ra <= rb:
                i += 1; ra = ra if i >= na else M[0, i]
            else:
                j += 1; rb = rb if j >= nb else M[1, j]
        ph[:] = nxt
    return Y

@njit(cache=True, fastmath=True)
def _k_wt(tab, ph, fr):
    """wavetable: frame fr (fractional), phase ph in cycles, 4-point read."""
    T, N = tab.shape; y = np.empty(len(ph), np.float32)
    for i in range(len(ph)):
        p = (ph[i] % 1.0) * N; j = int(p); t = p - j; q = min(max(fr[i], 0.0), T - 1.0); a = int(q); w = q - a; v = 0.0
        for f, g in ((a, 1 - w), (min(a + 1, T - 1), w)):
            if g == 0: continue
            y0 = tab[f, (j - 1) % N]; y1 = tab[f, j % N]; y2 = tab[f, (j + 1) % N]; y3 = tab[f, (j + 2) % N]
            v += g * (y1 + 0.5 * t * (y2 - y0 + t * (2 * y0 - 5 * y1 + 4 * y2 - y3 + t * (3 * (y1 - y2) + y3 - y0))))
        y[i] = v
    return y

# =====================================================================================================================
# plumbing
# =====================================================================================================================
_HP = sg.butter(2, 18, "high", fs=SR, output="sos")
def _in(x): return np.ascontiguousarray(to_stereo(x), F32)
def _rms(x): return math.sqrt(float(np.mean(np.square(x, dtype=np.float64))) + 1e-20) if len(x) else 1e-10
def _edge(y, a=.003, b=.005): return K.fade(y, a, b)
def _match(y, x, to=1.0):
    """bring y to the rms of x: at most 18 dB up, never above 1.1 x its peak."""
    return (y * min(8.0, (_rms(x) / _rms(y)) ** to, 1.1 * (float(np.abs(x).max(initial=0)) + 1e-9) / (float(np.abs(y).max(initial=0)) + 1e-9))).astype(F32)
def _win(N): return sg.get_window("hann", N).astype(F32)
def _smooth(e, s): w = max(3, n_(s)); return sg.fftconvolve(e, np.hanning(w + 2)[1:-1] / np.hanning(w + 2)[1:-1].sum(), "same").clip(0)
def _tame(y, top, s=.004):
    """no peak above top: a look-ahead gain that only moves where it must."""
    from scipy.ndimage import maximum_filter1d
    e = np.abs(y).max(1)
    if e.max(initial=0) <= top: return y.astype(F32)
    w = 2 * n_(s) + 1; h = np.hanning(w + 2)[1:-1]; g = np.minimum(1, top / np.maximum(maximum_filter1d(e, w), 1e-9)); return (y * np.convolve(np.pad(g, w // 2, mode="edge"), h / h.sum(), "valid")[:, None]).astype(F32)
def _pan(p): a = (np.clip(p, -1, 1) + 1) * PI / 4; return np.cos(a) * 2 ** .5, np.sin(a) * 2 ** .5
def _frames(q, c, N):
    """spectra (frames, 2, bins) of frames CENTRED at samples c. q = the audio with N zeros on both sides."""
    i = np.clip(np.round(c).astype(np.int64) + N // 2, 0, len(q) - N); return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(q, N, axis=0)[i] * _win(N), axis=2).astype(C64)
def _zeros(x, N): return np.pad(x, ((N, N), (0, 0)))
def _spectral(xs, N, H, fn, block=1024):
    """fn([spectra of each x]) -> spectra, frame by frame in blocks, back to len(xs[0]) samples. A window that sums exactly: fn = first gives the input back."""
    n = len(xs[0]); q = [_zeros(x, N) for x in xs]; nf = (n + N) // H + 2; out = np.zeros((n + 2 * N + H, 2), F32); s = np.zeros(len(out), F32); w = _win(N)
    for a in range(0, nf, block):
        c = np.arange(a, min(nf, a + block)) * H - N // 2; _k_ola(np.fft.irfft(fn([_frames(z, c, N) for z in q]), N, axis=2).astype(F32), w, H, a, out, s)
    return out[N:N + n] / np.maximum(s[N:N + n], .1 * s.max())[:, None]
def _splice(x, segs, n, end=.004):
    """segments (t, dur, source, speed, gain, pan, xf) in samples, laid into n samples; a joint's crossfade ends ON the start of the later one."""
    out = np.zeros((n, 2), F32); segs = [q for q in segs if q[1] >= 2]; R = np.empty((len(segs), 8)); touch = [i > 0 and abs(segs[i - 1][0] + segs[i - 1][1] - q[0]) < 2 for i, q in enumerate(segs)]
    f = [min(q[6], .3 * q[1], .3 * segs[i - 1][1] if touch[i] else 1e9) for i, q in enumerate(segs)]
    for i, (t, d, s, r, g, p, _) in enumerate(segs):
        o = f[i + 1] if i + 1 < len(segs) and touch[i + 1] else min(end * SR, .3 * d); a, b = _pan(p); R[i] = t - f[i], d + f[i], s - f[i] * r, r, a * g, b * g, f[i], o
    if len(R): _k_grains(x, out, R, _TAB, _W, _OS)
    return out

def _rise(h, i, w):
    """dB jump of the energy whose running sum is h, at samples i. What lies 45 dB under the mean counts as silence."""
    top = len(h) - 1; z = 3e-5 * h[-1] / max(top, 1) + 1e-13; at = lambda a, b: (h[np.clip(b, 0, top)] - h[np.clip(a, 0, top)]) / np.maximum(np.clip(b, 0, top) - np.clip(a, 0, top), 1); return 10 * np.log10((at(i, i + w) + z) / (at(i - w, i - 20) + z))
def _attacks(x, sens=1.0, gap=.045):
    """(samples, dB of the jump) of the hits: spectral flux, then refined on the waveform."""
    m = x.mean(1).astype(np.float64)
    if len(m) < 1024: return np.zeros(0, int), np.zeros(0)
    N, H = 1024, 128; q = np.pad(m.astype(F32), (N, N)); fr = np.lib.stride_tricks.sliding_window_view(q, N)[::H]; ed = np.unique(np.round(np.geomspace(1, 512, 30)).astype(int)); w = _win(N)
    S = np.concatenate([np.add.reduceat(np.abs(np.fft.rfft(fr[a:a + 4096] * w, axis=1)), ed, axis=1)[:, :-1] / np.diff(ed) for a in range(0, len(fr), 4096)]); L = np.log1p(200 * S / (S.max() + 1e-9))
    fl = np.concatenate([[0, 0], np.maximum(L[2:] - L[:-2], 0).sum(1)]); top = fl.max() + 1e-9; fl /= top; med = sg.medfilt(np.pad(fl, 20), 41)[20:-20]; pk, _ = sg.find_peaks(fl, height=np.maximum(max(.08, 5.2 / top) / sens, med * 1.8 + .05 / sens), distance=max(1, int(gap * SR / H)))
    if not len(pk): return np.zeros(0, int), np.zeros(0)
    d = np.diff(m, prepend=m[:1]); hf = np.concatenate([[0], np.cumsum(d * d)]); lo = sg.sosfiltfilt(sg.butter(2, 180, fs=SR, output="sos"), m); lf = np.concatenate([[0], np.cumsum(lo * lo)]); mean = float((m * m).mean()); o, v = [], []
    def jump(i): a = _rise(hf, i, 240); q = (lf[np.clip(i + 980, 0, len(m))] - lf[np.clip(i, 0, len(m))]) / 980; return np.maximum(a, np.where(q > .02 * mean, _rise(lf, i, 980) - 3, 0))          # a jump of the highs, or of the lows: a kick under a wall of hats
    for p in pk:
        c = np.clip(p * H - N // 2 + np.arange(-980, 980, 16), 0, len(m) - 1); i = int(c[np.argmax(jump(c))]); f = np.clip(i + np.arange(-326, 327, 6), 0, len(m) - 1); a = _rise(hf, f, 98) - np.abs(f - i) / 160
        if a.max() > 5: i = int(f[np.argmax(a)]); f = np.arange(max(0, i - 8), i + 9); i = int(f[np.argmax(_rise(hf, f, 65))])
        j = float(jump(np.array([i]))[0])
        if j > 4 and hf[-1] > 0 and _rms(m[i:i + 980]) > 1e-4 and (not o or i - o[-1] > gap * SR * .7): o.append(i); v.append(j)
    return np.array(o, int), np.array(v)
def attacks(x, sens=1.0, gap=.045):
    """seconds of every hit, found by spectral flux (glitch.onsets reads the peak envelope: quicker, better on bare drums)."""
    return _attacks(_in(x), sens, gap)[0] / SR

# =====================================================================================================================
# pitch
# =====================================================================================================================
def _praat(m, step, lo, hi):
    import parselmouth
    p = parselmouth.Sound(np.asarray(m, np.float64), SR).to_pitch_ac(time_step=step, pitch_floor=lo, pitch_ceiling=hi, voicing_threshold=.35); return p.xs(), p.selected_array["frequency"], p.selected_array["strength"]
def pitch_of(x, lo=50.0, hi=1200.0):
    """(midi, confidence 0..1): the median of the strongest voiced frames."""
    m = _in(x).mean(1).astype(np.float64)
    if len(m) < 220 or np.abs(m).max() < 1e-5: return 60.0, 0.0
    m = m / np.abs(m).max(); lo = max(lo, 2.2 * SR / len(m))
    if len(m) > .08 * SR:
        _, f, s = _praat(m, .005, lo, hi); k = f > 0
        if k.sum() < 3: return 60.0, float(k.mean() * .3)
        w = np.argsort(s * k)[-max(3, int(k.sum() * .6)):]; w = w[k[w]]; return float(K.midi(np.median(f[w]))), float(np.clip(np.mean(s[w]) * min(1, k.mean() * 2), 0, 1))
    N = 2 ** math.ceil(math.log2(2 * len(m))); h = np.hanning(len(m)); w = np.fft.irfft(np.abs(np.fft.rfft(h, N)) ** 2)[:len(m)]; r = np.fft.irfft(np.abs(np.fft.rfft(m * h, N)) ** 2)[:len(m)]
    r = r / (r[0] + 1e-12) / np.maximum(w / w[0], .15); a, b = int(SR / hi), min(int(SR / lo), len(r) - 2)
    if b <= a + 2: return 60.0, 0.0
    i = a + int(np.argmax(r[a:b] - .000115 * np.arange(b - a))); y0, y1, y2 = r[i - 1:i + 2]; d = np.clip(.5 * (y0 - y2) / (y0 - 2 * y1 + y2 - 1e-12), -1, 1); return float(K.midi(SR / (i + d))), float(np.clip(r[i], 0, 1))
def _track(x):
    """(seconds, midi with the gaps filled, voiced)"""
    t, f, _ = _praat(x.mean(1), .005, 60, 1100); v = f > 0
    if v.sum() < 2: return t, np.full(len(t), 60.0), v
    k = K.midi(np.maximum(f, 1)); return t, np.interp(t, t[v], sg.medfilt(k[v], 5) if v.sum() > 5 else k[v]), v
def _steady(x):
    """seconds of the steadiest pitched place (of the loudest one when nothing is pitched)."""
    n = len(x); h = n_(.0085)
    if n < .06 * SR: return 0.0
    t, k, v = _track(x) if n > .12 * SR else (np.zeros(1), np.zeros(1), np.zeros(1, bool))
    if v.sum() < 4: return int(np.argmax([_rms(x[i:i + 2 * h]) for i in range(0, n - 2 * h, h)])) * h / SR + .004
    e = np.array([_rms(x[max(0, n_(q - .0136)):n_(q + .0136)]) for q in t]); z = v * e / e.max() / (1 + 8 * sg.medfilt(np.abs(np.gradient(k)), 5)); return float(max(0, t[int(np.argmax(np.convolve(z, np.ones(9) / 9, "same")))] - .015))

# =====================================================================================================================
# time and pitch apart
# =====================================================================================================================
def _pv(x, tau, n, N=4096, H=512, marks=(), block=384):
    """phase vocoder over any time map tau(output samples) -> source samples. marks: output samples where phases start afresh from the source."""
    nf = (n + N) // H + 2; t = np.arange(nf) * H - N // 2 + H; c = tau(t.astype(float)); q = _zeros(x, N); reset = np.zeros(nf, bool); reset[0] = True; w = _win(N); out = np.zeros(((nf - 1) * H + N, 2), F32); s = np.zeros(len(out), F32); last = np.zeros((2, N // 2 + 1), C64)
    for m in marks: reset[min(max(0, math.ceil((m - t[0]) / H)), nf - 1)] = True
    for a in range(0, nf, block):
        k = slice(a, min(nf, a + block)); Y = _k_lock(_frames(q, c[k], N), _frames(q, np.round(c[k]) - H, N), reset[k], last); last = Y[-1].copy(); _k_ola(np.fft.irfft(Y, N, axis=2).astype(F32), w, H, a, out, s)
    o = N // 2 - t[0]; return out[o:o + n] / np.maximum(s[o:o + n], .1 * s.max())[:, None]
def hpss(x, size=2048, power=2.0):
    """(tonal, hits), adding back to x."""
    from scipy.ndimage import median_filter
    x = _in(x); n = len(x); H = size // 4; M = 9; L = 2048; q = _zeros(x, size); nf = (n + size) // H + 2; out = np.zeros((n + 2 * size + H, 2), F32); s = np.zeros(len(out), F32); w = _win(size)      # 19 frames = .2 s along time, 15 bins = 350 Hz along pitch
    for a in range(0, nf, L):
        i, j = max(0, a - M), min(nf, a + L + M); X = _frames(q, np.arange(i, j) * H - size // 2, size); m = np.abs(X).sum(1); h = median_filter(m, (2 * M + 1, 1)) ** power; p = median_filter(m, (1, 15)) ** power; X *= (h / (h + p + 1e-12))[:, None].astype(F32)
        _k_ola(np.fft.irfft(X[a - i:min(nf, a + L) - i], size, axis=2).astype(F32), w, H, a, out, s)
    y = out[size:size + n] / np.maximum(s[size:size + n], .1 * s.max())[:, None]; return y, x - y
def _apart(x):
    """hpss for a mix: finer in pitch under 600 Hz, or plucked basses end up among the hits and smear over their neighbours."""
    lo, hi = F.split(x, 600); (a, b), (c, d) = hpss(lo, 4096, 4.0), hpss(hi); return a + c, b + d
def _level(y, x, tau, w):
    """give a stretched layer the loudness curve of its source (overlapped noise frames lose up to 3 dB)."""
    a, b = _smooth((x.astype(np.float64) ** 2).sum(1), w), _smooth((y.astype(np.float64) ** 2).sum(1), w); g = np.arange(0, len(y) + 64, 64); t = np.interp(np.arange(len(y)), g, np.interp(tau(g.astype(float)), np.arange(len(a)), a)); e = 1e-8 + 1e-4 * a.max(); return y * np.clip(np.sqrt((t + e) / (b + e)), .6, 1.7)[:, None].astype(F32)
def _balance(y, x):
    """tone of the source back: apart and stretched, the two layers lose about 1 dB of what they shared. A smooth curve, 3 dB at most."""
    if min(len(x), len(y)) < 16384: return y
    f, a = sg.welch(x, SR, nperseg=4096, axis=0); b = sg.welch(y, SR, nperseg=4096, axis=0)[1]; a, b = a.sum(1), b.sum(1); c = np.geomspace(40, 20000, 28); z = 1e-7 * a.max() + 1e-20
    g = [10 * math.log10((a[k].sum() + z) / (b[k].sum() + z)) for k in ((f > q / 1.25) & (f < q * 1.25) for q in c)]; h = sg.firwin2(511, np.r_[0, c, SR / 2], db(np.clip(np.r_[g[0], g, g[-1]], -3, 3)), fs=SR); return sg.oaconvolve(y, h[:, None], "same", axes=0)
def warp(x, src, dst, mode="music", hold=.045, _hits=None):
    """see the module docstring. _hits: (samples, dB) of the attacks, given by decks.conform so that all stems of a song share one map."""
    x = _in(x); s = np.asarray(src, float) * SR; d = np.asarray(dst, float) * SR; L = len(x)
    if s[0] > 1: s = np.concatenate([[0], s]); d = np.concatenate([[max(0, d[0] - s[1])], d])
    if len(s) < 2 or (np.diff(d) <= 0).any() or (np.diff(s) < 0).any(): raise ValueError("warp: src and dst need two or more rising times")
    n = int(round(d[-1]))
    if np.abs((s - s[0]) - (d - d[0])).max() < .5 and abs(d[0] - s[0]) < .5: return np.array(K.fit(x, n / SR), F32)                 # nothing moves: hand back the original
    if mode == "tape":
        from scipy.interpolate import CubicSpline
        return _edge(_read(x, (CubicSpline(d, s) if len(s) > 2 else lambda q: np.interp(q, d, s))(np.arange(n, dtype=float))), 0, .002)
    if mode not in ("music", "drums", "voice", "smooth"): raise ValueError(f"warp: mode {mode!r}")
    through = lambda D, S: lambda t: np.interp(t, D, S) + np.minimum(t - D[0], 0) + np.maximum(t - D[-1], 0); tau = through(d, s); marks = []
    if mode != "smooth" and L > 2000:
        o, v = _attacks(x) if _hits is None else _hits; k = (o > s[0]) & (o < s[-1] - 220); o, v = o[k], v[k]; q = np.interp(o, s, d); S, D = [s[0]], [d[0]]; hd = hold * SR * (.7 if mode == "voice" else 1)
        for i in range(len(o)):                                             # around every attack the map runs at speed 1
            g1 = (o[i + 1] if i + 1 < len(o) else s[-1]) - o[i]; g2 = (q[i + 1] if i + 1 < len(o) else d[-1]) - q[i]; h = min(hd, .55 * g1, .55 * g2); pre = min(140, .5 * (o[i] - S[-1]), .5 * (q[i] - D[-1]))
            if pre < 1: continue
            S += [o[i] - pre, o[i] + h]; D += [q[i] - pre, q[i] + h]
            if v[i] > 9: marks.append(q[i])
        for a, b in zip(s[1:-1], d[1:-1]):                                  # and between them it still follows the tempo
            j = int(np.searchsorted(D, b))
            if 0 < j < len(D) and j % 2 == 1 and D[j - 1] + 480 < b < D[j] - 480 and S[j - 1] < a < S[j]: D.insert(j, b); S.insert(j, a); D.insert(j, b - 1e-3); S.insert(j, a - 1e-3)
        S.append(s[-1]); D.append(d[-1]); tau = through(np.array(D), np.array(S))
    if mode == "voice":
        N, H = 1152, 576; q = _zeros(x, 4096); c = np.round(tau(np.arange(-1, n // H + 2) * H + N / 2.0) - N // 2 + 4096); return _k_wsola(q, q.mean(1), np.clip(c, 0, len(q) - N - 1).astype(np.int64), n + H, N, H, n_(.0075))[H:H + n].astype(F32)
    if mode == "smooth": return _pv(x, tau, n).astype(F32)
    h, p = hpss(x) if mode == "drums" else _apart(x); c = np.round(tau(np.arange(-512, n + 512, 128) + 256.0)).astype(np.int64)
    return _balance(_level(_pv(h, tau, n, 2048 if mode == "drums" else 4096, 512, marks), h, tau, .09) + _level(_k_olamap(p, c, 512, 128, n + 512)[:n], p, tau, .016), x[max(0, int(s[0])):int(s[-1]) + 1]).astype(F32)
def _wash(x, dur, window, seed):
    N = int(2 ** round(math.log2(window * SR))); H = N // 4; n = n_(dur); nf = n // H + 5; r = np.random.default_rng(seed); q = _zeros(x, N); out = np.zeros(((nf - 1) * H + N, 2), F32); s = np.zeros(len(out), F32); c = np.linspace(0, len(x), nf)
    for a in range(0, nf, 256): X = np.abs(_frames(q, c[a:a + 256], N)); _k_ola(np.fft.irfft(X * np.exp(2j * PI * r.random((len(X), 1, X.shape[2]))), N, axis=2).astype(F32), _win(N), H, a, out, s)
    return _edge(_match(out[N // 2:N // 2 + n] / np.maximum(s[N // 2:N // 2 + n], .1 * s.max())[:, None], x, .8), .02, .03)
def stretch(x, factor, mode="music", window=.25, seed=0):
    x = _in(x); T = len(x) / SR; n = int(round(len(x) * factor)); return _wash(x, n / SR, window, seed) if mode == "wash" else _edge(K.fit(warp(x, [0, T], [0, n / SR], mode), n / SR), .0006, .003)
def _envelope(M, ms=1.13):
    """smooth spectral envelope of magnitudes (..., bins): cepstral, following the peaks. ms = finest detail kept."""
    L = np.log(M + 1e-7); A = L; q = max(4, n_(ms / 1000))
    for _ in range(4): c = np.fft.irfft(A, axis=-1); c[..., q:-q] = 0; E = np.fft.rfft(c, axis=-1).real; A = np.maximum(L, E)
    return np.exp(E)
def _formants(x, z):
    """slide the spectral envelope down by the factor z, the partials stay: played z times faster, the vowel is back where it was."""
    f, c = pitch_of(x); ms = float(np.clip(430 / hz(f), 1.0, 3.5)) if c > .4 else 1.13; N, H = 2048, 512; k = np.arange(N // 2 + 1); i = np.clip(k * z, 0, N // 2); a = i.astype(int); b = np.minimum(a + 1, N // 2); w = i - a; roof = 1 / (1 + np.exp((k * SR / N - 16000 / max(z, 1)) / 700))
    def fn(X): e = _envelope(np.abs(X[0]), ms); return X[0] * (np.clip((e[..., a] * (1 - w) + e[..., b] * w) / e, .02, 30) * roof)
    return _match(_spectral([x], N, H, fn, 512), x)
def pitch_shift(x, semis, mode="music", formant=False):
    x = _in(x)
    if abs(semis) < 1e-6: return np.array(x)
    r = 2 ** (semis / 12); L = len(x); m = math.ceil(L / r); y = _read(_in(_formants(x, r)) if formant else x, np.arange(m) * r).astype(F32); return _edge(K.fit(warp(y, [0, m / SR], [0, L / SR], mode), L / SR), .0006, .003)

# =====================================================================================================================
# a recording as an instrument
# =====================================================================================================================
def _adsr(n, env):
    a, d, r = (max(1, n_(env[i])) for i in (0, 1, 3)); s = env[2]; t = np.arange(n); e = np.sin(np.minimum(t / a, 1) * PI / 2) ** 2; b = t > a; e[b] = s + (1 - s) * np.exp(-(t[b] - a) * 3.0 / d); k = min(r, n); e[n - k:] *= np.cos(np.linspace(0, PI / 2, k)) ** 2; return e[:, None]
def _line(m, n, frm=None, glide=.05, vib=0.0, rate=5.5):
    """a note or a pitch PATH -> midi per sample."""
    k = F.curve([(q[0], K.p(q[1])) + tuple(q[2:]) for q in m], n) if isinstance(m, (list, tuple)) else F.curve([(0, K.p(frm), "smooth"), (max(glide, .002), K.p(m))], n) if frm is not None else np.full(n, K.p(m)); k = np.asarray(k, float); t = np.arange(n) / SR
    return k + vib * np.sin(2 * PI * rate * t) * np.clip(t / .25 - .4, 0, 1) if vib else k
def _scan(scan, n, back=False):
    """0..1 through the captured frames."""
    u = np.arange(n) / max(n, 1); return np.clip(F.curve(scan, n), 0, 1).astype(float) if not np.isscalar(scan) else (u * scan if scan >= 0 else 1 - np.abs(1 - (u * -scan * 2) % 2))
class Osc:
    """an oscillator made of a few milliseconds of anything. Tables are band-limited for every note, phase-aligned, and drift through `span` seconds of the source."""
    M = 4096
    def __init__(s, x, at=None, frames=8, span=.12, cycles=1, ms=None):
        x = _in(x); L = len(x); m = x.mean(1).astype(np.float64); at = _steady(x) if at is None else at; c = n_(at); s.midi, s.conf = pitch_of(x[max(0, c - n_(.0295)):c + n_(.0295)]); s.pitched = s.conf > .45 and ms is None; P0 = SR / float(hz(s.midi)) if s.pitched else (ms or 6.0) * SR / 1000; s.at, s.cycles, M = at, cycles, s.M; T = []
        z2 = np.repeat(m[:, None], 2, 1)
        for i in range(frames):
            q = c + i * span * SR / max(frames - 1, 1); P = P0
            if s.pitched and i:                                             # follow the pitch of this very cycle
                a = int(q); w = int(2 * P0); lags = range(int(P0 * .92), int(P0 * 1.08) + 2); r = [float(np.dot(m[a:a + w], m[a + d:a + d + w])) / math.sqrt(float((m[a + d:a + d + w] ** 2).sum()) + 1e-9) if a + d + w < L else -1.0 for d in lags]
                if max(r) > 0: P = float(lags[int(np.argmax(r))])
            W = P * cycles; q = min(q, L - W * 1.3 - 2) if L > W * 1.3 + 2 else 0; z = _read(z2, q + np.arange(int(M * 1.25)) * W / M)[:, 0]; f = np.linspace(0, 1, M // 4); z[:M // 4] = z[:M // 4] * f + z[M:M + M // 4] * (1 - f); C = np.fft.rfft(z[:M]) / M; C[0] = 0; C[int(W / 2) + 1:] = 0
            if T: h = np.fft.irfft(C * np.conj(T[-1]), M); C = C * np.exp(2j * PI * np.arange(len(C)) * int(np.argmax(h)) / M)
            T.append(C / (math.sqrt(float((np.abs(C) ** 2).sum()) * 2) + 1e-9))
        s.C = np.array(T); s.tables = {}
    def _table(s, fmax):
        f = fmax / s.cycles; H = max(1, min(int(2 ** (math.ceil(math.log2(max(1, 19000 / f)) * 4) / 4)), int(21500 / f), s.M // 2 - 1))
        if H not in s.tables: D = np.zeros((len(s.C), 8193), complex); D[:, :H + 1] = s.C[:, :H + 1] * np.clip((H + 1 - np.arange(H + 1)) / max(1, H * .12), 0, 1); s.tables[H] = (np.fft.irfft(D, 16384, axis=1) * 16384).astype(F32)
        return s.tables[H]
    def play(s, m, dur, env=(.004, .25, .8, .03), scan=1.0, vib=0.0, vibrate=5.5, frm=None, glide=.05, unison=1, detune=12.0, width=.7, gain=0.0, seed=0):
        n = n_(dur); f = hz(_line(m, n, frm, glide, vib, vibrate)); fr = _scan(scan, n) * (len(s.C) - 1); tab = s._table(f.max() * (2 ** (detune / 1200) if unison > 1 else 1)); y = np.zeros((n, 2)); r = np.random.default_rng(seed)
        for u in range(unison): d = u / (unison - 1) * 2 - 1 if unison > 1 else 0.0; a, b = _pan(d * width); v = _k_wt(tab, np.cumsum(f * 2 ** (d * detune / 1200)) / SR / s.cycles + (r.random() if u else 0.0), fr) / math.sqrt(unison); y[:, 0] += v * a; y[:, 1] += v * b
        return (y * _adsr(n, env) * min(.22, .8 / (np.abs(y).max() + 1e-9)) * db(gain)).astype(F32)
def oscillator_from(x, m, dur, at=None, frames=8, span=.12, cycles=1, ms=None, **k): return Osc(x, at, frames, span, cycles, ms).play(m, dur, **k)
class Grain:
    """the other way to play a fragment: one windowed cycle of the source per cycle of the note, so the vowel stays put while the note moves."""
    def __init__(s, x, at=None, span=.2, ms=None):
        s.x = x = _in(x); L = len(x); at = _steady(x) if at is None else at; c = n_(at); s.midi, conf = pitch_of(x[max(0, c - n_(.034)):c + n_(.034)]); s.pitched = conf > .45 and ms is None; s.P = P = SR / float(hz(s.midi)) if s.pitched else (ms or 8.0) * SR / 1000; m = x.mean(1).astype(np.float64)
        i = c + int(np.argmax(m[c:c + int(P)])) if c + P < L else c; ep = [i]
        while ep[-1] < c + span * SR and ep[-1] + 3 * P < L:                # pitch marks, one per cycle
            a = ep[-1]
            if not s.pitched: ep.append(int(a + P * .5)); continue
            o = -int(P * .5) if a >= P * .5 else 0; w = 2 * int(P * .5); u = m[a + o:a + o + w]; R = range(int(P * .85), int(P * 1.15) + 1); v = [float(np.dot(u, m[a + d + o:a + d + o + w])) / math.sqrt(float((m[a + d + o:a + d + o + w] ** 2).sum()) + 1e-9) for d in R]; ep.append(a + R[int(np.argmax(v))])
        s.ep = np.array(ep, float)
    def play(s, m, dur, env=(.004, .3, .85, .03), scan=1.0, size=2.0, formant=0.0, frm=None, glide=.05, vib=0.0, vibrate=5.5, gain=0.0, width=0.0):
        n = n_(dur); ph = np.cumsum(hz(_line(m, n, frm, glide, vib, vibrate))) / SR; T = np.interp(np.arange(0, int(ph[-1]) + 1), ph, np.arange(n)); q = 2 ** (formant / 12); L = s.P * size / q
        e = s.ep[np.clip(np.round(np.interp(T, np.arange(n), _scan(scan, n)) * (len(s.ep) - 1)).astype(int), 0, len(s.ep) - 1)]; a, b = _pan(np.where(np.arange(len(T)) % 2, 1, -1) * width); per = np.gradient(T) if len(T) > 1 else np.array([L]); g = np.sqrt(np.minimum(1, per / (L * .5))); one = np.ones(len(T))
        y = np.zeros((n, 2), F32); _k_grains(s.x, y, np.stack([T - L / 2, L * one, e - L / 2 * q, q * one, a * g, b * g, L / 2 * one, L / 2 * one], 1), _TAB, _W, _OS); y = sg.sosfilt(_HP, y, axis=0); y = y * min(.16 / _rms(y), .8 / (np.abs(y).max() + 1e-9)) * db(gain); return (y * _adsr(n, env)).astype(F32)
def grain_note(x, m, dur, at=None, span=.2, ms=None, **k): return Grain(x, at, span, ms).play(m, dur, **k)
def resonate(x, m, decay=.35, bright=.6, mix=1.0, partials=40, seed=0):
    x = _in(x); t = np.arange(n_(decay * 1.6)) / SR; h = np.zeros(len(t)); r = np.random.default_rng(seed)
    for q in (m if isinstance(m, (list, tuple)) else [m]):
        f = float(hz(K.p(q)))
        for p in range(1, partials + 1):
            if f * p < 15000: h += p ** (-1.6 * (1 - bright)) * np.cos(2 * PI * f * p * t + (r.uniform(-.6, .6) if p > 1 else 0)) * np.exp(-t * 4.6 / decay * (1 + (p - 1) * .12 * (1.4 - bright)))
    y = _match(sg.fftconvolve(x, (h * (1 - np.exp(-t / .0008)))[:, None], axes=0), x) * F32(mix); y[:len(x)] += x * F32(1 - mix); return _edge(y, .001, .02)
def tune(x, m, mode="auto", formant=False, flat=1.0, keep_time=True):
    x = _in(x); m = K.p(m); n = len(x); k, c = pitch_of(x)
    if mode == "auto": mode = ("flat" if n > .1 * SR else "tape") if c > .5 else "ring"
    if mode == "ring": return resonate(x, m)
    if mode == "shift": return pitch_shift(x, m - k, formant=formant)
    if formant: x = _in(_formants(x, 2 ** ((m - k) / 12)))
    if mode == "tape": r = 2 ** ((m - k) / 12); return _edge(_read(x, np.arange(int(n / r)) * r), .001, .003)
    if mode != "flat": raise ValueError(f"tune: mode {mode!r}")
    t, q, _ = _track(x); r = 2 ** ((m + (q - k) * (1 - flat) - q) / 12); r = np.interp(np.arange(n), t * SR, sg.savgol_filter(r, 7, 2) if len(r) > 7 else r); T = np.cumsum(1 / r); y = _read(x, np.interp(np.arange(int(T[-1])), T, np.arange(n))).astype(F32)       # tape speed drawn against its own pitch: no artefacts
    if not keep_time: return _edge(y, .001, .003)
    s = np.linspace(0, n - 1, max(3, int(n / SR / .05))); return _edge(K.fit(warp(y, T[s.astype(int)] / SR, s / SR), n / SR), .001, .003)
def resynth_melody(notes, length_s, fragments, mode="flat", pick="cycle", gate=1.0, glide=0.0, sustain=True, env=None, gain=0.0, seed=0, **k):
    fr = [_in(f) for f in (fragments if isinstance(fragments, (list, tuple)) else [fragments])]; r = np.random.default_rng(seed); n = n_(length_s); y = np.zeros((n, 2), F32); own = [pitch_of(f) for f in fr]; made = {}; last = None; born = {q: k.pop(q) for q in ("at", "frames", "span", "cycles", "ms") if q in k}
    if mode not in ("tape", "flat", "formant", "osc", "grain"): raise ValueError(f"resynth_melody: mode {mode!r}")
    for i, a in enumerate(notes):
        j = {"cycle": i % len(fr), "random": int(r.integers(len(fr))), "nearest": int(np.argmin([abs(q[0] - a.p) + 40 * (q[1] < .5) for q in own]))}[pick] if isinstance(pick, str) else pick[i % len(pick)]; D = a.d * gate; pre = 0
        if mode in ("osc", "grain"):
            if j not in made: made[j] = (Osc if mode == "osc" else Grain)(fr[j], **born)
            z = made[j].play(a.p, D + .02, **{"env": env or (.004, .25, .8, .03), **({"frm": last, "glide": glide} if glide and last is not None else {}), **k})
        else:
            if (j, a.p) not in made: made[j, a.p] = tune(fr[j], a.p, ("tape" if own[j][1] > .5 else "ring") if mode == "tape" else "auto", mode == "formant")
            z = made[j, a.p]; o = _attacks(z)[0]; o = int(o[0]) if len(o) and o[0] < .12 * SR else 0; pre = min(o, 65); z = z[o - pre:]            # its attack lands on the note
            if len(z) < n_(D) + pre and sustain and len(z) > .14 * SR: L = len(z) / SR; q = float(np.clip(_steady(z) + .03, .25 * L, .7 * L)); z = _freeze(z, q, D - q + .06, size=2048)
            z = _edge(z[:n_(D) + pre], *(env or (.002, .02))[:2])
        last = a.p; b = n_(a.t) - pre; c = max(0, -b); b = max(b, 0); q = min(len(z) - c, n - b)
        if q > 0: y[b:b + q] += z[c:c + q] * F32(a.v / .8 * db(gain))
    return y
def microloop(x, dur, start=.12, to="A4", src=None, ramp=.7, back=False, pitch=0.0):
    x = _in(x); o = _attacks(x)[0] if src is None else []; s = n_(src) if src is not None else int(o[0]) if len(o) else 0; T = dur * SR; P0, P1 = start * SR, SR / float(hz(K.p(to))) if isinstance(to, str) else to * SR
    e = np.concatenate([[0], np.cumsum((x.astype(np.float64) ** 2).mean(1))]); rms = lambda P: math.sqrt((e[min(len(x), s + int(max(P, 440)))] - e[s]) / max(P, 440) + 1e-12); ref = rms(P0); seg = []; t = 0.0; turn = T / 2 if back else T * 2
    while t < T:
        u = min((t if t < turn else max(0.0, T - t)) / (T * ramp * (.5 if back else 1)), 1.0); P = P0 * (P1 / P0) ** u; g = db(np.clip(20 * math.log10(ref / rms(P)) * .7, -14, 9)); seg.append((t, P, s, 2 ** (pitch * min(t / T, 1) / 12), g, 0.0, .3 * P if P < .06 * SR else .003 * SR)); t += P
    return _edge(_splice(x, seg, n_(dur)), .001, .006)

# =====================================================================================================================
# one sound into another
# =====================================================================================================================
def morph(a, b, amount=None, mode="glide", size=4096):
    a, b = _in(a), _in(b); n = min(len(a), len(b)); a, b = a[:n], b[:n]; H = size // 4; amount = [(0, 0.0), (n / SR, 1.0)] if amount is None else amount; full = np.clip(F.curve(amount, n), 0, 1)
    if mode not in ("glide", "blend", "vocode"): raise ValueError(f"morph: mode {mode!r}")
    nf = n // H + 4; c = np.arange(nf) * H; g = full[np.clip(c, 0, n - 1)].astype(np.float64); qa, qb = _zeros(a, size), _zeros(b, size); A, B = _frames(qa, c, size), _frames(qb, c, size)
    if mode == "glide":
        w0 = 2 * PI * np.arange(size // 2 + 1) / size; inst = lambda X, q: w0 + (np.mod(np.angle((_frames(q, c + 32, size) * np.conj(X)).sum(1)) - w0 * 32 + PI, 2 * PI) - PI) / 32; Y = _k_transport(A, B, inst(A, qa), inst(B, qb), g, float(H))
    else:
        MA, MB = np.abs(A) + 1e-7, np.abs(B) + 1e-7; ea, eb = _envelope(MA, .9), _envelope(MB, .9); G = g[:, None, None]
        Y = A * np.clip((eb / ea) ** G, 0, 60) if mode == "vocode" else np.clip(MB / eb, 0, 4) ** G * np.clip(MA / ea, 0, 4) ** (1 - G) * ea ** (1 - G) * eb ** G * np.exp(1j * np.where(G > .5, np.angle(B), np.angle(A)))
    out = np.zeros(((nf - 1) * H + size, 2), F32); s = np.zeros(len(out), F32); _k_ola(np.fft.irfft(Y, size, axis=2).astype(F32), _win(size), H, 0, out, s); y = out[size // 2:size // 2 + n] / np.maximum(s[size // 2:size // 2 + n], .1 * s.max())[:, None]
    e = lambda z: np.sqrt(_smooth((z.astype(np.float64) ** 2).mean(1), .1) + 1e-12); return _tame(_edge(y * np.clip((e(a) * (1 - full) + e(b) * full) / (e(y) + 1e-5), 0, 6)[:, None], .002, .005), 1.12 * max(np.abs(a).max(), np.abs(b).max(), 1e-6))
def scrub(x, path, shape="hand"):
    p = np.array([q[:2] for q in path], float); t = np.arange(n_(p[-1, 0])) / SR; i = np.clip(np.searchsorted(p[:, 0], t, "right") - 1, 0, len(p) - 2); u = np.clip((t - p[i, 0]) / np.maximum(p[i + 1, 0] - p[i, 0], 1e-9), 0, 1)
    if shape == "hand": u = u ** 3 * (10 - 15 * u + 6 * u * u)
    pos = (p[i, 1] + (p[i + 1, 1] - p[i, 1]) * u) * SR; v = np.minimum(np.abs(np.gradient(pos)), 1); w = np.clip(v / .06, 0, 1); v = np.sqrt(v) * w * w * (3 - 2 * w); return _edge(sg.sosfilt(_HP, _read(_in(x), pos) * v[:, None], axis=0), .002, .004)
def packet_loss(x, loss=.25, ms=20.0, conceal="robot", burst=.5, codec=None, seed=0):
    x = _in(x); n = len(x); r = np.random.default_rng(seed); P = ms * SR / 1000; m = math.ceil(n / P); bad = np.zeros(m, bool); stay = .35 + .55 * burst; go = loss * (1 - stay) / max(1 - loss, .05); s = False; seg = []; k = 0; lag = 0.0
    if conceal not in ("robot", "repeat", "silence", "rush"): raise ValueError(f"packet_loss: conceal {conceal!r}")
    for q in range(1, m): s = r.random() < (stay if s else go); bad[q] = s
    while k < m:
        j = k
        while j < m and bad[j] == bad[k]: j += 1
        a, b = k * P, min(j * P, n); xf = .0015 * SR
        if not bad[k]:
            if lag > 0: c = min(b - a, lag * 1.6); seg.append((a, c, a - lag, 1 + lag / c, 1.0, 0.0, xf)); a += c; lag = 0.0
            seg.append((a, b - a, a, 1.0, 1.0, 0.0, xf))
        elif conceal == "repeat": seg += [(a + i * P, min(P, b - a - i * P), a - P, 1.0, db(-3.0 * i), 0.0, xf) for i in range(min(7, math.ceil((b - a) / P)))]
        elif conceal == "robot":                                            # what a phone does: the last pitch period, again and again, dying in .3 s
            f, c = pitch_of(x[max(0, int(a - .04 * SR)):int(a)]); Q = SR / float(hz(f)) if c > .5 else .006 * SR; seg += [(a + i * Q, min(Q, b - a - i * Q), a - Q, 1.0, db(-10 * i * Q / (.32 * SR)), 0.0, .2 * Q) for i in range(math.ceil(min(b - a, .32 * SR) / Q))]
        elif conceal == "rush": lag = min(b - a, .12 * SR)
        k = j
    y = _splice(x, seg, n, .002) if bad.any() else np.array(x); return F.eq(y, ("lp", codec, 36)) if codec else y

# =====================================================================================================================
# check
# =====================================================================================================================
def _fpk(x, lo, hi, a=.3, b=1.3):
    """strongest frequency in lo..hi between seconds a and b."""
    z = np.asarray(x, float).mean(1)[n_(a):n_(b)]; S = np.abs(np.fft.rfft(z * np.hanning(len(z)), 1 << 19)); f = np.fft.rfftfreq(1 << 19, 1 / SR); k = (f > lo) & (f < hi); return float(f[k][S[k].argmax()])
def _cents(x, note, a=.3, b=1.3, tone=80): f = float(hz(K.p(note))); return 1200 * math.log2(_fpk(x, f * 2 ** (-tone / 1200), f * 2 ** (tone / 1200), a, b) / f)
def _good(x, n=None, peak=1.0):
    ok = isinstance(x, np.ndarray) and x.dtype == F32 and x.ndim == 2 and x.shape[1] == 2 and np.isfinite(x).all() and 1e-3 < np.abs(x).max() <= peak and (n is None or abs(len(x) - n) <= 1); assert ok, (getattr(x, "dtype", None), np.shape(x), n, float(np.abs(x).max(initial=0)) if np.size(x) else None); return x
def _band_db(x, lo, hi): S = np.abs(np.fft.rfft(np.asarray(x, float).mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return 10 * math.log10(S[(f >= lo) & (f < hi)].sum() / (S.sum() + 1e-30) + 1e-30)
def _selftest():
    import time
    from . import drums as D, synth as S
    t0 = time.time(); say = lambda *a: print(f"[{time.time() - t0:5.1f}s]", *a, flush=True); miss = [q for q in __all__ if q not in __doc__]; assert not miss, miss
    half = lambda x: (_in(x) / np.abs(x).max() * .5).astype(F32); T = np.arange(4 * SR) / SR; same = lambda f: np.array_equal(f(), f())
    sine = lambda m, s=2.0: to_stereo((.4 * np.sin(2 * PI * float(hz(m)) * T[:n_(s)])).astype(F32)); g = K.Grid(120); ev = D.groove(g, {"kick": "X...x...", "snare": "....X..."}, bars=2); drum = half(D.render(ev, 4, "chip"))[:4 * SR]
    lead = half(K.fade(F.eq(_in(S.osc("saw", float(hz(57)), 2 * SR)), ("lp", 5000, 12)), .003, .05)); chord = half(S.pad([Note(0, 3.5, q, .7) for q in (57, 60, 64)], 4)); clap = half(D.kit("chip").hit("snare", .9)); hit = np.array(sorted({e[0] for e in ev}))
    r = np.random.default_rng(1)

    # 1. time and pitch
    a, b = hpss(drum * .6 + sine(69, 4.0)); mix = drum * .6 + sine(69, 4.0); assert np.abs(a + b - mix).max() < 1e-6
    s = sine(69, 4.0); keep = 20 * math.log10(_rms(hpss(s)[0]) / _rms(s)); click = np.zeros((4 * SR, 2), F32); click[np.arange(1, 8) * SR // 2] = .5; ck = 20 * math.log10(_rms(hpss(click)[1]) / _rms(click)); assert keep > -.5 and ck > -.5; say(f"hpss: sums back; a sine stays {keep:.2f} dB in tonal, clicks {ck:.2f} dB in hits")
    err = lambda y, want, f=onsets: 1000 * max(np.abs(np.asarray(f(y))[:, None] - np.asarray(want)[None]).min(0).max(), np.abs(np.asarray(f(y))[:, None] - np.asarray(want)[None]).min(1).max()); e0 = err(drum, hit, attacks); assert e0 < 3, e0
    for mode in ("music", "drums", "tape"): y = _good(stretch(drum, 1.25, mode) if mode != "tape" else warp(drum, [0, 4], [0, 5], "tape"), 5 * SR); e = err(y, hit * 1.25); assert e < 4, (mode, e); say(f"stretch 1.25 {mode}: every hit within {e:.2f} ms (source itself {e0:.2f})")
    for mode in ("music", "smooth", "voice"): y = _good(stretch(lead, 1.4, mode), 2.8 * SR); c = _cents(y, 57, .4, 1.8); assert abs(c) < 6, (mode, c); say(f"stretch 1.4 {mode}: pitch moved {c:+.1f} cents")
    y = _good(stretch(lead, 20, "wash"), 40 * SR); c = _cents(y, 57, 5, 9); assert abs(c) < 15; say(f"wash x20: {len(y) / SR:.0f} s long, {c:+.1f} cents"); assert same(lambda: stretch(clap, 8, "wash", seed=3))
    src = np.array([0, 1, 2, 3, 4.0]); dst = np.array([0, 1.3, 2.1, 3.5, 4.4]); y = _good(warp(drum, src, dst, "drums"), 4.4 * SR); e = err(y, np.interp(hit, src, dst)); assert e < 4, e; say(f"warp along a crooked map: worst hit {e:.2f} ms off")
    for q in (-5, 3, 7): y = _good(pitch_shift(lead, q), len(lead)); c = _cents(y, 57 + q); assert abs(c) < 6, c
    buzz = half(F.eq(_in(S.osc("saw", float(hz(45)), 2 * SR)), ("pk", 800, 22, 3), ("lp", 3000, 12))); f0 = [_peakband(z) for z in (buzz, pitch_shift(buzz, 7), pitch_shift(buzz, 7, formant=True))]; assert abs(f0[2] / f0[0] - 1) < .16 < f0[1] / f0[0] - 1, f0; assert abs(_cents(pitch_shift(buzz, 7, formant=True), 52)) < 8; say(f"pitch_shift: in tune; vowel peak at {f0[0]:.0f} Hz goes to {f0[1]:.0f}, with formant=True {f0[2]:.0f}")
    c = [100 * (pitch_of(z)[0] - 57) for z in (lead, lead[n_(.5):n_(.55)], lead[n_(.5):n_(.52)])]; assert max(map(abs, c)) < 15, c; assert pitch_of(r.normal(0, .1, SR))[1] < .35; say(f"pitch_of 2 s, 50 ms, 20 ms: {', '.join(f'{q:+.1f}' for q in c)} cents; noise is not a pitch")
    # 2. instruments
    glide = half(S.osc("saw", hz(np.interp(T[:2 * SR], [0, 2], [55.6, 58.1])), None)); spread = lambda z: float(np.ptp(np.percentile(_track(z)[1][20:-20], [5, 95]))) * 100
    for kw in ({}, {"formant": True}, {"mode": "shift"}, {"keep_time": False}): y = _good(tune(lead, "E4", **kw), len(lead) if kw != {"keep_time": False} else None); c = _cents(y, 64); assert abs(c) < 8, (kw, c)
    y = _good(tune(glide, "C4"), len(glide)); assert abs(_cents(y, 60)) < 10 and spread(y) < 25 < 150 < spread(glide); y2 = tune(glide, "C4", flat=0); assert spread(y2) > 150; say(f"tune: E4 within {abs(c):.1f} cents; a glide of {spread(glide):.0f} cents becomes a note that wanders {spread(y):.0f}")
    y = tune(clap, "D4"); assert abs(_cents(y, 62, 0, .4, 60)) < 12; assert len(tune(lead, 69, "tape")) < .6 * len(lead)
    o = Osc(lead); w = {}; gr = Grain(lead)
    for nm, f in (("Osc", o.play), ("Grain", gr.play)):
        w[nm] = [_cents(_good(f(q, 1.5), 1.5 * SR), q) for q in ("A1", "G3", "E5")]; assert max(map(abs, w[nm])) < 8, w
    z = o.play("C7", 1.0); assert _band_db(z, 0, float(hz(96)) * .9) < -45; say("Osc, Grain cents at A1 G3 E5:", {q: [round(c, 1) for c in v] for q, v in w.items()}, f"; Osc on C7: aliasing {_band_db(z, 0, float(hz(96)) * .9):.0f} dB")
    gb = Grain(buzz); pk = [_peakband(gb.play(q, 1.5, scan=0)) for q in ("G2", "E3")]; assert max(pk) / min(pk) < 1.3; say(f"Grain: the vowel peak stays, {pk[0]:.0f} and {pk[1]:.0f} Hz on G2 and E3")
    for y in (oscillator_from(lead, [(0, "E4"), (.3, "G4", "smooth"), (.6, "G4")], 1.2, unison=5, scan=[(0, 0), (1, 1)], vib=.2), o.play("G4", .5, frm="C4"), grain_note(lead, "F1", .4, scan=-1, width=.5), oscillator_from(clap, "A3", 1, ms=5), grain_note(clap, "A3", 1), Osc(lead, cycles=3).play("A2", .5)): _good(y)
    assert same(lambda: o.play("G4", .5, unison=5, seed=2))
    y = _good(resonate(clap, ["D3", "A3"], decay=.8)); v = [_cents(y, q, .05, .9, 60) for q in ("D3", "A3")]; tone = _band_db(y, 140, 156) - _band_db(clap, 140, 156); assert max(map(abs, v)) < 8 and tone > 5 and len(y) > len(clap); say(f"resonate: D3 and A3 ring within {max(map(abs, v)):.1f} cents, {tone:.0f} dB above the bare hit")
    ns = g.seq([(0, 1, "G4"), (1, .5, "E4"), (2, 2, "A4", .6)])
    for mode in ("tape", "flat", "formant", "osc", "grain"):
        y = _good(resynth_melody(ns, 3, [lead[:n_(.7)], lead[n_(.3):n_(1.2)]], mode), 3 * SR); c = [_cents(y, q.p, q.t + .05, q.t + q.d * .9) for q in ns]; assert max(map(abs, c)) < (12 if mode != "tape" else 25), (mode, c); gap = _rms(y[n_(.78):n_(.98)]) / _rms(y[n_(.1):n_(.4)]); assert gap < .05 and np.abs(y[n_(2.1):]).max() < 1e-4, (mode, gap); say(f"resynth_melody {mode}: worst note {max(map(abs, c)):.1f} cents, rests are silent")
    y = _good(microloop(lead, 2.0, .12, "A4"), 2 * SR); c = _cents(y, 69, 1.5, 1.95); y2 = _good(microloop(drum, 2.0, .01, .2), 2 * SR); lag = _period(y2[n_(1.45):], .1, .3); assert abs(c) < 6 and abs(lag - .2) < .004, (c, lag); _good(microloop(drum, 2.0, .12, "E3", back=True, pitch=5)); say(f"microloop: lands on A4 within {c:+.1f} cents; the other way it ends as a {lag * 1000:.0f} ms pulse (200 asked)")
    # 3. transformations
    a, b = sine(57, 3.0), sine(69, 3.0); y = _good(morph(a, b, .5), 3 * SR); mid = _fpk(y, 100, 1000, .5, 2.5); y0, y1 = morph(a, b, 0.0), morph(a, b, 1.0); assert np.abs(y0 - a)[SR // 2:-SR // 2].max() < .01 and abs(1200 * math.log2(_fpk(y1, 100, 1000) / float(hz(69)))) < 8 and 1.2 < mid / float(hz(57)) < 1.8, mid; bl = morph(a, b, .5, "blend"); say(f"morph glide {_fpk(a, 100, 1000):.0f} -> {_fpk(b, 100, 1000):.0f} Hz: halfway it is at {mid:.0f} Hz")
    y = _good(morph(lead, chord)); q = [_corr_spec(y[i:j], z[i:j]) for i, j in ((0, SR // 2), (3 * SR // 2, 2 * SR)) for z in (lead, chord[:len(lead)])]; assert q[0] > q[1] and q[3] > q[2], q; y = _good(morph(chord[:2 * SR], buzz, 1.0, "vocode")); assert _peakband(y) / f0[0] < 1.3 and abs(_cents(y, 57, tone=40)) < 10; _good(bl); say(f"morph lead -> chord: likeness to each at the start {q[0]:.2f}/{q[1]:.2f}, at the end {q[2]:.2f}/{q[3]:.2f}; vocode keeps the notes")
    y = _good(scrub(lead, [(0, .2), (1, 1.2)], "lin"), SR); c = _cents(y, 57, .1, .9); y2 = _good(scrub(lead, [(0, .2), (.5, 1.2), (1.0, .2)])); st = _rms(y2[n_(.495):n_(.505)]) / _rms(y2[n_(.2):n_(.3)]); assert abs(c) < 4 and st < .16; say(f"scrub at speed 1: {c:+.1f} cents; at the turning point the level is {20 * math.log10(st):.0f} dB")
    for m in ("robot", "repeat", "silence", "rush"): y = _good(packet_loss(lead, .3, 20, m, seed=4), len(lead)); lost = float(np.mean(np.abs(y - lead).max(1) > 1e-4)); assert .1 < lost < .8, (m, lost); assert same(lambda: packet_loss(lead, .3, 20, m, seed=4))
    q = np.mean([packet_loss(np.ones(20 * SR, F32) * .5, .3, 20, "silence", seed=i)[:, 0] < .01 for i in range(4)]); y = packet_loss(lead, .3, 20, "robot", seed=4); assert abs(q - .3) < .08, q; assert abs(_cents(y, 57)) < 8 and np.array_equal(packet_loss(lead, 0.0), lead); z = packet_loss(drum, .2, codec=3400); assert _band_db(z, 6000, 20000) < _band_db(drum, 6000, 20000) - 20; say(f"packet_loss: asked 30 %, lost {100 * q:.0f} %; robot keeps the pitch ({_cents(y, 57):+.1f} cents); loss=0 is bit exact")
    say("MORPH OK")
def _peakband(x):
    """centre of the strongest resonance, 1/3-octave smoothed."""
    S = np.abs(np.fft.rfft(np.asarray(x, float).mean(1) * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); c = np.geomspace(350, 3000, 120); return float(c[np.argmax([S[(f > q / 1.13) & (f < q * 1.13)].sum() / q ** .5 for q in c])])
def _period(x, lo, hi): z = np.abs(np.asarray(x, float).mean(1)); z = z - z.mean(); r = np.fft.irfft(np.abs(np.fft.rfft(z, 1 << 18)) ** 2); a, b = n_(lo), n_(hi); return (a + int(np.argmax(r[a:b]))) / SR
def _corr_spec(a, b): A, B = (np.convolve(np.abs(np.fft.rfft(np.asarray(z, float).mean(1) * np.hanning(len(z)))), np.ones(9), "same") for z in (a, b)); return float((A * B).sum() / math.sqrt((A * A).sum() * (B * B).sum() + 1e-30))
if __name__ == "__main__": _selftest()
