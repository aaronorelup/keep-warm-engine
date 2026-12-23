"""kw.song: the frame a song is built in. Everything it writes goes into your song's folder (core.WORK).
  s = Song(tempo=108, bars=48, name="demo", swing=.54)     s.g = swung Grid, s.s = straight Grid, s.t(bar, beat) -> seconds. tempo may be a map: [(0, 88), (32, 176)]
  ns = s.seq(rows, bar=4, transpose=0, vel=.8)  rows (beat, dur, pitch[, vel[, art]]) -> Notes on the swung grid;  s.keep("hook", ns) stores them in meta.json
  s.add("bass", audio, bar=4)                   part names are 'stem' or 'stem-part' (drums-kick, drums-hats, harmony-ep, melody-vibes, fx-riser ...; stems: core.STEMS).
                                                audio starts at that bar (or t=seconds); gain in dB, pan -1..1
  s.play("harmony-ep", KY.wurli, notes, gain=-13, pan=.2, seed=2, trem=.3)   render fn(notes, length, **kw) and add it, CACHED: a part whose notes and settings did not
                                                change is not rendered again. Use this for every instrument and for D.render (drum events).
                                                fx=[f1, f2] applies functions to the audio after the cache (eq, sidechain, reverb ...)
  a, b = s.say("voices/line1.mp3", bar=0, beat=1.5, room="kitchen", who="ann", text="...")    a spoken line through a room; returns its start and end in s.
                                                after=b, gap=.2 places it right after another line; room: ROOMS below or any kw.fx voice chain; raw=True returns the dry audio
  s.sung("voices/slow_line.mp3", "the words", notes, lang="en")     a recording of someone SAYING the words slowly, sung on your notes, one syllable per note.
                                                s.syl("the words") lists the syllables, so you write the right number of notes. More: kw.voice
  s.edit([(bar, beat, len_beats, op, params, parts), ...])   glitch table on the straight grid (ops: kw.glitch docstring). parts: 'drums', 'drums-hats', 'harmony,melody', '*', '-drums-kick'
  s.kicks(times)                                kick times in s: the bass is carved out of their way at finish()
  s.claim("drop", bars=(34, 63), ok=bool, text="what is audibly true")   a check you compute, printed and kept with the song
  s.finish("what changed", lufs=None)           ducks, carves, saves stems/<name>/<stem>.flac + meta.json, writes out/<name>/vNN.mp3 and prints a report. Old previews are kept.
                                                Unmastered unless you give lufs (e.g. -12); then vNN.wav is written too."""
from __future__ import annotations
import glob, re, subprocess, time
from .core import *
from .core import HOME, WORK, A4
from . import fx as F
from .mix import carve, mono_below
ROOMS = {"kitchen": ("across_room", dict(dist=.28, lufs=-19.5)), "close": ("intimate", dict(lufs=-20)), "appliance": ("appliance", dict(lufs=-21)), "across": ("across_room", dict(dist=.75, pan_=.7, lufs=-20)), "bathroom": ("bathroom", dict(wet=.42, lufs=-19.5)),
         "underwater": ("bathroom", dict(wet=.3, lufs=-18)), "pa": ("pa", dict(size="hall", lufs=-18.5)), "commentator": ("commentator", dict(lufs=-17.5))}
class slot:
    """at most N heavy renders at once per HOME, across every process (locks vanish with the process). KW_SLOTS: about half the machine's cores"""
    N = int(os.environ.get("KW_SLOTS", 5))
    @staticmethod
    def _lock(f, on):
        if os.name == "nt":
            import msvcrt; f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK if on else msvcrt.LK_UNLCK, 1)
        else:
            import fcntl; fcntl.flock(f, (fcntl.LOCK_EX | fcntl.LOCK_NB) if on else fcntl.LOCK_UN)
    def __enter__(s):
        d = os.path.join(HOME, ".slots"); os.makedirs(d, exist_ok=True)
        while True:
            for i in range(slot.N):
                f = open(os.path.join(d, f"{i}.lock"), "a+b")
                try: slot._lock(f, True); s.f = f; return s
                except OSError: f.close()
            time.sleep(.25)
    def __exit__(s, *a): slot._lock(s.f, False); s.f.close()
class Song:
    def __init__(s, tempo, bars, name="song", swing=.5, swing_unit=.25, tail=3.0, human=0.0, seed=1, beats=4):
        if not re.fullmatch(r"[\w-]+", name): raise ValueError("name: letters, digits, - and _ only (it becomes a folder)")
        s.name, s.bars, s.beats = name, bars, beats; s.g = Grid(tempo, swing, swing_unit, human=human, seed=seed); s.s = Grid(tempo); s.len = s.s.sec(bars * beats); s.T = s.len + tail
        s.parts, s.notes, s.said, s.claims, s._k, s.t_start = {}, {}, [], [], [], time.time()
    def t(s, bar, beat=0.0, swing=False): return (s.g if swing else s.s).sec(bar * s.beats + beat)
    def seq(s, rows, bar=0.0, transpose=0, vel=.8, scale=1.0): return s.g.seq(rows, at=bar * s.beats, transpose=transpose, vel=vel, scale=scale)
    def keep(s, name, notes): s.notes.setdefault(name, []).extend(notes); return notes
    def add(s, part, x, bar=0.0, beat=0.0, t=None, gain=0.0, pan=0.0):
        if part.split("-")[0] not in STEMS: raise ValueError(f"{part}: stem must be one of {STEMS}")
        n = n_(s.T); buf = s.parts.get(part); buf = np.zeros((n, 2), np.float32) if buf is None else buf; s.parts[part] = place(buf, x, s.t(bar, beat) if t is None else t, float(db(gain)), pan)[:n]; return s
    def render(s, name, fn, notes, **kw):
        import hashlib, pickle, inspect
        src = inspect.getsourcefile(fn); k = hashlib.sha1(open(src, "rb").read() + fn.__qualname__.encode() + pickle.dumps(([(n.t, n.d, n.p, n.v, sorted(n.art.items(), key=str)) if isinstance(n, Note) else n for n in notes], sorted(kw.items(), key=str), s.T, A4, os.path.exists(os.path.join(HOME, "instruments", "bass", "index.json"))))).hexdigest()[:14]
        d = os.path.join(WORK, "out", "cache", s.name); os.makedirs(d, exist_ok=True); f = os.path.join(d, f"{name}__{k}.flac"); tx = f[:-5] + ".txt"
        if os.path.exists(f) and os.path.exists(tx): x = sf.read(f, dtype="float32", always_2d=True)[0] * float(open(tx).read()); return x
        with slot(): x = np.asarray(fn(notes, s.T, **kw), np.float32)
        x = to_stereo(x); pk = max(float(np.abs(x).max()), 1e-6)
        for q in glob.glob(os.path.join(d, f"{name}__*")): os.remove(q)                                  # one version per part: the disk is small
        sf.write(f, x / pk * .98, SR, subtype="PCM_16"); open(tx, "w").write(repr(pk / .98)); return x
    def play(s, part, fn, notes, gain=0.0, pan=0.0, name=None, fx=(), **kw):
        x = s.render(name or part, fn, notes, **kw)
        for f in fx: x = np.asarray(f(x), np.float32)
        s.add(part, x, t=0, gain=gain, pan=pan); return x
    def say(s, file, bar=0, beat=0.0, t=None, after=None, gap=.18, gain=0.0, room="close", raw=False, part="dialogue", pan=0.0, who="", text="", **kw):
        x = load(file)
        if raw: return x
        fn, base = ROOMS.get(room, (room, {})); y = F.voice(x, fn, **{**base, **kw}); y = F.underwater(y, .8) if room == "underwater" else y
        t0 = (after + gap) if after is not None else (t if t is not None else s.t(bar, beat)); d = len(x) / SR; s.add(part, y, t=t0, gain=gain, pan=pan)
        s.said.append(dict(id=os.path.splitext(os.path.basename(file))[0], t0=round(t0, 3), t1=round(t0 + d, 3), spk=who, text=text)); return t0, t0 + d
    def sung(s, file, words, notes, lang="en", gain=-9.0, part=None, add=True, who="singer", **kw):
        """kw goes to kw.voice.sing (formant, breath, vib, transpose ...). Returns the audio."""
        from . import voice as V
        id = re.sub(r"\W+", "_", os.path.splitext(os.path.basename(file))[0]); seg = V.syllables(file, words, lang=lang); s.sylls = [getattr(z, "syl", "") for z in seg]
        if len(notes) != len(seg): print(f"sung {id}: {len(seg)} syllables, {len(notes)} notes: {s.sylls}")
        y = V.sing(file, seg, notes, s.T, **kw); s.keep("sung_" + id, notes)
        if add: s.add(part or "synthvox-" + id, y, t=0, gain=gain); s.said.append(dict(id=id, t0=round(notes[0].t, 3), t1=round(notes[-1].t + notes[-1].d, 3), spk=who, text=words))
        return y
    def syl(s, words, lang="en"):
        from . import voice as V
        return [z[0] for z in V.syllabify(words, lang)]
    def edit(s, rows):
        from . import glitch as Q
        s.edits = getattr(s, "edits", 0) + len(rows); s.parts = Q.apply(s.parts, s.s, [(r[0] * s.beats + r[1], *r[2:]) for r in rows])
    def kicks(s, times): s._k = sorted(set(s._k) | {round(float(q), 4) for q in times})
    def claim(s, id, bars, ok, text): s.claims.append(dict(id=id, bars=list(bars), ok=bool(ok), text=text)); print("CLAIM", "ok  " if ok else "FAIL", id, bars, text)
    def stems(s, duck_db=4.5, carve_db=7.0):
        out = {}
        for k, x in s.parts.items(): st = k.split("-")[0]; out[st] = out[st] + x if st in out else x.copy()
        if "bass" in out and s._k and carve_db: out["bass"] = carve(out["bass"], times=s._k, db=carve_db)
        for st in ("drums", "bass"):
            if st in out: out[st] = mono_below(out[st], 120)
        if "dialogue" in out and duck_db:
            for st in ("harmony", "melody", "vocals", "synthvox", "fx"):
                if st in out: out[st] = F.duck(out[st], out["dialogue"], db=duck_db, band="voice", full=1.5)
            if "drums" in out: out["drums"] = F.duck(out["drums"], out["dialogue"], db=2.0, band="voice")
        return {k: fit(np.asarray(v, np.float32), s.T) for k, v in out.items()}
    def finish(s, note="", duck_db=4.5, carve_db=7.0, lufs=None):
        with slot(): o = s.stems(duck_db, carve_db)
        d = os.path.join(WORK, "stems", s.name); os.makedirs(d, exist_ok=True); od = os.path.join(WORK, "out", s.name); os.makedirs(od, exist_ok=True)
        pk = {}
        for k, x in o.items(): pk[k] = float(np.abs(x).max()); f = os.path.join(d, k + ".flac"); sf.write(f + ".new", np.clip(x, -1, 1), SR, subtype="PCM_16", format="FLAC")      # all new files first, then the swap: a full disk never costs the old take
        for f in glob.glob(os.path.join(d, "*.flac")): os.remove(f)
        for f in glob.glob(os.path.join(d, "*.flac.new")): os.replace(f, f[:-4])
        meta = dict(name=s.name, note=note, bars=s.bars, len=s.len, kicks=s._k, said=s.said, claims=s.claims, edits=getattr(s, "edits", 0), notes={k: [(round(a.t, 4), round(a.d, 4), a.p, round(a.v, 2)) for a in v] for k, v in s.notes.items()}); json.dump(meta, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
        mix = mixdown(*o.values()); v = 1 + max([int(os.path.basename(q)[1:-4]) for q in glob.glob(os.path.join(od, "v*.mp3")) if os.path.basename(q)[1:-4].isdigit()] + [0]); w = os.path.join(od, f"v{v:02d}.wav"); g = min(1.0, .97 / max(1e-6, float(np.abs(mix).max())))
        if lufs is not None: from .mix import master; mix = master(mix, target_lufs=lufs, tp=-1); g = 1.0
        sf.write(w, mix * g, SR, subtype="PCM_16"); mp = w[:-3] + "mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-b:a", "160k", "-metadata", f"comment={note}", mp], check=True)
        if lufs is None: os.remove(w)
        print(f"== {s.name} {os.path.relpath(mp, WORK)}  {time.time() - s.t_start:.0f}s render  edits {meta['edits']}  peaks " + " ".join(f"{k}:{20 * math.log10(max(q, 1e-6)):.0f}" for k, q in pk.items()))
        for a in range(0, s.bars, 8 if s.bars > 40 else 4):
            b = min(s.bars, a + (8 if s.bars > 40 else 4)); i, j = n_(s.t(a)), n_(s.t(b)); L = lambda x: F.lufs(x[i:j]) if np.abs(x[i:j]).max() > 1e-4 else -99
            print(f"  bars {a:2d}-{b:2d}  mix {L(mix):6.1f} LUFS | " + " ".join(f"{k[:5]} {L(x):5.0f}" for k, x in o.items()))
        bad = [c for c in s.claims if not c["ok"]]; print("  claims", len(s.claims), "failed", len(bad)); s.mp3 = mp; return o
