"""Stage 2, step 6a: synthesize the kit's sound effects (decision D37: our own sounds, no licence questions).

Deterministic (fixed seeds), 48 kHz mono WAV, peak-normalized to 0 dBFS so a cue's level_db sets the final peak.
Usage:  python scripts/stage2/sfx.py            -> assets/sfx/*.wav
The mixer maps a storyboard cue to a sound with classify().
"""
from pathlib import Path

import numpy as np
import wave

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "sfx"
SR = 48000


def lowpass_sweep(x, f0, f1, sr=SR):
    """One-pole low-pass whose cutoff glides from f0 to f1 (Hz) across the signal."""
    n = len(x)
    fc = np.geomspace(f0, f1, n)
    a = np.exp(-2 * np.pi * fc / sr)
    y = np.empty(n)
    prev = 0.0
    for i in range(n):
        prev = (1 - a[i]) * x[i] + a[i] * prev
        y[i] = prev
    return y


def env(n, attack, release_shape=3.0):
    a = int(n * attack)
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a) ** 2
    e[a:] = np.linspace(1, 0, n - a) ** release_shape
    return e


def norm(x):
    x = x - np.mean(x)
    return x / (np.max(np.abs(x)) + 1e-12)


def whoosh(ms=350, bright=1.0, seed=1):
    """Soft, dry paper-slide whoosh: filtered noise, cutoff rising then falling, no tonal content."""
    rng = np.random.default_rng(seed)
    n = int(SR * ms / 1000)
    noise = rng.standard_normal(n)
    up = lowpass_sweep(noise[: n // 2], 600 * bright, 5200 * bright)
    down = lowpass_sweep(noise[n // 2:], 5200 * bright, 900 * bright)
    hp = np.concatenate([up, down])
    hp = hp - lowpass_sweep(hp, 250, 250)  # remove rumble
    return norm(hp * env(n, 0.35, 2.2))


def low_hit(ms=600, seed=2):
    """Felt-mallet boom: 45 Hz sine with a pitch drop and exponential decay, plus a soft low-passed thump."""
    rng = np.random.default_rng(seed)
    n = int(SR * ms / 1000)
    t = np.arange(n) / SR
    f = 58 * np.exp(-t * 6) + 42
    phase = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-t * 5.5)
    thump = lowpass_sweep(rng.standard_normal(n), 900, 120) * np.exp(-t * 40)
    x = body + 0.6 * norm(thump)
    x[: int(SR * 0.004)] *= np.linspace(0, 1, int(SR * 0.004))  # click-free attack
    return norm(x)


def click(ms=60, seed=3):
    rng = np.random.default_rng(seed)
    n = int(SR * ms / 1000)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) + 0.3 * rng.standard_normal(n) * np.exp(-t * 200)
    return norm(x)


def chime(ms=900):
    n = int(SR * ms / 1000)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(1046.5, 1, 4), (1568, .5, 5), (2093, .25, 7)])
    x[: int(SR * 0.005)] *= np.linspace(0, 1, int(SR * 0.005))
    return norm(x)


SOUNDS = {
    "whoosh": lambda: whoosh(350, 1.0, 1),
    "slide": lambda: whoosh(500, 1.25, 4),
    "low_hit": low_hit,
    "click": click,
    "chime": chime,
}


def classify(desc):
    d = desc.lower()
    if "hit" in d or "boom" in d:
        return "low_hit"
    if "slide" in d and ("500" in d or "longer" in d or "single" in d):
        return "slide"
    if "whoosh" in d or "slide" in d or "swish" in d:
        return "whoosh"
    if "chime" in d or "bell" in d or "glock" in d:
        return "chime"
    return "click"


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767 * 0.98).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def load(name):
    p = OUT / f"{name}.wav"
    if not p.exists():
        main()
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32767


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in SOUNDS.items():
        write_wav(OUT / f"{name}.wav", fn())
    (OUT / "LICENSE.txt").write_text(
        "These sound effects were synthesized by scripts/stage2/sfx.py for this project (numpy, fixed seeds).\n"
        "No third-party audio is used. Dedicated to the public domain under CC0 1.0.\n", encoding="utf-8")
    print("sfx:", ", ".join(SOUNDS))


if __name__ == "__main__":
    main()
