"""kw/talk.py: the talk-over. talkover(stems, said, target=8) -> (stems, report). The mic of a DJ mixer, but it listens: for every spoken line it measures the voice and the band in the range words live in (600 to 4500 Hz)
while that line is being said, and closes the gap: first the voice comes up (at most `lift` dB), then the band dips in that range only (drums and bass least), last of all everything dips a little. Loud lines cost nothing.
It never touches the sung stem, the bass below 600 Hz or the kick, so the groove keeps its weight under the talk. said = the song's meta["said"] (id, t0, t1, spk)."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import gaussian_filter1d
from .core import SR, db
F32 = np.float32; HOP = 480
def _band(x, a=600.0, b=4500.0): return sosfiltfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x, axis=0).astype(F32)
def _env(x):
    n = len(x) // HOP; return np.sqrt((x[:n * HOP].reshape(n, HOP, -1) ** 2).mean((1, 2)) + 1e-12)
def _curve(n, spans, att=.10, rel=.35):
    """one value per hop, dB; each span (t0, t1, dB) opens before the line and closes after it"""
    g = np.zeros(n, F32); t = np.arange(n) * HOP / SR
    for a, b, d in spans: g = np.maximum(g, d * np.clip(np.minimum((t - (a - att - .04)) / att, (b + .08 + rel - t) / rel), 0, 1))
    return gaussian_filter1d(g, 3)
def _apply(x, g):
    k = np.interp(np.arange(len(x)), np.arange(len(g)) * HOP + HOP / 2, g).astype(F32); return x * np.exp(k * F32(.1151292546))[:, None]
def voice(dia, said, speakers="DP", bright=-7.0, most=8.0, even=.5, up=9.0):
    """what a dialogue editor does before the mic reaches the desk. Per line: (1) presence, a wide lift from 1.4 to 6 kHz until that range stands `bright` dB under the whole voice, at most `most` dB (the Player is a dark baritone);
    (2) the ends of sentences come up: syllables quieter than the line's own level are raised by `even` of the difference, at most `up` dB; breaths and room 26 dB down stay where they are."""
    y = np.array(dia, F32); sos = butter(1, [1400, 6000], "band", fs=SR, output="sos")
    for q in said:
        if q["spk"] not in speakers or q["t1"] - q["t0"] < .15: continue
        i, j = max(0, int((q["t0"] - .03) * SR)), min(len(y), int((q["t1"] + .12) * SR)); x = y[i:j]
        if len(x) < SR // 10 or np.abs(x).max() < 1e-4: continue
        h = sosfiltfilt(sos, x, axis=0).astype(F32); e, eh = _env(x), _env(h); on = e > e.max() * .1; lift = float(np.clip(bright - 20 * np.log10(np.sqrt((eh[on] ** 2).mean()) / np.sqrt((e[on] ** 2).mean())), 0, most)); z = x + h * F32(db(lift) - 1)
        e = gaussian_filter1d(_env(z), 3); ref = np.sqrt((e[e > e.max() * .25] ** 2).mean()); L = 20 * np.log10(np.maximum(e, 1e-6) / ref); g = np.where(L < 0, -L * even, 0.0); g = np.minimum(g, up) * np.clip((L + 26) / 6, 0, 1); g = gaussian_filter1d(g, 4); w = np.ones(j - i, F32); f = min(960, (j - i) // 4); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
        y[i:j] = x * (1 - w[:, None]) + _apply(z, g) * w[:, None]
    return y
LINES = {"117": 15.0, "118": 15.0, "121": 20.0, "716": 13.0, "114": 15.0, "115": 17.0, "719": 17.0, "815": 15.0, "807": 14.0, "613": 12.0, "317": 14.0, "501": 13.0}      # lines that need more room than their song gives them (found by transcribing the master)
def talkover(stems, said, target=8.0, lift=5.0, dip=10.0, floor=2.5, speakers="DP"):
    S = dict(stems); dia = S.get("dialogue"); L = [q for q in said if q["spk"] in speakers and q["t1"] - q["t0"] > .15]
    if dia is None or not L: return S, []
    n = len(dia) // HOP; low = [k for k in ("drums", "bass") if k in S]; mid = [k for k in S if k not in ("drums", "bass", "dialogue")]; B = {k: _band(S[k]) for k in low + mid}; ed = _env(_band(dia)); el = _env(sum(B[k] for k in low)) if low else np.zeros(n); em = _env(sum(B[k] for k in mid)) if mid else np.zeros(n); n = min(n, len(ed)); up, d1, d2, rep = [], [], [], []
    for q in L:
        a, b = int(q["t0"] * SR / HOP), max(int(q["t0"] * SR / HOP) + 4, int(q["t1"] * SR / HOP)); v = ed[a:b]
        if not len(v) or v.max() < 1e-5: continue
        on = v > v.max() * .12; vo = np.sqrt((v[on] ** 2).mean()); mu = np.sqrt((el[a:b][on[:len(el[a:b])]] ** 2 + em[a:b][on[:len(em[a:b])]] ** 2).mean()); tg = max(target, LINES.get(q["id"], 0.0)); gap = tg - 20 * np.log10(vo / max(mu, 1e-6)); u = float(np.clip(gap, 0, lift + (tg - target) / 3)); g = float(np.clip(gap - u, 0, dip)); w = float(np.clip(gap - u - g, 0, floor)); up.append((q["t0"], q["t1"], u)); d1.append((q["t0"], q["t1"], g)); d2.append((q["t0"], q["t1"], w)); rep.append((q["id"], round(target - gap, 1), round(u, 1), round(g, 1), round(w, 1)))
    cu, c1, c2 = _curve(n, up), _curve(n, d1), _curve(n, d2); S["dialogue"] = _apply(dia, cu)
    for k in low + mid: b = B[k]; S[k] = _apply(S[k] - b + _apply(b, -c1 * (.6 if k in low else 1.0)), -c2)
    return S, rep
