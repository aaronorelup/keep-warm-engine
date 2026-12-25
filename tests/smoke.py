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
for m in "core fx mix sampler bass drums keys winds synth voice glitch talk song deep space nature mouth melody morph decks machines strings extras instruments".split(): importlib.import_module("kw." + m)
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
from kw import melody as Me, mouth as Mo, voice as V
from kw.core import Grid
g = Grid(120); k = Mo.syllable_kit(); y = k.play([Note(.3, .5, 57, .8, {"chop": 1})], 1); ok("a syllable is a playable key", len(k) == 5 and abs(V.track(y, [Note(.3, .5, 57)])[0]) < 25, k.names)
y = k.play(k.write(g, "0 1x2 - r2 | 4+5 _ mo -"), 4.5); z = Mo.beatbox(g, {"kick": "X...x...", "snare": "....X...", "hat": "x.x.x.x."}, 1); ok("syllables written as text, a beatbox groove", all(.05 < np.abs(q).max() <= 1 for q in (y, z)))
c = float(V.track(Mo.voice_lead([Note(.2, .8, 64.5)], 1.2), [Note(.2, .8, 64.5)])[0]); ok("a shout as a lead, on a quarter tone", abs(c) < 35, round(c, 1))
ok("talking bass and choir", all(np.isfinite(q).all() and .05 < np.abs(q).max() <= 1 for q in (Mo.voice_bass([Note(0, 1, 36)], 1.2), Mo.choir([(0, 1, ["A3", "C4", "E4"])], 1.5))))
w = [Note(.2 + .5 * i, .45, q) for i, q in enumerate((62, 65, 65, 69.5))]; q = Me.steal(S.lead(w, 2.6, sub=0, vib=0, glide=0, space=0)); c = max([abs(a.p - b.p) * 100 for a, b in zip(q, w)]) if len(q) == 4 else 999; ok("a tune taken from audio", c < 30 and min(a.art["conf"] for a in q) > .6, round(c, 1))
x, seg = Mo.babble(); m = Me.from_speech(x, "D bayati", seg); Q = Me.scale("D bayati"); ok("a tune taken from speech, in a quarter-tone scale", len(m) == len(seg) and all(abs(Q.snap(a.p) - a.p) < 1e-6 for a in m), [a.p for a in m])
r = Me.answer(w, "D minor"); ok("a reply that lands home; inverted twice is the tune; facts", Q.degree(r[-1].p) == 1 and [a.p for a in Me.vary(Me.vary(w, "invert"), "invert")] == [a.p for a in w] and Me.report(w)["range_semitones"] == 7.5)
from kw import morph as Mf, decks as Dk, drums as D, glitch as G
lead = S.lead(N(57), 2, vib=0) * .5; y = Mf.resynth_melody(N(64), 2, lead); z = Mf.oscillator_from(lead, 69, 2); w = Mf.pitch_shift(Mf.stretch(lead, 1.3), 3)
c = {"resynth": cents(y, 64), "oscillator": cents(z, 69), "stretched and shifted": cents(w, 60)}; ok("a recording becomes an instrument, in tune", max(map(abs, c.values())) < 15 and len(w) == round(len(lead) * 1.3), {k: round(float(v), 1) for k, v in c.items()})
a, b = Mf.hpss(lead); ok("tonal and hits add back", np.abs(a + b - lead).max() < 1e-5)
g = Grid(120); x = D.render(D.groove(g, {"kick": "X...x...", "snare": "....X..."}, bars=2), 4, "chip") * .5; r = Grid([(0, 120, "ramp"), (8, 132)])
y = Dk.conform(x, 120, r); e = max(min(abs(t - r.sec(k)) for t in G.onsets(y)) for k in range(0, 8, 2)); ok("a loop follows a moving tempo", e < .005 and abs(len(y) / 48000 - r.sec(8)) < .001, f"{1000 * e:.1f} ms")
z, t = Dk.echo_join(x, lead, 120); q, t2 = Dk.false_drop(lead, x, 120, "stop"); ok("hand-overs land where they say", t == len(x) / 48000 and np.array_equal(q[round(t2 * 48000):], x) and np.isfinite(z).all())
f = Dk.key_fit("A minor", "Bb minor")[0]; ok("keys that fit", (f.semis, f.relation) == (-1, "same"), f)
from kw import machines as X, strings as St, extras as Ex
g = Grid(120); m = X.Meter("7/8:2+2+3, 5/4", 4); e = X.write(g, m, {"kick": "@odd", "snare": "@even", "hat": "x."}); x = X.render(e, g.sec(m.total), "909")
ok("a drum machine in 7/8 and 5/4", m.total == 17 and len(X.times(e, "hat")) == 34 and x.shape == (int(8.5 * 48000), 2) and .1 < np.abs(x).max() <= .9)
x = X.render(X.bank("two_step", g, 2), 4, "two_step"); y = X.make_break("amber", 165).audio; ok("a style and a break from nothing", .1 < np.abs(x).max() <= .9 and len(y) == round(8 * 60 / 165 * 48000))
c = {"pluck": cents(St.guitar(N(52), 2), 52), "harmonic": cents(St.guitar([Note(0, 1.6, 64, .7, {"tech": "harm", "string": 6})], 2), 64), "open d": cents(St.guitar(N(38), 2, tuning="dadgad"), 38), "bow": cents(St.bowed(N(69), 2, vib=0), 69), "talking bass": cents(St.say(N(33), 2, "wa"), 33)}
ok("strings are in tune", max(map(abs, c.values())) < 12, {k: round(float(v), 1) for k, v in c.items()})
x = St.hit("thumb"); y = St.hit("nails"); q = lambda z: np.abs(np.diff(z.mean(1))).sum() / np.abs(z).sum(); ok("hands on the wood: thumb dark, nails bright", q(y) > 3 * q(x))
ok("shimmer climbs an octave", freq(Ex.shimmer(St.bowed(N(57), 2, vib=0), 1, 0)[96000:], 380, 480) > 430)
shutil.rmtree(W, ignore_errors=True)
print("SMOKE OK" if not bad else f"FAILED: {bad}"); sys.exit(bool(bad))
