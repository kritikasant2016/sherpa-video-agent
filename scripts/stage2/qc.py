"""Stage 2, step 9: automated quality checks on the finished MP4 (the frame-by-frame visual review is done by eye).

Checks: container/stream format; duration vs timing_actual.json; loudness (EBU R128 integrated, true peak);
caption sync (a second Whisper pass on the FINAL MIX vs caption in-times); one mid-scene frame per scene, tiled
into contact sheets for review against the storyboard.

Usage:  python scripts/stage2/qc.py <run_dir> [--video <file>.mp4] [--model small]
Output: <run_dir>/video/qc/frames/sceneNN.jpg, qc/contact_*.jpg, qc/qc_metrics.json
"""
import argparse
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def ff(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def parse_srt(p):
    out = []
    for b in p.read_text(encoding="utf-8").strip().split("\n\n"):
        lines = b.split("\n")
        s, e = lines[1].split(" --> ")
        to = lambda t: (lambda h, m, rest: int(h) * 3600 + int(m) * 60 + float(rest.replace(",", ".")))(*t.split(":"))
        out.append({"start": to(s), "end": to(e), "text": " ".join(lines[2:])})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--video", default=None)
    ap.add_argument("--model", default="small")
    a = ap.parse_args()
    d = Path(a.run_dir); vd = d / "video"; qd = vd / "qc"; fd = qd / "frames"
    fd.mkdir(parents=True, exist_ok=True)
    video = Path(a.video) if a.video else vd / f"{d.name}.mp4"
    tm = json.loads((vd / "timing_actual.json").read_text(encoding="utf-8-sig"))
    sb = json.loads((d / "storyboard.json").read_text(encoding="utf-8-sig"))
    m = {"video": video.name, "size_mb": round(video.stat().st_size / 1e6, 1)}

    pr = json.loads(ff(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)]).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    au = next(s for s in pr["streams"] if s["codec_type"] == "audio")
    m["format"] = {"video": f"{v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']} {v.get('pix_fmt')}",
                   "audio": f"{au['codec_name']} {au['sample_rate']} Hz {au['channels']} ch"}
    dur = float(pr["format"]["duration"])
    m["duration"] = {"video_s": round(dur, 3), "timing_actual_s": tm["total_s"], "diff_s": round(dur - tm["total_s"], 3)}

    r = ff(["ffmpeg", "-hide_banner", "-i", str(video), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"])
    m["loudness"] = {"integrated_lufs": float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1]),
                     "true_peak_dbfs": float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1]),
                     "lra_lu": float(re.findall(r"LRA:\s+(-?[\d.]+) LU", r.stderr)[-1])}

    # one frame from the middle of each scene + contact sheets (4x2 per sheet)
    frames = []
    for sc in sb["scenes"]:
        t = (sc["start_s"] + sc["end_s"]) / 2
        p = fd / f"scene{sc['scene']:02d}.jpg"
        ff(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-vf", "scale=640:-1", str(p)])
        frames.append((sc["scene"], t, p))
    for k in range(0, len(frames), 8):
        group = frames[k:k + 8]
        ins = sum((["-i", str(p)] for _, _, p in group), [])
        n = len(group)
        lay = "|".join(f"{(i % 4) * 640}_{(i // 4) * 360}" for i in range(n))
        ff(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
            "".join(f"[{i}:v]drawtext=text='S{group[i][0]:02d} @ {group[i][1]:.1f}s':x=12:y=12:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6[f{i}];" for i in range(n))
            + "".join(f"[f{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={lay}:fill=black",
            "-frames:v", "1", str(qd / f"contact_{k // 8 + 1}.jpg")])

    # caption sync: Whisper on the final mix vs caption in-times
    import whisper
    wav = qd / "final_audio.wav"
    ff(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-ac", "1", "-ar", "16000", str(wav)])
    res = whisper.load_model(a.model).transcribe(str(wav), word_timestamps=True, language="en", fp16=False)
    heard = [{"w": re.sub(r"[^a-z0-9']", "", w["word"].lower()), "s": w["start"], "e": w["end"]}
             for s in res["segments"] for w in s.get("words", [])]

    # 1) is the final file's audio at exactly the voiceover's position? cross-correlate 10 ms energy envelopes
    import numpy as np
    def env(p):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                           capture_output=True, check=True)
        x = np.frombuffer(r.stdout, "<f4"); n = len(x) // 160
        return np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(1))
    e_mix, e_vo = env(wav), env(vd / "vo" / "voiceover.wav")
    k = min(len(e_mix), len(e_vo)); e_mix, e_vo = e_mix[:k] - e_mix[:k].mean(), e_vo[:k] - e_vo[:k].mean()
    lags = range(-50, 51)
    best = max(lags, key=lambda L: float(np.dot(e_mix[max(0, L):k + min(0, L)], e_vo[max(0, -L):k - max(0, L)])))
    m["audio_offset_vs_voiceover_s"] = best / 100
    wav.unlink()

    # 2) Whisper stretches the first word after a pause back over the silence. Correct the independent
    #    transcription with the voiceover's measured pauses (valid because offset ~ 0, checked above).
    from captions import snap_to_speech  # same rule the captions use
    r = ff(["ffmpeg", "-hide_banner", "-i", str(vd / "vo" / "voiceover.wav"), "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"])
    shift = m["audio_offset_vs_voiceover_s"]
    sil = [(float(a_) + shift, float(b_) + shift) for a_, b_ in zip(re.findall(r"silence_start: (-?[\d.]+)", r.stderr),
                                                                     re.findall(r"silence_end: (-?[\d.]+)", r.stderr))]
    snap_to_speech(heard, sil)
    words = [(h["w"], h["s"]) for h in heard]
    caps = parse_srt(vd / "captions" / "captions.srt")
    offs = []
    for c in caps:
        toks = [re.sub(r"[^a-z0-9']", "", x.lower()) for x in c["text"].split()][:2]
        # match the caption's first two words as a sequence, so a common first word ("the", "in") can't match
        # an earlier occurrence; one-word captions fall back to the single word
        cand = [words[i][1] for i in range(len(words))
                if [w for w, _ in words[i:i + len(toks)]] == toks and abs(words[i][1] - c["start"]) < 1.5]
        if cand:
            offs.append(min(cand, key=lambda t: abs(t - c["start"])) - c["start"])
            c["offset"] = offs[-1]
    m["caption_sync"] = {"captions": len(caps), "matched": len(offs),
                         "median_abs_offset_s": round(statistics.median(abs(o) for o in offs), 3),
                         "max_abs_offset_s": round(max(abs(o) for o in offs), 3),
                         "share_within_0_25s": round(sum(abs(o) <= 0.25 for o in offs) / len(offs), 3),
                         "outliers_over_0_25s": [{"start": round(c["start"], 2), "offset_s": round(c["offset"], 2),
                                                  "text": c["text"]} for c in caps if abs(c.get("offset", 0)) > 0.25],
                         "final_mix_words": [(w, round(t, 2)) for w, t in words]}
    (qd / "qc_metrics.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    print(json.dumps(m, indent=1))


if __name__ == "__main__":
    main()
