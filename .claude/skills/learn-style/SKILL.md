---
name: learn-style
description: Stage 0 (run once, refresh occasionally). Find evidence-picked YouTube explainer references and distil them into style_guide.md + style_params.json. Has two human approval gates.
---

# /learn-style

**Runs on Windows, macOS and Linux (D53).** First run `python scripts/doctor.py` (`python3` on macOS/Linux; `python` or `py -3` on Windows). It checks the tools and prints **PY**, the Python to use, plus the cache folder. Commands below are written `PY -I scripts/...` with forward slashes, which every shell accepts. In bash, write `"$PY" -I scripts/...`; in PowerShell, `& $PY -I scripts/...`. If doctor shows a plain `python3`/`python` on PATH, just type that. `npx` must be on PATH for HyperFrames, and doctor checks it.

The media cache is the folder doctor prints as **CACHE** (`SHERPA_CACHE` if set, else the OS cache folder: `%LOCALAPPDATA%\sherpa-video-agent\Cache`, `~/Library/Caches/sherpa-video-agent` or `~/.cache/sherpa-video-agent`), **outside the repo**. Never copy media, frames or transcripts into the repo.

**Method (approved, decisions D4–D6):** proven teaching ranks the videos, and performance is only a gate.

**B. Search (metadata only)**
- `PY -I scripts/stage0/yt_search.py --per-query 25` writes `stage0_output/candidates.{json,csv}`.
- Target: 70–100 candidates, 2–8 min long.
- If it finds fewer, raise `--per-query`. Don't add queries without logging a decision.

**C. Score**
1. `PY -I scripts/stage0/score_performance.py` writes `performance.csv`. This computes outperformance vs channel median, velocity, like rate and comment rate, as equal-weight percentiles. Gate: at least the 40th percentile and at least 30 comments.
2. `PY -I scripts/stage0/yt_comments.py --top 20 --max 80` fetches the top 80 comments for the top 20 gate-passers.
3. Launch `comment-rater` subagents. Split the 20 files across about 4 of them, in parallel. They write `stage0_output/comment_labels/`.
4. `PY -I scripts/stage0/score_teaching.py` gives a first ranking, with no endorsements yet.
5. For the top 10 by comment evidence, use web search for community endorsement. Search for the exact title plus "reddit" and writing-community sites. Count only distinct threads where someone recommends the video for learning. Record the links in `stage0_output/endorsements.json`.
6. Rerun `score_teaching.py` to get the final `scores.csv`.

**D. Content check** (top 5–7, after a style pre-screen from thumbnails and titles)
- `PY -I scripts/stage0/analyze_video.py <id>` for each. Run it in the background, since it takes a few minutes each.
- Look at `CACHE/<id>/sheet_*.jpg` and write a verdict per video: does the content teach clearly, and are the visuals strong? This goes in `stage0_output/reference_report.md`.

**E. Reproducibility**
- Tag each video's dominant style from its frames: kinetic text, diagram/motion graphics, flat illustration, screen capture, or talking head.
- Score from 0 to 1 for how easy it is for an AI pipeline to make. Talking-head-led videos are demoted.

**F. Match to article types**
- Pick 1–2 references each for how-to, list, case-study and concept.

**G. Gate:** present the top 3–5 with scores, frame notes and reasons, then **stop and wait** for the user's approval.

**H. Distil**
- From `stage0_output/analysis/*.json` of the approved references: WPM, scene length (mean and median), hook time (from the cached transcript's first 30 s), scene count, and BGM/SFX patterns.
- Write `stage0_output/metrics.json`, `style_guide.md` (shared rules plus one section per type) and `style_params.json` with `"provisional": false`.
- Learn style only. Never copy reference content: phrasing, examples or visuals.

Log every decision in `docs/decisions_log.md` as you go.
