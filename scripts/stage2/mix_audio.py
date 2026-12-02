"""Stage 2, step 6b: mix voiceover + music bed (following the storyboard's BGM cues) + SFX at their cues.

Levels (decision D28/D39):
- The voiceover and the music are each loudness-matched to -16 LUFS first.
- A BGM cue's level_db is read the way the storyboard's global note defines it: VO peaks at about -9 dBFS,
  so bed gain = level_db + 9 dB relative to equal loudness. -24 -> -15 dB (15 dB under the voice, D28),
  -60 -> silent, -22 -> -13.
- In speech gaps of 1 s or more, while the bed is in a normal state, it swells +6 dB (style guide §2).
- SFX are placed at at_s with their peak at level_db dBFS (pre-normalization).
- The final mix goes through a two-pass loudnorm to -16 LUFS integrated, -1.5 dBTP, linear gain (no pumping).
Music shorter than the video is looped with a 3 s equal-power crossfade.

Usage:  python scripts/stage2/mix_audio.py <run_dir> [--music assets/music/<file>]
Output: <run_dir>/video/audio/mix.wav (48 kHz stereo), music_bed.wav, sfx.wav, mix_report.json
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import wave

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx as SFX  # noqa: E402

SR = 48000


def decode(path, channels):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", str(channels), "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, "<f4").astype(np.float64)
    return x.reshape(-1, channels) if channels > 1 else x


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return float(i[-1]), (float(tp[-1]) if tp else None)


def write(path, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def loop_to(music, n, xfade_s=3.0):
    if len(music) >= n:
        return music[:n]
    xf = int(SR * xfade_s)
    out = music.copy()
    fade_in = np.sqrt(np.linspace(0, 1, xf))[:, None]
    fade_out = np.sqrt(np.linspace(1, 0, xf))[:, None]
    while len(out) < n:
        out = np.concatenate([out[:-xf], out[-xf:] * fade_out + music[:xf] * fade_in, music[xf:]])
    return out[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--music", default=None)
    a = ap.parse_args()
    d = Path(a.run_dir)
    vd = d / "video"
    ad = vd / "audio"
    ad.mkdir(parents=True, exist_ok=True)
    sb = json.loads((d / "storyboard.json").read_text(encoding="utf-8-sig"))
    tm = json.loads((vd / "timing_actual.json").read_text(encoding="utf-8-sig"))
    total = tm["total_s"]
    n = int(round(total * SR))

    # --- voiceover at -16 LUFS
    vo_path = vd / "vo" / "voiceover.wav"
    vo_lufs, _ = lufs(vo_path)
    vo = decode(vo_path, 1)[:n]
    vo = np.pad(vo, (0, n - len(vo))) * 10 ** ((-16 - vo_lufs) / 20)

    # --- music bed: loop, loudness-match, cue envelope, gap swells
    music_file = Path(a.music) if a.music else next((ROOT / "assets" / "music").glob("*.mp3"), None)
    bed = np.zeros((n, 2))
    if music_file:
        m = decode(music_file, 2)
        m_lufs, _ = lufs(music_file)
        m = loop_to(m * 10 ** ((-16 - m_lufs) / 20), n)
        cues = sorted(((c["at_s"], c["action"], c["level_db"]) for sc in sb["scenes"] for c in sc["bgm"]), key=lambda c: c[0])
        target = np.full(n, -120.0)
        normal = np.zeros(n, dtype=bool)  # states where a gap swell is allowed
        for k, (t, action, lvl) in enumerate(cues):
            i0 = int(t * SR)
            i1 = int(cues[k + 1][0] * SR) if k + 1 < len(cues) else n
            target[i0:i1] = lvl + 9
            normal[i0:i1] = action in ("start", "continue", "change")
        # speech gaps >= 1 s from the measured timing: +6 dB while in a normal state
        speech = [(v["start_s"], v["end_s"]) for sc in tm["scenes"] for v in sc["vo"]]
        for (s0, e0), (s1, _) in zip(speech, speech[1:]):
            if s1 - e0 >= 1.0:
                i0, i1 = int((e0 + 0.15) * SR), int((s1 - 0.15) * SR)
                seg = slice(i0, i1)
                target[seg] = np.where(normal[seg], target[seg] + 6, target[seg])
        # smooth the gain changes (~120 ms ramps) so ducks don't click
        g = 10 ** (target / 20)
        k_ = int(SR * 0.12)
        g = np.convolve(np.pad(g, (k_, k_), mode="edge"), np.ones(k_) / k_, mode="same")[k_:-k_]
        fade = np.ones(n); fi = int(SR * 0.5); fo = int(SR * 1.5)
        fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
        bed = m * (g * fade)[:, None]
    write(ad / "music_bed.wav", bed)

    # --- SFX at their cues
    fx = np.zeros(n)
    placed = []
    for sc in sb["scenes"]:
        for c in sc["sfx"]:
            name = SFX.classify(c["sound"])
            s = SFX.load(name) * 10 ** (c["level_db"] / 20)
            i0 = int(c["at_s"] * SR)
            seg = s[: max(0, n - i0)]
            fx[i0:i0 + len(seg)] += seg
            placed.append({"scene": sc["scene"], "at_s": c["at_s"], "sound": name, "level_db": c["level_db"]})
    write(ad / "sfx.wav", fx)

    # --- sum, then two-pass loudnorm (linear) to -16 LUFS / -1.5 dBTP
    mix = bed + (vo + fx)[:, None]
    pre = ad / "mix_pre.wav"
    write(pre, mix / max(1.0, np.max(np.abs(mix))))
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    meas = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    af = ("loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:"
          f"measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
          f"measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af", af, "-ar", str(SR), str(ad / "mix.wav")], check=True)
    pre.unlink()
    final_i, final_tp = lufs(ad / "mix.wav")
    report = {"vo_input_lufs": vo_lufs, "music": music_file.name if music_file else None,
              "music_rule": "bed gain = level_db + 9 dB vs loudness-matched VO; +6 dB in speech gaps >= 1 s",
              "sfx": placed, "final_lufs": final_i, "final_true_peak_dbfs": final_tp, "duration_s": total}
    (ad / "mix_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"mix: {final_i} LUFS, true peak {final_tp} dBFS, {len(placed)} sfx, music={report['music']}")


if __name__ == "__main__":
    main()
