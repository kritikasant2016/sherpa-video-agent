"""Stage 2, step 1: voiceover with edge-tts, one audio file per VO line (decision D34: the voice sets the timing).

Usage:
  # full voiceover for a run folder (lines come from screenplay.json; the storyboard mirrors them verbatim)
  python scripts/stage2/tts.py <run_dir> --voice en-US-AvaMultilingualNeural [--rate +0%]
  # voice audition: a few scenes in several voices, one stitched file per voice
  python scripts/stage2/tts.py <run_dir> --audition en-US-AvaMultilingualNeural,en-US-AndrewMultilingualNeural --scenes 1,5

Output (full):     <run_dir>/video/vo/lines/sNN_lMM.mp3, <run_dir>/video/vo/lines.json
Output (audition): <run_dir>/video/voice_samples/<voice>.mp3 and audition.json (measured wpm)
Note: edge-tts sends the text to Microsoft's online Edge read-aloud service.
"""
import argparse
import asyncio
import json
import re
import subprocess
import tempfile
from pathlib import Path

import edge_tts

PAUSE_LINE, PAUSE_SCENE = 0.25, 0.5


def spoken(text):
    """Text as it should be read: curly quotes straightened, symbols read naturally."""
    t = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = t.replace("&", " and ").replace("—", ", ").replace("–", ", ")
    return re.sub(r"\s+", " ", t).strip()


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def words(text):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", text))


async def synth(text, voice, rate, out, tries=4):
    for attempt in range(tries):
        try:
            await edge_tts.Communicate(spoken(text), voice, rate=rate).save(str(out))
            if out.exists() and out.stat().st_size > 1000:
                return
        except Exception as e:  # network hiccups / rate limits on the free endpoint
            err = e
        await asyncio.sleep(2 * (attempt + 1))
    raise SystemExit(f"TTS failed for {out.name}: {err if 'err' in dir() else 'empty output'}")


def silence(path, secs):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                    "-t", f"{secs}", "-c:a", "libmp3lame", "-b:a", "48k", str(path)], check=True)


def concat(parts, out):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write("".join(f"file '{Path(p).as_posix()}'\n" for p in parts))
        lst = f.name
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k", str(out)], check=True)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--voice", default="en-US-AvaMultilingualNeural")
    ap.add_argument("--rate", default="+0%")
    ap.add_argument("--audition", help="comma-separated voices")
    ap.add_argument("--scenes", help="comma-separated scene numbers (audition)")
    a = ap.parse_args()
    d = Path(a.run_dir)
    # VO lines come from the fact-checked screenplay (the storyboard repeats them verbatim, validate.py checks that),
    # so the voiceover can be recorded while the storyboard is still being written
    sb = json.loads((d / "screenplay.json").read_text(encoding="utf-8-sig"))

    if a.audition:
        want = {int(x) for x in (a.scenes or "1").split(",")}
        lines = [(sc["scene"], i, v["line"]) for sc in sb["scenes"] if sc["scene"] in want
                 for i, v in enumerate(sc["vo"], 1)]
        out_dir = d / "video" / "voice_samples"
        out_dir.mkdir(parents=True, exist_ok=True)
        report = {}
        with tempfile.TemporaryDirectory() as td:
            gap_l, gap_s = Path(td) / "gl.mp3", Path(td) / "gs.mp3"
            silence(gap_l, PAUSE_LINE); silence(gap_s, PAUSE_SCENE)
            for voice in a.audition.split(","):
                parts, secs, nwords, prev = [], 0.0, 0, None
                for sc, i, text in lines:
                    p = Path(td) / f"{voice}_{sc}_{i}.mp3"
                    await synth(text, voice, a.rate, p)
                    if prev is not None:
                        parts.append(gap_s if sc != prev else gap_l)
                    parts.append(p); prev = sc
                    secs += duration(p); nwords += words(text)
                concat(parts, out_dir / f"{voice}.mp3")
                report[voice] = {"words": nwords, "speech_s": round(secs, 2), "wpm": round(nwords / secs * 60, 1)}
                print(f"{voice}: {report[voice]['wpm']} wpm over {nwords} words -> {out_dir / (voice + '.mp3')}")
        (out_dir / "audition.json").write_text(json.dumps({"scenes": sorted(want), "rate": a.rate, "voices": report},
                                                          indent=1), encoding="utf-8")
        return

    out_dir = d / "video" / "vo" / "lines"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for sc in sb["scenes"]:
        for i, v in enumerate(sc["vo"], 1):
            p = out_dir / f"s{sc['scene']:02d}_l{i:02d}.mp3"
            await synth(v["line"], a.voice, a.rate, p)
            rows.append({"scene": sc["scene"], "line": i, "text": v["line"], "file": p.name,
                         "words": words(v["line"]), "duration_s": round(duration(p), 3)})
    total_words = sum(r["words"] for r in rows)
    speech = sum(r["duration_s"] for r in rows)
    meta = {"voice": a.voice, "rate": a.rate, "service": "edge-tts (Microsoft Edge online TTS)",
            "lines": rows, "words": total_words, "speech_s": round(speech, 2),
            "wpm": round(total_words / speech * 60, 1)}
    (d / "video" / "vo" / "lines.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(rows)} lines, {total_words} words, {speech:.1f} s of speech, {meta['wpm']} wpm ({a.voice}, rate {a.rate})")


if __name__ == "__main__":
    asyncio.run(main())
