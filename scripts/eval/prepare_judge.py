"""P6: prepare a blind A/B folder for the script-judge.

Usage: python scripts/eval/prepare_judge.py <run_dir> <out_dir> <script1.json> <script2.json> [--seed N]

Copies the article and labels, and the two scripts as script_A.json and script_B.json in random order.
Writer-only material is stripped: brief.notes, revision, part. metrics.json holds the calculated numbers for
each, and key.json records which file is which. The judge must not read key.json.
"""
import json
import random
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import load, metrics  # noqa: E402


def strip(sp):
    sp = json.loads(json.dumps(sp))
    sp.pop("revision", None)
    sp.pop("part", None)
    if isinstance(sp.get("brief"), dict):
        sp["brief"].pop("notes", None)
    return sp


def main():
    a = sys.argv[1:]
    if len(a) < 4:
        sys.exit(__doc__)
    d, out, s1, s2 = Path(a[0]), Path(a[1]), Path(a[2]), Path(a[3])
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else random.SystemRandom().randrange(10**6)
    order = [s1, s2]
    random.Random(seed).shuffle(order)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(d / "article_numbered.md", out / "article_numbered.md")
    shutil.copy(d / "labels.md", out / "labels.md")
    m = {}
    for tag, src in zip("AB", order):
        (out / f"script_{tag}.json").write_text(json.dumps(strip(load(src)), indent=1, ensure_ascii=False), encoding="utf-8")
        m[tag] = metrics(d, src)
    (out / "metrics.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "key.json").write_text(json.dumps({"seed": seed, "A": str(order[0]), "B": str(order[1])}, indent=1), encoding="utf-8")
    print(f"seed {seed}: A and B written to {out} (key in key.json, not for the judge)")


if __name__ == "__main__":
    main()
