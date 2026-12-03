"""Stage 0, Steps D + H: analyse one shortlisted video.

Downloads a low-res copy to the CACHE (outside the repo, decision D7), then:
  * Whisper transcript with word timestamps -> words per minute, transcript of the first 30 s (for hook timing)
  * FFmpeg scene-cut detection -> scene count, average/median scene length, one frame per scene,
    and contact sheets (5x4 grids of scene frames) for visual review
  * audio heuristics (labelled as such): music-bed level in speech gaps, intro music before first word,
    SFX-like transients and how many land on a cut

Usage:  python scripts/stage0/analyze_video.py <video_id> [--model small] [--threshold 0.3]
Output: stage0_output/analysis/<id>.json  (numbers only; no media, no transcript text)
        CACHE/<id>/analysis_full.json (with transcript), video.*, frames/*.jpg, sheet_*.jpg
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stage0_output" / "analysis"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sherpa_env import cache_dir  # noqa: E402  (SHERPA_CACHE, else the OS cache folder, D53)

CACHE = cache_dir()
SR = 16000
HOP = 0.05  # 50 ms analysis frames


def sh(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def download(vid, d):
    existing = [p for p in d.glob("video.*") if p.suffix not in (".part", ".ytdl")]
    if existing:
        return existing[0]
    url = f"https://www.youtube.com/watch?v={vid}"
    # format 18 (360p mp4) is smallest but sometimes stalls; fall back to separate low-res video + audio
    for fmt in (["-f", "18/best[height<=360]/worst"],
                ["-f", "bv*[height<=360]+ba/b[height<=480]", "--merge-output-format", "mp4"]):
        for p in d.glob("video.*.part"):
            p.unlink()
        sh(["yt-dlp", *fmt, "--no-warnings", "-o", str(d / "video.%(ext)s"), url])
        if [p for p in d.glob("video.*") if p.suffix not in (".part", ".ytdl")]:
            break
    existing = [p for p in d.glob("video.*") if p.suffix not in (".part", ".ytdl")]
    if not existing:
        raise SystemExit(f"download failed for {vid}")
    return existing[0]


def duration_of(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


def scene_cuts(path, thr):
    # FFmpeg 9 removed -vsync; -fps_mode is the replacement. Fail loudly instead of returning "1 scene".
    r = sh(["ffmpeg", "-hide_banner", "-i", str(path), "-vf", f"select='gt(scene,{thr})',showinfo",
            "-fps_mode", "vfr", "-f", "null", "-"])
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg scene detection failed: {r.stderr[-500:]}")
    return [float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]


def frames_and_sheets(path, d, starts, dur):
    fd = d / "frames"
    fd.mkdir(exist_ok=True)
    for i, t in enumerate(starts):
        out = fd / f"scene_{i:03d}_{t:07.2f}.jpg"
        if not out.exists():
            sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{min(t + 0.4, dur - 0.1):.2f}",
                "-i", str(path), "-frames:v", "1", "-vf", "scale=480:-1", str(out)])
    # contact sheets: 20 scene frames per sheet, labelled with their timestamps
    for old in d.glob("sheet_*.jpg"):
        old.unlink()
    frames = sorted(fd.glob("scene_*.jpg"))
    for s in range(0, len(frames), 20):
        chunk = frames[s:s + 20]
        lst = d / "sheet_list.txt"
        lst.write_text("".join(f"file '{f.as_posix()}'\nduration 1\n" for f in chunk), encoding="utf-8")
        sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
            "-vf", "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,"
                   "tile=5x4:padding=4:color=white", "-frames:v", "1", str(d / f"sheet_{s // 20 + 1:02d}.jpg")])
    return len(frames)


def transcribe(path, model_name):
    import whisper
    model = whisper.load_model(model_name)
    res = model.transcribe(str(path), word_timestamps=True, language="en", fp16=False)
    words = [{"w": w["word"].strip(), "s": round(w["start"], 2), "e": round(w["end"], 2)}
             for seg in res["segments"] for w in seg.get("words", [])]
    return res["text"].strip(), words


def audio_heuristics(path, words, cuts, dur):
    import whisper
    audio = whisper.load_audio(str(path))  # mono float32 @16k via ffmpeg
    hop = int(SR * HOP)
    n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    t = np.arange(n) * HOP
    speech = np.zeros(n, dtype=bool)
    for w in words:
        speech[(t >= w["s"] - 0.05) & (t <= w["e"] + 0.05)] = True
    speech_db = float(np.median(db[speech])) if speech.any() else None
    gap_db = db[~speech & (t > 0.5) & (t < dur - 0.5)]
    gap_level = float(np.median(gap_db)) if gap_db.size else None
    first_word = words[0]["s"] if words else None
    intro = db[t < (first_word or 0)]
    intro_level = float(np.median(intro)) if intro.size > 5 else None
    # transients: frame >= 10 dB above the median of the preceding 300 ms, in non-speech frames
    onsets = []
    for i in range(6, n):
        if not speech[i] and db[i] - np.median(db[i - 6:i]) >= 10 and db[i] > -40:
            if not onsets or t[i] - onsets[-1] > 0.5:
                onsets.append(float(t[i]))
    on_cut = sum(1 for o in onsets if any(abs(o - c) <= 0.3 for c in cuts))
    bed = gap_level is not None and gap_level > -50 and speech_db is not None and speech_db - gap_level < 30
    return {
        "_note": "heuristic: levels in dBFS from 50 ms RMS; speech mask from Whisper word timestamps",
        "speech_level_db": speech_db,
        "gap_level_db": gap_level,
        "music_bed_likely": bool(bed),
        "bed_below_speech_db": (speech_db - gap_level) if (speech_db is not None and gap_level is not None) else None,
        "intro_before_first_word_s": first_word,
        "intro_level_db": intro_level,
        "sfx_like_transients": len(onsets),
        "transients_on_cuts": on_cut,
        "transient_times": [round(o, 2) for o in onsets[:60]],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_id")
    ap.add_argument("--model", default="small")
    ap.add_argument("--threshold", type=float, default=0.3)
    a = ap.parse_args()
    d = CACHE / a.video_id
    d.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    path = download(a.video_id, d)
    dur = duration_of(path)
    cuts = scene_cuts(path, a.threshold)
    starts = [0.0] + cuts
    lengths = [b - s for s, b in zip(starts, starts[1:] + [dur])]
    n_frames = frames_and_sheets(path, d, starts, dur)

    tpath = d / f"transcript_{a.model}.json"
    if tpath.exists():
        cached = json.loads(tpath.read_text(encoding="utf-8"))
        text, words = cached["text"], cached["words"]
    else:
        text, words = transcribe(path, a.model)
        tpath.write_text(json.dumps({"text": text, "words": words}), encoding="utf-8")

    speech_span = (words[-1]["e"] - words[0]["s"]) if words else 0
    result = {
        "video_id": a.video_id,
        "duration_s": round(dur, 2),
        "word_count": len(words),
        "wpm_overall": round(len(words) / dur * 60, 1) if dur else None,
        "wpm_speech_span": round(len(words) / speech_span * 60, 1) if speech_span else None,
        "scene_threshold": a.threshold,
        "scene_count": len(starts),
        "scene_len_mean_s": round(statistics.mean(lengths), 2),
        "scene_len_median_s": round(statistics.median(lengths), 2),
        "cuts_per_minute": round(len(cuts) / dur * 60, 1),
        "scene_starts_s": [round(s, 2) for s in starts],
        "first_30s_transcript": " ".join(w["w"] for w in words if w["s"] < 30),
        "first_30s_words": [w for w in words if w["s"] < 30],
        "audio": audio_heuristics(path, words, cuts, dur),
        "transcript": text,
        "frames_saved": n_frames,
        "cache_dir": str(d),
    }
    # full result (with transcript text) stays in the cache; the repo only gets numbers (decision D12)
    (d / "analysis_full.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    repo_view = {k: v for k, v in result.items() if k not in ("transcript", "first_30s_transcript", "first_30s_words")}
    (OUT / f"{a.video_id}.json").write_text(json.dumps(repo_view, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("transcript", "first_30s_words", "scene_starts_s", "first_30s_transcript")}, indent=1))


if __name__ == "__main__":
    main()
