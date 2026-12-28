# keep-warm-engine

Write, perform, mix and master music in Python. You (or your coding agent) choose every note; the engine plays them like
a band would. No plugins, no DAW, no song generator, no GPU.

It was written by Claude for Aaron Orelup's record *Keep Warm* and taken out of it so other songs can use it.

## Start

Python 3.11 or newer, and `ffmpeg` on your PATH.

```
git clone https://github.com/aaronorelup/keep-warm-engine
cd keep-warm-engine
pip install -e .
python tests/smoke.py              # does it run here? about a minute the first time
python examples/demo.py            # eight bars -> out/demo/v01.mp3
python -m kw.instruments           # recorded drums, pianos, Rhodes, Wurlitzer and more (475 MB)
```

Songs live in their own folder, not in this one:

```python
from kw.song import Song
from kw import drums as D, bass as B, keys as K

s = Song(tempo=108, bars=8, name="mine", swing=.56)
s.play("harmony-ep", K.rhodes, s.seq([(0, 3.5, p, .6) for p in ("A3", "C4", "E4", "G4")]), gain=-9)
s.play("bass", B.electric, s.seq([(0, .7, "A1"), (1.75, .4, "A2", .9), (3, .9, "E2", .85, {"slide_from": -2})]), tone="finger", gain=-6)
s.finish("first try", lufs=-13)
```

`finish()` writes a preview, one file per stem and a level report. Only parts you changed are rendered again.

## What is in it

The text at the top of each file is its manual. Read that before using a module.

| Module | What it does |
|---|---|
| `kw.song` | the frame: tempo, bars, parts, caching, stems, report |
| `kw.drums` | eight kits, grooves as text, chopped breaks, kitchen percussion |
| `kw.bass` | slap, finger, pick, flatwound and upright bass with slides, ghosts and pops; sub, reese, growl, acid |
| `kw.keys` | pianos, Rhodes, Wurlitzer, clavinet, organ, mallets, harp, guitars; chord voicing and comping |
| `kw.winds` | sax, brass, flute, strings, choir and whistle, with real legato, bends and falls |
| `kw.synth` | leads, pads, plucks, FM, a Famicom chip, risers |
| `kw.glide` | notes that travel: an 808 that slides while it rings (and can say vowels), wide saw chords whose voices slide into the next chord, pulse and talk |
| `kw.voice` | someone says a line; you make them sing it on your notes. Choirs, chops, vocoder |
| `kw.speak` | somebody says a line on your own machine, free, and you get the time of every syllable (needs a 326 MB speech model, see below) |
| `kw.sung` | real speech and singing moved onto your notes with the person left in: sing a spoken line and keep the words, straighten a sung take a little, put a reading on the beat |
| `kw.deep` | slow, low, enormous: a breathing ground note, bowed low strings, bowls and bells, soft pulses, light that rises with every beat |
| `kw.struck` | odd things you hit: toy piano, music box, timpani with rolls, talking drum, iron bars and chains, a wet finger on a glass; and `learn`: one recording of a stroke on anything becomes a tuned instrument |
| `kw.space` | rooms you place sounds in by metres (pool hall, chapel, valley, snow, van), moving sources, widening, a reverb that lasts half a minute |
| `kw.nature` | rain on six surfaces, drips, lapping water, wind, thunder, footsteps, the quiet of a big room |
| `kw.mouth` | a spoken line becomes an instrument: syllables as keys, beatbox, a shout as a lead, a talking bass, a choir. Works without a recording |
| `kw.melody` | take a tune from a performance or a spoken line, answer it, vary it, measure it. Scales in cents, maqam and gamelan too |
| `kw.sheet` | a line written as text, bar by bar (`The=C4e moon=E4q. ...`): refuses a bar that doesn't add up, gives rows for `s.seq` and syllables for the voices |
| `kw.morph` | any sound becomes something else: time-stretch, pitch-shift, tonal/hits split, a recording as an oscillator or a melody, morphs, tape scrubs, bad phone calls |
| `kw.decks` | joining two finished songs: tempo matching (moving tempos and stems too), key finder and fit, filter sweeps, echo joins, double and false drops, radio dial, rewinds |
| `kw.disc` | music that has been on a record: a 33 rpm disc with dust, a scratch that ticks once per turn and a needle that gets stuck; a band recorded through one horn in 1924 |
| `kw.machines` | drum machines (909, 808, house, techno, gabber, dub), seven style grooves, breaks made and chopped from nothing, patterns in any meter |
| `kw.strings` | percussive steel-string guitar and acoustic bass by physical model, body hits, altered tunings, a lone violin, a bass that talks or turns into another |
| `kw.amp` | a guitar amplifier for anything dry (clean, crunch, lead, dark, and a low metal one with a rusty transformer), and a low electric guitar that plays power chords and palm mutes into it |
| `kw.extras` | shimmer reverb |
| `kw.fx` | reverbs, rooms and phones for dialogue, ducking, saturation, "under water" |
| `kw.glitch` | stutters, scratches, tape stops and beat juggling, written as a table |
| `kw.mix` | mixer, automation, kick and bass carving, loudness meter, master |
| `kw.check` | ears for somebody who has none: clashing notes, parts that are flat or late, a tune nobody can make out, clicks, lost words, the beat on a phone speaker |
| `kw.talk` | keeps speech clear over music |

Only want to remaster a finished file? `kw.mix` and `kw.fx` work on any audio array:

```python
from kw import mix as M
from kw.core import load, save
x = load("song.wav"); print(M.report(x))
save("song_master.wav", M.master(x, target_lufs=-12, tp=-1))
```

`docs/WRITING.md` has the musical rules the engine was built around, and the traps.

## Recordings

The recordings are other people's work, so they are not in this repository.

| | Plays |
|---|---|
| straight away | all of `synth`, `deep`, `space`, `nature`, `fx`, `glitch`, `mix`, `voice`, `glide`, `struck`, `disc`, `sheet`, `check`; `amp` on your own sound; the `chip` drum kit; clavinet, organ, music box, whistle; every bass (as a string model) |
| after `python -m kw.instruments` | every drum kit, grand and upright piano, Rhodes, Wurlitzer, CP80, Pianet, muted funk guitar |
| after `pip install onnxruntime kokoro-onnx` and `python -m kw.speak --get` | spoken lines (`kw.speak`): the open Kokoro-82M model, 330 MB |
| only with your own copies | sax, brass, flute, strings, choir, vibraphone, marimba, glockenspiel, harp, clean and nylon guitar (`amp.riff` plays the clean one), recorded basses, recorded kitchen sounds. These were cut and renamed by hand and have no download yet. The patterns the engine looks for are in `kw/keys.py` (`bank`), `kw/winds.py` (`_defs`, `_ens`) and `kw/bass.py` |

The downloader takes each file from its author's own page: Karoryfer (Big Rusty Drums, Swirly Drums), Versilian Studios
(VCSL, Virtuosity Drums), body_percussion, Jeff Learman (jRhodes3d, CC BY 4.0), Greg Sullivan (E-Pianos, CC BY 3.0), the
Splendid Grand Piano, FreePats (Upright Piano KW) and Damien's Funky Guitar. Their terms are on those pages.

## Settings

Environment variables, read when `kw` is first imported:

| | |
|---|---|
| `KW_A4` | tuning in Hz, 440 by default. Remastering a song that is a little sharp or flat? Set it to that song's tuning. |
| `KW_HOME` | where the recordings live. Default: this checkout, or `~/.kw` if installed without one |
| `KW_WORK` | your song's folder. Default: the folder you start Python in |
| `KW_SLOTS` | heavy renders at once, 5 by default. About half your cores |

On Windows, set `OPENBLAS_NUM_THREADS=1` before NumPy loads, or several renders at once can eat your memory.

## Changing it

Change the sound of an instrument and every song that uses it changes at its next render. Songs that must stay the same
should note the commit they were made with. Run `python tests/smoke.py` before pushing. `python -m kw.fx`, `kw.glitch`,
`kw.mix` and `kw.synth` run a longer check of one module; `python -m kw.voice` needs a slowly spoken line (`KW_SPEECH=line.mp3`).

The code is MIT licensed. It imports `pedalboard` and `praat-parselmouth`, which are GPL v3: that matters if you ship a
product with them inside, not for the music you make.
