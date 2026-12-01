"""Stage 1: deterministic timing from word counts (used by the validator and the storyboarder).

Scene length = sum(words_in_line / wpm * 60) + line_gap_s * (lines - 1) + scene_pad_s
WPM, gaps and pads come from style_params.json (measured from the references in Stage 0, Step H).

Usage:  python scripts/stage1/timing.py runs/<slug>/screenplay.json
Output: runs/<slug>/timing.json   {wpm, total_words, total_s, scenes:[{scene, start_s, end_s, vo:[{line,start_s,end_s}]}]}
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_params():
    return json.loads((ROOT / "style_params.json").read_text(encoding="utf-8-sig"))


def count_words(text):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*", text))


def compute(screenplay, params=None):
    p = params or load_params()
    wpm, gap, pad = p["wpm"], p["line_gap_s"], p["scene_pad_s"]
    t, scenes, total_words = 0.0, [], 0
    for sc in screenplay["scenes"]:
        start = t
        t += pad / 2
        lines = []
        for i, v in enumerate(sc["vo"]):
            w = count_words(v["line"])
            total_words += w
            d = w / wpm * 60
            lines.append({"line": v["line"], "words": w, "start_s": round(t, 2), "end_s": round(t + d, 2)})
            t += d + (gap if i < len(sc["vo"]) - 1 else 0)
        t += pad / 2
        scenes.append({"scene": sc["scene"], "start_s": round(start, 2), "end_s": round(t, 2),
                       "duration_s": round(t - start, 2), "vo": lines})
    return {"wpm": wpm, "provisional_params": p.get("provisional", False), "total_words": total_words,
            "total_s": round(t, 2), "scenes": scenes}


def main():
    path = Path(sys.argv[1])
    sp = json.loads(path.read_text(encoding="utf-8-sig"))
    res = compute(sp)
    (path.parent / "timing.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{res['total_words']} words at {res['wpm']} wpm -> {res['total_s']} s over {len(res['scenes'])} scenes")


if __name__ == "__main__":
    main()
