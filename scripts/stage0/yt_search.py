"""Stage 0, Step B: find candidate explainer videos on YouTube (metadata only, no downloads).

Usage:  python scripts/stage0/yt_search.py [--per-query 15]
Output: stage0_output/candidates.json  (full metadata for kept videos)
        stage0_output/candidates.csv   (flat summary)
"""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stage0_output"

# ~12 queries (decision D6): half on Sherpa-adjacent craft/earning topics, half on short concept explainers.
QUERIES = [
    "how to write a hook for your story",
    "how to write a cliffhanger",
    "story structure explained",
    "how to outline a novel quickly",
    "serial fiction web novel writing tips",
    "character arc explained",
    "how writers make money online explained",
    "how to grow an audience as a writer",
    "how the recommendation algorithm works explained",
    "concept explained in 5 minutes animated",
    "writing tips explained animation",
    "storytelling explained motion graphics",
]

MIN_S, MAX_S = 120, 480  # 2-8 minutes (decision D6)


def run_json_lines(args):
    proc = subprocess.run(["yt-dlp", *args], capture_output=True, text=True, encoding="utf-8")
    out = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    if proc.returncode not in (0, 1):
        print(proc.stderr[-2000:], file=sys.stderr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-query", type=int, default=15)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)

    # 1) flat search -> ids
    ids, query_of = [], {}
    for q in QUERIES:
        hits = run_json_lines(["--flat-playlist", "--dump-json", "--skip-download", f"ytsearch{a.per_query}:{q}"])
        print(f"{len(hits):3d} hits  {q}")
        for h in hits:
            vid = h.get("id")
            dur = h.get("duration") or 0
            if not vid or vid in query_of:
                continue
            if dur and not (MIN_S <= dur <= MAX_S):
                continue  # cheap pre-filter on flat duration when present
            query_of[vid] = q
            ids.append(vid)
    print(f"{len(ids)} unique ids after flat duration filter")

    # 2) full metadata (still no download)
    urls = [f"https://www.youtube.com/watch?v={i}" for i in ids]
    full = run_json_lines(["--dump-json", "--skip-download", "--ignore-errors", "--no-warnings", *urls])
    keep = []
    for m in full:
        dur = m.get("duration") or 0
        if not (MIN_S <= dur <= MAX_S):
            continue
        if "/shorts/" in (m.get("webpage_url") or ""):
            continue
        lang = (m.get("language") or "en").lower()
        if not lang.startswith("en"):
            continue
        keep.append({
            "id": m["id"],
            "title": m.get("title"),
            "channel": m.get("channel"),
            "channel_id": m.get("channel_id"),
            "channel_url": m.get("channel_url"),
            "channel_follower_count": m.get("channel_follower_count"),
            "duration": dur,
            "upload_date": m.get("upload_date"),
            "view_count": m.get("view_count"),
            "like_count": m.get("like_count"),
            "comment_count": m.get("comment_count"),
            "language": m.get("language"),
            "query": query_of.get(m["id"]),
            "url": m.get("webpage_url"),
            "description": (m.get("description") or "")[:500],
        })
    (OUT / "candidates.json").write_text(json.dumps(keep, indent=2, ensure_ascii=False), encoding="utf-8")
    cols = ["id", "title", "channel", "channel_follower_count", "duration", "upload_date",
            "view_count", "like_count", "comment_count", "query", "url"]
    with open(OUT / "candidates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(keep)
    print(f"kept {len(keep)} candidates -> {OUT / 'candidates.csv'}")


if __name__ == "__main__":
    main()
