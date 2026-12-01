"""Stage 0, Step C (part 1): performance score used as a GATE (decisions D4, D5).

Four metrics, each turned into a percentile rank within the candidate pool, equal weights (25% each):
  outperformance = views / median views of the channel's last 30 uploads
                   (fallback: views / subscribers when the channel listing is unavailable)
  velocity       = log(views) / log(days_online + 1)    -- corrects for time online
  like_rate      = likes / views
  comment_rate   = comments / views
Videos under 30 days old are excluded (too young to judge).
Gate: performance percentile >= 40 AND comment_count >= 30.

Usage:  python scripts/stage0/score_performance.py
Input:  stage0_output/candidates.json
Output: stage0_output/performance.csv, stage0_output/channel_medians.json (cache)
"""
import csv
import json
import math
import statistics
import subprocess
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stage0_output"
WEIGHTS = {"outperformance": 0.25, "velocity": 0.25, "like_rate": 0.25, "comment_rate": 0.25}
GATE_PCT, MIN_COMMENTS, MIN_AGE_DAYS = 40.0, 30, 30
TODAY = date.today()


def channel_median(channel_url, cache):
    if not channel_url:
        return None
    if channel_url in cache:
        return cache[channel_url]
    proc = subprocess.run(
        ["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "30", "--no-warnings", channel_url.rstrip("/") + "/videos"],
        capture_output=True, text=True, encoding="utf-8")
    med = None
    try:
        data = json.loads(proc.stdout)
        views = [e.get("view_count") for e in data.get("entries") or [] if e.get("view_count")]
        if len(views) >= 5:
            med = statistics.median(views)
    except (json.JSONDecodeError, TypeError):
        pass
    cache[channel_url] = med
    return med


def pct_ranks(values):
    """Percentile rank (0-100) for each value; None stays None."""
    present = sorted(v for v in values if v is not None)
    n = len(present)
    out = []
    for v in values:
        if v is None or n == 0:
            out.append(None)
            continue
        below = sum(1 for x in present if x < v)
        equal = sum(1 for x in present if x == v)
        out.append(100.0 * (below + 0.5 * equal) / n)
    return out


def main():
    cands = json.loads((OUT / "candidates.json").read_text(encoding="utf-8"))
    cache_path = OUT / "channel_medians.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    rows = []
    for c in cands:
        views = c.get("view_count") or 0
        if not c.get("upload_date") or views <= 0:
            continue
        age = (TODAY - datetime.strptime(c["upload_date"], "%Y%m%d").date()).days
        if age < MIN_AGE_DAYS:
            continue
        med = channel_median(c.get("channel_url"), cache)
        if med:
            outp, outp_basis = views / med, "channel_median"
        elif c.get("channel_follower_count"):
            outp, outp_basis = views / c["channel_follower_count"], "subscribers"
        else:
            outp, outp_basis = None, "none"
        rows.append({
            **{k: c.get(k) for k in ("id", "title", "channel", "url", "duration", "view_count",
                                     "like_count", "comment_count", "channel_follower_count")},
            "age_days": age,
            "channel_median_views": med,
            "outperformance": outp,
            "outperformance_basis": outp_basis,
            "velocity": math.log(views) / math.log(age + 1),
            "like_rate": (c["like_count"] / views) if c.get("like_count") is not None else None,
            "comment_rate": (c["comment_count"] / views) if c.get("comment_count") is not None else None,
        })
        cache_path.write_text(json.dumps(cache, indent=1), encoding="utf-8")

    for m in WEIGHTS:
        for r, p in zip(rows, pct_ranks([r[m] for r in rows])):
            r[m + "_pct"] = p
    for r in rows:
        parts = [(WEIGHTS[m], r[m + "_pct"]) for m in WEIGHTS if r[m + "_pct"] is not None]
        wsum = sum(w for w, _ in parts)
        r["performance_raw"] = sum(w * p for w, p in parts) / wsum if wsum else None
    for r, p in zip(rows, pct_ranks([r["performance_raw"] for r in rows])):
        r["performance_pct"] = p
        r["passes_gate"] = bool(p is not None and p >= GATE_PCT and (r["comment_count"] or 0) >= MIN_COMMENTS)

    rows.sort(key=lambda r: -(r["performance_pct"] or 0))
    with open(OUT / "performance.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print(f"{len(rows)} scored, {sum(r['passes_gate'] for r in rows)} pass the gate -> performance.csv")


if __name__ == "__main__":
    main()
