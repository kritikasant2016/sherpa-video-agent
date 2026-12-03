"""Stage 0, Step E pre-screen: grab N evenly spaced frames from a video's stream (no full download)
and tile them into one contact sheet in the CACHE, to judge visual style before full analysis.

Usage:  python scripts/stage0/sample_frames.py <video_id> [<video_id> ...] [--n 8]
Output: CACHE/<id>/prescreen.jpg   (outside the repo)
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sherpa_env import cache_dir  # noqa: E402  (SHERPA_CACHE, else the OS cache folder, D53)

CACHE = cache_dir()


def sh(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--n", type=int, default=8)
    a = ap.parse_args()
    for vid in a.ids:
        d = CACHE / vid
        d.mkdir(parents=True, exist_ok=True)
        r = sh(["yt-dlp", "-f", "bv*[height<=360]/18/worst", "-g", "--print", "duration", "--no-warnings",
                f"https://www.youtube.com/watch?v={vid}"])
        lines = [l for l in r.stdout.splitlines() if l.strip()]
        try:
            dur = float(lines[0]); url = lines[-1]
        except (IndexError, ValueError):
            print(f"{vid}: could not resolve stream"); continue
        frames = []
        for i in range(a.n):
            t = dur * (i + 0.5) / a.n
            out = d / f"pre_{i:02d}.jpg"
            sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.1f}", "-i", url,
                "-frames:v", "1", "-vf", "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",
                str(out)])
            if out.exists():
                frames.append(out)
        if not frames:
            print(f"{vid}: no frames"); continue
        lst = d / "pre_list.txt"
        lst.write_text("".join(f"file '{f.as_posix()}'\nduration 1\n" for f in frames), encoding="utf-8")
        sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
            "-vf", "tile=4x2:padding=4:color=white", "-frames:v", "1", str(d / "prescreen.jpg")])
        print(f"{vid}: {len(frames)} frames -> {d / 'prescreen.jpg'}")


if __name__ == "__main__":
    main()
