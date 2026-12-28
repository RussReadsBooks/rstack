"""Voiceover generator: one Kokoro clip per narration line in inputs/script.md.

Writes public/vo/sNN-LL.wav and src/vo.json ({scene: [{text, file, sec}]}).
Uses phrase-level speed modulation, targeted IPA emphasis, per-phrase gain accents,
and exact pause stitching calibrated to Russell's voice memo and micro-audio notes.

Run after editing the script:
  ~/repos/esmv-video/.tts/venv/bin/python scripts/make_vo.py [voice] [speed_scale]
"""
import json
import os
import pathlib
import re
import sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = pathlib.Path(__file__).resolve().parent.parent
TTS = pathlib.Path(os.environ.get("KOKORO_DIR", pathlib.Path.home() / "repos/esmv-video/.tts"))
VOICE = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
SPEED_SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0

# Phrase-level delivery blueprint:
# Each entry is (phrase_text, speed, pause_after_ms, extra_phoneme_fixes, gain_db).
LINE_BLUEPRINTS = {
    ("1", 0): [
        ("Ask AI for a figure,", 1.16, 200, [], 0.0),
        ("and you get slop.", 1.06, 0, [], 0.0),
    ],
    ("1", 1): [
        ("deslop-figures fixes it in one shot.", 1.12, 0, [], 0.0),
    ],
    ("2", 0): [
        # Crisp 3-syllable staccato enunciation of "mat-plot-lib"
        ("Over thirty-five matplotlib helpers,", 1.20, 300, [(r"mˈætplɑːtlˌɪb", "mˈæt plˈɑːt lˌɪb")], 0.0),
        ("twenty graphical linting rules,", 1.28, 240, [], 0.0),
        ("and bundled fonts that never break across Windows, Mac, or Linux.", 1.24, 0, [], 0.0),
    ],
    ("2", 1): [
        ("Zero overlapping labels,", 1.28, 250, [], 0.0, None),
        ("zero clipped axes,", 1.28, 140, [], 0.0, None),
        ("and zero chartjunk.", 1.20, 440, [], 0.0, None),
        # Smooth, unbroken single-breath flow (collapse Kokoro's 270ms dip after "survive")
        ("Every figure comes out ready to survive a tough design review.", 1.24, 0, [], 0.0, 40),
    ],
    ("3", 0): [
        ("Forty years of Edward Tufte and classic graphics,", 1.24, 260, [], 0.0),
        # Slightly slower with clear "fif-TEEN" enunciation
        ("plus Russell Newman's fifteen years in aerospace.", 1.15, 0, [(r"fˈɪftiːn", "fˌɪftˈiːn")], 0.0),
    ],
    ("4", 0): [
        ("deslop-figures is a free, MIT-licensed skill inside the rstack plugin,", 1.24, 220, [], 0.0),
        ("working offline in every major coding agent.", 1.28, 0, [], 0.0),
    ],
    ("4", 1): [
        # Continuous smooth "Install Russell Newman's rstack," (no pause between Russell & Newman's)
        ("Install Russell Newman's rstack,", 1.14, 220, [(r"ɹˈʌsəl nˈuːmənz", "ɹˌʌsəlnˈuːmənz")], 0.0, 35),
        ("and never fix a figure by hand again.", 1.07, 0, [(r"ɐɡˈɛn", "əɡˈɛːn")], 0.0),
    ],
}
DEFAULT_SPEED = 1.24

# Pre-phonemize spelling hints only where Kokoro drops a syllable or merges a hyphenated word.
SAY = [
    (r"\bdeslop-figures\b", "deslop figures"),
    (r"\bTufte-inspired\b", "Tufte inspired"),
    (r"\bMIT-licensed\b", "MIT licensed"),
]

# Exact IPA phoneme fixes applied after phonemization, before synthesis (is_phonemes=True).
PHONEME_FIXES = [
    (r"\bklˈaɪ\b", "sˌiːˌɛlˈaɪ"),
    (r"\btˈʌft\b", "tˈʌfti"),
    (r"\bwˈɪlk\b", "wˈɪlkə"),
    (r"mˈætplətlˌɪb", "mˈætplɑːtlˌɪb"),
    (r"dˈɛsləp", "dˌiːslˈɑːp"),
    (r"dˈɛsləpfˌɪɡ", "dˌiːslˈɑːpfˌɪɡ"),
    (r"ˈɑːɹstˈæk", "ˈɑːɹstˌæk"),
    (r"ˈæksᵻz", "ˈæksiːz"),
    (r"ɡˈɪt hˈʌb", "ɡˈɪthˌʌb"),
    # Prevent "for a" collapsing into a swallowed schwa before a consonant
    (r"\bfɚɹə\b", "fɔːɹ ɐ"),
    (r"\bfɚɹɐ\b", "fɔːɹ ɐ"),
]


def trim_silence(audio: np.ndarray, sr: int, thresh: float = 0.008, pad_ms: float = 18.0) -> np.ndarray:
    """Trim Kokoro's leading/trailing dead air to a crisp broadcast pad with click-free fades."""
    idx = np.flatnonzero(np.abs(audio) > thresh)
    if len(idx) == 0:
        return audio
    pad = int(sr * pad_ms / 1000.0)
    lo = max(0, int(idx[0]) - pad)
    hi = min(len(audio), int(idx[-1]) + pad)
    trimmed = audio[lo:hi].copy()
    fade = min(int(sr * 0.005), len(trimmed) // 4)
    if fade > 1:
        ramp = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, fade)))
        trimmed[:fade] *= ramp
        trimmed[-fade:] *= ramp[::-1]
    return trimmed


def smooth_internal_gaps(audio: np.ndarray, sr: int, max_gap_ms: float, thresh_db: float = -36.0) -> np.ndarray:
    """Collapse any unwanted long silence dip inside a single continuous phrase."""
    win = int(sr * 0.01)
    n = len(audio) // win
    if n < 10:
        return audio
    rms = np.sqrt(np.mean(audio[: n * win].reshape(n, win) ** 2, axis=1))
    silent = (20.0 * np.log10(rms + 1e-9)) < thresh_db
    min_run = int(round((max_gap_ms + 30) / 10.0))
    keep_half = int(sr * (max_gap_ms / 2000.0))
    xfade = int(sr * 0.012)

    cuts = []
    i = 0
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            if (j - i) >= min_run and i > 0 and j < n:
                cuts.append((i * win, j * win))
            i = j
        else:
            i += 1
    if not cuts:
        return audio

    out = audio[: cuts[0][0] + keep_half]
    for idx, (s, e) in enumerate(cuts):
        nxt_start = max(s + keep_half, e - keep_half)
        nxt_end = cuts[idx + 1][0] + keep_half if idx + 1 < len(cuts) else len(audio)
        tail = audio[nxt_start:nxt_end]
        ov = min(xfade, len(out), len(tail))
        if ov > 1:
            t = np.linspace(0, 1, ov)
            blend = out[-ov:] * (0.5 * (1 + np.cos(np.pi * t))) + tail[:ov] * (0.5 * (1 - np.cos(np.pi * t)))
            out = np.concatenate([out[:-ov], blend, tail[ov:]])
        else:
            out = np.concatenate([out, tail])
    return out


def synth_phrase(
    kokoro: Kokoro,
    text: str,
    speed: float,
    extra_fixes: list,
    gain_db: float = 0.0,
    max_gap_ms: float | None = None,
) -> tuple[np.ndarray, int, str]:
    spoken = text
    for pat, rep in SAY:
        spoken = re.sub(pat, rep, spoken)
    phonemes = kokoro.tokenizer.phonemize(spoken, "en-us")
    for pat, rep in PHONEME_FIXES + extra_fixes:
        phonemes = re.sub(pat, rep, phonemes)
    if "CLI" in text:
        assert "sˌiːˌɛlˈaɪ" in phonemes, f"CLI not fixed: {text!r} -> {phonemes}"
    if "Tufte" in text:
        assert "tˈʌfti" in phonemes, f"Tufte not fixed: {text!r} -> {phonemes}"
    if "Wilke" in text:
        assert "wˈɪlkə" in phonemes, f"Wilke not fixed: {text!r} -> {phonemes}"
    audio, sr = kokoro.create(phonemes, voice=VOICE, speed=speed, lang="en-us", is_phonemes=True)
    audio = trim_silence(audio, sr, pad_ms=18.0)
    if max_gap_ms is not None:
        audio = smooth_internal_gaps(audio, sr, max_gap_ms)
    if gain_db != 0.0:
        audio = np.clip(audio * (10.0 ** (gain_db / 20.0)), -0.95, 0.95)
    return audio, sr, phonemes


scenes, cur = {}, None
for line in (ROOT / "inputs/script.md").read_text().splitlines():
    m = re.match(r"## (\d+)\.", line)
    if m:
        cur = m.group(1)
        scenes[cur] = []
    elif cur and line.startswith(">"):
        scenes[cur].append(line[1:].strip())

kokoro = Kokoro(str(TTS / "kokoro-v1.0.onnx"), str(TTS / "voices-v1.0.bin"))
out = ROOT / "public/vo"
out.mkdir(parents=True, exist_ok=True)
for f in out.glob("*.wav"):
    f.unlink()

manifest = {}
for s, lines in scenes.items():
    manifest[s] = []
    for i, text in enumerate(lines):
        blueprint = LINE_BLUEPRINTS.get((s, i))
        if blueprint:
            chunks = []
            ph_parts = []
            sr = 24000
            for entry in blueprint:
                phrase, spd, pause_ms, extra, gain_db = entry[:5]
                max_gap = entry[5] if len(entry) > 5 else None
                adj_spd = round(spd * SPEED_SCALE, 3)
                chunk, sr, ph = synth_phrase(kokoro, phrase, adj_spd, extra, gain_db, max_gap)
                chunks.append(chunk)
                tag = f"[{adj_spd:.2f}x{f' +{gain_db:.1f}dB' if gain_db else ''}]"
                ph_parts.append(f"{tag} {ph}")
                if pause_ms > 0:
                    chunks.append(np.zeros(int(sr * pause_ms / 1000.0), dtype=np.float32))
                    ph_parts.append(f"<{pause_ms}ms>")
            audio = np.concatenate(chunks)
            ph_log = " ".join(ph_parts)
        else:
            adj_spd = round(DEFAULT_SPEED * SPEED_SCALE, 3)
            audio, sr, ph_log = synth_phrase(kokoro, text, adj_spd, [])

        name = f"s{int(s):02d}-{i:02d}.wav"
        sf.write(out / name, audio, sr)
        manifest[s].append({"text": text, "file": f"vo/{name}", "sec": round(len(audio) / sr, 3)})
        print(f"  {name} ({len(audio)/sr:4.2f}s) | {ph_log}")

(ROOT / "src/vo.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
total = sum(l["sec"] for v in manifest.values() for l in v)
print(f"\n{VOICE} (phrase-paced x{SPEED_SCALE:.2f}): {sum(len(v) for v in manifest.values())} clips, {total:.1f}s of speech")
