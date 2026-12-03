"""Stage 2, steps 2-3: the measured voiceover sets the timing (decision D34).

Builds timing_actual.json from the real length of every VO line (keeping the storyboard's pauses),
stitches one continuous VO track, and writes a human-readable report of what moved.

Usage:  python scripts/stage2/audio_timing.py <run_dir>
Input:  <run_dir>/video/vo/lines.json + lines/*.mp3 (from tts.py), <run_dir>/timing.json (planned)
Output: <run_dir>/video/timing_actual.json   same shape as timing.json, so retime_storyboard.py can use it
        <run_dir>/video/vo/voiceover.wav     48 kHz mono, the exact VO track used in the mix
        <run_dir>/video/timing_changes.md    planned vs actual per scene
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "stage1"))
from timing import load_params  # noqa: E402

SR = 48000


def main():
    d = Path(sys.argv[1])
    vd = d / "video"
    meta = json.loads((vd / "vo" / "lines.json").read_text(encoding="utf-8-sig"))
    planned = json.loads((d / "timing.json").read_text(encoding="utf-8-sig"))
    p = load_params()
    gap, pad = p["line_gap_s"], p["scene_pad_s"]

    by_scene = {}
    for r in meta["lines"]:
        by_scene.setdefault(r["scene"], []).append(r)

    t, scenes, parts = 0.0, [], []  # parts: ("silence", secs) or ("file", path)
    for sc in planned["scenes"]:
        rows = by_scene[sc["scene"]]
        start = t
        t += pad / 2; parts.append(("silence", pad / 2))
        lines = []
        for i, r in enumerate(rows):
            lines.append({"line": r["text"], "words": r["words"], "start_s": round(t, 3),
                          "end_s": round(t + r["duration_s"], 3)})
            parts.append(("file", vd / "vo" / "lines" / r["file"]))
            t += r["duration_s"]
            if i < len(rows) - 1:
                t += gap; parts.append(("silence", gap))
        t += pad / 2; parts.append(("silence", pad / 2))
        if sc is planned["scenes"][-1] and p.get("end_hold_s"):
            # end-card hold: the CTA stays up with the music tail after the last line (D47)
            t += p["end_hold_s"]; parts.append(("silence", p["end_hold_s"]))
        scenes.append({"scene": sc["scene"], "start_s": round(start, 3), "end_s": round(t, 3),
                       "duration_s": round(t - start, 3), "vo": lines})
    actual = {"source": "measured edge-tts audio", "voice": meta["voice"], "rate": meta["rate"],
              "wpm": meta["wpm"], "total_words": meta["words"], "total_s": round(t, 3), "scenes": scenes}
    (vd / "timing_actual.json").write_text(json.dumps(actual, indent=1, ensure_ascii=False), encoding="utf-8")

    # one continuous, sample-accurate VO track: decode each piece to 48 kHz mono PCM and concatenate
    with tempfile.TemporaryDirectory() as td:
        pcs = []
        for k, (kind, val) in enumerate(parts):
            out = Path(td) / f"{k:04d}.wav"
            if kind == "silence":
                cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{val}"]
            else:
                cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(val), "-ac", "1", "-ar", str(SR)]
            subprocess.run(cmd + ["-c:a", "pcm_s16le", str(out)], check=True)
            pcs.append(out)
        lst = Path(td) / "list.txt"
        lst.write_text("".join(f"file '{x.as_posix()}'\n" for x in pcs), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-c:a", "pcm_s16le", str(vd / "vo" / "voiceover.wav")], check=True)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(vd / "vo" / "voiceover.wav")], capture_output=True, text=True)
    track = float(r.stdout)

    rows = ["# Timing changes: planned (150 wpm estimate) vs actual (measured voiceover)", "",
            f"Voice **{meta['voice']}** at rate {meta['rate']}: measured **{meta['wpm']} wpm** "
            f"({meta['words']} words in {meta['speech_s']} s of speech). Pauses kept from style_params.json "
            f"({gap} s between lines, {pad} s between scenes).", "",
            f"**Total: planned {planned['total_s']:.2f} s → actual {t:.2f} s "
            f"({t - planned['total_s']:+.2f} s).** VO track length {track:.2f} s.", "",
            "| Scene | Planned start | Actual start | Planned length | Actual length | Change |",
            "|---|---|---|---|---|---|"]
    for ps, a_ in zip(planned["scenes"], scenes):
        rows.append(f"| {ps['scene']} | {ps['start_s']:.2f} | {a_['start_s']:.2f} | {ps['duration_s']:.2f} | "
                    f"{a_['duration_s']:.2f} | {a_['duration_s'] - ps['duration_s']:+.2f} |")
    (vd / "timing_changes.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    lp = d / "length_plan.json"  # the run's own length decision (D49), else the 3-4 min default
    lo, hi = json.loads(lp.read_text(encoding="utf-8-sig"))["target_seconds"] if lp.exists() else p["target_seconds"]
    hi += p.get("end_hold_s", 0)
    flag = "" if lo <= t <= hi else f"  !! outside {lo}-{hi} s: adjust --rate and re-run tts.py"
    print(f"actual {t:.2f} s vs planned {planned['total_s']:.2f} s; VO track {track:.2f} s{flag}")


if __name__ == "__main__":
    main()
