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
for m in "core fx mix sampler bass drums keys winds synth voice glitch talk song deep space nature mouth melody morph decks machines strings extras speak sung check glide amp disc struck sheet instruments".split(): importlib.import_module("kw." + m)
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
d = os.path.join(W, "flat"); os.makedirs(d); import soundfile as sf; from kw.sampler import Bank
sf.write(os.path.join(d, "A3.flac"), np.sin(2 * np.pi * 220 * np.arange(48000) / 48000) * np.exp(-np.arange(48000) / 2e4) * .5, 48000); open(os.path.join(d, "x.sfz"), "w").write("<region> sample=samples/gone/A3.wav key=57\n")
ok("recordings that lie beside their .sfz are found on every system", len(Bank.sfz(os.path.join(d, "x.sfz")).reg) == 1)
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
from kw import speak as Sk
q = Sk.syllables([(c, .1 + .08 * i, .18 + .08 * i) for i, c in enumerate("stˈeəz ɐɡˈɛn, ˈɪndʌstɹi")]); ok("a spoken line is cut into its syllables", [z.syl for z in q] == ["steəz", "ɐ", "ɡɛn", "ɪn", "dʌs", "tɹi"] and [z.word for z in q] == [0, 1, 1, 2, 2, 2])
if not os.path.exists(os.path.join(Sk.DIR, "model.onnx")):
    try: Sk.say(ph="a"); ok("a missing speech model says how to get it", False)
    except FileNotFoundError as e: ok("a missing speech model says how to get it", "kw.speak --get" in str(e))
from kw import sung as Su
x, q = Su._line(); w = [Note(.5 + .5 * i, .45, p, .8) for i, p in enumerate((60, 62, 57, 59, 64))]; c = float(np.abs(V.track(Su.croon(x, q, w, 3.4, vib=0, scoop=0, human=0), w)).max()); ok("a line sung words first, in tune", c < 25, round(c, 1))
y, m, _, r = Su.tuck(x, [s[2] for s in q], [.3 + .36 * i for i in range(5)], [58, 60, 56, 58, 61], free=0, lo=120, hi=500); z, t = Su.pocket(x, q, [.5, .75, 1.25, 1.5, 2.], human=0, lo=100)
ok("a sung take moved onto the grid, a reading onto the beat", np.abs(np.diff(m) - .36).max() < .002 and np.abs(r - 1).max() < .3 and np.isfinite(z).all() and abs(t - .2) < 1e-6)
from kw import check as Ck
w = [Note(.2 + .6 * i, .5, q, .8) for i, q in enumerate((60, 64, 67, 72))]; x = Ck._tone(w, 3, 14, 12); x[59232] += .3; r = Ck.report({"a": x}, {"a": w}, quiet=True)["a"]; ok("a part 14 cents sharp, 12 ms late, with one click, is caught", abs(r["cents"] - 14) < 1 and 11 < r["ms"] < 16 and [t for t, _ in r["clicks"]] == [1.234], (r["cents"], r["ms"]))
y = Ck._tone([Note(0, 3, 40, .8)], 3); ok("a covered tune, a minor ninth and parallel fifths are caught", min(b for _, b, _ in Ck.heard(x, y, w)) > 5 and max(b for _, b, _ in Ck.heard(x * .001, x + y, w)) == 0 and len(Ck.clashes({"a": [Note(0, 1, 60)], "b": [Note(.5, 1, 73), Note(.5, 1, 64)]})) == 1 and [q[1] for q in Ck.counterpoint({"s": [Note(0, 1, 67), Note(1, 1, 69)], "b": [Note(0, 1, 60), Note(1, 1, 62)]})] == ["parallel"])
from kw import glide as Gl; from kw.core import SR, n_
x = Gl.low([Note(0, .8, 33), Note(.8, .8, 40, .8, {"glide": .08})], 1.7); f = lambda a, b: float(np.abs(np.fft.rfft(x[n_(a):n_(b), 0] * np.hanning(n_(b) - n_(a)), 1 << 18))[:1400].argmax() * SR / (1 << 18)); ok("an 808 slides from A1 to E2", abs(1200 * np.log2(f(.25, .75) / 55)) < 15 and abs(1200 * np.log2(f(1.1, 1.55) / 82.407)) < 15, (round(f(.25, .75), 1), round(f(1.1, 1.55), 1)))
x = Gl.chords([(0, .25, ["F3", "A3", "C4"], .9), (.3, 1., ["E3", "G3", "C4"], .9, .25, "oi")], 1.5); e = np.abs(x[n_(.3):n_(1.3)]).max(1).reshape(20, -1).max(1); ok("gliding chords pulse", np.isfinite(x).all() and e.max() > 2 * e.min(), round(float(e.max() / e.min()), 1))
from kw import amp as Am
x = Am._pluck(65.4, 1.2) + Am._pluck(98., 1.2, 1); e = [float(np.abs(Am.amp(x, v)).max()) for v in ("clean", "crunch", "lead", "dark", "rust")]; ok("five guitar amps", .1 < min(e) and max(e) < 1.1, [round(v, 2) for v in e])
q = Am.amp(.3 * np.sin(2 * np.pi * 2217 * np.arange(48000) / 48000), "rust", gate=False); Q = np.abs(np.fft.rfft(q * np.hanning(48000))); h = np.ones(len(Q), bool); [h.__setitem__(slice(2217 * k - 14, 2217 * k + 15), False) for k in range(1, 11)]; ok("the hardest amp adds no false tones", 20 * np.log10(Q[60:][h[60:]].max() / Q.max()) < -55, round(float(20 * np.log10(Q[60:][h[60:]].max() / Q.max()))))
from kw import disc as Di
r = np.random.default_rng(0).normal(0, .1, (6 * 48000, 2)).astype(np.float32); y, u = Di.play(r, Di.stuck(4, 2), wow=0, drift=0, thump=0, rumble_db=-200); i, m = int(2.3 * 48000), 70000; ok("a stuck needle plays the same turn again", all(np.abs(y[i + 86400 * j:][:m] - y[i:][:m]).max() < 1e-3 for j in (1, 2)) and abs(len(y) / 48000 - 9.6) < .01 and Di.vinyl(r).shape == r.shape)
z = Di.horn1924({"a": (r, 2.), "b": (r * .5, [(0, 3.), (3, .8)])}); P = np.abs(np.fft.rfft(z[:, 0])) ** 2; b = lambda lo, hi: 10 * np.log10(P[6 * lo:6 * hi].mean()); ok("one horn for the whole band: no lows, no air", b(300, 3300) - b(5000, 9000) > 20 and b(300, 3300) - b(60, 120) > 15, round(float(b(300, 3300) - b(60, 120))))
from kw import struck as St
x, M = St._bell(); m = St.learn(x, 67); f0 = 391.995; e = max(min(abs(1200 * np.log2(f / (f0 * k))) for f in m["f"]) for k, _, _ in M); w = [Note(.2 + .7 * i, .45, q, .8) for i, q in enumerate((62, 67, 74))]; c = max(abs(v) for _, v in Ck.pitch(St.ring(w, 2.6, m), w)); ok("one stroke on a bell becomes a tuned instrument", e < 5 and c < 5, (round(float(e), 2), c))
w = [Note(.1, .8, 72, .8), Note(1, .5, 76, .8)]; z = [f(w, 2) for f in (St.toypiano, St.musicbox, St.glass, St.iron)] + [f([Note(.1, .8, 48, .8), Note(1, .5, 45, .8, {"roll": True})], 2) for f in (St.timpani, St.talking)] + [St.chain([(0, 1, 60, .8)], 2)]; ok("seven struck and rubbed things", all(y.shape == (96000, 2) and np.isfinite(y).all() and .02 < np.abs(y).max() < 1.2 for y in z), [round(float(np.abs(y).max()), 2) for y in z])
from kw import sheet as Sh, space as Sp
v = Sh.line("The=C4e moon=E4q. is=D4e low=C4q.~ | @.9 C4h G4T F#4T Eb4T"); short = 0
try: Sh.line("C4q | D4w")
except ValueError as e: short = "bar 1 has 1 beats" in str(e)
ok("a tune written as text, and a bar that is too short", short and v.rows[3][:3] == (2.5, 3.5, 60) and [t for _, t in v.words] == ["The", "moon", "is", "low"] and len(v.rows) == 7)
flat = lambda ns, L: Ck._tone([Note(q.t, q.d, q.p + .3, q.v) for q in ns], L); w = [Note(.2 + .4 * i, .2, q, .8) for i, q in enumerate((60, 64, 67))]; Ck.in_tune(flat, w, 1.6, leave=0); ok("a sharp instrument is played again in tune", abs(Ck.in_tune.report["before"] - 30) < 2 and abs(Ck.in_tune.report["after"]) < 2, Ck.in_tune.report)
y = St.hands([(.2, .8, 4), (.7, .5, [1])], 1.2); x = np.zeros(2400, np.float32); x[0] = 1; z = Sp.put(x, "courtyard", (0, 4, 1.5)); ok("four people clap; a courtyard goes silent", .05 < np.abs(y).max() < 1.2 and np.abs(y[:7000]).max() < 1e-3 and 20 * np.log10(np.abs(z[72000:]).max(initial=1e-9) / np.abs(z).max()) < -60)
shutil.rmtree(W, ignore_errors=True)
print("SMOKE OK" if not bad else f"FAILED: {bad}"); sys.exit(bool(bad))
