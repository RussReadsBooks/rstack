"""Synthesized music and sound effects with NumPy (no licensed external audio needed).

Writes public/music/{beat,tension,hit,whoosh,stamp,chime}.wav.
Run: ~/repos/esmv-video/.tts/venv/bin/python scripts/make_music.py
"""
import pathlib
import numpy as np
import soundfile as sf

SR = 44100
BPM = 122
BEAT = 60 / BPM
OUT = pathlib.Path(__file__).resolve().parent.parent / "public/music"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(19)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def place(track, clip, at):
    i = int(at * SR)
    n = min(len(clip), len(track) - i)
    if n > 0:
        track[i : i + n] += clip[:n]


def norm(x, peak=0.88):
    m = np.max(np.abs(x))
    return x / m * peak if m > 0 else x


def note(n):
    return 440 * 2 ** ((n - 69) / 12)


# Drum one-shots
tt = t(0.42)
kick = np.sin(2 * np.pi * np.cumsum(48 + 130 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 7.5)
tt = t(0.055)
hat = np.diff(rng.standard_normal(len(tt) + 1)) * np.exp(-tt * 75) * 0.24
tt = t(0.18)
clap = lowpass(rng.standard_normal(len(tt)), 3200) * np.exp(-tt * 24) * 0.85

# Upbeat energetic groove: 48 bars (~94s) in D minor -> Bb -> F -> C
BARS = 48
beat = np.zeros(int(BARS * 4 * BEAT * SR) + SR)
duck = np.ones_like(beat)
chords = [[62, 65, 69], [58, 62, 65], [60, 65, 69], [60, 64, 67]]  # Dm Bb F C
roots = [50, 46, 41, 48]  # D3 Bb2 F2 C3
arp = [0, 1, 2, 1, 2, 0, 2, 1]

for bar in range(BARS):
    for b in range(4):
        at = (bar * 4 + b) * BEAT
        place(beat, kick, at)
        i = int(at * SR)
        n = int(0.24 * SR)
        duck[i : i + n] = np.minimum(duck[i : i + n], 1 - 0.65 * np.exp(-np.arange(n) / SR * 15))
        place(beat, hat, at + BEAT / 2)
        if b in (1, 3):
            place(beat, clap * 0.48, at)
    root = roots[(bar // 2) % 4]
    chord = chords[(bar // 2) % 4]
    for e in range(8):
        f = note(root + (12 if e in (1, 5, 7) else 0))
        tt = t(BEAT / 2)
        saw = sum(np.sin(2 * np.pi * f * k * tt) / k for k in range(1, 6))
        place(beat, saw * np.exp(-tt * 6.5) * 0.2, bar * 4 * BEAT + e * BEAT / 2)
        # Subtle crisp pluck arpeggio for forward momentum
        if bar >= 4:
            pf = note(chord[arp[e]] + 12)
            pluck = (np.sin(2 * np.pi * pf * tt) + 0.35 * np.sin(2 * np.pi * pf * 2 * tt)) * np.exp(-tt * 14)
            place(beat, pluck * 0.09, bar * 4 * BEAT + e * BEAT / 2)

# Warm stereo-like detuned pad
pad = np.zeros_like(beat)
for c in range(BARS // 2):
    tt = t(8 * BEAT)
    env = np.minimum(1, tt / 0.5) * np.minimum(1, (8 * BEAT - tt) / 0.5)
    tone = sum(np.sin(2 * np.pi * note(n) * d * tt) for n in chords[c % 4] for d in (0.997, 1.003))
    place(pad, tone * env * 0.045, c * 8 * BEAT)
pad = lowpass(pad, 1900)
mix = (beat + pad) * duck * 0.58 + beat * 0.42
sf.write(OUT / "beat.wav", norm(mix), SR)

# Tension opener (14 s): low pulsing drone with subtle tick
tt = t(14)
drone = (np.sin(2 * np.pi * 58.3 * tt) + 0.45 * np.sin(2 * np.pi * 87.3 * tt)) * 0.25 * np.minimum(1, tt / 1.2)
tick_t = t(0.025)
tick = np.sin(2 * np.pi * 2200 * tick_t) * np.exp(-tick_t * 220)
for s in np.arange(0.5, 13.5, 0.5):
    place(drone, tick * 0.35, s)
sf.write(OUT / "tension.wav", norm(drone, 0.72), SR)

# Hit: deep title boom
tt = t(1.5)
boom = np.sin(2 * np.pi * np.cumsum(40 + 95 * np.exp(-tt * 13)) / SR) * np.exp(-tt * 2.8)
boom += lowpass(rng.standard_normal(len(tt)), 1000) * np.exp(-tt * 10) * 0.55
sf.write(OUT / "hit.wav", norm(boom), SR)

# Whoosh: scene sweep
tt = t(0.55)
env = np.sin(np.pi * tt / 0.55) ** 2
whoosh = lowpass(rng.standard_normal(len(tt)), 2600) * env
sf.write(OUT / "whoosh.wav", norm(whoosh, 0.48), SR)

# Stamp variations: 5 punchy thuds with subtle pitch variation for the 5 red defects
for idx, pitch in enumerate((1.08, 1.03, 0.99, 0.95, 0.90)):
    tt = t(0.16)
    st = np.sin(2 * np.pi * np.cumsum((68 + 185 * np.exp(-tt * 46)) * pitch) / SR) * np.exp(-tt * 24)
    st += lowpass(rng.standard_normal(len(tt)), 1800) * np.exp(-tt * 38) * 0.38
    sf.write(OUT / f"thud{idx}.wav", norm(st, 0.74), SR)

# Ascending pentatonic bubble/marimba pops (F5, G5, A5, C6, D6, F6 — in key with Dm/Bb/F/C beat)
for idx, midi in enumerate((77, 79, 81, 84, 86, 89)):
    tt = t(0.24)
    f0 = note(midi)
    # Soft pitch-up attack gives a tactile wooden bubble-pop feel (no harsh metal ding)
    freq = f0 * (1 - 0.14 * np.exp(-tt * 95))
    pop_wav = (
        np.sin(2 * np.pi * np.cumsum(freq) / SR) * 0.72
        + np.sin(2 * np.pi * np.cumsum(freq * 2) / SR) * 0.18 * np.exp(-tt * 24)
    ) * np.exp(-tt * 14) * np.minimum(1, tt / 0.005)
    sf.write(OUT / f"pop{idx}.wav", norm(pop_wav, 0.68), SR)

# Swipe: soft airy squeegee sweep for A -> B slide wipes
tt = t(0.24)
env = np.sin(np.pi * tt / 0.24) ** 1.6
noise = rng.standard_normal(len(tt))
swipe = (lowpass(noise, 4200) - lowpass(noise, 950)) * env
sf.write(OUT / "swipe.wav", norm(swipe, 0.42), SR)

# Click: crisp tactile mechanical mouse-click (press + micro-release) for GitHub Star
tt = t(0.065)
click = np.zeros_like(tt)
p1 = t(0.014)
snap1 = (lowpass(rng.standard_normal(len(p1)), 5200) + np.sin(2 * np.pi * 2400 * p1) * 0.5) * np.exp(-p1 * 340)
p2 = t(0.012)
snap2 = (lowpass(rng.standard_normal(len(p2)), 4600) + np.sin(2 * np.pi * 1900 * p2) * 0.4) * np.exp(-p2 * 380)
place(click, snap1, 0.0)
place(click, snap2 * 0.72, 0.032)
sf.write(OUT / "click.wav", norm(click, 0.80), SR)

# Sparkle: warm ascending major-9th arpeggio bloom when GitHub Star lights up gold
tt = t(0.75)
sparkle = np.zeros_like(tt)
for k, midi in enumerate((74, 81, 86, 88, 93)):
    nt = t(0.55)
    tone = (np.sin(2 * np.pi * note(midi) * nt) + 0.25 * np.sin(2 * np.pi * note(midi + 12) * nt)) * np.exp(-nt * 7.5) * np.minimum(1, nt / 0.006)
    place(sparkle, tone * (0.42 - k * 0.04), k * 0.038)
sf.write(OUT / "sparkle.wav", norm(sparkle, 0.62), SR)

# Riser: gentle upward swell for Books energy convergence
tt = t(0.58)
riser_f = np.linspace(220, 660, len(tt))
riser = np.sin(2 * np.pi * np.cumsum(riser_f) / SR) * (tt / 0.58) ** 1.8 * np.exp(-np.maximum(0, tt - 0.48) * 28) * 0.35
riser += lowpass(rng.standard_normal(len(tt)), 2200) * (tt / 0.58) ** 2 * np.exp(-np.maximum(0, tt - 0.48) * 25) * 0.45
sf.write(OUT / "riser.wav", norm(riser, 0.50), SR)

# Keep stamp and chime for backwards compatibility
tt = t(0.16)
stamp = np.sin(2 * np.pi * np.cumsum(70 + 180 * np.exp(-tt * 45)) / SR) * np.exp(-tt * 24)
stamp += lowpass(rng.standard_normal(len(tt)), 1800) * np.exp(-tt * 38) * 0.4
sf.write(OUT / "stamp.wav", norm(stamp, 0.75), SR)

tt = t(0.65)
chime = (
    np.sin(2 * np.pi * note(74) * tt) * 0.55
    + np.sin(2 * np.pi * note(81) * tt) * 0.35
    + np.sin(2 * np.pi * note(86) * tt) * 0.20
) * np.exp(-tt * 5.2) * np.minimum(1, tt / 0.008)
sf.write(OUT / "chime.wav", norm(chime, 0.65), SR)

print("wrote", sorted(p.name for p in OUT.glob("*.wav")), f"beat {len(mix) / SR:.1f}s")
