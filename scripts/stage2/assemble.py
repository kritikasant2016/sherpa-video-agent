"""Stage 2, step 8: final assembly with FFmpeg (decision D41: delivery format).

silent HyperFrames render + mixed audio + burnt-in ASS captions ->
H.264 High, yuv420p, 1920x1080, 30 fps (CFR), CRF 18, AAC 192 kbps 48 kHz, +faststart.

Usage:  python scripts/stage2/assemble.py <run_dir> [--render <silent.mp4>] [--out <name>.mp4]
Output: <run_dir>/video/<slug>.mp4
"""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--render", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    d = Path(a.run_dir)
    vd = d / "video"
    render = Path(a.render) if a.render else vd / "render" / "silent.mp4"
    out = vd / (a.out or f"{d.name}.mp4")
    total = json.loads((vd / "timing_actual.json").read_text(encoding="utf-8-sig"))["total_s"]
    # libass filter paths are awkward on Windows (drive colons); work from a temp dir with relative names
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        shutil.copy(vd / "captions" / "captions.ass", td / "cap.ass")
        fonts = td / "fonts"
        shutil.copytree(ROOT / "assets" / "fonts", fonts)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(render.resolve()), "-i", str((vd / "audio" / "mix.wav").resolve()),
               "-filter_complex", "[0:v]fps=30,scale=1920:1080:flags=lanczos,format=yuv420p,ass=cap.ass:fontsdir=fonts[v]",
               "-map", "[v]", "-map", "1:a", "-t", f"{total:.3f}",
               "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18", "-r", "30",
               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out.resolve())]
        subprocess.run(cmd, check=True, cwd=td)
    size = out.stat().st_size / 1e6
    print(f"{out}  {size:.1f} MB")


if __name__ == "__main__":
    main()
