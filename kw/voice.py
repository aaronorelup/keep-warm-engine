"""voice.py: speech in, singing out. Every sung, chopped or robotic voice.
All results are float32 (n,2) at 48 kHz, t = 0 at sample 0, sung level .16 (K-weighted RMS of the loud parts), peaks about .7. Notes are core.Note.

QUICK START
    from kw import voice as V
    S = V.syllables("voices/raw/tts/rhyme_slow.mp3", lang="ja")          # -> [Seg(start, end, vowel_start, vowel_end)]
    y = V.music_voice("voices/raw/tts/rhyme_slow.mp3", S[:22], G.seq(THEME, transpose=-12), 21, "offduty")

SOURCE AUDIO (matters more than any parameter)
    Dry TTS, made with eleven.py: it writes NAME.json beside NAME.mp3 and syllables() reads the timings in it, so move the two together.
    Ask for "[slowly, gently, holding each syllable]" with every mora drawn out: long source vowels sound best when held.
    Japanese: send KANA, not kanji. Best range is about 0..12 semitones above the speaker: analyse(f).pitch gives the
    speaker's MIDI pitch (the test voice sits at 51-54). For THEME use transpose=-12; at 0 it works but thins above D5.

ANALYSIS
  analyse(path_or_array, fmin=65, fmax=620) -> Voice      .x mono, .f0 Hz per 5 ms (0 = unvoiced), .pitch MIDI median, .dur. f0 is cached on disk.
  syllables(audio, text=None, lang="ja", n=None, manual=None, whisper=True, verbose=False) -> [Seg]
      Seg unpacks as (start, end, vowel_start, vowel_end) and carries .syl .cons .vow. Timing comes from the JSON, else whisper words
      (not for Japanese), else acoustics alone. No JSON: pass text=. manual=[(start, end)] or [(s, e, vs, ve)] overrides everything.
      n = expected count: on a mismatch it says so and falls back to acoustics; hyphens force a split ("eve-ning"). ALWAYS print the
      result once and compare it with the words. Typical error 10-40 ms; the worst cases are vowel-to-vowel joins (na-i) and "th".
  syllabify(text, lang) -> [(syl, cons, vowel, i0, i1, word)]     ja (kana), ko, en nl fr it es de pt.

SINGING
  sing(audio, segments, notes, length_s, transpose=0, formant=0, breath=.09, gender=0, method="auto", porta=.085, overshoot=.5,
       vib=.42, vib_rate=5.5, vib_delay=.24, scoop=.45, jitter=1, tune=0, legato=.09, expr=1, human=.006, tilt=0, presence=1.5, air=0,
       match=.8, comp=.5, cons=1.15, inhale=.5, open_=.75, keep=1, whisper=0, formant_lfo=None, vowel_only=False, lead=0, width=0,
       detune=0, release=.09, level=.16, seed=0, info=False) -> stereo, or (stereo, info)
      One segment per note, in order (segments repeat if there are fewer). note.t is where the VOWEL starts: the consonant sits before it,
      so leave .2 s before the first note or pass lead=.2 and place the result .2 s early. MELISMA: art syl "-" holds the last vowel.
      Notes closer than `legato` s join. formant -6..+6 st, independent of pitch; gender -1 (larger body) .. +1; tune 0 human .. 1 hard-tuned;
      keep 1 fixed formants .. 0 chipmunk; formant_lfo=(Hz, semitones); expr 0..1.5 dynamics; match 0..1 pulls bright TTS to a record-like tone.
      art keys: scoop, fall, bend [(0..1, st)], slide_from, glide (s), vib, vib_rate, vib_delay, formant.
      method: "world" (harmonics + breath rebuilt from a WORLD analysis: any shift, any length) or "psola" (the recording's own
      cycles; drops octaves beyond about 8 st). "auto" takes psola only when mean shift < 3 st, max < 6 st and vowels stretch < 3x;
      in the one blind comparison made (shifts of 1-9 st) the listener preferred world. info["why"] says which was used and why.
      Raising vib, jitter, scoop and expr far above the defaults sounded LESS human in a blind A/B, both orders.
  harmonise(audio, segments, chord_notes, length_s, doubles=1, spread=.75, human=.012, detune=7, formants=.5, gains=None, seed=0, **sing)      formant= may be a list, one per part
      chord_notes = [[Note..], [Note..]] one list per voice, or [(t, dur, ["G3","B3","D4"]), ...] one chord per syllable.
  hardtune(audio, target="G major", speed=0, transpose=0, formant=0, amount=1, formant_lfo=None, method="auto", match=.6, level=.16)
      keeps the speech timing and snaps its pitch. target: "F dorian" (major minor mixolydian dorian majpent minpent chromatic),
      a pitch ("G3") or Notes. speed = retune time in s (0 = robot steps, .08 = soft).
  robot(audio, "G3", **hardtune)          one pitch, no inflection.
  music_voice(audio, segments, notes, length_s, preset, transpose=0, level=.16, seed=0, **sing_overrides)       presets in MUSIC_VOICE:
      "offduty"       the signature: formants +2.4, a vocoded double an octave below and above with 50 Hz mains in it (double=.3, hum=.18)
      "bassline"      the lyric sung at E1-D#2 (octave chosen for you) with drive and a sine sub. Mono-safe.
      "whisper"       no pitch to speak of, close and wide      "choir"   voices=8 different-sized takes, a quarter an octave down, wide.
                      It is a thick double, NOT a crowd: the listener heard one warm male voice in reverb. For a choir stack harmonise() chords.
      "huge"          four stacked parts in octaves + vocoder + saturation      "instrumental"   vowels only, dark, deep vibrato

CARRIERS AND FILTERS
  buzz_carrier(notes, length_s, octaves=(-12,0,12), detune=6, hum=.12, bright=.992, square=False, width=.6, level=.3)    band-limited saws; chords fine.
  vocoder(modulator, carrier, bands=28, lo=90, hi=11000, attack=.002, release=.022, shift=0, flat=.85, sib=.6, noise=.25, level=.16)
      sib/noise = the hiss path that keeps words readable. bands 16 = robot, 28-40 = clear. shift moves the formants (st).
      Feed it speech or sing() output: V.vocoder(V.analyse(f).x, V.buzz_carrier(chords, dur))
  talkbox(carrier, vowels, glide=.07, size=0, drive=1.5, tone=5200)      vowels "wa o i" spread evenly, or [(t, "a"), ...]; any carrier.
      vowels known: a i u e o ae er y m n

VOWEL OSCILLATOR AND BASS
  vowels(audio, segments) -> Bank     the voice's own vowels: envelopes, and .cycle["a"] = one averaged glottal cycle (2048 samples, a wavetable).
  builtin_vowels() -> Bank            formant model, needs no recording.
  osc(notes, length_s, bank=None, vowel="a", formant=0, keep=1, breath=.1, attack=.012, release=.07, porta=.05, vib=.25, drive=0, sub=0,
      growl=None, wobble=None, tone=0, seed=0)      monophonic. art syl or vowel = a path ("u o a") or a mouth word: doom gah dap dih bwoww
      wah wow yoi ooh aah mmm. wobble=(Hz, 0..1) sweeps along the path; growl=(Hz, depth) flutters the level.
  vocal_bass(notes, length_s, bank=None, formant=-3, sub=.6, drive=.35, tone=2600, **osc)      a mouth-bass: low end is solid (peak 65-130 Hz)
      but the listener called it a robotic beatbox voice, "thin", "lo-fi". Layer it on a real bass; darker: drive=0, tone=1100
      (tuned within 10 cents, peaks at 1.0, sound not judged). drive 1.5-3, tone 5000 = growl.
      play core.RIFF directly: slap=doom, pop=dap, finger=dih, ghost, growl=bwoww. V.vocal_bass(G.seq(RIFF), 5, bank)

CHOPS AND MOUTH PERCUSSION
  chops(audio, segments) -> C;  C.play(notes, length_s, choice="rr", keep=1, gate=1, pan=0, vowel_only=False, seed=0, **sing)
      polyphonic syllable sampler. choice "rr" | "random" | [indexes or syllables]; per note art chop="か" or 3. keep=0 = chipmunk.
  stutter(audio, seg, note, length_s, start_rate=4, hold=.3, curve=1.6, formant_keep=.35)     repeats a syllable until it IS the note.
  consonants(audio, segments) -> {"k": [mono, ..], "t": .., "ch": ..};  perc(notes, length_s, kit, pitch=0, decay=None, crush=0)
      art syl picks the sound; a list falls through to the first one that exists. Pitch of the note is ignored.

HELPERS
  pitch_curve(notes, ...) -> MIDI pitch per 5 ms frame, the curve sing() follows.      compress(x, thresh=.25, ratio=3, attack=.003, release=.09)

CHECKING
  track(audio, notes, transpose=0, start=0) -> cents error per note. Monophonic lines only; stacks with octaves read an octave out.
  python -m kw.voice [name ...]      renders out/demo/voice/ and asserts pitch and levels (all, or only the demos whose name contains a word).

LIMITS  It reads as a synthetic singer, not a person: the blind listener said "Vocaloid", in tune. Offline whisper on THEME: English 18 of 21
  words right, Japanese 20 of 25 kana. English consonant clusters on notes under .2 s blur. Above D5 vowels lose identity.
  First call after ANY edit of this file or on a new machine compiles for 1-2 min and writes the numba cache (needs free disk). After that,
  120 s of audio on this loaded laptop: sing 5-10 s, offduty 31-42, huge 50, choir 58. Only what is listed here was tested; signatures above
  leave out rarely used parameters (sing: borrow_from; osc: map_tech, steps; perc: vary; consonants: tail).
"""
from __future__ import annotations
import os, re, json, math, hashlib, unicodedata, warnings
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
from .core import SR, WORK, hz, midi, Note, Grid, fade, place, to_stereo, save, load, p as _p, n_, THEME, RIFF

FP, HOP, NFFT = 0.005, 240, 2048                  # 5 ms frames, WORLD fft size at 48 kHz
BINHZ = SR / NFFT
CACHE = os.path.join(WORK, "out", "cache")
TAU = 2 * math.pi

# =====================================================================================================================
# analysis
# =====================================================================================================================
class Voice:
    """What analyse() returns. .x mono float64 48 k, .f0 Hz per 5 ms frame (0 = unvoiced), .db frame level, .path, .key,
    .L log power envelope, .A aperiodicity (0..1), .P phase, .F1 (computed on first use)."""
    def __init__(s, x, f0, key, path): s.x, s.f0, s.key, s.path, s._spec = x, f0, key, path, None
    @property
    def dur(s): return len(s.x) / SR
    @property
    def pitch(s):
        v = s.f0[s.f0 > 0]; return float(midi(np.median(v))) if len(v) else 57.0
    @property
    def db(s):
        if not hasattr(s, "_db"):
            c = np.concatenate([[0], np.cumsum(s.x ** 2)]); k = (np.arange(len(s.f0)) * HOP).astype(int)
            a, b = np.clip(k - 480, 0, len(s.x)), np.clip(k + 480, 1, len(s.x))
            s._db = 10 * np.log10((c[b] - c[a]) / np.maximum(1, b - a) + 1e-10)
        return s._db
    def spec(s):
        if s._spec is None:
            import pyworld as pw, parselmouth
            t = np.arange(len(s.f0)) * FP; f = s.f0.astype(np.float64)
            sp = pw.cheaptrick(s.x, f, t, SR, fft_size=NFFT); ap = pw.d4c(s.x, f, t, SR, fft_size=NFFT)
            on = f > 0; tot = (sp.sum(1) * BINHZ)[on].mean() if on.any() else (sp.sum(1) * BINHZ).mean()
            pw_x = (10 ** (s.db / 10))[on].mean() if on.any() else (10 ** (s.db / 10)).mean()
            L = np.log(sp * (pw_x / max(tot, 1e-20)) + 1e-16)                       # now PSD in units^2/Hz
            cep = np.fft.irfft(L * .5, axis=1); w = np.zeros(NFFT); w[0] = w[NFFT // 2] = 1; w[1:NFFT // 2] = 2
            P = np.imag(np.fft.rfft(cep * w, axis=1))                              # minimum phase
            # a real glottis is not a click: smooth frequency-dependent dispersion, fixed per voice
            r = np.random.default_rng(int(s.key[:8], 16)); fr = np.arange(NFFT // 2 + 1) * BINHZ
            kn = np.arange(0, 25000, 700.); d = np.interp(fr, kn, r.normal(0, 1, len(kn))); d *= np.clip((fr - 600) / 3000, 0, 1) * 1.3
            P = P + d[None] - 0.9 * np.sin(np.clip(fr / 2500, 0, 1) * math.pi)[None]
            try:
                fm = parselmouth.Sound(s.x, SR).to_formant_burg(FP, 5, 5600, .025, 50)
                F1 = np.array([fm.get_value_at_time(1, u) for u in t]); F1 = np.where(np.isfinite(F1), F1, 500.)
            except Exception: F1 = np.full(len(t), 550.)
            F1 = np.clip(_med(F1, 9), 260, 1050)
            s._spec = (L.astype(np.float32), np.clip(ap, 0, 1).astype(np.float32), P.astype(np.float32), F1)
        return s._spec

_REF = ((0, 0), (900, 0), (1000, -4), (2000, -10), (3000, -12), (4000, -15), (6000, -20), (8000, -23), (10000, -25), (12000, -28), (14000, -32), (24000, -40))      # long-term spectrum of a sung lead on records, dB re its 300-700 Hz band
def _match(V, amount):
    """FIR that takes this recording's long-term spectrum towards a sung lead vocal (above 900 Hz, at most -14..+5 dB)."""
    if not hasattr(V, "_eq"):
        from scipy.signal import welch
        on = np.repeat(V.f0 > 0, HOP)[:len(V.x)]; on = np.pad(on, (0, len(V.x) - len(on))); f, S = welch(V.x[on] if on.sum() > SR // 4 else V.x, SR, nperseg=4096); fc = np.array([a for a, _ in _REF[2:-1]], float)
        bnd = np.array([S[(f > c / 1.19) & (f < c * 1.19)].sum() for c in fc]); ref = np.sqrt(S[(f > 250) & (f < 420)].sum() * S[(f > 420) & (f < 700)].sum()) + 1e-20
        V._eq = (fc, np.clip(np.array([b for _, b in _REF[2:-1]]) - 10 * np.log10(bnd / ref + 1e-12), -14, 5))
    fc, d = V._eq; fr = np.fft.rfftfreq(1024, 1 / SR); g = np.interp(np.log(np.maximum(fr, 50)), np.log(np.concatenate([[50, 800], fc, [18000]])), np.concatenate([[0, 0], d, [d[-1]]])) * amount
    cep = np.fft.irfft(g / 20 * math.log(10)); w = np.zeros(1024); w[0] = w[512] = 1; w[1:512] = 2; return np.fft.irfft(np.exp(np.fft.rfft(cep * w)))[:400] * np.hanning(800)[400:]      # minimum phase

_VOICES: dict = {}
def _med(x, k):
    from scipy.ndimage import median_filter; return median_filter(np.asarray(x, float), k, mode="nearest")

def analyse(src, fmin=65.0, fmax=620.0):
    if isinstance(src, Voice): return src
    path = None
    if isinstance(src, str):
        path = src if os.path.isabs(src) else os.path.join(WORK, src); st = os.stat(path)
        mk = (path, st.st_mtime_ns, st.st_size)
        if mk in _VOICES: return _VOICES[mk]
        if path.lower().endswith((".mp3", ".m4a", ".ogg")):
            import librosa; x, r = librosa.load(path, sr=None, mono=True); x = x.astype(np.float64)
            if r != SR: g = math.gcd(int(r), SR); x = resample_poly(x, SR // g, int(r) // g)
        else: x = load(path).mean(1).astype(np.float64)
    else:
        x = np.asarray(src, np.float64); x = x.mean(1) if x.ndim == 2 else x; mk = None
    x = sosfiltfilt(butter(2, 55, "hp", fs=SR, output="sos"), x)
    pk = np.abs(x).max(); x = x / pk * .7 if pk > 1e-6 else x
    key = hashlib.sha1(np.round(x[::7], 4).astype(np.float32).tobytes() + f"{fmin},{fmax},3".encode()).hexdigest()
    if key in _VOICES: return _VOICES[key]
    f = os.path.join(CACHE, f"voice_f0_{key[:16]}.npy")
    if os.path.exists(f): f0 = np.load(f)
    else:
        f0 = _f0(x, fmin, fmax); os.makedirs(CACHE, exist_ok=True); np.save(f, f0)
    v = Voice(x, f0, key, path); _VOICES[key] = v
    if mk: _VOICES[mk] = v
    return v

def _f0(x, fmin, fmax):
    """WORLD harvest and Praat autocorrelation must agree; Praat decides voicing, harvest fixes octave slips."""
    import pyworld as pw, parselmouth
    y = resample_poly(x, 1, 3); f, t = pw.harvest(y, SR // 3, f0_floor=fmin, f0_ceil=fmax, frame_period=FP * 1000)
    f = pw.stonemask(y, f, t, SR // 3); K = int(len(x) / HOP) + 1; f = np.interp(np.arange(K), np.arange(len(f)), f) * (np.pad(f, (0, max(0, K - len(f))))[:K] > 0)
    pt = parselmouth.Sound(x, SR).to_pitch_ac(FP, fmin, 15, False, .03, .38, .02, .6, .14, fmax)
    g = np.array([pt.get_value_at_time(k * FP) for k in range(K)]); g = np.where(np.isfinite(g), g, 0)
    ok = (g > 0) & (f > 0); r = np.where(ok, g / np.maximum(f, 1), 1)
    out = np.where(g > 0, g, 0.0); bad = ok & (np.abs(np.log2(np.maximum(r, 1e-3))) > .2)
    if ok.any():
        m = np.exp(_med(np.log(np.interp(np.arange(K), np.flatnonzero(ok), g[ok])), 41))
        pick = np.abs(np.log(np.maximum(f, 1) / m)) < np.abs(np.log(np.maximum(g, 1) / m)); out = np.where(bad & pick, f, out)
    on = out > 0; d = np.diff(np.concatenate([[0], on.astype(int), [0]]))           # drop voiced blips under 20 ms, bridge 10 ms holes
    for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if b - a < 4: out[a:b] = 0
    on = out > 0; d = np.diff(np.concatenate([[1], on.astype(int), [1]]))
    for a, b in zip(np.flatnonzero(d == -1), np.flatnonzero(d == 1)):
        if 0 < a and b < K and b - a <= 2: out[a:b] = np.linspace(out[a - 1], out[b], b - a + 2)[1:-1]
    return out

# =====================================================================================================================
# text -> syllables
# =====================================================================================================================
_ROWS = {"": "あいうえお", "k": "かきくけこ", "s": "さしすせそ", "t": "たちつてと", "n": "なにぬねの", "h": "はひふへほ", "m": "まみむめも", "r": "らりるれろ",
         "g": "がぎぐげご", "z": "ざじずぜぞ", "d": "だぢづでど", "b": "ばびぶべぼ", "p": "ぱぴぷぺぽ"}
_KANA = {c: (r, v) for r, cs in _ROWS.items() for c, v in zip(cs, "aiueo")}
_KANA.update({"や": ("y", "a"), "ゆ": ("y", "u"), "よ": ("y", "o"), "わ": ("w", "a"), "を": ("", "o"), "ん": ("", "n"), "し": ("sh", "i"), "ち": ("ch", "i"),
              "つ": ("ts", "u"), "ふ": ("f", "u"), "じ": ("j", "i"), "ぢ": ("j", "i"), "づ": ("z", "u"), "ゔ": ("v", "u")})
_SMALL = {"ゃ": "a", "ゅ": "u", "ょ": "o", "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o"}
_KO_C = "g kk n d tt r m b pp s ss . j jj ch k t p h".split(); _KO_V = "a e ya ye o e yo ye o wa we we yo u wo we wi yu u i i".split()
_ON2 = set("bl br ch cl cr dr dw fl fr gh gl gn gr kl kn kr lh nh ll ph pl pr ps qu rr sc sh sk sl sm sn sp st sw th tr ts tw tz vl vr wh wr zw sch scr shr spl spr str thr schr".split())

def _hira(s): return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヴ" else c for c in s)
def _plain(c): return unicodedata.normalize("NFD", c)[0]

def syllabify(text, lang="en"):
    """text -> [(syl, consonant, vowel, char_start, char_end, word_index)]. Japanese: kana only, one per mora (small tsu
    is a closure, not a unit; long marks extend). Korean: one per block. Others: rule based; force it with hyphens."""
    U = []; w = 0; i = 0; N = len(text); T = _hira(text); br = False
    if lang in ("ja", "ko") or re.search("[ぁ-ヴ가-힣]", text):
        for i, c in enumerate(T):
            if c == "[": br = True
            if c == "]": br = False; continue
            if br: continue
            if c in _KANA:
                k, v = _KANA[c]; U.append([c, k, v, i, i + 1, w])
            elif c in _SMALL and U: U[-1][0] += c; U[-1][2] = _SMALL[c]; U[-1][4] = i + 1; U[-1][1] += "y" if U[-1][1] in tuple("kgnhbpmr") else ""
            elif c in "ー〜~" and U and U[-1][4] == i: U[-1][4] = i + 1
            elif "가" <= c <= "힣":
                o = ord(c) - 0xAC00; v = _KO_V[(o // 28) % 21]; U.append([c, _KO_C[o // 588].strip("."), v[-1], i, i + 1, w])
            elif c in "、。！？ ,.!?　": w += 1
            elif "一" <= c <= "鿿": raise ValueError(f"kanji {c!r}: pass kana (and send kana to the TTS) so sounds and text line up")
        return [tuple(u) for u in U]
    for m in re.finditer(r"\[[^\]]*\]|[^\W\d_]+(?:['’·-][^\W\d_]+)*", text):
        if m.group().startswith("["): continue
        word, o = m.group(), m.start(); parts = []
        if re.search("[-·]", word):
            q = 0
            for part in re.split("[-·]", word): parts.append((q, q + len(part))); q += len(part) + 1
        else: parts = _split_latin(word.lower(), lang)
        for a, b in parts:
            s = word[a:b].lower(); pl = "".join(_plain(c) for c in s); vm = re.search(r"[aeiouy]", pl[1:] if re.match("y[aeiou]", pl) or re.match("[qg]u[aeiou]", pl) else pl)
            k = vm.start() + (1 if re.match("y[aeiou]", pl) or re.match("[qg]u[aeiou]", pl) else 0) if vm else len(pl)
            v = pl[k] if vm else "a"; U.append((word[a:b], pl[:k], {"y": "i"}.get(v, v), o + a, o + b, w))
        w += 1
    return U

def _split_latin(word, lang):
    pl = "".join(_plain(c) for c in word); V = "aeiouy"; G = []; i = 0
    while i < len(pl):
        if pl[i] in V and not (pl[i] == "y" and i + 1 < len(pl) and pl[i + 1] in "aeiou") and not (pl[i] == "u" and i and pl[i - 1] == "q"):
            j = i + 1
            while j < len(pl) and pl[j] in V and not (word[j] in "íúïëü" and lang in ("es", "it", "pt", "nl", "fr")): j += 1
            G.append([i, j]); i = j
        else: i += 1
    if len(G) > 1 and G[-1][1] - G[-1][0] == 1:
        a = G[-1][0]; tail = pl[a:]
        if lang == "en" and tail == "e" and not (pl[a - 1] == "l" and pl[a - 2] not in V): G.pop()
        elif lang == "en" and tail == "ed" and pl[a - 1] not in "td": G.pop()
        elif lang == "en" and tail == "es" and pl[a - 1] not in "szxcgh": G.pop()
        elif lang == "fr" and tail in ("e", "es", "ent") and word[a] == "e": G.pop()
    if len(G) < 2: return [(0, len(word))]
    cuts = [0]
    for (a, b), (c, d) in zip(G, G[1:]):
        m = c - b; k = b
        if m >= 2: k = c - 3 if m >= 3 and pl[c - 3:c] in _ON2 else c - 2 if pl[c - 2:c] in _ON2 else c - 1
        cuts.append(k)
    cuts.append(len(word)); return list(zip(cuts, cuts[1:]))

class Seg(tuple):
    """(start, end, vowel_start, vowel_end) in seconds, plus .syl .cons .vow .word labels. Unpacks as a plain 4-tuple."""
    def __new__(c, s, e, vs, ve, syl="", cons="", vow="", word=0, tight=False):
        o = tuple.__new__(c, (float(s), float(e), float(vs), float(ve))); o.syl, o.cons, o.vow, o.word, o.tight = syl, cons, vow, word, tight; return o
    def __reduce__(s): return (Seg, (*s, s.syl, s.cons, s.vow, s.word, s.tight))
    def __repr__(s): return f"Seg({s.syl or '?'} {s[0]:.3f}-{s[1]:.3f} v {s[2]:.3f}-{s[3]:.3f})"

def _whisper(V, lang, model="base"):
    f = os.path.join(CACHE, f"voice_wh_{V.key[:16]}_{lang}.json")
    if os.path.exists(f): return json.load(open(f, encoding="utf-8"))
    try:
        from faster_whisper import WhisperModel
        warnings.filterwarnings("ignore"); m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=3)
        y = resample_poly(V.x, 1, 3).astype(np.float32); s, _ = m.transcribe(y, language=lang, word_timestamps=True, beam_size=5)
        W = [(w.word.strip(), float(w.start), float(w.end)) for g in s for w in g.words]
    except Exception as e: print("voice: whisper unavailable, using acoustics only:", type(e).__name__, e); return None
    os.makedirs(CACHE, exist_ok=True); json.dump(W, open(f, "w", encoding="utf-8"), ensure_ascii=False); return W

def _feat(V):
    if not hasattr(V, "_ft"):
        import librosa
        S = librosa.feature.melspectrogram(y=np.pad(V.x, (0, HOP)).astype(np.float32), sr=SR, n_fft=2048, win_length=960, hop_length=HOP, n_mels=40, fmin=80, fmax=12000)
        M = 10 * np.log10(S.T[:len(V.f0)] + 1e-7); top = np.percentile(M.max(1), 98); M = np.maximum(M, top - 62)
        C = np.fft.irfft(np.concatenate([M, M[:, ::-1]], 1), axis=1)[:, :14] if False else _dct(M)[:, :14]
        lo = np.array([M[max(0, k - 4):k].mean(0) if k else M[0] for k in range(len(M))]); hi = np.array([M[k:k + 4].mean(0) for k in range(len(M))])
        nov = np.sqrt((_dct(hi - lo)[:, :14] ** 2).sum(1)); nov /= np.percentile(nov, 95) + 1e-9
        b = librosa.mel_frequencies(40, fmin=80, fmax=12000); m = (b > 250) & (b < 3200); son = 10 * np.log10((10 ** (M[:, m] / 10)).sum(1)); son -= np.percentile(son, 97)
        V._ft = (M, C, nov, son)
    return V._ft
def _dct(M):
    from scipy.fft import dct; return dct(M, axis=1, norm="ortho")

def _align_json(path):
    f = os.path.splitext(path)[0] + ".json" if path else None
    if not f or not os.path.exists(f): return None
    try: a = json.load(open(f, encoding="utf-8")).get("alignment")
    except Exception: return None
    if not a: return None
    return "".join(a["characters"]) if all(len(c) == 1 for c in a["characters"]) else None, a["character_start_times_seconds"], a["character_end_times_seconds"]

_UNV = set("k kk c q t tt p pp ch ts s ss sh f sch st sp sk x ky py ".split())
_OBS = set("h wh j z g gy d b by v th dh dr br gr gl bl dz zh zw w".split())
def _closed(syl): return bool(syl) and not re.search("[aeiouyぁ-ヴ]$", "".join(_plain(c) for c in _hira(syl.lower())))
def syllables(audio, text=None, lang="ja", n=None, manual=None, whisper=True, verbose=False):
    V = analyse(audio); M, C, nov, son = _feat(V); K = len(V.f0); act = (son > -34) | (V.db > np.percentile(V.db, 97) - 36)
    if manual is not None:
        U = syllabify(text, lang) if text else []
        U = U if len(U) == len(manual) else [("", "", "", 0, 0, i) for i in range(len(manual))]
        return [Seg(*(m if len(m) == 4 else (m[0], m[1], *_vowel(V, m[0], m[1], u[1]))), u[0], u[1], u[2], u[5]) for m, u in zip(manual, U)]
    A = _align_json(V.path); U = prior = None; sig = .13
    if A and A[0]:
        s = A[0]; U = syllabify(s, lang)
        if text is not None:
            want = [u[0] for u in syllabify(text, lang)]
            if [_hira(u[0]).lower() for u in U] != [_hira(x).lower() for x in want]:
                j = re.sub(r"\W", "", s.lower()); q = re.sub(r"\W", "", re.sub(r"\[[^\]]*\]", "", text).lower())
                U = _remap(syllabify(text, lang), text, s) if q and q in re.sub(r"\W", "", re.sub(r"\[[^\]]*\]", "", s).lower()) else None
        if U: prior = [(A[1][u[3]], A[2][u[4] - 1]) for u in U]
    if U is None and text is not None:
        U = syllabify(text, lang); W = _whisper(V, lang) if whisper and lang not in ("ja",) else None
        if W: prior = _words_prior(U, text, W); sig = .09
    if U is not None and n is not None and len(U) != n:
        print(f"voice.syllables: text gives {len(U)} syllables {[u[0] for u in U]}, you asked for {n}; hyphenate the text to force a split. Falling back to acoustics."); U = prior = None
    if U is None: U = [("", "", "", 0, 0, 0)] * (n or max(1, _count(son, act)))
    N = len(U)
    if prior is None:                                      # no alignment: spread over active time, wide prior
        c = np.cumsum(act * 1.0); c /= c[-1]; e = [float(np.searchsorted(c, i / N)) * FP for i in range(N + 1)]; prior = list(zip(e, e[1:])); sig = .25
    loc = [k for k in range(1, K - 1) if nov[k] >= nov[k - 1] and nov[k] > nov[k + 1] and nov[k] > .12]
    on = [k for k in range(3, K) if act[k] and not act[k - 1]]; cand = np.unique(np.array(loc + on + [0])) if loc or on else np.arange(0, K, 4)
    vo_ = V.f0 > 0; cs = np.concatenate([[0], np.cumsum(np.where(vo_ & (son > -22), 1, 0))]); uv = np.concatenate([[0], np.cumsum(~vo_)])
    rs = np.zeros(K + 1); k = 0                              # rs counts voicing onsets (runs of 25 ms or more)
    while k < K:
        if vo_[k] and (k == 0 or not vo_[k - 1]) and vo_[k:k + 5].all(): rs[k + 1] = 1
        k += 1
    rs = np.cumsum(rs); quiet = np.array([not act[max(0, k - 12):max(1, k - 1)].any() for k in range(K)])
    best = None                                             # Viterbi over candidate onsets
    for i in range(N):
        t0 = prior[i][0] / FP; w = cand[(cand > t0 - 5 * sig / FP) & (cand < t0 + 5 * sig / FP)]; w = np.unique(np.append(w, min(K - 2, int(t0))))
        fr = (uv[np.minimum(K, w + 8)] - uv[w]) / 8; hard = U[i][1] in _UNV; dt = np.abs(w - t0) * FP / sig
        sc = np.minimum(nov[w], 2.0) * 1.2 - np.where(dt < 1, .5 * dt ** 2, dt - .5) + .9 * quiet[w]
        if text or A: sc = sc + np.where(quiet[w], 0, 2.4 * (fr - .45) if hard else 0 if U[i][1] in _OBS else -1.6 * fr)
        if best is None: best = [(w, sc - 2.0 * rs[w], None)]; continue
        pw_, ps, _ = best[-1]; gap = w[None, :] - pw_[:, None]; vo = cs[w][None, :] - cs[pw_][:, None]
        rv = rs[w][None, :] - rs[pw_][:, None]
        tr = ps[:, None] + np.where(gap < 10, -1e6, 0) + np.where(vo < 5, -2.5, 0) - .15 * np.maximum(0, 18 - gap) - 2.5 * np.maximum(0, rv - 1); b = tr.argmax(0); best.append((w, sc + tr.max(0), b))
    path = [int(best[-1][1].argmax())]
    for i in range(N - 1, 0, -1): path.append(int(best[i][2][path[-1]]))
    st = [int(best[i][0][j]) for i, j in enumerate(path[::-1])]; out = []
    for i in range(1, N):                                   # an onset that starts inside its own hiss or closure moves back to the start of it
        if (U[i][1] in _UNV or U[i][1] in _OBS) and not _closed(U[i - 1][0]):
            k = st[i]
            while k > st[i - 1] + 10 and not vo_[k - 1] and act[k - 1] and st[i] - k < 44: k -= 1
            if cs[k] - cs[st[i - 1]] >= 5: st[i] = k
    for i, k in enumerate(st):
        e = st[i + 1] if i + 1 < N else K - 1; tight = i + 1 < N; q = k
        while q < e - 6 and not act[q]: q += 1                # skip leading silence, keep a stop's closure (60 ms)
        j = q; run = 0
        while j < e - 6 and cs[j] - cs[q] < 5:               # a real pause before the vowel: start after it
            run = 0 if act[j] else run + 1
            if run > 16: q = j + 1
            j += 1
        k = max(k, q - 12) if q > k + 16 else k
        r = q + 1; run = 0; last = e
        if act[max(0, k - 14):k].any(): q = max(k, q - 12)
        while r < e:                                         # a pause inside the unit ends it
            run = 0 if act[r] else run + 1
            if run > 13 and cs[r - run] - cs[q] >= 5: last = r - run; tight = False; break
            r += 1
        a, b = q * FP, max(last, q + 6) * FP; vs, ve = _vowel(V, a, b, U[i][1] if text or A else None)
        out.append(Seg(a, b, vs, ve, U[i][0], U[i][1], U[i][2], U[i][5], tight))
    if verbose: print(*out, sep="\n")
    return out

def _remap(U, text, s):
    """char spans of `text` -> char spans of the alignment string `s` (letters only, first occurrence)."""
    P = [i for i, c in enumerate(re.sub(r"\[[^\]]*\]", lambda m: "\0" * len(m.group()), s)) if re.match(r"\w", c)]
    Q = [i for i, c in enumerate(re.sub(r"\[[^\]]*\]", lambda m: "\0" * len(m.group()), text)) if re.match(r"\w", c)]
    a = "".join(s[i] for i in P).lower(); b = "".join(text[i] for i in Q).lower(); o = a.find(b); M = {q: P[o + j] for j, q in enumerate(Q)}
    out = []
    for u in U:
        ks = [M[i] for i in range(u[3], u[4]) if i in M]; out.append((*u[:3], ks[0], ks[-1] + 1, u[5]))
    return out

def _words_prior(U, text, W):
    import difflib
    ws = {}; [ws.setdefault(u[5], []).append(i) for i, u in enumerate(U)]; keys = sorted(ws); norm = lambda s: re.sub(r"\W", "", s.lower())
    a = [norm("".join(U[i][0] for i in ws[k])) for k in keys]; b = [norm(w[0]) for w in W]; T = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if i2 > i1 and j2 > j1:
            s, e = W[j1][1], W[j2 - 1][2]; L = np.cumsum([0] + [len(x) + 1 for x in a[i1:i2]]); L = L / L[-1]
            for q, i in enumerate(range(i1, i2)): T[i] = (s + (e - s) * L[q], s + (e - s) * L[q + 1])
    P = [None] * len(U)
    for i, k in enumerate(keys):
        if i not in T:
            lo = max([T[j][1] for j in T if j < i], default=0.); hi = min([T[j][0] for j in T if j > i], default=lo + .3); T[i] = (lo, max(hi, lo + .1))
        s, e = T[i]; L = np.cumsum([0] + [len(U[q][0]) for q in ws[k]]); L = L / L[-1]
        for j, q in enumerate(ws[k]): P[q] = (s + (e - s) * L[j], s + (e - s) * L[j + 1])
    return P

def _count(son, act):
    from scipy.signal import find_peaks
    s = np.convolve(son, np.hanning(11) / np.hanning(11).sum(), "same"); return len(find_peaks(np.where(act, s, -60), height=-22, prominence=3, distance=16)[0])

def _vowel(V, a, b, cons=None):
    """vowel span inside [a, b]: from the most sonorous stable frame outwards while voiced, loud and spectrally alike."""
    M, C, nov, son = _feat(V); i, j = int(round(a / FP)), max(int(round(a / FP)) + 4, int(round(b / FP))); j = min(j, len(son) - 1); i = min(i, j - 3)
    k = np.arange(i, j); sm = np.convolve(np.pad(son, 4, mode="edge"), np.ones(9) / 9, "valid")[k]; nv = np.convolve(np.pad(nov, 4, mode="edge"), np.ones(9) / 9, "valid")[k]
    pos = (k - i) / max(1, j - i); sc = sm - 7 * nv + np.where(V.f0[k] > 0, 0, -18) - 10 * np.maximum(0, .22 - pos) * (cons != "") - 8 * np.maximum(0, pos - .7)
    c = int(k[sc.argmax()]); ref = C[max(i, c - 2):c + 3].mean(0); d = np.sqrt(((C[k] - ref)[:, 1:] ** 2).sum(1)); e = C[k][:, 0] / math.sqrt(40)
    e0 = e[c - i]; dl = d[:c - i + 1].max() if c > i else 0; dr = d[c - i:].max()
    tl, tr = max(13., .5 * dl), max(16., .55 * dr); vs, ve = c, c
    ok = lambda q, th, lv: V.f0[q] > 0 and d[q - i] < th and son[q] > son[c] - lv
    while vs > i and ok(vs - 1, tl, 9): vs -= 1
    while ve < j - 1 and ok(ve + 1, tr, 9): ve += 1
    if cons == "" and vs - i < 14: vs = i
    if ve - vs < 5: vs, ve = max(i, c - 3), min(j, max(i, c - 3) + 6)
    return vs * FP, ve * FP

# =====================================================================================================================
# synthesis kernels
# =====================================================================================================================
@njit(cache=True, fastmath=True)
def _lerp2(X, q0, uq, b0, ub, q1, b1):
    return (X[q0, b0] * (1 - ub) + X[q0, b1] * ub) * (1 - uq) + (X[q1, b0] * (1 - ub) + X[q1, b1] * ub) * uq

@njit(cache=True, fastmath=True)
def _harm(n, f0, q, r, g, L, A, P, F1, breath, opn, tilt, fmax, ph0):
    """harmonic part: a sum of sines read off the voice's own envelope at h*f0 (so no aliasing, formants stay put)."""
    K = len(q); out = np.zeros(n); ph = np.zeros(n); T, B = L.shape; fmin = 1e9
    for k in range(K):
        if f0[k] > 0 and f0[k] < fmin: fmin = f0[k]
    H = int(fmax / fmin) + 2; s0 = np.zeros(H); c0 = np.zeros(H); s1 = np.zeros(H); c1 = np.zeros(H); phase = ph0; h0 = 0
    for k in range(K):
        s1[:] = 0; c1[:] = 0; h1 = 0
        if g[k] > 1e-7:
            f = f0[k]; h1 = min(H - 1, int(fmax / f)); qq = min(max(q[k], 0.0), T - 1.001); q0 = int(qq); uq = qq - q0; q1 = q0 + 1; fr1 = F1[q0]
            x0 = f / r[k]; wp = opn > 0 and x0 > fr1; xo = fr1 + (x0 - fr1) * (1 - opn) if wp else x0; fc = max(1500., 1.6 * x0)
            for h in range(1, h1 + 1):
                fh = h * f; fs = fh / r[k]
                if wp and fs < fc: fs = fs * xo / x0 if fs <= x0 else xo + (fs - x0) * (fc - xo) / (fc - x0)
                b = min(fs / BINHZ, B - 1.001); b0 = int(b); ub = b - b0
                a = _lerp2(A, q0, uq, b0, ub, q1, b0 + 1); a = a + (1 - a) * min(1.0, breath * (.25 + (fh / 3500) ** 1.5))
                e = math.exp(.5 * _lerp2(L, q0, uq, b0, ub, q1, b0 + 1)) * math.sqrt(max(0., 1 - a * a) * 2 * f) * g[k]
                if tilt[k] != 0: e *= 10 ** (tilt[k] * min(3.5, max(-1.5, math.log2(fh / 900))) / 20)
                if fh > .85 * fmax: e *= (fmax - fh) / (.15 * fmax)
                th = _lerp2(P, q0, uq, b0, ub, q1, b0 + 1); s1[h] = e * math.cos(th); c1[h] = e * math.sin(th)
        if k > 0:
            hm = max(h0, h1); fa = f0[k - 1]; fb = f0[k]
            for j in range(HOP):
                i = (k - 1) * HOP + j
                if i >= n: break
                u = j / HOP; phase += 6.283185307179586 * (fa + (fb - fa) * u) / SR
                if phase > 6.283185307179586: phase -= 6.283185307179586
                ph[i] = phase
                if hm > 0:
                    c = math.cos(phase); s = math.sin(phase); zc = 1.0; zs = 0.0; y = 0.0
                    for h in range(1, hm + 1):
                        t = zc * c - zs * s; zs = zc * s + zs * c; zc = t
                        y += (s0[h] + (s1[h] - s0[h]) * u) * zs + (c0[h] + (c1[h] - c0[h]) * u) * zc
                    out[i] = y
        for h in range(H): s0[h] = s1[h]; c0[h] = c1[h]
        h0 = h1
    return out, ph

@njit(cache=True, fastmath=True)
def _nmag(q, r, g, L, A, breath, tilt, voiced, f0, F1, opn):
    K = len(q); T, B = L.shape; O = np.zeros((K, 513), np.float32)
    for k in range(K):
        if g[k] <= 1e-7: continue
        qq = min(max(q[k], 0.0), T - 1.001); q0 = int(qq); uq = qq - q0
        x0 = f0[k] / r[k]; fr1 = F1[q0]; wp = opn > 0 and x0 > fr1; xo = fr1 + (x0 - fr1) * (1 - opn); fc = max(1500., 1.6 * x0)
        calm = (240. / x0) ** .85 if breath < 5 and x0 > 240 else 1.0         # high notes: folds close harder, and the harmonics miss the peaks; keep the hiss under them
        for b_ in range(1, 513):
            fh = b_ * SR / 1024; fs = fh / r[k]
            if wp and fs < fc: fs = fs * xo / x0 if fs <= x0 else xo + (fs - x0) * (fc - xo) / (fc - x0)
            b = min(fs / BINHZ, B - 1.001); b0 = int(b); ub = b - b0
            a = _lerp2(A, q0, uq, b0, ub, q0 + 1, b0 + 1); a = a + (1 - a) * min(1.0, breath * (.25 + (fh / 3500) ** 1.5))
            e = math.exp(.5 * _lerp2(L, q0, uq, b0, ub, q0 + 1, b0 + 1)) * a * g[k] * math.sqrt(SR / 2)
            if tilt[k] != 0: e *= 10 ** (tilt[k] * min(3.5, max(-1.5, math.log2(fh / 900))) / 20)
            e *= calm
            if voiced and fh < 500: e *= fh / 500                       # d4c overestimates breath under the first harmonics
            O[k, b_] = e
    return O

@njit(cache=True, fastmath=True)
def _ola(out, F, k0, hop):
    n = len(out); W = F.shape[1]
    for k in range(F.shape[0]):
        i0 = (k0 + k) * hop - W // 2
        for j in range(max(0, -i0), min(W, n - i0)): out[i0 + j] += F[k, j]

_W1024 = np.sqrt(np.hanning(1025)[:1024]).astype(np.float32)
def _noise(n, q, r, g, L, A, breath, tilt, ph, rng, mod=.55, voiced=True, f0=None, F1=None, opn=0.0):
    """breath part: noise through the same envelope, pulsing gently with the glottis."""
    f0 = np.ones(len(q)) if f0 is None else f0; F1 = np.full(len(L), 500.) if F1 is None else F1; out = np.zeros(n); w = rng.standard_normal(n + 2048).astype(np.float32)
    for k0 in range(0, len(q), 1500):
        s = slice(k0, min(len(q), k0 + 1500)); idx = np.arange(s.start, s.stop) * HOP
        F = np.lib.stride_tricks.sliding_window_view(w, 1024)[np.minimum(idx, len(w) - 1024)] * _W1024
        Z = np.fft.rfft(F, axis=1) * _nmag(q[s], r[s], g[s], L, A, breath, tilt[s], voiced, f0[s], F1, opn); Y = np.fft.irfft(Z, axis=1).astype(np.float64) * _W1024
        _ola(out, Y, k0, HOP)
    out *= HOP / (512.)                                                 # window-overlap normalisation
    if mod and ph is not None: out *= 1 + mod * np.cos(ph - 1.0)
    return out

@njit(cache=True, fastmath=True)
def _marks(x, f0):
    """pitch marks: one per period, on the strongest negative-going excursion near the predicted place."""
    M = []; K = len(f0); k = 0; n = len(x)
    while k < K:
        if f0[k] <= 0: k += 1; continue
        T = SR / f0[k]; a = k * HOP; b = min(n - 1, int(a + T)); p = a
        for i in range(a, b):
            if x[i] < x[p]: p = i
        while True:
            kk = p // HOP
            if kk >= K or f0[kk] <= 0: break
            M.append(p); T = SR / f0[kk]; c = p + T; lo = int(c - .18 * T); hi = min(n - 1, int(c + .18 * T)); m = lo; bv = 1e9
            if hi <= lo + 1: break
            for i in range(lo, hi):
                v = x[i] * (1 - .8 * abs(i - c) / T)
                if v < bv: bv = v; m = i
            p = m
        k = max(k + 1, p // HOP + 1)
        while k < K and f0[k] > 0 and k * HOP <= p: k += 1
    return np.array(M if len(M) else [0], np.int64)

@njit(cache=True, fastmath=True)
def _psola(n, x, M, f0src, f0, q, r, g, rnd):
    out = np.zeros(n); wsum = np.zeros(n); ph = np.zeros(n); K = len(q); phase = 0.0; c = 0; N = len(x)
    for i in range(n):
        u = i / HOP; k = int(u); u -= k
        if k >= K - 1: break
        f = f0[k] + (f0[k + 1] - f0[k]) * u; phase += f / SR; ph[i] = 6.283185307179586 * (phase - math.floor(phase))
        if phase >= 1.0:
            phase -= 1.0; gg = g[k] + (g[k + 1] - g[k]) * u
            if gg <= 1e-7: continue
            fr = phase / (f / SR); s = (q[k] + (q[k + 1] - q[k]) * u if abs(q[k + 1] - q[k]) < 4 else q[k]) * HOP
            m = np.searchsorted(M, s)
            if m >= len(M): m = len(M) - 1
            if m > 0 and abs(M[m - 1] - s) < abs(M[m] - s): m -= 1
            z = rnd[c % len(rnd)]; c += 1
            if z > .72 and m + 1 < len(M) and M[m + 1] - M[m] < 900: m += 1
            elif z < .28 and m > 0 and M[m] - M[m - 1] < 900: m -= 1
            fs = f0src[min(len(f0src) - 1, M[m] // HOP)]; Ts = SR / fs if fs > 0 else (M[m] - M[m - 1] if m > 0 else 240)
            Tt = SR / f; W = min(Ts, max(Tt, .62 * Ts)) if Tt < Ts else Ts; hw = int(W / r[k]) + 1
            for j in range(-hw, hw + 1):
                o = i + j
                if 0 <= o < n:
                    y = M[m] + (j + fr) * r[k]; yi = int(math.floor(y)); yf = y - yi
                    if 0 <= yi < N - 1:
                        w = .5 + .5 * math.cos(math.pi * min(1.0, abs(j + fr) / hw)); out[o] += w * gg * (x[yi] * (1 - yf) + x[yi + 1] * yf); wsum[o] += w
    for i in range(n):
        if wsum[i] > 1.0: out[i] /= wsum[i]
    return out, ph

@njit(cache=True, fastmath=True)
def _copy(n, x, q, g):
    """1:1 copy of the recording for consonants (overlap-add; bit-exact where the map runs at speed 1)."""
    out = np.zeros(n); N = len(x)
    for k in range(len(q)):
        if g[k] <= 1e-7: continue
        o = k * HOP; s = int(math.floor(q[k] * HOP + .5))
        for j in range(-HOP, HOP):
            if 0 <= o + j < n and 0 <= s + j < N: out[o + j] += (.5 + .5 * math.cos(math.pi * j / HOP)) * g[k] * x[s + j]
    return out

# =====================================================================================================================
# the singing line
# =====================================================================================================================
def _lp_noise(rng, K, fc, fs=1 / FP):
    y = sosfilt(butter(2, min(.49 * fs, fc), "lp", fs=fs, output="sos"), rng.standard_normal(K + 200))[200:]; return y / (y.std() + 1e-9)

def pitch_curve(notes, K, lead=0.0, porta=.085, overshoot=.5, vib=.32, vib_rate=5.5, vib_delay=.26, scoop=.35, jitter=1.0, tune=0.0, seed=0, joins=None):
    """MIDI pitch per 5 ms frame, the way a throat does it: each move is a damped step that lands just as the vowel starts."""
    rng = np.random.default_rng(seed + 77); t = np.arange(K) * FP - lead; y = np.zeros(K); on = np.zeros(K, bool); N = len(notes); porta = porta * (1 - tune) + .004 * tune
    z = 1 - .5 * overshoot * (1 - tune); jitter = jitter * (1 - tune) ** 2; prev = None
    for i, a in enumerate(notes):
        nt = notes[i + 1].t if i + 1 < N else 1e9; art = a.art or {}; new = prev is None or a.t - (prev.t + prev.d) > .16
        gl = float(art.get("glide", porta)); gl = max(.004, min(gl, .75 * a.d + .03)); dl = (0 if prev is None else a.p - prev.p); w = 3.3 / gl; t0 = a.t - .78 * gl
        if art.get("glide"): t0 = a.t - .1 * gl
        k0 = 0 if prev is None else max(0, int((t0 + lead) / FP))
        u = np.maximum(0, t[k0:] - t0)
        if prev is None: y[:] = a.p
        elif new:                                           # after a rest: no slide across the gap
            m = int(max(0, (min(a.t - .12, prev.t + prev.d + .1 + .5 * (a.t - prev.t - prev.d)) + lead)) / FP); y[m:] += dl
        else:
            zz = max(z, 1 - 2.4 / max(1, abs(dl)) ** 1.1 * .3) if abs(dl) > 4 else z; zz = min(.999, zz); wd = w * math.sqrt(1 - zz * zz)
            y[k0:] += dl * (1 - np.exp(-zz * w * u) * (np.cos(wd * u) + zz / math.sqrt(1 - zz * zz) * np.sin(wd * u)))
        e = min(nt, a.t + a.d + .25); k1, k2 = max(0, int((a.t - .1 + lead) / FP)), min(K, int((e + lead) / FP)); k3 = max(0, int((a.t + lead) / FP)); tt = t[k3:k2] - a.t
        sc = art.get("scoop", scoop * (1 - tune) if new else 0.0)
        if sc: ts = t[k1:k2] - a.t; y[k1:k2] -= sc * np.exp(-np.maximum(0, ts + .06) / (.045 if "scoop" not in art else min(.09, .3 * a.d)))
        if len(tt):
            vd = art.get("vib", vib * (1 - tune) * rng.uniform(.8, 1.15) if a.d > .42 else 0.0); vr = art.get("vib_rate", vib_rate * rng.uniform(.95, 1.05)); vl = art.get("vib_delay", vib_delay * rng.uniform(.85, 1.2) + .08 * min(1.5, a.d))
            if vd:
                rise = np.clip((tt - vl) / max(.08, .3 * min(1.2, a.d)), 0, 1); rise = rise * rise * (3 - 2 * rise); rl = np.clip((a.d + .02 - tt) / .09, 0, 1)
                y[k3:k2] += vd * rise * rl * np.sin(TAU * vr * (tt - vl) + .4 * np.sin(1.3 * tt))
            if art.get("bend"):
                b = sorted(art["bend"]); y[k3:k2] += np.interp(tt / a.d, [q[0] for q in b], [q[1] for q in b])
            if art.get("fall"): x = np.clip((tt - max(.45 * a.d, a.d - .22)) / min(.22, .55 * a.d), 0, 1.4); y[k3:k2] -= art["fall"] * x ** 1.6
            if art.get("slide_from"): y[k3:k2] += art["slide_from"] * np.exp(-tt / min(.07, .3 * a.d))
        prev = a
    if jitter: y += jitter * (.06 * _lp_noise(rng, K, 1.4) + (.03 * _lp_noise(rng, K, 9) + .03 * _lp_noise(rng, K, 70)) * np.clip((y - 36) / 16, .1, 1))      # low notes: jitter faster than the cycle is roughness, not life
    return y

def _timemap(segs, notes, K, lead, V, legato=.09, drift=1.0, cons_max=.17, cons_speed=1.0, seed=0, vowel_only=False):
    """output frame -> source frame. Consonant 1:1 and finished at note.t; only the vowel stretches, by wandering inside its
    stable part (a slow random walk, not a loop); the way out of the vowel 1:1 again. Returns q, on, core, note index, spans."""
    rng = np.random.default_rng(seed + 5); q = np.zeros(K); on = np.zeros(K); core = np.zeros(K); idx = np.zeros(K, int); N = len(notes); spans = []
    C = []
    for i, (a, s) in enumerate(zip(notes, segs)):
        c = 0 if s is None or vowel_only else min(cons_max, s[2] - s[0]) / cons_speed
        if s is not None and i and s.cons == "" and not vowel_only: c = min(c, .03)
        if i: c = min(c, .5 * (a.t - notes[i - 1].t))
        C.append(max(0., c))
    i = 0
    while i < N:
        j = i + 1
        while j < N and segs[j] is None: j += 1               # melisma: following None segments keep this vowel
        s = segs[i]; a, z = notes[i], notes[j - 1]; end = z.t + z.d; nxt = notes[j].t - C[j] if j < N else 1e9; leg = nxt - end < legato or end > nxt
        coda = max(0., s[1] - s[3]); cont = j < N and s.tight and segs[j][0] - s[1] < .02 and segs[j][0] >= s[1] - .02
        closed = _closed(s.syl)
        if vowel_only: coda = 0.
        elif leg and not cont and not closed: coda = 0.
        else: coda = min(coda, .16 if closed else .07, .4 * max(.02, (nxt if leg else end) - a.t))
        ve = (nxt if leg else end + (.4 * coda if closed else 0)) - coda; ve = max(ve, a.t + .03); f = lambda x: int(round((x + lead) / FP))
        k0, k1, k2, k3 = f(a.t - C[i]), f(a.t), f(ve), f(ve + coda)
        k1 = max(k1, k0); k2 = max(k2, k1 + 2); k3 = max(k3, k2)
        vs, vq = s[2] / FP, s[3] / FP; c0 = vs - (k1 - k0) * (1 if C[i] >= (s[2] - s[0]) - 1e-6 else min(cons_speed if C[i] >= min(cons_max, s[2] - s[0]) / cons_speed - 1e-6 else 1.6, 1.6))
        def put(k, v, lvl, co):
            m = (k >= 0) & (k < K); q[k[m]] = v[m]; on[k[m]] = lvl; core[k[m]] = co[m] if isinstance(co, np.ndarray) else co; idx[k[m]] = i
        if k1 > k0: put(np.arange(k0, k1), np.linspace(c0, vs, k1 - k0, endpoint=False), 1, 0.)
        n = k2 - k1; Lv = max(3., vq - vs); hd, tl = min(.38 * Lv, 14.), min(.22 * Lv, 8.)
        if n <= Lv * 1.25: v = np.linspace(vs, vq, n)
        else:
            m = n - int(hd) - int(tl); lo, hi = vs + hd, vq - tl; W = _lp_noise(rng, max(4, m), .9 if hi - lo > 30 else .5); pos = (lo + hi) / 2 + (hi - lo) / 2 * np.tanh(.8 * W) * min(1., drift)
            r = np.clip(np.arange(m) / max(1, min(24, m / 3)), 0, 1); pos = lo + (pos - lo) * r; r2 = np.clip((m - 1 - np.arange(m)) / max(1, min(24, m / 3)), 0, 1); pos = hi + (pos - hi) * r2
            v = np.concatenate([np.linspace(vs, lo, int(hd), endpoint=False), pos, np.linspace(hi, vq, int(tl))])[:n]
        put(np.arange(k1, k1 + len(v)), v, 1, np.minimum(1., (np.arange(len(v)) + 1) / 3.))
        if k3 > k2: put(np.arange(k2, k3), vq + np.arange(k3 - k2) * min(1.6, max(1., (s[1] / FP - vq) / max(1, k3 - k2) if closed else 1.)), 1, 0.)
        for w in range(i, j): spans.append((k0 if w == i else f(notes[w].t), f(notes[w].t) if w > i else k1, f(notes[w + 1].t) if w + 1 < j else k2, k3 if w == j - 1 else f(notes[w + 1].t)))
        i = j
    return q, on, core, idx, spans

_DN = np.random.default_rng(1).standard_normal(65536) * 1e-10
def _nd(x):
    """a -200 dB noise floor: without it every rest fills the filters with denormals and they run ten times slower."""
    d = np.resize(_DN, len(x)); return x + (d if x.ndim == 1 else d[:, None])
def _kw(x):
    """K-weighting-like loudness filter for level matching."""
    x = _nd(np.asarray(x, np.float64)); y = sosfilt(butter(1, 120, "hp", fs=SR, output="sos"), x); return y + 1.0 * sosfilt(butter(1, 1800, "hp", fs=SR, output="sos"), y)

def _expand(segs, notes):
    """give every note its syllable; syl '-' (or missing segments at the end) holds the previous vowel. Too few segments: they repeat."""
    segs = [s if s is None or isinstance(s, Seg) else Seg(*s) for s in segs]; out, k = [], 0
    if len(segs) == len(notes) and not any((a.art or {}).get("syl") in ("-", "~") for a in notes): return segs
    for i, a in enumerate(notes):
        if (a.art or {}).get("syl") in ("-", "~") and i: out.append(None); continue
        out.append(segs[k % len(segs)]); k += 1
    return out

def _borrow(V, segs, all_segs):
    """a devoiced syllable (Japanese fu, shi, tsu) has no vowel to sing: take the vowel of a sister syllable."""
    out = {}
    for s in {x for x in segs if x is not None}:
        a, b = int(s[2] / FP), int(s[3] / FP) + 1; vf = (V.f0[a:b] > 0).mean() if b > a else 0
        if vf < .4:
            c = [o for o in all_segs if o is not None and o is not s and (V.f0[int(o[2] / FP):int(o[3] / FP) + 1] > 0).mean() > .8]
            for want in ([s.vow] if s.vow else []) + list({"u": "oia", "i": "eua", "e": "iao", "o": "uae", "a": "eo"}.get(s.vow, "uoaei")) + [None]:
                m = [o for o in c if want is None or o.vow == want]
                if m: out[s] = max(m, key=lambda o: o[3] - o[2]); break
    return out

def sing(audio, segments, notes, length_s, transpose=0, formant=0.0, breath=.09, gender=0.0, method="auto", porta=.085, overshoot=.5, vib=.42, vib_rate=5.5,
         vib_delay=.24, scoop=.45, jitter=1.0, tune=0.0, legato=.09, open_=.75, tilt=0.0, presence=1.5, air=0.0, level=.16, cons=1.15, inhale=.5, formant_lfo=None,
         keep=1.0, whisper=0.0, lead=0.0, width=0.0, seed=0, vowel_only=False, info=False, detune=0.0, release=.09, borrow_from=None, expr=1.0, comp=.5, human=.006, match=.8):
    V = analyse(audio); notes = sorted(notes, key=lambda a: a.t); rng = np.random.default_rng(seed + 11)
    if not notes: return (np.zeros((n_(length_s), 2), np.float32), {}) if info else np.zeros((n_(length_s), 2), np.float32)
    hr = np.random.default_rng(seed + 23); mp = float(np.mean([a.p for a in notes])); ht = [0.] + [float(hr.normal(0, human)) for _ in notes[1:]]      # timing, and higher notes a little louder
    notes = [Note(a.t + h, max(.03, a.d - h), a.p + transpose + detune / 100, a.v * 10 ** ((.22 * np.clip(a.p - mp, -9, 9) * expr + hr.normal(0, .6) * (human > 0)) / 30), a.art or {}) for a, h in zip(notes, ht)]; segs = _expand(segments, notes); segs[0] = segs[0] or next(s for s in segs if s)
    n = n_(length_s); K = n // HOP + 2; L, A, P, F1 = V.spec()
    q, on, core, idx, spans = _timemap(segs, notes, K, lead, V, legato=legato, seed=seed, vowel_only=vowel_only)
    pc = pitch_curve(notes, K, lead, porta, overshoot, vib, vib_rate, vib_delay, scoop, jitter, tune, seed); f0 = hz(pc)
    fm = np.full(K, formant + 3.2 * gender, float)
    for a, (k0, k1, k2, k3) in zip(notes, spans):
        if "formant" in a.art: fm[max(0, k0):max(0, k3)] += a.art["formant"]
    fm = np.convolve(np.pad(fm, 4, mode="edge"), np.ones(9) / 9, "valid")
    if keep < 1: fm = fm + (pc - V.pitch) * (1 - keep)
    if formant_lfo: fm = fm + formant_lfo[1] * np.sin(TAU * formant_lfo[0] * (np.arange(K) * FP - lead) + (formant_lfo[2] if len(formant_lfo) > 2 else 0))
    r = 2 ** (fm / 12 + .012 * jitter * _lp_noise(rng, K, 1.2) / 1.2)
    # borrowed vowels for devoiced syllables
    bor = _borrow(V, segs, [s for s in (borrow_from or segments) if s is not None])
    qv = q.copy()
    for i, s in enumerate(segs):
        if s in bor:
            o = bor[s]; k1, k2 = spans[i][1], spans[i][2]; k = np.arange(max(0, k1), min(K, k2)); lo, hi = o[2] / FP, o[3] / FP; qv[k] = lo + (hi - lo) * np.clip((q[k] - s[2] / FP) / max(1, (s[3] - s[2]) / FP), 0, 1)
    qi = np.clip(np.round(qv).astype(int), 0, len(V.f0) - 1); vo = np.where(V.f0[qi] > 0, 1., 0.); vo = np.maximum(vo, core); vo = np.convolve(np.pad(vo, 1, mode="edge"), [.25, .5, .25], "valid") * on
    un = on * np.clip(1 - vo, 0, 1)
    # flatten the speech dynamics inside vowels, keep them in consonants
    dbf = V.db[qi]; lv = np.zeros(K); vl = []
    for i, s in enumerate(segs):
        s = s or next(x for x in reversed(segs[:i]) if x); o = bor.get(s, s); a, b = int(o[2] / FP), int(o[3] / FP) + 1; m = float(np.median(V.db[a:b])); vl.append(m); k0, k1, k2, k3 = spans[i]; k = slice(max(0, k0), max(0, k3))
        d = m - dbf[k]; w = np.interp(np.arange(max(0, k0), max(0, k3))[:len(d)], [k0, k1, k1 + 4, k2, max(k2 + 1, k3)], [.0, .15, .8, .8, .1]); lv[k] = np.clip(d, -8, 8) * w
    lv = np.convolve(np.pad(lv, 2, mode="edge"), np.ones(5) / 5, "valid"); base = 10 ** (lv / 20)
    tl = np.zeros(K); env = np.zeros(K)
    for i, (a, (k0, k1, k2, k3)) in enumerate(zip(notes, spans)):
        k = np.arange(max(0, k0), min(K, max(k3, k0 + 1))); u = np.clip((k - k1) / max(1, k2 - k1), 0, 1)
        z = expr * min(1, a.d / .7); sw = z * (2.6 * np.sin(math.pi * np.minimum(1, u * 1.05)) ** .8 - 2.2 * u - 1.4 * np.exp(-u * a.d / .05))      # dB: lean in, bloom, let go
        env[k] = 10 ** (sw / 20); tl[k] = (a.v - .82) * 5.0 + tilt + .55 * sw
        gap = (notes[i + 1].t - (a.t + a.d)) if i + 1 < len(notes) else 1; rl = int(min(release, .35 * a.d) / FP)
        if (gap > legato or i + 1 == len(notes)) and rl > 1: kk = np.arange(max(0, k2 - rl), min(K, k3 + 1)); env[kk] *= np.interp(kk, [k2 - rl, k2, max(k3, k2) + 1], [1, .35 if k3 > k2 else 0, .3 if k3 > k2 else 0])
    env = np.convolve(np.pad(env, 1, mode="edge"), [.25, .5, .25], "valid"); shim = 1 + .04 * jitter * _lp_noise(rng, K, 12) + .06 * jitter * _lp_noise(rng, K, 1.5) + .03 * jitter * _lp_noise(rng, K, 70)
    g = base * vo * env * shim * (1 - whisper)
    why, shift, st = "", np.array([a.p for a in notes]) - V.pitch, np.array([(s2[2] - s2[1]) * FP / max(.02, (bor.get(s, s)[3] - bor.get(s, s)[2])) if s else 1 for s, s2 in zip(segs, spans)])
    if method == "auto":
        wd = np.array([a.d for a in notes]); ms, mt = float(np.average(np.abs(shift), weights=wd)), float(np.average(st, weights=wd))
        method = "psola" if ms < 3 and mt < 3 and np.abs(shift).max() < 6 and not bor and not whisper and abs(formant) < 4 else "world"
        why = f"mean shift {ms:.1f} st, mean vowel stretch {mt:.1f}x -> {method}"
    f0 = np.clip(f0, 25, 4000); F1 = F1.copy()
    for s in {bor.get(x, x) for x in segs if x is not None}:                # LPC loses F1 under the harmonics of a high voice: hold it near what the vowel can be
        if s.vow in _VF: a, b = int(s[0] / FP), int(s[1] / FP) + 1; ty = 1.12 * _VF[s.vow][0]; F1[a:b] = np.where(np.abs(np.log2(F1[a:b] / ty)) < .35, F1[a:b], ty)
    if method == "world":
        h, ph = _harm(n, f0, qv, r, g, L, A, P, F1, breath, open_, tl, 20000., 0.)
        nz = _noise(n, qv, r, base * vo * env * shim, L, A, breath + 20 * whisper, tl, ph, rng, .55 * (1 - whisper), True, f0, F1, open_ * (1 - whisper)); y = h + nz * (1 + 2.2 * whisper)
    else:
        if not hasattr(V, "_mk"): V._mk = _marks(sosfiltfilt(butter(2, 1200, "lp", fs=SR, output="sos"), V.x), V.f0)
        y, ph = _psola(n, V.x, V._mk, V.f0, f0, qv, r, g, rng.random(4096))
        if breath > .02: y = y + _noise(n, qv, r, base * vo * env, L, np.full_like(A, .12), breath, tl, ph, rng)
    # level: every vowel to its velocity, consonants keep their size relative to their own vowel
    kwy = _kw(y); c2 = np.concatenate([[0], np.cumsum(kwy ** 2)]); G = np.ones(K); Gc = np.ones(K); xv = _kw(V.x) if not hasattr(V, "_kx") else V._kx; V._kx = xv; cx = np.concatenate([[0], np.cumsum(xv ** 2)])
    for i, (a, (k0, k1, k2, k3)) in enumerate(zip(notes, spans)):
        s = segs[i] or next(x for x in reversed(segs[:i]) if x); s_ = bor.get(s, s); ia, ib = max(0, k1 * HOP), min(n, max(k1 + 3, min(k2, k1 + 80)) * HOP)
        rm = math.sqrt(max(1e-12, (c2[ib] - c2[ia]) / max(1, ib - ia))) if ib > ia else 1; tg = level * (a.v / .85) ** 1.5
        xa, xb = int(s_[2] * SR), min(len(V.x), int(s_[3] * SR)); rx = math.sqrt(max(1e-12, (cx[xb] - cx[xa]) / max(1, xb - xa))); k = slice(max(0, k0), max(0, max(k3, k0 + 1)))
        G[k] = min(tg / max(rm, 1e-5), 60); Gc[k] = min(tg / max(rx, 1e-5), 20)
    sm = lambda z: np.exp(np.convolve(np.pad(np.log(z), 3, mode="edge"), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, "valid")); G, Gc = sm(G), sm(Gc)
    ks = np.arange(n) / HOP; y = y * np.interp(ks, np.arange(K), G)
    y += _copy(n, V.x, q, un * Gc * env * cons * (.95 if not whisper else 1.15))
    if match: from scipy.signal import fftconvolve; y = fftconvolve(y, _match(V, match))[:n]
    y = _nd(y)
    if comp: y = compress(y, level * 1.5, 1 + 3 * comp)
    if inhale: y += _inhales(V, n, notes, spans, lead, rng, inhale * level, q, r)
    y = _tone(y, presence, air); y = y[:, None] * np.ones(2)
    if width: y = _widen(y, width, seed)
    if abs(on[0]) > 0: y[:240] *= np.linspace(0, 1, 240)[:, None]
    y[-240:] *= np.linspace(1, 0, 240)[:, None]; y = y.astype(np.float32)
    if info: return y, dict(method=method, why=why, shift=shift, stretch=st, borrowed={s.syl: o.syl for s, o in bor.items()}, spans=[tuple(x * FP - lead for x in z) for z in spans])
    return y

def _tone(y, presence, air):
    if presence: y = y + (10 ** (presence / 20) - 1) * sosfilt(butter(1, [2300, 4200], "bp", fs=SR, output="sos"), y)
    if air: y = y + (10 ** (air / 20) - 1) * sosfilt(butter(1, 7500, "hp", fs=SR, output="sos"), y)
    return y

def _widen(y, w, seed=0):
    """decorrelated sides from short random all-pass-ish FIRs; mono sum stays clean."""
    r = np.random.default_rng(seed + 3); m = y.mean(1); k = r.standard_normal(900) * np.exp(-np.arange(900) / 260.); k /= np.sqrt((k ** 2).sum())
    from scipy.signal import fftconvolve
    s = sosfilt(butter(1, 350, "hp", fs=SR, output="sos"), fftconvolve(m, k)[:len(m)]) * w * .7; return np.stack([m + s, m - s], 1)

def _inhales(V, n, notes, spans, lead, rng, amp, q, r):
    """a short breath in before a phrase when there is room: noise through the mouth shape of the coming vowel."""
    out = np.zeros(n); prev = -9.; L, A, P, F1 = V.spec()
    for a, sp in zip(notes, spans):
        s = sp[0] * FP - lead; gap = s - prev; prev = a.t + a.d
        if gap < .42: continue
        D = min(.3, gap * .45) * rng.uniform(.75, 1.1); K = int(D / FP); m = K * HOP; i = n_(s - D - .03 + lead)
        if i < 0 or i + m > n or K < 12: continue
        kv = min(len(q) - 1, sp[1] + 8); u = np.linspace(0, 1, K); g = np.minimum(1, u / .55) ** 1.5 * np.minimum(1, (1 - u) / .25)
        b = _noise(m, np.full(K, q[kv]), np.full(K, 1.12), g, L, A, 1e3, np.full(K, 1.5), None, rng, 0); b = sosfilt(butter(2, 700, "hp", fs=SR, output="sos"), b)
        rs = np.sqrt((b ** 2).mean()) + 1e-9; out[i:i + m] += b / rs * .16 * amp
    return out

@njit(cache=True, fastmath=True)
def _comp(x, th, ratio, at, rl):
    e = 0.0; o = np.empty_like(x)
    for i in range(len(x)):
        a = abs(x[i]); c = at if a > e else rl; e += (a - e) * c; o[i] = x[i] * ((th / e) ** (1 - 1 / ratio) if e > th else 1.0)
    return o
def compress(x, thresh=.25, ratio=3.0, attack=.003, release=.09):
    """peak-following compressor (mono or stereo-linked); used on every sung line so vowels sit like a record vocal."""
    k = lambda t: 1 - math.exp(-1 / (t * SR)); x = np.asarray(x, np.float64)
    if x.ndim == 1: return _comp(x, thresh, ratio, k(attack), k(release))
    m = np.abs(x).max(1) + 1e-12; return x * (_comp(m, thresh, ratio, k(attack), k(release)) / m)[:, None]

# =====================================================================================================================
# checking
# =====================================================================================================================
def track(audio, notes, transpose=0, start=0.0):
    """cents error per note: median pitch over the settled middle of each note vs the score (Praat autocorrelation)."""
    import parselmouth
    x = np.asarray(audio, float); x = x.mean(1) if x.ndim == 2 else x; res = []
    for a in notes:
        f = float(hz(a.p + transpose)); i, j = n_(a.t + start - .01), n_(a.t + a.d + start + .01); y = x[max(0, i):j]
        if len(y) < int(.05 * SR): res.append(np.nan); continue
        y = np.pad(y, 2400); pt = parselmouth.Sound(y, SR).to_pitch_ac(.004, max(28, f / 2.4), 15, False, .01, .3, .045, .35, .14, min(6000, f * 2.2)); v = pt.selected_array["frequency"]; t = pt.xs() - .05
        w = v[(t > min(.12, .35 * a.d)) & (t < a.d * .9) & (v > 0)]; w = w if len(w) > 2 else v[v > 0]; res.append(float(1200 * np.log2(np.median(w) / f)) if len(w) else np.nan)
    return np.array(res)

# =====================================================================================================================
# many voices, carriers, vocoder, talkbox, tuning
# =====================================================================================================================
def _parts(chord_notes):
    """[(t, d, [pitches])] -> one Note list per voice; Note lists pass through."""
    if chord_notes and isinstance(chord_notes[0], (tuple,)) and not isinstance(chord_notes[0], Note):
        m = max(len(c[2]) for c in chord_notes); return [[Note(c[0], c[1], _p(sorted(map(_p, c[2]))[min(i, len(c[2]) - 1)]), .8, {}) for c in chord_notes] for i in range(m)]
    return [list(x) for x in chord_notes]

def harmonise(audio, segments, chord_notes, length_s, doubles=1, spread=.75, human=.012, detune=7.0, formants=.5, gains=None, seed=0, **kw):
    V = analyse(audio); parts = _parts(chord_notes); rng = np.random.default_rng(seed + 101); out = np.zeros((n_(length_s), 2)); M = len(parts) * doubles
    for i in range(M):
        ns = parts[i % len(parts)]; off = 0 if i == 0 else rng.normal(0, human); j = rng.normal(0, human * .4, len(ns))
        nn = [Note(max(0, a.t + off + q), a.d + rng.normal(0, human), a.p, a.v, a.art) for a, q in zip(ns, j)]
        fo = kw.get("formant", 0); fo = fo[i % len(fo)] if isinstance(fo, (list, tuple)) else fo; k = dict(kw); k["formant"] = fo + rng.normal(0, formants); k["vib_rate"] = kw.get("vib_rate", 5.5) * rng.uniform(.9, 1.1); k.setdefault("inhale", .4 if i == 0 else 0); k["cons"] = kw.get("cons", 1.0) * (1 if i == 0 else .45)
        y = sing(V, segments, nn, length_s, seed=seed + 17 * i, detune=kw.get("detune", 0) + (0 if i == 0 else rng.normal(0, detune)), **{a: b for a, b in k.items() if a != "detune"})[:, 0]
        pan = 0 if M == 1 else spread * ((2 * (((i * 2) % M) + (1 if i * 2 >= M and M % 2 == 0 else 0)) / max(1, M - 1)) - 1); g = 1 if gains is None else gains[i % len(gains)]
        out += y[:, None] * np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)]) * math.sqrt(2) * g / M ** .55
    return out.astype(np.float32)

@njit(cache=True, fastmath=True)
def _saw(f, amp, ph0, fmax, bright, square):
    """additive band-limited saw/pulse at a per-sample frequency: exact, no aliasing."""
    n = len(f); o = np.zeros(n); p = ph0
    for i in range(n):
        p += 6.283185307179586 * f[i] / SR
        if p > 6.283185307179586: p -= 6.283185307179586
        if amp[i] <= 1e-6: continue
        H = min(400, int(fmax / f[i])); c = math.cos(p); s = math.sin(p); zc = c; zs = s; y = 0.0; w = 1.0
        for h in range(1, H + 1):
            if not square or h % 2 == 1: y += zs * w / h
            t = zc * c - zs * s; zs = zc * s + zs * c; zc = t; w *= bright
        o[i] = y * amp[i]
    return o

def buzz_carrier(notes, length_s, octaves=(-12, 0, 12), detune=6.0, hum=.12, bright=.992, square=False, porta=.05, vib=.15, seed=0, width=.6, level=.3, fmax=15000, tune=0.0, attack=.02, release=.12):
    """the lit-up mains carrier: detuned band-limited saws following the notes (mono line or chords) plus the 50 Hz hum of the flat."""
    n = n_(length_s); K = n // HOP + 2; rng = np.random.default_rng(seed + 31); out = np.zeros((n, 2)); ks = np.arange(n) / HOP; notes = sorted(notes, key=lambda a: (a.t, a.p)); lines = []
    for a in notes:                                          # greedy voice allocation
        for l in lines:
            if a.t >= l[-1].t + l[-1].d - .06 and a.t > l[-1].t + .02: l.append(a); break
        else: lines.append([a])
    for li, l in enumerate(lines):
        amp = np.zeros(K)
        for a in l:
            k = np.arange(max(0, int(a.t / FP) - 2), min(K, int((a.t + a.d + release) / FP) + 2)); u = k * FP - a.t; amp[k] = np.maximum(amp[k], (a.v / .85) * np.clip(u / attack + .2, 0, 1) * np.clip((a.d + release - u) / release, 0, 1))
        for oi, oc in enumerate(octaves):
            for side in (-1, 1):
                pc = pitch_curve(l, K, 0, porta, .3, vib, 5.3, .3, 0, .5, tune, seed + li * 7 + oi); f = np.interp(ks, np.arange(K), hz(pc + oc + side * detune / 100 * rng.uniform(.6, 1.2)))
                y = _saw(f, np.interp(ks, np.arange(K), amp), rng.uniform(0, TAU), fmax, bright, square); pan = side * width; out += y[:, None] * np.array([1 - max(0, pan), 1 + min(0, pan)]) * .5 / len(octaves)
    if hum: h = _saw(np.full(n, 50.0), np.ones(n), 0., 5000, .97, False); out += (hum * h * np.interp(ks, np.arange(K), .25 + .75 * np.minimum(1, amp)))[:, None]
    return (out * level).astype(np.float32)

@njit(cache=True, fastmath=True)
def _band(m, cL, cR, bm, bc, at, rl, slow, flat, floor, oL, oR, gain):
    z = np.zeros((6, 2)); e = 0.0; s = floor * floor; n = len(m)
    for i in range(n):
        x = m[i]                                             # two cascaded band-passes (transposed DF2) on each input
        y = bm[0] * x + z[0, 0]; z[0, 0] = -bm[1] * y + z[0, 1]; z[0, 1] = -bm[0] * x - bm[2] * y; x = y
        y = bm[0] * x + z[1, 0]; z[1, 0] = -bm[1] * y + z[1, 1]; z[1, 1] = -bm[0] * x - bm[2] * y
        a = abs(y); e += (a - e) * (at if a > e else rl)
        x = cL[i]; y = bc[0] * x + z[2, 0]; z[2, 0] = -bc[1] * y + z[2, 1]; z[2, 1] = -bc[0] * x - bc[2] * y; x = y
        yl = bc[0] * x + z[3, 0]; z[3, 0] = -bc[1] * yl + z[3, 1]; z[3, 1] = -bc[0] * x - bc[2] * yl
        x = cR[i]; y = bc[0] * x + z[4, 0]; z[4, 0] = -bc[1] * y + z[4, 1]; z[4, 1] = -bc[0] * x - bc[2] * y; x = y
        yr = bc[0] * x + z[5, 0]; z[5, 0] = -bc[1] * yr + z[5, 1]; z[5, 1] = -bc[0] * x - bc[2] * yr
        s += (.5 * (yl * yl + yr * yr) - s) * slow; g = e * gain * (1 - flat + flat / math.sqrt(s + floor * floor)); oL[i] += yl * g; oR[i] += yr * g

def _bp(f, bw):                                              # constant-peak biquad band-pass: b0, a1, a2 (b1 = 0, b2 = -b0)
    w = TAU * min(f, .46 * SR) / SR; al = math.sin(w) * math.sinh(math.log(2) / 2 * bw * w / math.sin(w)); return np.array([al / (1 + al), -2 * math.cos(w) / (1 + al), (1 - al) / (1 + al)])

def vocoder(modulator, carrier, bands=28, lo=90, hi=11000, attack=.002, release=.022, shift=0.0, flat=.85, sib=.6, noise=.25, level=.16, seed=0):
    m = np.asarray(modulator, np.float64); m = m.mean(1) if m.ndim == 2 else m; c = to_stereo(carrier).astype(np.float64); n = min(len(m), len(c)); m, c = _nd(m[:n]), _nd(c[:n])
    fc = np.geomspace(lo, hi, bands); bw = math.log2(hi / lo) / (bands - 1) * 1.15; oL, oR = np.zeros(n), np.zeros(n); k = lambda t: 1 - math.exp(-1 / (t * SR)); fl = 3e-4 + .02 * float(np.sqrt((c ** 2).mean())); cL, cR = np.ascontiguousarray(c[:, 0]), np.ascontiguousarray(c[:, 1])
    for f in fc:
        rl = max(release, 1.2 / f); _band(m, cL, cR, _bp(f, bw), _bp(f * 2 ** (shift / 12), bw), k(max(attack, .35 / f)), k(rl), k(.04), flat, fl, oL, oR, 1.6)
    y = np.stack([oL, oR], 1); a, b = _lvl(m), _lvl(y.mean(1)); y *= a / max(b, 1e-6)
    if sib or noise:                                         # hiss and stops bypass the bands: this is what keeps words readable
        h = sosfilt(butter(3, 4800, "hp", fs=SR, output="sos"), m); l = sosfilt(butter(2, [200, 3000], "bp", fs=SR, output="sos"), m); lp = butter(1, 45, fs=SR, output="sos")
        eh, el = np.sqrt(np.maximum(0, sosfilt(lp, h * h))), np.sqrt(np.maximum(0, sosfilt(lp, l * l))); g = np.clip((eh / (el + 1e-4) - .35) / .5, 0, 1); g = sosfilt(butter(1, 60, fs=SR, output="sos"), g)
        w = np.random.default_rng(seed).standard_normal((n, 2)); w = sosfilt(butter(2, [3500, 11000], "bp", fs=SR, output="sos"), w, axis=0); w /= w.std() + 1e-9
        y += (sib * h * g)[:, None] + noise * w * (eh * g)[:, None]
    return (y * level / max(1e-6, _lvl(y.mean(1)))).astype(np.float32) if level else y.astype(np.float32)

def _lvl(x):
    """level of the sounding parts (mean of the loudest 40 % of 50 ms blocks, K-weighted)."""
    x = np.asarray(x, float); x = x.mean(1) if x.ndim == 2 else x; k = _kw(x); b = len(k) // 2400
    if b < 1: return float(np.sqrt((k ** 2).mean() + 1e-16))
    r = np.sort((k[:b * 2400].reshape(b, 2400) ** 2).mean(1))[::-1]; return float(np.sqrt(r[:max(1, int(.4 * b))].mean() + 1e-16))

_VF = {"a": (820, 1250, 2700, 3600, 4700), "i": (310, 2300, 3050, 3750, 4900), "u": (340, 950, 2450, 3500, 4600), "e": (500, 2000, 2700, 3650, 4800), "o": (480, 850, 2600, 3500, 4600),
       "ae": (720, 1750, 2600, 3600, 4700), "er": (480, 1350, 1750, 3400, 4500), "y": (310, 1750, 2300, 3400, 4500), "m": (260, 1050, 2200, 3300, 4300), "n": (280, 1500, 2500, 3400, 4500)}
_VB = (80, 95, 130, 180, 250); _VG = {"m": (1, .06, .03, .01, .005), "n": (1, .08, .05, .02, .01)}
_VOWDB = {"a": (0, -5, -14, -18, -26), "i": (0, -14, -13, -17, -26), "u": (0, -12, -26, -30, -38), "e": (0, -10, -13, -17, -26), "o": (0, -7, -24, -28, -34), "ae": (0, -6, -11, -16, -24), "er": (0, -8, -11, -22, -30), "y": (0, -10, -14, -22, -30)}

@njit(cache=True, fastmath=True)
def _fbank(x, F, G, BW, hop):
    """parallel state-variable band-passes with moving centre frequencies (TPT: stays stable while it sweeps)."""
    n = len(x); K, M = F.shape; o = np.zeros(n); s1 = np.zeros(M); s2 = np.zeros(M)
    for i in range(n):
        u = i / hop; k = min(K - 2, int(u)); u -= k; y = 0.0
        for m in range(M):
            f = F[k, m] + (F[k + 1, m] - F[k, m]) * u; g = math.tan(math.pi * min(f, .45 * SR) / SR); R = BW[m] / f; a1 = 1 / (1 + g * (g + R)); v3 = x[i] - s2[m]; v1 = a1 * (s1[m] + g * v3); v2 = s2[m] + g * v1
            s1[m] = 2 * v1 - s1[m]; s2[m] = 2 * v2 - s2[m]; y += R * v1 * (G[k, m] + (G[k + 1, m] - G[k, m]) * u) * (-1.0 if m % 2 else 1.0)
        o[i] = y
    return o

def talkbox(carrier, vowels, glide=.07, size=0.0, drive=1.5, tone=5200, mix=1.0, level=.16):
    c = _nd(to_stereo(carrier).astype(np.float64)); n = len(c); K = n // HOP + 2; t = np.arange(K) * FP
    if isinstance(vowels, str): v = _path(vowels); vowels = [(i * n / SR / len(v), q) for i, q in enumerate(v)]
    ev = sorted((float(a), w if w in _VF else _path(w)[0]) for a, w in vowels); idx = np.clip(np.searchsorted([e[0] for e in ev], t + 1e-9) - 1, 0, None); sc = 2 ** (size / 12)
    F = np.array([_VF[e[1]] for e in ev])[idx] * sc; G = 10 ** (np.array([_VOWDB.get(e[1], (0, -24, -30, -40, -46)) for e in ev])[idx] / 20.); k = max(1, int(glide / FP)); w = np.hanning(k + 2)[1:-1]; w /= w.sum()
    sm = lambda X: np.stack([np.convolve(np.pad(X[:, j], (k // 2, k - 1 - k // 2), mode="edge"), w, "valid") for j in range(X.shape[1])], 1); F, G = np.exp(sm(np.log(F))), sm(G); out = np.zeros((n, 2))
    for ch_ in (0, 1):
        x = np.tanh(drive * c[:, ch_] / max(1e-6, 3 * c.std())) if drive else c[:, ch_]; x = np.diff(x, prepend=0) * 4 + x * .25      # horn driver into a tube: lows gone, edge up
        out[:, ch_] = _fbank(np.ascontiguousarray(x), F, G, np.array(_VB, float), HOP)
    out = sosfilt(butter(2, tone, fs=SR, output="sos"), sosfilt(butter(1, 140, "hp", fs=SR, output="sos"), out, axis=0), axis=0); out = np.tanh(out / max(1e-6, 4 * out.std()) * 1.6)
    out *= level / max(1e-6, _lvl(out)); return (mix * out + (1 - mix) * c).astype(np.float32)

SCALES = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10), "mixolydian": (0, 2, 4, 5, 7, 9, 10), "dorian": (0, 2, 3, 5, 7, 9, 10), "majpent": (0, 2, 4, 7, 9), "minpent": (0, 3, 5, 7, 10), "chromatic": tuple(range(12))}
def hardtune(audio, target="G major", speed=0.0, transpose=0, formant=0.0, method="auto", breath=.08, amount=1.0, formant_lfo=None, level=.16, seed=0, match=.6):
    V = analyse(audio); K = len(V.f0); n = len(V.x); on = V.f0 > 0; k = np.arange(K); src = np.interp(k, k[on], midi(V.f0[on])) + transpose if on.any() else np.full(K, 57.)
    if np.isscalar(target) and not isinstance(target, str) or (isinstance(target, str) and re.fullmatch(r"[A-G][#b]*-?\d", target)): tg = np.full(K, _p(target))
    elif isinstance(target, str):
        root, sc = target.split(); pcs = {(int(_p(root + "4")) + s) % 12 for s in SCALES[sc]}; grid = np.array([m for m in range(12, 120) if m % 12 in pcs]); sm = _med(src, 5); tg = np.zeros(K); cur = None
        for i in range(K):                                   # nearest scale note with 0.35 st of hysteresis so it steps, not chatters
            if cur is None or not on[i] or abs(sm[i] - cur) > np.min(np.abs(grid - sm[i])) + .35: cur = grid[np.argmin(np.abs(grid - sm[i]))]
            tg[i] = cur
    else:
        ns = sorted(target, key=lambda a: a.t); tg = np.full(K, float(ns[0].p))
        for a in ns: tg[k * FP >= a.t - .03] = a.p
    a = 1 - math.exp(-FP / max(1e-4, speed)); y = np.empty(K); s = tg[0]
    for i in range(K): s = tg[i] if (i and on[i] and not on[i - 1]) or speed <= 0 else s + (tg[i] - s) * a; y[i] = s
    y = src + (y - src) * amount; f0 = np.clip(hz(y), 30, 3000); sh = float(np.mean(np.abs(y - (src - transpose))[on])) if on.any() else 0
    fm = np.full(K, float(formant)) + (formant_lfo[1] * np.sin(TAU * formant_lfo[0] * k * FP) if formant_lfo else 0); r = 2 ** (fm / 12); L, A, P, F1 = V.spec(); q = k.astype(float); vo = np.convolve(np.pad(on * 1., 1, mode="edge"), [.25, .5, .25], "valid"); rng = np.random.default_rng(seed)
    if method == "auto": method = "psola" if sh < 3.5 else "world"
    if method == "world": h, ph = _harm(n, f0, q, r, vo, L, A, P, F1, breath, .5, np.zeros(K), 20000., 0.); z = h + _noise(n, q, r, vo, L, A, breath, np.zeros(K), ph, rng, f0=f0, F1=F1)
    else:
        if not hasattr(V, "_mk"): V._mk = _marks(sosfiltfilt(butter(2, 1200, "lp", fs=SR, output="sos"), V.x), V.f0)
        z, ph = _psola(n, V.x, V._mk, V.f0, f0, q, r, vo, np.full(4096, .5))
    z += _copy(n, V.x, q, 1 - vo)
    if match: from scipy.signal import fftconvolve; z = fftconvolve(z, _match(V, match))[:n]
    z *= level / max(1e-6, _lvl(z)); return fade((z[:, None] * np.ones(2)).astype(np.float32), .003, .005)

def robot(audio, note="G3", **kw):
    """one pitch, no inflection: the appliance reading its manual."""
    return hardtune(audio, _p(note), **kw)

# =====================================================================================================================
# vowel bank: single glottal cycles of the real voice as an oscillator
# =====================================================================================================================
_WORDS = {"doom": ("d", "u u m"), "gah": ("g", "a"), "dap": ("d", "ae p"), "dih": ("d", "i"), "bwoww": ("b", "u o a a o u"), "bwow": ("b", "u o a o u"), "wah": ("", "u a"), "wow": ("", "u a u"), "yoi": ("", "i o i"), "ooh": ("", "u"), "aah": ("", "a"), "mmm": ("", "m"), "ow": ("", "a u"), "ghost": ("g", "er p")}
_TECH = {"slap": "doom", "ghost": "ghost", "pop": "dap", "finger": "dih", "ham": "dih", "pick": "dih", "slide": "wow", "harm": "ooh"}
def _path(s):
    s = s.strip().lower()
    if s in _WORDS: return [v for v in _WORDS[s][1].split() if v != "p"]
    if " " in s or "-" in s: return [v for q in re.split("[ -]+", s) for v in _path(q)]
    if s in _VF: return [s]
    for a, b in (("oo", "u"), ("ou", "u"), ("ee", "i"), ("ah", "a"), ("eh", "e"), ("ih", "i"), ("oh", "o"), ("w", "u"), ("y", "i")): s = s.replace(a, b)
    v = [c for c in s if c in _VF]; return v or ["a"]

class Bank:
    """vowel -> envelope row, formants and one averaged glottal cycle (2048 samples). .L .A .P .F dict-indexed by vowel; .f0 source pitch."""
    def __init__(s): s.L, s.A, s.P, s.F, s.cycle, s.f0 = {}, {}, {}, {}, {}, 200.0
def _minph(L, d=1.0):
    cep = np.fft.irfft(L * .5); w = np.zeros(NFFT); w[0] = w[NFFT // 2] = 1; w[1:NFFT // 2] = 2; fr = np.arange(NFFT // 2 + 1) * BINHZ; r = np.random.default_rng(9); kn = np.arange(0, 25000, 700.)
    return np.imag(np.fft.rfft(cep * w)) + d * np.interp(fr, kn, r.normal(0, 1.2, len(kn))) * np.clip((fr - 500) / 2500, 0, 1)

def builtin_vowels():
    """a formant-model bank, for when there is no recording at hand (a chesty, slightly robotic voice)."""
    B = Bank(); fr = np.arange(NFFT // 2 + 1) * BINHZ; B.f0 = 110.0
    for v, F in _VF.items():
        g = np.array(_VG[v]) if v in _VG else 10 ** (np.array(_VOWDB[v]) / 20); H = sum(a / np.sqrt(1 + ((fr - f) / (b / 2)) ** 2) for a, f, b in zip(g, F, _VB)); H = H / (1 + (fr / 5500) ** 2) + 2e-4; H *= np.minimum(1, (fr + 60) / 220)
        L = 2 * np.log(H); B.L[v], B.P[v], B.A[v], B.F[v] = L, _minph(L), np.clip(.02 + (fr / 9000) ** 1.5, 0, .9), np.array(F[:3], float)
    return B

def vowels(audio, segments):
    """vowel bank taken from the recording: for each vowel the most stable stretch of its longest syllable; the rest is filled in
    from the nearest vowel or the built-in model."""
    import parselmouth
    V = analyse(audio); L, A, P, F1 = V.spec(); B = builtin_vowels(); own = {}; M, C, nov, son = _feat(V); B.f0 = float(hz(V.pitch)); B.real = []
    for s in segments:
        s = s if isinstance(s, Seg) else Seg(*s); a, b = int(s[2] / FP), int(s[3] / FP); vv = s.vow or "a"
        if b - a >= 5 and (V.f0[a:b] > 0).mean() > .9 and (vv not in own or b - a > own[vv][1] - own[vv][0]): own[vv] = (a, b)
    snd = parselmouth.Sound(V.x, SR).to_formant_burg(FP, 5, 5600, .025, 50); ref = None; x = V.x; mk = _marks(sosfiltfilt(butter(2, 1200, "lp", fs=SR, output="sos"), x), V.f0)
    for v, (a, b) in own.items():
        w = min(b - a, 12); c = min(range(a, b - w + 1), key=lambda i: nov[i:i + w].mean() - .02 * son[i:i + w].mean()); r = slice(c, c + w); l = L[r].mean(0).astype(float); l -= np.log(np.exp(l[8:200]).sum()); f = np.array([np.nanmedian([snd.get_value_at_time(q, k * FP) for k in range(c, c + w)]) for q in (1, 2, 3)])
        ty = np.array(_VF.get(v, _VF["a"])[:3], float) * 1.1; f = np.where(np.isfinite(f) & (np.abs(np.log2(np.maximum(f, 1) / ty)) < .5), f, ty)
        B.L[v], B.A[v], B.P[v], B.F[v] = l, A[r].mean(0).astype(float), _minph(l), f; B.real.append(v)
        ms = mk[(mk >= c * HOP) & (mk < (c + w) * HOP)]; cy = [np.interp(np.linspace(i, j, 2048, endpoint=False), np.arange(i, j + 1), x[i:j + 1]) for i, j in zip(ms, ms[1:]) if 60 < j - i < 900]
        if cy: y = np.mean(cy, 0); y = y - y.mean(); y -= np.linspace(y[0], y[-1], 2048) - np.linspace(y[0], y[-1], 2048).mean(); B.cycle[v] = (y / (np.abs(y).max() + 1e-9)).astype(np.float32)
    ref = np.mean([np.log(np.exp(B.L[v][8:200]).sum()) for v in B.real]) if B.real else 0
    for v in B.L:
        if v not in B.real: B.L[v] = B.L[v] - np.log(np.exp(B.L[v][8:200]).sum()) + ref
    return B

def _morph(La, Fa, Lb, Fb, u):
    """envelope between two vowels with the formants actually moving (frequency-warped cross-fade)."""
    fr = np.arange(NFFT // 2 + 1) * BINHZ; Fm = np.exp((1 - u) * np.log(Fa) + u * np.log(Fb)); hi = 6000.
    g = lambda F: np.interp(fr, np.concatenate([[0], np.maximum.accumulate(Fm + np.arange(3)), [hi, 24000]]), np.concatenate([[0], np.maximum.accumulate(F + np.arange(3)), [hi, 24000]]))
    return (1 - u) * np.interp(g(Fa), fr, La) + u * np.interp(g(Fb), fr, Lb)

def osc(notes, length_s, bank=None, vowel="a", formant=0.0, keep=1.0, breath=.1, attack=.012, release=.07, porta=.05, vib=.25, vib_rate=5.4, open_=.5, drive=0.0, sub=0.0, growl=None, wobble=None,
        consonants=True, tune=0.0, jitter=1.0, level=.16, seed=0, bright=0.0, map_tech=False, steps=8, tone=0):
    B = bank or builtin_vowels(); n = n_(length_s); K = n // HOP + 2; notes = sorted(notes, key=lambda a: a.t); rng = np.random.default_rng(seed + 3)
    if not notes: return np.zeros((n, 2), np.float32)
    pc = pitch_curve(notes, K, 0, porta, .3, vib, vib_rate, .22, 0.0, jitter, tune, seed); rows, pos = [], {}; q = np.zeros(K); g = np.zeros(K); tl = np.full(K, bright); cl = np.zeros(n)
    def rowset(path):
        key = tuple(path)
        if key not in pos:
            s0 = len(rows)
            for a, b in zip(path, path[1:] or path): rows.extend([(a, b, u / steps) for u in range(steps)])
            rows.append((path[-1], path[-1], 0.)); pos[key] = (s0, len(rows) - 1)
        return pos[key]
    for i, a in enumerate(notes):
        w = (a.art or {}).get("syl"); w = w if w else _TECH.get(a.art.get("tech"), "doom") if map_tech else None
        if map_tech and a.art.get("growl"): w = "bwoww"
        co = _WORDS[w][0] if w in _WORDS else (re.match("[^aeiouwy]*", w).group()[:1] if w and w not in _VF else ""); pth = _path(w or vowel); stop = w in _WORDS and _WORDS[w][1].endswith(" p"); p0, p1 = rowset(pth)
        nt = notes[i + 1].t if i + 1 < len(notes) else 1e9; e = min(a.t + a.d, nt); leg = nt - (a.t + a.d) < .02; rl = .018 if stop else release; k0, k1 = int(round(a.t / FP)), int(round((e + (0 if leg else rl)) / FP)); k = np.arange(max(0, k0), min(K, k1 + 1))
        if not len(k): continue
        u = np.clip((k * FP - a.t) / max(.03, e - a.t), 0, 1); span = min(1., .34 / max(.05, a.d)) if len(pth) > 1 and w not in ("bwoww", "bwow") else 1.; x = np.clip(u / span, 0, 1) ** .8
        if wobble: x = .5 - .5 * np.cos(TAU * wobble[0] * (k * FP - a.t)); x = x * wobble[1]
        q[k] = p0 + (p1 - p0) * x; am = np.clip((k * FP - a.t) / attack + (.25 if co else 0), 0, 1) * (1 - .22 * np.clip((k * FP - a.t) / .5, 0, 1)) * np.clip((e + (0 if leg else rl) - k * FP) / max(rl, .012), 0, 1); amp = (a.v / .85) ** 1.4; g[k] = np.maximum(am * amp, 0); tl[k] += (a.v - .82) * 6
        if co and consonants:
            i0 = n_(a.t); f, bw, du, am_ = {"d": (3300, 2600, .012, .5), "g": (1700, 1100, .02, .55), "b": (500, 500, .012, .6), "t": (4500, 3500, .02, .6), "k": (2000, 1300, .026, .6), "p": (900, 900, .016, .5)}.get(co, (3000, 2000, .01, .2)); m = n_(du * 3); z = rng.standard_normal(m) * np.exp(-np.arange(m) / (du * SR)); z = sosfilt(butter(1, [max(80, f - bw / 2), f + bw / 2], "bp", fs=SR, output="sos"), z); z = z / (np.abs(z).max() + 1e-9) * am_ * amp; i0 = max(0, i0 - n_(.006)); m = min(m, n - i0)
            if m > 0: cl[i0:i0 + m] += z[:m]
    g = np.convolve(np.pad(g, 1, mode="edge"), [.25, .5, .25], "valid"); L = np.array([B.L[a] if u == 0 or a == b else _morph(B.L[a], B.F[a], B.L[b], B.F[b], u) for a, b, u in rows]); A = np.array([(1 - u) * B.A[a] + u * B.A[b] for a, b, u in rows]); P = np.array([_minph(l) for l in L]); F1 = np.array([(1 - u) * B.F[a][0] + u * B.F[b][0] for a, b, u in rows])
    if len(L) == 1: L, A, P, F1 = (np.repeat(z, 2, 0) for z in (L, A, P, F1))
    fm = formant + (pc - float(midi(B.f0))) * (1 - keep); r = 2 ** (fm / 12 + .01 * jitter * _lp_noise(rng, K, 1.3)); f0 = np.clip(hz(pc), 22, 5000); sh = 1 + jitter * (.03 * _lp_noise(rng, K, 5) + .03 * _lp_noise(rng, K, 60) * np.clip((pc - 40) / 14, 0, 1))
    if growl: sh = sh * (1 - growl[1] * (.5 + .5 * np.sin(TAU * growl[0] * np.arange(K) * FP)))
    g_ = g * sh; L32, A32, P32 = L.astype(np.float32), A.astype(np.float32), P.astype(np.float32); h, ph = _harm(n, f0, q, r, g_, L32, A32, P32, F1, breath, open_, tl, 18000., 0.); y = h + _noise(n, q, r, g_, L32, A32, breath, tl, ph, rng)
    y = _nd(y)
    if tone: y = sosfilt(butter(2, tone, fs=SR, output="sos"), y)
    y /= max(1e-9, _lvl(y))
    if drive: y = np.tanh(y * .5 * (1 + drive)) / math.tanh(.5 * (1 + drive)) * 1.2 if drive < 8 else np.tanh(y * drive)
    y += cl * 1.6
    if sub: ks = np.arange(n) / HOP; f = np.interp(ks, np.arange(K), f0); s = np.sin(TAU * np.cumsum(f) / SR) * np.clip((165 - f) / 60, .15, 1); y = sosfilt(butter(2, 90, "hp", fs=SR, output="sos"), y) + sub * 1.7 * np.tanh(1.4 * s) * np.interp(ks, np.arange(K), np.minimum(1.2, g))
    y *= level / max(1e-9, _lvl(y)); y = compress(y, level * 2.2, 3, .004, .08); return fade((y[:, None] * np.ones(2)).astype(np.float32), .002, .005)

def vocal_bass(notes, length_s, bank=None, formant=-3.0, sub=.6, drive=.35, level=.2, **kw):
    kw = {**dict(map_tech=True, vib=.2, porta=.035, breath=.0, open_=0., release=.05, attack=.006, tone=2600), **kw}; return osc(notes, length_s, bank, formant=formant, sub=sub, drive=drive, level=level, **kw)

# =====================================================================================================================
# chops, stutter, consonant percussion
# =====================================================================================================================
class Chops:
    """a syllable sampler. .segs, .names; play() below."""
    def __init__(s, V, segs): s.V, s.segs = V, [x if isinstance(x, Seg) else Seg(*x) for x in segs]; s.names = [x.syl for x in s.segs]; s._memo = {}
    def pick(s, i, a, choice, rng):
        w = (a.art or {}).get("chop", (a.art or {}).get("syl")); w = w if w is not None else (choice[i % len(choice)] if isinstance(choice, (list, tuple)) and len(choice) else None)
        if isinstance(w, (int, np.integer)): return int(w) % len(s.segs)
        if isinstance(w, str):
            m = [j for j, x in enumerate(s.segs) if x.syl == w or x.cons + x.vow == w] or [j for j, x in enumerate(s.segs) if x.vow == w]
            if m: return m[rng.integers(len(m))]
        return int(rng.integers(len(s.segs))) if choice == "random" else i % len(s.segs)
    def play(s, notes, length_s, choice="rr", keep=1.0, gate=1.0, pan=0.0, seed=0, vowel_only=False, attack_cons=True, **kw):
        """notes -> stereo. Every note is its own cut: polyphony is fine. choice 'rr' | 'random' | list of indexes/syllables; per note art chop=."""
        rng = np.random.default_rng(seed + 7); out = np.zeros((n_(length_s), 2)); kw = {**dict(vib=.12, scoop=0., porta=.02, inhale=0, release=.02, comp=.3, expr=.4), **kw}
        for i, a in enumerate(notes):
            j = s.pick(i, a, choice, rng); d = max(.03, a.d * gate); ld = .18; key = (j, round(d, 3), round(a.p, 2), round(a.v, 1), keep, vowel_only, i % 3, tuple(sorted((k, str(v)) for k, v in {**kw, **a.art}.items())))
            if key not in s._memo:
                if len(s._memo) > 400: s._memo.clear()
                s._memo[key] = sing(s.V, [s.segs[j]], [Note(ld, d, a.p, a.v, {k: v for k, v in a.art.items() if k not in ("syl", "chop", "pan")})], d + ld + .22, keep=keep, seed=seed + i % 3, vowel_only=vowel_only, borrow_from=s.segs, **kw)[:, 0]
            y = s._memo[key]; i0 = n_(a.t - ld); o = max(0, -i0); m = min(len(y) - o, len(out) - i0 - o)
            if m > 0: p_ = np.clip(pan * (1 if i % 2 else -1) + a.art.get("pan", 0), -1, 1); out[i0 + o:i0 + o + m] += y[o:o + m, None] * np.array([math.cos((p_ + 1) * math.pi / 4), math.sin((p_ + 1) * math.pi / 4)]) * math.sqrt(2)
        return fade(out.astype(np.float32), .001, .004)
def chops(audio, segments): return Chops(analyse(audio), segments)

@njit(cache=True, fastmath=True)
def _stut(n, x, f, a, v, dur, tmax):
    out = np.zeros(n); ph = 1.0; N = len(x)
    for i in range(n):
        ph += f[i] / SR
        if ph >= 1.0:
            ph -= 1.0; fr = ph * SR / f[i]; T = SR / f[i]; w = min(max(0., (f[i] - 9) / 22), 1.); T_ = min(T, dur * (1 - w) + (v - a) * w + 1e-9 if T > 4000 else T); o0 = a + (v - a) * w; fd = min(.22 * T_, 240.); L = int(T_ + fd) + 1
            for j in range(L):
                k = i + j
                if k >= n: break
                u = j + fr; s = o0 + u; si = int(s)
                if si >= N - 1 or si < 0: break
                g = .5 - .5 * math.cos(math.pi * u / fd) if u < fd else (.5 + .5 * math.cos(math.pi * (u - T_) / fd) if u > T_ else 1.0)
                if u > T_ + fd: g = 0.0
                out[k] += g * (x[si] * (1 - (s - si)) + x[si + 1] * (s - si))
    return out

def stutter(audio, segment, note, length_s, start_rate=4.0, hold=.3, curve=1.6, level=.16, formant_keep=.35, bank=None, release=.03, seed=0):
    """repeat a syllable faster and faster until it is a tone at exactly `note`. hold = share of the time spent on the finished pitch."""
    V = analyse(audio); s = segment if isinstance(segment, Seg) else Seg(*segment); n = n_(length_s); ft = float(hz(_p(note))); t = np.arange(n) / n; u = np.clip(t / max(1e-6, 1 - hold), 0, 1) ** curve; f = start_rate * (ft / start_rate) ** u
    a, e = max(0, int((s[0] + .0) * SR)), int(s[1] * SR); vs, ve = int(s[2] * SR), int(s[3] * SR); mk = _marks(sosfiltfilt(butter(2, 1200, "lp", fs=SR, output="sos"), V.x), V.f0); c = (vs + ve) // 2; c = int(mk[np.argmin(np.abs(mk - c))]) - 4
    y = _stut(n, V.x, f, float(a), float(c), float(e - a), 0.); y /= max(1e-6, _lvl(y))
    if formant_keep:                                         # the finished tone also gets the real vowel's formants, faded in as pitch appears
        g = np.clip((np.log2(f) - math.log2(45)) / 2.2, 0, 1); K = n // HOP + 2; B = bank or vowels(V, [s]); vw = s.vow if s.vow in B.L else "a"; kf = np.interp(np.arange(K) * HOP, np.arange(n), f); L = np.repeat(B.L[vw][None], 2, 0).astype(np.float32); A = np.repeat(B.A[vw][None], 2, 0).astype(np.float32); P = np.repeat(B.P[vw][None], 2, 0).astype(np.float32)
        h, _ = _harm(n, np.maximum(25, kf), np.zeros(K), np.ones(K), np.ones(K), L, A, P, np.full(2, B.F[vw][0]), .05, 0., np.zeros(K), 16000., 0.); h /= max(1e-9, _lvl(h[-n // 4:])); y = y * (1 - formant_keep * g) + h * g * formant_keep
    e = np.sqrt(np.maximum(0, sosfiltfilt(butter(1, 7, fs=SR, output="sos"), _kw(y) ** 2))); y = y * np.clip(1 / np.maximum(e, .05), .5, 5) ** np.interp(f, [8, 30], [0, .9])      # the climb must not sag
    y = compress(y * level, level * 2, 4, .002, .06); return fade((y[:, None] * np.ones(2)).astype(np.float32), .002, release)

def _s_end(s): return int(s[3] / FP)
def consonants(audio, segments, tail=.012):
    """one-shot percussion from the real mouth: {'k': [mono...], 't': ..., 'ch', 'p', 's', 'sh', 'ts', 'f', 'h', ...}, trimmed to the burst, high-passed, peak 0.9."""
    V = analyse(audio); out = {}; hp = sosfiltfilt(butter(2, 180, "hp", fs=SR, output="sos"), V.x)
    for s in segments:
        c = getattr(s, "cons", ""); c = {"c": "k", "q": "k", "ky": "k", "py": "p"}.get(c, c)
        if c not in ("k", "t", "ch", "p", "s", "sh", "ts", "f", "h", "j", "z", "st", "x"): continue
        a, b = int(s[0] * SR), min(len(hp), int((s[2] + tail) * SR)); y = hp[max(0, a - 480):b].copy(); e = np.convolve(np.abs(y), np.ones(96) / 96, "same")
        if len(y) < 700 or e.max() < 1e-3: continue
        if c in ("k", "t", "p", "ch", "ts"): d = np.diff(np.log(e + 2e-3), prepend=np.log(e[0] + 2e-3)); d = np.convolve(d, np.ones(192), "same"); i = max(0, int(np.argmax(d * (e < e.max() * .9))) - 200)
        else: i = max(0, int(np.argmax(e > .12 * e.max())) - 60)
        vo = V.f0[max(0, (a - 480 + i) // HOP + 2):_s_end(s)] > 0; j = int(np.argmax(vo)) if vo.any() else len(vo); y = y[i:][:min((j + 2) * HOP + 200, n_({"k": .07, "t": .06, "p": .06}.get(c, .16)))]      # stop where the voice starts
        if len(y) < 400: continue
        out.setdefault(c, []).append(fade(y / (np.abs(y).max() + 1e-9) * .9, .0008, min(.02, .4 * len(y) / SR)))
    return out

def perc(notes, length_s, kit, pitch=0.0, vary=.6, decay=None, crush=0.0, level=1.0, seed=0):
    """play a consonants() kit: each Note's art syl names the sound ('k','t','ch'...; a list falls through to what exists), v = level, art pan. p is ignored."""
    rng = np.random.default_rng(seed); out = np.zeros((n_(length_s), 2), np.float32); names = list(kit); cnt = {}
    for a in notes:
        c = (a.art or {}).get("syl", names[0]); c = next((x for x in ([c] if isinstance(c, str) else c) if x in kit), names[0]); i = cnt[c] = cnt.get(c, -1) + 1; y = kit[c][i % len(kit[c])]; r = 2 ** ((pitch + a.art.get("pitch", 0) + rng.normal(0, vary)) / 12)
        y = np.interp(np.arange(0, len(y) - 1, r), np.arange(len(y)), y); y = y * np.exp(-np.arange(len(y)) / (decay * SR)) if decay else y; y = np.tanh(y * (1 + 5 * crush)) if crush else y
        out = place(out, fade(y * (a.v ** 1.5) * level * rng.uniform(.92, 1.05), .0005, .004), a.t, 1.0, a.art.get("pan", 0))[:n_(length_s)]
    return out

# =====================================================================================================================
# the character
# =====================================================================================================================
MUSIC_VOICE = {
    "offduty": dict(formant=2.4, breath=.1, presence=2.5, air=1.0, vib=.45, porta=.08),
    "bassline": dict(formant=-4.0, breath=.06, vib=.12, porta=.03, scoop=0., open_=0., inhale=0, expr=.4, comp=1.0),
    "whisper": dict(whisper=1.0, formant=1.0, breath=.5, presence=3.0, air=-2.0, inhale=.8, comp=1.0, cons=1.0),
    "choir": dict(breath=.14, vib=.35, porta=.11, scoop=.6, presence=0., air=-1.5, inhale=.4, release=.18),
    "huge": dict(formant=.8, breath=.08, vib=.35, presence=3.0, air=0.5, comp=1.0),
    "instrumental": dict(vowel_only=True, formant=-.5, breath=.05, vib=.55, vib_delay=.12, porta=.13, presence=0., air=0., inhale=0, open_=1.0, expr=1.3, release=.12)}

def music_voice(audio, segments, notes, length_s, preset="offduty", transpose=0, seed=0, level=.16, **over):
    """the third character in one call -> (n,2)."""
    V = analyse(audio); kw = {**MUSIC_VOICE[preset], **over}; N = [Note(a.t, a.d, a.p + transpose, a.v, a.art) for a in sorted(notes, key=lambda a: a.t)]; n = n_(length_s); hum = kw.pop("hum", None)
    if preset == "offduty":
        dbl = kw.pop("double", .3); ld = sing(V, segments, N, length_s, seed=seed, **kw)
        c = buzz_carrier(N, length_s, (-12, 12), hum=.18 if hum is None else hum, seed=seed, vib=.2); v = vocoder(ld, c, 30, sib=.15, noise=.1, level=0); v = sosfilt(butter(2, 170, "hp", fs=SR, output="sos"), v, axis=0); v *= _lvl(ld) / max(1e-6, _lvl(v))
        y = ld + dbl * v
    elif preset == "bassline":
        m = np.median([a.p for a in N]); o = -12 * math.ceil((m - 39.5) / 12) if m > 39.5 else 0; N = [Note(a.t, a.d, a.p + o, a.v, a.art) for a in N]; y = sing(V, segments, N, length_s, seed=seed, **kw).astype(float); K = n // HOP + 2; ks = np.arange(n) / HOP
        f = np.interp(ks, np.arange(K), hz(pitch_curve(N, K, 0, kw["porta"], .5, kw["vib"], 5.5, .24, 0., 1., 0., seed))); sg = np.clip((165 - f) / 60, .15, 1); g = np.zeros(K)
        for a in N: k = np.arange(max(0, int(a.t / FP)), min(K, int((a.t + a.d) / FP) + 6)); g[k] = np.maximum(g[k], (a.v / .85) * np.clip((k * FP - a.t) / .012 + .1, 0, 1) * np.clip((a.t + a.d + .025 - k * FP) / .03, 0, 1))
        y = np.tanh(y / level * .9) * level * 1.2; y = sosfilt(butter(2, 95, "hp", fs=SR, output="sos"), y, axis=0) + (.42 * np.sqrt(level / .16) * np.tanh(1.3 * sg * np.sin(TAU * np.cumsum(f) / SR)) * np.interp(ks, np.arange(K), g))[:, None]
    elif preset == "whisper":
        y = sing(V, segments, N, length_s, seed=seed, **kw); y = _widen(y, .5, seed) + .1 * sing(V, segments, N, length_s, seed=seed, **{**kw, "whisper": 0., "breath": .7, "cons": 0., "inhale": 0})
    elif preset == "choir":                                  # singers of different sizes, a third of them an octave down
        lo = [Note(a.t, a.d, a.p - 12, a.v, a.art) for a in N]; f = kw.pop("formant", 0.0)
        y = harmonise(V, segments, [N, lo, N, N], length_s, doubles=max(1, kw.pop("voices", 8) // 4), spread=.95, human=.02, detune=14, formants=.7, gains=(1, .95, .9, .9), seed=seed, formant=(f - .5, f - 3., f + 2.2, f - 1.8), **kw)
    elif preset == "huge":
        y = harmonise(V, segments, [N, [Note(a.t, a.d, a.p - 12, a.v, a.art) for a in N], N, [Note(a.t, a.d, a.p + 12, a.v * .8, a.art) for a in N]], length_s, spread=.8, human=.009, detune=9, gains=(1.25, .8, .8, .35), seed=seed, **kw)
        c = buzz_carrier(N, length_s, (-12, 0, 7), hum=.12 if hum is None else hum, seed=seed); v = vocoder(y, c, 32, sib=.3, level=0); v *= _lvl(y) / max(1e-6, _lvl(v)); y = y + .5 * v; g = level * 2.6; y = compress(g * np.tanh(y / g * 1.25), level * 1.6, 3)
    elif preset == "instrumental":
        y = sing(V, segments, N, length_s, seed=seed, **kw); y = sosfilt(butter(2, 3800, fs=SR, output="sos"), y, axis=0); y = _widen(y, .35, seed)
    y = np.asarray(y, np.float64); y *= level / max(1e-6, _lvl(y)); return fade(y.astype(np.float32), .001, .005)

# =====================================================================================================================
def _test_source():
    f = os.environ.get("KW_SPEECH")
    if not f: raise SystemExit("this test needs a recording of someone speaking one line: set KW_SPEECH=line.mp3 (and KW_WORDS to its text)")
    return os.path.abspath(f), os.environ.get("KW_LANG", "en"), os.environ.get("KW_WORDS")

def _selftest():
    import time, sys
    sys.stdout.reconfigure(encoding="utf-8"); src, lang, text = _test_source(); V = analyse(src); S = syllables(V, text, lang); G = Grid(100, t0=.3); T = G.seq(THEME, transpose=-12); L = G.sec(28.5); bad = []
    print("source", os.path.basename(src), "pitch %.1f" % V.pitch, len(S), "syllables", [s.syl for s in S]); G2 = Grid(108, t0=.15); R = G2.seq(RIFF); B = vowels(V, S); C = chops(V, S); K = consonants(V, S); phr = T[:7]; Lp = 4.6
    arp = G2.seq([(i * .5, .42, a, .8) for i, a in enumerate("G3 B3 D4 E4 G4 E4 D4 B3".split() * 2)])
    only = sys.argv[1:]
    def run(name, fn, notes=None, mx=60):
        if only and not any(o in name for o in only): return
        t = time.time(); y = fn(); dt = time.time() - t; pk = float(np.abs(y).max()); ok = np.isfinite(y).all() and y.dtype == np.float32 and y.ndim == 2 and .05 < pk < 1.6 and np.abs(np.diff(y[:, 0])).max() < .9; msg = ""
        if notes:
            c = track(y, notes); c = c[[a.d > .15 for a in notes]]; ok = ok and np.nanmedian(np.abs(c)) < 15 and np.nanmax(np.abs(c)) < mx; msg = f"cents median {np.nanmedian(np.abs(c)):.1f} max {np.nanmax(np.abs(c)):.0f}"
        save(f"out/demo/voice/{name}.flac", y); print(f"{'ok ' if ok else 'BAD'} {name:16s} {dt:5.1f}s peak {pk:.2f} level {_lvl(y):.3f} {msg}", flush=True); bad.extend([] if ok else [name]); return y
    run("01_offduty", lambda: music_voice(V, S, T, L, "offduty", double=.3, hum=.18), T); run("02_plain", lambda: sing(V, S, T, L), T)
    e = os.path.join(WORK, "voices", "raw", "tts", "en_plain.mp3")
    if os.path.exists(e): E = analyse(e); SE = syllables(E, None, "en"); run("03_english", lambda: sing(E, SE, T, L, transpose=0), T)
    run("04_vocal_bass", lambda: vocal_bass(R, G2.sec(8.5), B), [a for a in R if a.art.get("tech") != "ghost"]); run("05_choir", lambda: music_voice(V, S, phr, Lp, "choir")); run("06_huge", lambda: music_voice(V, S, phr, Lp, "huge"))
    for i, k in enumerate(("bassline", "whisper", "instrumental")): run(f"{7 + i:02d}_{k}", lambda: music_voice(V, S, phr, Lp, k), None if k != "instrumental" else phr)
    run("10_chops", lambda: C.play(arp, G2.sec(8.5), gate=.9), arp); run("11_stutter", lambda: stutter(V, S[min(7, len(S) - 1)], "G4", 3.0)); run("12_robot", lambda: robot(V, "G3")[:n_(4)])
    ln = T[:7]; run("13_talkbox", lambda: talkbox(buzz_carrier(ln, Lp, (0,), hum=0), [(a.t, s.vow or "a") for a, s in zip(ln, S)]), ln); run("14_vocoder", lambda: vocoder(V.x[:n_(4.2)], buzz_carrier([Note(.05, 4.0, a, .8) for a in (43, 55, 59, 62, 66)], 4.2)))
    k = list(K); run("15_perc", lambda: perc([Note(.1 + i * .139, .1, 60, .6 + .4 * (i % 4 == 0), {"syl": [["k", "t"], ["ch", "s"], ["t", "k"], ["ch", "s"]][i % 4]}) for i in range(16)], 2.6, K)); run("16_harmonise", lambda: harmonise(V, S[:4], [(.3 + i * .9, .88, c.split()) for i, c in enumerate(("G3 B3 D4", "E3 G3 B3", "C3 E3 G3", "D3 F#3 A3"))], 4.2))
    y = stutter(V, S[min(7, len(S) - 1)], "G4", 3.0)[n_(2.3):n_(2.9), 0]; Z = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 19)); f = float(hz(67)); i = int(f * (1 << 19) / SR); w = 300; pk = (i - w + int(Z[i - w:i + w].argmax())) * SR / (1 << 19); print("stutter lands %.2f cents from G4" % (1200 * math.log2(pk / f))); assert abs(1200 * math.log2(pk / f)) < 2
    assert not bad, bad; print("voice self-test passed")

if __name__ == "__main__": _selftest()
