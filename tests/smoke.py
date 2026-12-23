"""Does the engine work here? Needs no recordings, keys or network.  python tests/smoke.py"""
import os, sys, tempfile, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "2")
W = tempfile.mkdtemp(prefix="kw_smoke_"); os.environ["KW_WORK"] = W
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import importlib, json, shutil, numpy as np
t0 = time.time(); bad = []
def ok(name, c, v=""): print(f"{'ok  ' if c else 'FAIL'} {time.time() - t0:5.1f}s  {name} {v}", flush=True); bad.extend([] if c else [name])
def freq(x, lo, hi, sr=48000):
    x = np.asarray(x, float).mean(1)[int(.3 * sr):int(1.3 * sr)]; S = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 20)); f = np.fft.rfftfreq(1 << 20, 1 / sr); m = (f > lo) & (f < hi); return float(f[m][S[m].argmax()])
for m in "core fx mix sampler bass drums keys winds synth voice glitch talk song deep space nature instruments".split(): importlib.import_module("kw." + m)
ok("every module imports", True)
from kw import bass as B, fx as F, keys as K, mix as M, synth as S, winds as Wi
from kw.core import A4, HOME, Note, hz, load, missing
from kw.song import Song
cents = lambda x, p: 1200 * np.log2(freq(x, float(hz(p)) * .94, float(hz(p)) * 1.06) / float(hz(p)))
N = lambda p: [Note(0, 1.6, p, .7)]
c = {"lead": cents(S.lead(N(69), 2, vib=0), 69), "electric piano": cents(S.fm_ep(N(69), 2, tremolo=0), 69), "bass": cents(B.electric(N(45), 2, "finger", engine="model", human=0), 45), "organ": cents(K.organ(N(69), 2, drawbars="008000000", leslie="stop"), 69)}
ok(f"instruments are in tune at A = {A4:g}", max(map(abs, c.values())) < 12, {k: round(v, 1) for k, v in c.items()})
from kw import deep as De, nature as Na, space as Sp
c = {"ground": cents(De.ground(N(45), 2, attack=.1, breath=0), 45), "bow": cents(De.bow(N(57), 2, vib=0), 57), "bowl": cents(De.bell(N(57), 2, beat=0), 57)}
ok("slow instruments are in tune", max(map(abs, c.values())) < 12, {k: round(float(v), 1) for k, v in c.items()})
y = Sp.put(S.lead(N(69), 2), "pool_hall", (3, 5, 1.5)); z = Na.rain(2, "window", .5); ok("a sound in a room, rain on a window", all(q.ndim == 2 and np.isfinite(q).all() and .001 < np.abs(q).max() < 1.5 for q in (y, z)) and len(y) > 2 * 48000)
if not os.path.exists(os.path.join(HOME, "instruments", "winds")):
    try: Wi.sax(N(69), 1.); ok("a missing recording says so", False)
    except FileNotFoundError as e: ok("a missing recording says so", "README" in str(e))
def song(vel):
    s = Song(120, 4, "t"); s.play("melody-lead", S.lead, s.seq([(0, 1, "A4", vel), (2, 1, "C5")]), gain=-8); s.play("bass", B.electric, s.seq([(i, .8, "A1") for i in range(16)]), tone="finger", engine="model", gain=-6)
    s.kicks([0, 1, 2]); s.edit([(3, 0, 1, "stutter", {"div": .25}, "melody")]); s.finish("test", lufs=-13); return s
s = song(.8); d = os.path.join(W, "out", "cache", "t"); a = {f: os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d)}; s = song(.5); b = {f: os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d)}
ok("a song writes a preview, stems and notes", all(os.path.exists(os.path.join(W, *p.split("/"))) for p in ("out/t/v02.mp3", "out/t/v02.wav", "stems/t/bass.flac", "stems/t/meta.json")))
same = {k.split("__")[0] for k in a if b.get(k) == a[k]}; ok("only the changed part was rendered again", same == {"bass"}, same)
ok("mastered to -13 LUFS under -1 dB", abs(M.loudness(load("out/t/v02.wav"))["I"] + 13) < .7 and np.abs(load("out/t/v02.wav")).max() < .9, round(float(M.loudness(load("out/t/v02.wav"))["I"]), 2))
shutil.rmtree(W, ignore_errors=True)
print("SMOKE OK" if not bad else f"FAILED: {bad}"); sys.exit(bool(bad))
