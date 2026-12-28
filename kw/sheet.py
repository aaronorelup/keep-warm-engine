"""sheet.py: a line written as text, bar by bar. You can read it back, change one bar without counting beats, and it refuses a bar that does not add up.
Songs written as (beat, length, pitch) numbers go wrong in the counting: this counts for you.

    from kw import sheet
    t = sheet.line("F4q. E4e D4q rq | @.9 C4w~ | C4q r", beats=4)                  # t.rows for Song.seq or Grid.seq, t.bars, t.beats
    s.play("melody", W.sax, s.seq(t.rows, bar=4))          # with a Grid: g.seq(t.rows, at=16)
    v = sheet.line("The=C4e moon=E4q. is=D4e low=C4q. | ...", beats=4); v.words       # [(row number, "The"), ...] for kw.sung.croon and kw.voice.sing

  a note      pitch, then length: w h q e s = 4 2 1 1/2 1/4 beats, T = 2/3, t = 1/3; a dot after it = half as long again; a number in < > = that many beats: C4<1.25>
  r           a rest: rq  rh.  r<3>; r alone = rest until the bar is full      "|" ends a bar; the last one may be left out      ~ at the very end of a note ties it into the next one, over the bar line too
  +           notes at once: C4+E4+G4h
  word=       the syllable sung on this note
  @.7         the loudness from here on
  marks, after the length:  > accent (+.15, a little shorter)   ' short (half)   _ long (into the next note)   and any art of the instrument: (vib=.3) (slide_from=-2) (bend=0:0,.5:-1,1:0) (tech=ham) (roll)
line(text, beats=4, vel=.8, at=0, pickup=0, name="") -> Sheet      pickup = beats of an upbeat before the first bar line (they count before `at`). # starts a comment that runs to the end of its text line.
Sheet: .rows [(beat, beats, midi, v, art)]   .words   .bars   .beats   .abc(title, bpm, key) -> ABC text, to look at the line as notes (triplets come out as raw fractions, not as triplet signs)

Check: python -m kw.sheet"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from .core import p as _p
_LEN = dict(w=4., h=2., q=1., e=.5, s=.25, T=2 / 3, t=1 / 3)
_TOK = re.compile(r"^(?:(?P<word>[^=()|]+)=)?(?P<n>r|[A-G][b#]?-?\d(?:\+[A-G][b#]?-?\d)*)(?:(?P<l>[whqesTt])(?P<dot>\.?)|<(?P<x>[\d./]+)>)(?P<m>.*)$"); _ART = re.compile(r"\((\w+)(?:=([^)]*))?\)")

@dataclass
class Sheet:
    rows: list = field(default_factory=list); words: list = field(default_factory=list); bars: int = 0; beats: float = 4.0; pickup: float = 0.0; at: float = 0.0
    def abc(s, title="line", bpm=100, key="C"):
        def nm(m): n = ["C", "^C", "D", "_E", "E", "F", "^F", "G", "_A", "A", "_B", "B"][int(round(m)) % 12]; k = int(round(m)) // 12 - 1; return n[:-1] + (n[-1].lower() + "'" * (k - 5) if k > 4 else n[-1] + "," * (4 - k))
        u = 48; o = []; w = []; W = {i: t for i, t in s.words}; G = {}; t = round((s.at - s.pickup) * u); end = round((s.at + s.bars * s.beats) * u); bar = lambda q: (q - round(s.at * u)) % round(s.beats * u)
        for i, r in enumerate(s.rows): G.setdefault(round(r[0] * u), []).append((i, r))
        def put(name, a, b):
            while a < b: n = min(b - a, round(s.beats * u) - bar(a)); o.append(f"{name}{n}" + ("-" if name != "z" and a + n < b else "")); a += n; (o.append("|") if bar(a) == 0 else None)
        for k in sorted(G): put("z", t, k); d = min(max(round(r[1] * u) for _, r in G[k]), min((q for q in G if q > k), default=end) - k); m = [nm(r[2]) for _, r in G[k]]; put(m[0] if len(m) == 1 else "[" + "".join(m) + "]", k, k + d); t = k + d; w.append(next((W[i] for i, _ in G[k] if i in W), "*"))
        put("z", t, end); b = s.beats; M = f"{int(b)}/4" if b == int(b) else f"{round(b * 2)}/8"; return f"X:1\nT:{title}\nM:{M}\nL:1/{u * 4}\nQ:1/4={bpm:g}\nK:{key}\n" + " ".join(o) + "\n" + ("w: " + " ".join(w) + "\n" if s.words else "")

def _val(v):
    if v is None: return True
    if ":" in v: return [tuple(float(z) for z in q.split(":")) for q in v.split(",")]
    try: return float(v)
    except ValueError: return v

def line(text, beats=4, vel=.8, at=0.0, pickup=0.0, name=""):
    S = Sheet(beats=float(beats), pickup=float(pickup), at=float(at)); b = at - pickup; v = vel; tie = {}; B = " ".join(l.split("#", 1)[0] if re.search(r"(^|\s)#", l) else l for l in text.splitlines()).split("|")
    if not B[-1].strip(): B = B[:-1]
    for i, bar in enumerate(B):
        want = float(pickup) if pickup and i == 0 else float(beats); got = 0.; who = f"{name + ' ' if name else ''}bar {i if pickup else i + 1}"
        for tok in bar.split():
            if tok[0] == "@": v = float(tok[1:]); continue
            if tok == "r" and got < want: tok = f"r<{want - got:.6f}>"
            m = _TOK.match(tok)
            if not m: raise ValueError(f"kw.sheet: {who}: cannot read {tok!r}")
            d = _LEN[m["l"]] * (1.5 if m["dot"] else 1) if m["l"] else (lambda q: float(q[0]) / float(q[1]) if len(q) == 2 else float(q[0]))(m["x"].split("/")); marks = m["m"]; hold = marks.endswith("~"); art = {k: _val(x or None) for k, x in _ART.findall(marks)}; f = _ART.sub("", marks).rstrip("~")
            if set(f) - set(">'_"): raise ValueError(f"kw.sheet: {who}: unknown mark {f!r} in {tok!r}")
            if m["n"] == "r": tie = {}
            else:
                new = {}
                for j, q in enumerate(m["n"].split("+")):
                    k = _p(q)
                    if k in tie: r = S.rows[tie[k]]; S.rows[tie[k]] = (r[0], round(r[1] + d, 6), r[2], r[3], {**r[4], **art}); new[k] = tie[k]
                    else:
                        S.rows.append((round(b, 6), round(d * (.5 if "'" in f else .85 if ">" in f else 1.02 if "_" in f else 1.), 6), k, round(min(1., v + .15 * (">" in f)), 3), art)); new[k] = len(S.rows) - 1
                        if m["word"] and j == 0: S.words.append((new[k], m["word"]))
                tie = new if hold else {}
            b += d; got += d
        if abs(got - want) > 1e-3: raise ValueError(f"kw.sheet: {who} has {got:g} beats, not {want:g}: {bar.strip()}")
        S.bars += not (pickup and i == 0)
    return S

def _selftest():
    s = line("The=C4e moon=E4q. is=D4e low=C4q.~ | @.9 C4h G4T F#4T Eb4T |\n r<1/2> A4+C5e'(vib=.3)(bend=0:0,1:-1) Bb3h.   # the end", name="tune"); R = s.rows; ok = s.bars == 3 and R[3][:3] == (2.5, 3.5, 60) and [r[2] for r in R] == [60, 64, 62, 60, 67, 66, 63, 69, 72, 58] and R[7][1] == .25 and R[7][4] == {"vib": .3, "bend": [(0., 0.), (1., -1.)]} and [w for _, w in s.words] == ["The", "moon", "is", "low"] and R[4][3] == .9
    for bad in ("C4q | D4w", "C4q H4q C4h"):
        try: line(bad); ok = False
        except ValueError as e: print("refused:", e)
    u = line("C4q r | r | D4w"); ok &= u.bars == 3 and [r[0] for r in u.rows] == [0., 8.]
    u = line("G3q | C4w", pickup=1, at=8); ok &= [r[0] for r in u.rows] == [7., 8.] and u.bars == 1; a = s.abc("moon", 72); ok &= a.count("|") == 3 and "w: The moon is low" in a; print(a); print("SHEET OK" if ok else "SHEET FAILED"); return bool(ok)

if __name__ == "__main__":
    import sys
    sys.exit(not _selftest())
