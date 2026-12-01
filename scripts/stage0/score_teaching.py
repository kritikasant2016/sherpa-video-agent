"""Stage 0, Step C (part 3): teaching score (decision D4) -> shortlist ranking.

comment_evidence = (3*applied + 2*understood - 2*confused) / labelled   (irrelevant dropped, generic = 0)
                   then Bayesian shrinkage toward the pool mean with k = 30:
                   shrunk = (n * raw + k * pool_mean) / (n + k)
endorsement      = distinct writing-community threads recommending the video (capped at 5),
                   read from stage0_output/endorsements.json  {video_id: {"count": n, "links": [...]}}
                   (searched for the top 10 by comment evidence only, decision D6; others count as 0)
teaching         = 0.75 * pct(comment_evidence) + 0.25 * pct(endorsement)
Ranking: teaching desc, ties broken by performance percentile.

Usage:  python scripts/stage0/score_teaching.py
Output: stage0_output/scores.csv
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stage0_output"
W = {"applied": 3, "understood": 2, "generic": 0, "confused": -2}
K = 30


def pct_ranks(values):
    s = sorted(values)
    n = len(s)
    return [100.0 * (sum(x < v for x in s) + 0.5 * sum(x == v for x in s)) / n for v in values]


def check_labels():
    """Every comment must get exactly one valid label, and no label may point at a comment that doesn't exist."""
    problems = []
    for p in sorted((OUT / "comment_labels").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        src = OUT / "comments" / f"{d['video_id']}.json"
        if not src.exists():
            continue  # comments are local-only (gitignored); skip on a fresh clone
        want = {c["cid"] for c in json.loads(src.read_text(encoding="utf-8-sig"))}
        got = [l["cid"] for l in d["labels"]]
        bad_label = [l["cid"] for l in d["labels"] if l["label"] not in (*W, "irrelevant")]
        if set(got) != want or len(got) != len(set(got)) or bad_label:
            problems.append(f"{d['video_id']}: missing {len(want - set(got))}, unknown {len(set(got) - want)}, "
                            f"duplicates {len(got) - len(set(got))}, bad labels {len(bad_label)}")
    return problems


def main():
    problems = check_labels()
    if problems:
        raise SystemExit("label files don't match source comments:\n  " + "\n  ".join(problems))
    with open(OUT / "performance.csv", encoding="utf-8") as f:
        perf = {r["id"]: r for r in csv.DictReader(f)}
    endo_path = OUT / "endorsements.json"
    endo = json.loads(endo_path.read_text(encoding="utf-8-sig")) if endo_path.exists() else {}

    rows = []
    for p in sorted((OUT / "comment_labels").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        counts = {k: 0 for k in (*W, "irrelevant")}
        for lab in d["labels"]:
            counts[lab["label"]] = counts.get(lab["label"], 0) + 1
        n = sum(counts[k] for k in W)
        raw = sum(W[k] * counts[k] for k in W) / n if n else 0.0
        vid = d["video_id"]
        rows.append({"id": vid, "title": perf.get(vid, {}).get("title"), "channel": perf.get(vid, {}).get("channel"),
                     "url": perf.get(vid, {}).get("url"), **counts, "labelled": n, "evidence_raw": raw,
                     "performance_pct": float(perf.get(vid, {}).get("performance_pct") or 0)})
    if not rows:
        raise SystemExit("no comment_labels found")
    total_n = sum(r["labelled"] for r in rows)
    pool_mean = sum(r["evidence_raw"] * r["labelled"] for r in rows) / total_n if total_n else 0
    for r in rows:
        r["evidence_shrunk"] = (r["labelled"] * r["evidence_raw"] + K * pool_mean) / (r["labelled"] + K)
        e = endo.get(r["id"], {})
        r["endorsements"] = min(int(e.get("count", 0)), 5)
        r["endorsement_links"] = " | ".join(e.get("links", []))
    for r, p in zip(rows, pct_ranks([r["evidence_shrunk"] for r in rows])):
        r["evidence_pct"] = p
    for r, p in zip(rows, pct_ranks([r["endorsements"] for r in rows])):
        r["endorsement_pct"] = p
    for r in rows:
        r["teaching"] = 0.75 * r["evidence_pct"] + 0.25 * r["endorsement_pct"]
    rows.sort(key=lambda r: (-r["teaching"], -r["performance_pct"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    with open(OUT / "scores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["rank", *[k for k in rows[0] if k != "rank"]])
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print(f"pool mean evidence {pool_mean:.3f}; wrote scores.csv")
    for r in rows[:10]:
        print(f"{r['rank']:2d}. teach {r['teaching']:5.1f}  ev {r['evidence_shrunk']:.2f}  endo {r['endorsements']}  {r['title'][:60]}")


if __name__ == "__main__":
    main()
