"""Stage 1: merge a targeted fact-check re-run (only the changed lines) into the full fact-check.

Usage:  python scripts/stage1/merge_recheck.py runs/<slug> [--target screenplay|storyboard]
Reads:  factcheck_recheck.json  (items for the changed refs only, pass >= 2)
Writes: factcheck.json (items replaced by ref, pass bumped); previous version kept as factcheck_pass1.json
        if no earlier copy exists. The recheck file is deleted after a successful merge.
"""
import argparse
import json
import shutil
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--target", default="screenplay", choices=["screenplay", "storyboard"])
    a = ap.parse_args()
    d = Path(a.run_dir)
    main_name = "factcheck.json" if a.target == "screenplay" else "factcheck_storyboard.json"
    fc = json.loads((d / main_name).read_text(encoding="utf-8-sig"))
    rc = json.loads((d / "factcheck_recheck.json").read_text(encoding="utf-8-sig"))
    by_ref = {it["ref"]: it for it in rc["items"]}
    refs = {it["ref"] for it in fc["items"]}
    new = sorted(set(by_ref) - refs)  # lines that didn't exist before (e.g. a shot was split); validate.py
    if new:                           # still rejects any ref that isn't in the current script
        print(f"adding new refs: {new}")
    backup = d / main_name.replace(".json", "_pass1.json")
    if not backup.exists():
        shutil.copy(d / main_name, backup)
    fc["items"] = [by_ref.get(it["ref"], it) for it in fc["items"]] + [by_ref[r] for r in new]
    fc["pass"] = max(fc.get("pass", 1), rc.get("pass", 2))
    (d / main_name).write_text(json.dumps(fc, indent=1, ensure_ascii=False), encoding="utf-8")
    (d / "factcheck_recheck.json").unlink()
    for r, it in by_ref.items():
        print(f"{r}: {it['verdict']} (cited_ids_ok={it['cited_ids_ok']}) evidence {it['evidence']}")


if __name__ == "__main__":
    main()
