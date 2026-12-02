"""Stage 1: re-time an existing storyboard after VO lines changed in the screenplay (no re-drawing).

Recomputes timing.json from the screenplay, then for every scene maps each old time to its new time
piecewise-linearly between VO anchors (scene start, each VO line's start/end, scene end). Visual
structure, on-screen text, transitions and cue order are kept; only their clock moves. VO line text is
copied from the screenplay, so the storyboard's VO always matches it verbatim.

Usage:  python scripts/stage1/retime_storyboard.py runs/<slug>                       (after a script edit)
        python scripts/stage1/retime_storyboard.py runs/<slug> --timing runs/<slug>/video/timing_actual.json
                                                   --backup runs/<slug>/video/storyboard_planned.json
                                                   (Stage 2: snap the storyboard to the measured voiceover)
Writes: timing.json (word-count mode only), storyboard.json (previous copy kept as storyboard.prev.json or --backup)
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing import compute  # noqa: E402


def anchors(scene_start, scene_end, vo):
    pts = [scene_start]
    for v in vo:
        pts += [v["start_s"], v["end_s"]]
    pts.append(scene_end)
    return pts


def mapper(old_pts, new_pts):
    def f(t):
        for (a0, a1), (b0, b1) in zip(zip(old_pts, old_pts[1:]), zip(new_pts, new_pts[1:])):
            if a0 - 1e-6 <= t <= a1 + 1e-6:
                return round(b0 if a1 == a0 else b0 + (t - a0) * (b1 - b0) / (a1 - a0), 2)
        return round(new_pts[-1] if t > old_pts[-1] else new_pts[0], 2)
    return f


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--timing", help="use this timing file (e.g. video/timing_actual.json from measured audio) "
                                     "instead of recomputing timing.json from word counts")
    ap.add_argument("--backup", help="where to keep the previous storyboard (default storyboard.prev.json)")
    a = ap.parse_args()
    d = Path(a.run_dir)
    sp = json.loads((d / "screenplay.json").read_text(encoding="utf-8-sig"))
    sb = json.loads((d / "storyboard.json").read_text(encoding="utf-8-sig"))
    if a.timing:
        tm = json.loads(Path(a.timing).read_text(encoding="utf-8-sig"))
    else:
        tm = compute(sp)
        (d / "timing.json").write_text(json.dumps(tm, indent=1, ensure_ascii=False), encoding="utf-8")
    shutil.copy(d / "storyboard.json", Path(a.backup) if a.backup else d / "storyboard.prev.json")
    if len(sb["scenes"]) != len(tm["scenes"]):
        sys.exit("scene count changed; re-run the storyboarder instead of re-timing")
    changed = []
    for sc, nt in zip(sb["scenes"], tm["scenes"]):
        if len(sc["vo"]) != len(nt["vo"]):
            sys.exit(f"scene {sc['scene']}: VO line count changed; re-run the storyboarder for this scene")
        f = mapper(anchors(sc["start_s"], sc["end_s"], sc["vo"]), anchors(nt["start_s"], nt["end_s"], nt["vo"]))
        if abs(sc["end_s"] - nt["end_s"]) > 0.01 or abs(sc["start_s"] - nt["start_s"]) > 0.01:
            changed.append(sc["scene"])
        for sh in sc["shots"]:
            sh["start_s"], sh["end_s"] = f(sh["start_s"]), f(sh["end_s"])
            for t in sh["on_screen_text"]:
                t["in_s"], t["out_s"] = f(t["in_s"]), f(t["out_s"])
        for cue in sc["bgm"] + sc["sfx"]:
            cue["at_s"] = f(cue["at_s"])
        for v, nv in zip(sc["vo"], nt["vo"]):
            v["line"], v["start_s"], v["end_s"] = nv["line"], nv["start_s"], nv["end_s"]
        sc["start_s"], sc["end_s"] = nt["start_s"], nt["end_s"]
        sc["shots"][0]["start_s"], sc["shots"][-1]["end_s"] = nt["start_s"], nt["end_s"]
    sb["total_s"] = tm["total_s"]
    (d / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"re-timed: total {tm['total_s']} s; scenes with moved boundaries: {changed}")
    # report shots the stretch pushed outside the style guide's shot-length range for this type (fix by split/merge)
    from timing import load_params
    lo, hi = load_params()["per_type"].get(sp["article_type"], {}).get("shot_len_s", [0, 1e9])
    out = [(sc["scene"], k, round(sh["end_s"] - sh["start_s"], 2)) for sc in sb["scenes"]
           for k, sh in enumerate(sc["shots"], 1) if not lo - 0.1 <= sh["end_s"] - sh["start_s"] <= hi + 0.1]
    print(f"shots outside {lo}-{hi} s: {out if out else 'none'}")


if __name__ == "__main__":
    main()
