"""Eight bars that need no recordings. Run it from an empty folder: python path/to/examples/demo.py   -> out/demo/v01.mp3 and v01.wav"""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kw.song import Song
from kw import drums as D, synth as S, bass as B, fx as F

s = Song(112, 8, "demo", swing=.56)
beat = D.groove(s.g, {"kick": "X..x..x...x..x..", "snare": "....X..o.o..X..o", "hat": "x.8.x.8.x.8.x.6."}, bars=8)
s.play("drums", D.render, beat, kit="chip", gain=-5)
s.kicks([e[0] for e in beat if e[1] == "kick"])

line = [(0, .7, "A1", 1), (1.5, .2, "A1", .5), (1.75, .4, "A2", .9), (2.5, .4, "G2", .8), (3, .9, "E2", .85, {"slide_from": -2})]
low = [n for bar, up in enumerate((0, 0, 5, 5, -4, -4, -2, -2)) for n in s.seq(line, bar=bar, transpose=up)]
s.play("bass", B.electric, low, tone="finger", engine="model", gain=-6)

chords = [("A3", "C4", "E4", "G4"), ("D4", "F4", "A4", "C5"), ("F3", "A3", "C4", "E4"), ("G3", "B3", "D4", "F4")]
s.play("harmony-ep", S.fm_ep, [n for i, c in enumerate(chords) for n in s.seq([(0, 6.5, x, .55) for x in c], bar=i * 2)], gain=-11)

tune = [(0, .5, "E5"), (.75, .5, "G5"), (1.5, 1.5, "A5", .9, {"vib": .25}), (4, .5, "G5"), (4.5, .5, "E5"), (5, 2, "D5", .8, {"scoop": 1})]
s.play("melody-lead", S.lead, s.seq(tune) + s.seq(tune, bar=4, transpose=-2), gain=-9, fx=[lambda x: F.reverb(x, "plate", .2)])
s.edit([(7, 2, 1, "stutter", {"div": 1 / 4}, "drums")])
s.finish("the demo", lufs=-13)
