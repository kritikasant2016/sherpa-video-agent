---
name: article-to-video
description: Stage 1. Turn one Sherpa Academy article URL into a fact-checked 3–4 minute explainer screenplay, and optionally a storyboard. Usage - /article-to-video <url> [--storyboard] [--out samples]
---

# /article-to-video

Turns one article into `screenplay.md` (+ `factcheck.md`), and with `--storyboard`, `storyboard.md`. It runs on Windows with Python 3.12:
**Runs on Windows, macOS and Linux (D53).** First run `python scripts/doctor.py` (`python3` on macOS/Linux; `python` or `py -3` on Windows). It checks the tools and prints **PY**, the Python to use, plus the cache folder. Commands below are written `PY -I scripts/...` with forward slashes, which every shell accepts. In bash, write `"$PY" -I scripts/...`; in PowerShell, `& $PY -I scripts/...`. If doctor shows a plain `python3`/`python` on PATH, just type that. `npx` must be on PATH for HyperFrames, and doctor checks it.

**Before you start:** open `style_params.json`. If `"provisional": true`, Stage 0 is not finished. Warn the user that the output follows provisional style numbers, and don't write into `samples/` (decision D10).

**Out of scope (P2):** writer-story pages (already videos, no article text) and FAQ answers (short paragraphs, too short for this format). If the URL is one of these, stop and tell the user.

Let `OUT` = `--out` (default `runs`) and `D` = `OUT/<slug>`, where slug = the last segment of the URL.

## Steps (stop and report if any step fails twice)

1. **Fetch**: `PY -I scripts/stage1/fetch_article.py <url> --out OUT`
   - If it prints `PARSE_FAILED`, open the URL in the built-in browser, get the page text, save it to the scratchpad with `## ` headings, and rerun with `--from-text <file>`.

1b. **Plan the length**: `PY -I scripts/stage1/plan_length.py D` writes `D/length_plan.json` (D49).
   - It estimates the content load and decides the length: **default** 3–4 min, **extended** up to 7 min, or **parts** (3–5 min each, each with its own recap and call to action).
   - It records a one-line reason and the ordered coverage units, which are every section and list item in the article's order.
   - Report the tier and reason to the user.
   - For **parts**, steps 3–6 run once per part (`screenplay_partN.json`, `storyboard_partN.json`).

2. **Extract**: launch the `article-extractor` subagent with: "Article: D/article_numbered.md. Write D/extraction.json."
   - Then run `PY -I scripts/stage1/validate.py extraction D`. If it fails, send the errors back to the same subagent once.

**Image matching (P3; run it after step 3 below, before validating):** the fetch step saved every article image and `D/images.json`; image files go in the cache, never the repo. After the screenplay is written, run `PY -I scripts/stage1/match_images.py D`. It matches captions to cited section headings first, then falls back to an image's own section.
   - Open each matched image and check it shows what that scene's VO describes.
   - Record each check with `match_images.py D --confirm <img> "<section>" yes|no "<what it shows>"`.
   - Then add the confirmed ids to the scenes' `images` and re-validate.

3. **Write**: launch the `screenplay-writer` subagent with: "Slug <slug>, run dir D. Article type: <type from extraction>. Write D/screenplay.json."
   - Then run `validate.py screenplay D`. If it fails on length or ids, resume the writer with the exact errors. Allow at most 2 revisions.

4. **Fact-check, as a separate subagent.** Launch a **fresh** `fact-checker` subagent with: "Screenplay mode. Article: D/article_numbered.md. Target: D/screenplay.json. Write D/factcheck.json."
   - Don't pass it any of the writer's output beyond screenplay.json, and don't summarise the article for it. Then run `validate.py factcheck D`.
   - If any line is UNSUPPORTED, or has `cited_ids_ok: false`, resume the **writer** with just those items (ref, verdict, note) and ask for a revision.
   - Rerun `validate.py screenplay D`, then launch a **new** fact-checker for pass 2.
   - Anything still flagged after pass 2 stays flagged. It's shown to the human in `factcheck.md`, not hidden.

5. **Storyboard** (only with `--storyboard`):
   - Run `PY -I scripts/stage1/timing.py D/screenplay.json`.
   - Launch the `storyboarder` subagent with: "Run dir D. Write D/storyboard.json."
   - Run `validate.py storyboard D`. If it fails, resume the storyboarder with the errors (max 2).
   - Launch a **fresh** `fact-checker` in storyboard mode, which writes D/factcheck_storyboard.json. Then run `validate.py factcheck D --target storyboard`.
   - If any on-screen text is UNSUPPORTED, have the storyboarder fix only that text, then re-check.

6. **Render and final check**:
   - `PY -I scripts/stage1/render.py D`
   - `PY -I scripts/stage1/validate.py all D`. It must exit 0.

7. **Report** to the user:
   - article type
   - words and runtime
   - number of scenes
   - fact-check verdict counts, and the flagged lines quoted
   - links to D/screenplay.md, D/factcheck.md and D/storyboard.md

## Why it is built this way (see docs/decisions_log.md)
- The writer and the checker are separate subagents with separate contexts. The checker only ever sees the article and the script (D2).
- Anything a script can verify isn't left to an LLM: verbatim quotes, ids, word counts, seconds, timeline continuity, and VO identity between the screenplay and the storyboard (D3).
- Timing is computed from word counts at the WPM measured from the references, so the storyboard's clock matches the script.
