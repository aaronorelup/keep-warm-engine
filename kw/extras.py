"""kw.extras: effects that had no other home. Audio in: mono or (n,2) at 48 kHz, out: (n + tail, 2) float32.   from kw import extras as E

shimmer(x, wet=.35, dry=1, semis=12, amount=.62, kind="hall", decay=1.6, lp=9000, tail=6, seed=0)
    a reverb whose tail climbs: what comes out goes up by `semis` and in again, three times. Pads, held guitar notes, the end of a song become a sky.
    amount = how much of each round survives. semis 12 is the classic, 7 stacks fifths, -12 opens a floor. Feed it single notes or open chords: thirds pile up into mud.
    kind and decay as in fx.reverb. For a long reverb that stays on its notes: space.halo.
Check:  python -m kw.extras"""
from __future__ import annotations
import sys
import numpy as np
from .core import SR, n_
F32 = np.float32
def shimmer(x, wet=.35, dry=1.0, semis=12.0, amount=.62, kind="hall", decay=1.6, lp=9000.0, tail=6.0, seed=0):
    """see the module docstring"""
    from pedalboard import PitchShift
    from . import fx as F
    x = np.asarray(x, F32); x = np.stack([x, x], 1) if x.ndim == 1 else x; g = np.pad(x, ((0, n_(tail)), (0, 0))); N = len(g); out = np.zeros((N, 2), F32); s = g; a = 1.0
    for k in range(4):
        v = F.reverb(s, kind, 1.0, 0.0, decay=decay, lp=lp / (1 + .25 * k), hp=60, tail=0, seed=seed + k)[:N]; out += v * F32(a); a *= amount
        if k < 3: s = PitchShift(semitones=float(semis))(np.ascontiguousarray(v.T), SR).T[:N]; s = np.pad(s, ((0, N - len(s)), (0, 0)))
    r = lambda z: float(np.sqrt((z ** 2).mean())) + 1e-9; out *= F32(r(g) / r(out)); j = min(n_(1.5), N // 3); out[N - j:] *= np.cos(np.linspace(0, np.pi / 2, j, dtype=F32))[:, None] ** 2
    y = g * F32(dry) + out * F32(wet); p = float(np.abs(y).max()); return np.ascontiguousarray(y * F32(.95 / p) if p > .95 else y, F32)
def _selftest():
    t = np.arange(SR) / SR; x = (.3 * np.sin(2 * np.pi * 220 * t) * np.minimum(1, (1 - t) * 20)).astype(F32); y = shimmer(x, 1.0, 0.0); z = y.mean(1); bad = []
    def ok(name, c, v=""): print("ok  " if c else "FAIL", name, v); bad.extend([] if c else [name])
    def band(f, a, b): q = z[n_(a):n_(b)]; S = np.abs(np.fft.rfft(q * np.hanning(len(q)), 1 << 19)); w = np.fft.rfftfreq(1 << 19, 1 / SR); m = (w > f * .97) & (w < f * 1.03); return 20 * np.log10(S[m].max() + 1e-9)
    ok("shape, level", y.shape == (SR + 6 * SR, 2) and y.dtype == F32 and np.isfinite(y).all() and .01 < np.abs(y).max() <= .951); d = [round(float(band(f, 1.2, 3) - band(220, 1.2, 3)), 1) for f in (440, 880, 1760)]
    ok("one 220 Hz tone in: its octaves are in the tail, each weaker", d[0] > -25 and d[1] > -45 and d[2] < d[0], f"{d} dB to 220"); e = [float(band(440, a, a + .6) - band(220, a, a + .6)) for a in (.1, 2.5)]; ok("the tail climbs with time", e[1] > e[0] + 3, np.round(e, 1)); ok("repeatable", np.array_equal(y, shimmer(x, 1.0, 0.0))); ok("dry is untouched", np.allclose(shimmer(x, 0.0, 1.0)[:SR, 0], x))
    print("extras OK" if not bad else f"FAILED: {bad}"); return not bad
if __name__ == "__main__": sys.exit(0 if _selftest() else 1)
