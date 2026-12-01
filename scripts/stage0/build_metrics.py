"""Stage 0, Step H: combine the approved references' measurements into stage0_output/metrics.json.

Inputs:  stage0_output/analysis/<id>.json (numbers from analyze_video.py)
         stage0_output/hook_annotations.json (hand-annotated hook timings)
Usage:   python scripts/stage0/build_metrics.py
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stage0_output"
APPROVED = {  # decision D25
    "LgUCyWhJf6s": ("School of Life: What is Emotional Intelligence?", "concept", "narrated"),
    "5PCwca1a3uw": ("rachel writes: How to Write a Short Story", "how-to", "presenter"),
    "hZRQ2GzWdXw": ("Joe Webb: Character Arc guide", "list", "presenter"),
    "GRifLK2DXKQ": ("Write for Animation: Paperman in 3 Acts", "case-study", "presenter"),
}


def main():
    hooks = json.loads((OUT / "hook_annotations.json").read_text(encoding="utf-8-sig"))
    refs = []
    for vid, (name, typ, delivery) in APPROVED.items():
        a = json.loads((OUT / "analysis" / f"{vid}.json").read_text(encoding="utf-8-sig"))
        au = a["audio"]
        mins = a["duration_s"] / 60
        refs.append({
            "id": vid, "name": name, "article_type": typ, "delivery": delivery,
            "duration_s": a["duration_s"], "words": a["word_count"],
            "wpm": a["wpm_speech_span"],
            "shots": a["scene_count"], "shot_len_mean_s": a["scene_len_mean_s"],
            "shot_len_median_s": a["scene_len_median_s"], "cuts_per_min": a["cuts_per_minute"],
            "hook_promise_s": hooks[vid].get("promise_s"), "hook_opener": hooks[vid]["opener_device"],
            "music_bed": au["music_bed_likely"], "bed_below_voice_db": round(au["bed_below_speech_db"], 1),
            "sfx_per_min": round(au["sfx_like_transients"] / mins, 1),
            "sfx_on_cut_share": round(au["transients_on_cuts"] / au["sfx_like_transients"], 2) if au["sfx_like_transients"] else None,
        })
    beds = [r["bed_below_voice_db"] for r in refs if r["music_bed"]]
    summary = {
        "wpm_narrated": [r["wpm"] for r in refs if r["delivery"] == "narrated"],
        "wpm_presenter_range": [min(r["wpm"] for r in refs if r["delivery"] == "presenter"),
                                max(r["wpm"] for r in refs if r["delivery"] == "presenter")],
        "shot_len_median_range_s": [min(r["shot_len_median_s"] for r in refs), max(r["shot_len_median_s"] for r in refs)],
        "cuts_per_min_median": statistics.median(r["cuts_per_min"] for r in refs),
        "hook_promise_s_range": [min(r["hook_promise_s"] for r in refs if r["hook_promise_s"]),
                                 max(r["hook_promise_s"] for r in refs if r["hook_promise_s"])],
        "music_bed_share": f"{len(beds)}/{len(refs)}",
        "bed_below_voice_db_range": [min(beds), max(beds)] if beds else None,
        "sfx_per_min_median": statistics.median(r["sfx_per_min"] for r in refs),
    }
    out = {"_note": "Audio figures are heuristics (decision D13). Shots = FFmpeg scene cuts at threshold 0.3.",
           "references": refs, "summary": summary}
    (OUT / "metrics.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    for r in refs:
        print(f"{r['article_type']:<10} wpm {r['wpm']:5}  shots {r['shots']:3}  median {r['shot_len_median_s']:4}s  "
              f"cuts/min {r['cuts_per_min']:4}  promise {r['hook_promise_s']}s  bed {r['music_bed']} "
              f"(-{r['bed_below_voice_db']} dB)  sfx/min {r['sfx_per_min']}  on-cut {r['sfx_on_cut_share']}")


if __name__ == "__main__":
    main()
