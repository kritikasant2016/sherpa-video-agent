"""Stage 0, Step C (part 2): fetch top comments for the top N gate-passers (metadata only).

Decision D6: top 80 comments (sorted by 'top', no replies) for the top 20 gate-passers.
Gate-passers are ordered by performance percentile, since teaching can't be scored before comments exist.

Usage:  python scripts/stage0/yt_comments.py [--top 20] [--max 80]
Output: stage0_output/comments/<id>.json  ->  [{"cid", "text", "likes"}]
"""
import argparse
import csv
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stage0_output"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--max", type=int, default=80)
    a = ap.parse_args()
    with open(OUT / "performance.csv", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["passes_gate"] == "True"]
    rows.sort(key=lambda r: -float(r["performance_pct"]))
    (OUT / "comments").mkdir(exist_ok=True)
    for r in rows[: a.top]:
        dest = OUT / "comments" / f"{r['id']}.json"
        if dest.exists():
            continue
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([
                "yt-dlp", "--skip-download", "--write-info-json", "--write-comments", "--no-warnings",
                "--extractor-args", f"youtube:max_comments={a.max},{a.max},0,0;comment_sort=top",
                "-o", str(Path(td) / "%(id)s.%(ext)s"), r["url"]], capture_output=True)
            info = Path(td) / f"{r['id']}.info.json"
            comments = []
            if info.exists():
                data = json.loads(info.read_text(encoding="utf-8"))
                for c in (data.get("comments") or [])[: a.max]:
                    if c.get("parent", "root") == "root":
                        comments.append({"cid": c.get("id"), "text": c.get("text", ""), "likes": c.get("like_count")})
        dest.write_text(json.dumps(comments, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{len(comments):3d} comments  {r['title'][:70]}")


if __name__ == "__main__":
    main()
