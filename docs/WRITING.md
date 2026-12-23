# Writing a song with the engine

What made *Keep Warm* work, without its story. Written for a coding agent; it reads fine for people too.

## What good means

1. Someone who misses the joke must like it as music. A real arrangement: intro, statement, development, contrast, payoff. Something new at least every 4 bars, something gone every 8.
2. The hook is stated clean once, early, on a sound with a face. Then it comes back changed: other instrument, other octave, answered, inverted, displaced by an eighth, reharmonised, cut up, in the bass.
3. Lead lines are performed: slides, scoops, falls, vibrato that arrives late, changing strength, rests. No bare quarter notes, no arpeggio as melody.
4. The bass is a lead instrument, never a root-note pump: riffs with holes, ghosts, pops, octaves, chromatic approaches, slides into beat 1. One sub under everything, mono below 120 Hz, out of the kick's way.
5. Harmony can be rich if the top line is singable: voice-led 9ths and 13ths, real ii-Vs.
6. Drums have a pocket: swing chosen on purpose, ghost notes, fills that lead somewhere, two or three grooves, never one loop for 32 bars.
7. Glitch is an instrument. Plan edits as phrases that recur and grow, keep the kick or hat steady under them, always land on the bar line, and set dense passages against passages with none.
8. Speech needs room: drop the lead and thin the middle under a line. Do not stop the groove for it.
9. Avoid: a riser at every change, four-bar loops copied to fill time, supersaw chords everywhere, a crash every 8 bars, reverb to hide a thin sound.

For a tune that matters, have several writers work apart and pick blind, on the bare melody. The winner is usually the one with rests and a single peak. Do not fill the rests.

## Levels

- Working gains into `s.play` (dB): bass -6, kick -5, kit -6, break -12, keys, organ and guitar -5 to -9, brass -3, sax -1, sung lines -1 (in front) to -11 (hidden), scratches -10, small noises -13.
- In a loud bar: dialogue, bass and lead about -18 LUFS, drums -19, harmony -22 to -24, the sum -14.5 to -16, before mastering. Quiet parts sit 6 to 10 dB lower.
- Compare two versions at the same loudness, always. Louder fools everybody.

## If you cannot hear

Measure, and say that is what you did: a transcriber on the full mix for every sung and spoken word; low end in mono; tone balance against good songs in the same style; copied bars, clicks and holes; the loudness report from `finish()`. A listening model is a second opinion: ask it what happens when, and which of two it prefers, in both orders. Do not ask whether it is good.

## Singing

Record or synthesise someone saying the line slowly, every syllable apart. `s.syl("the words")` lists the syllables; write one note for each; `s.sung(file, words, notes)` sings it. The melody is always yours. Finding the syllables needs `pip install -e ".[voice]"`.

## Traps

- Render instruments through `s.play(...)`: unchanged parts come from the cache.
- The first call of a module compiles for up to a minute. After that a two-minute part takes 10 to 40 seconds.
- A drum pattern string is 16ths: `X` accent, `x` normal, `o` ghost, `.` rest. Swing comes from the grid.
- Set `KW_A4` before Python starts. It cannot change halfway through a program.
