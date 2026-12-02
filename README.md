# Sherpa video agent

Turns any [Sherpa Academy](https://sherpa.pocketfm.com/academy) article into a video-ready package:
- a **3–4 minute explainer screenplay**: scene by scene, with voiceover, BGM, SFX and visual notes
- a **storyboard** detailed enough to build the video without guessing

Every line is traced to the exact sentence of the article it came from, and an independent fact-check pass flags anything the article doesn't support.

- **How it was built and why:** [docs/process.md](docs/process.md), which includes a flowchart.
- **Every decision, as it was made:** [docs/decisions_log.md](docs/decisions_log.md).

## Two stages

| Stage | Runs | What it does | Output |
|---|---|---|---|
| **0 · learn the style** `/learn-style` | once, refresh occasionally | Finds explainer videos with *proven teaching* (YouTube comments showing viewers understood and applied the lesson, gated on performance). Checks their content and style with Whisper + FFmpeg, keeps styles an AI pipeline can make, and measures them | [style_guide.md](style_guide.md), [style_params.json](style_params.json), [stage0_output/reference_report.md](stage0_output/reference_report.md) |
| **1 · article → video** `/article-to-video <url> [--storyboard]` | per article | fetch → extract → write → **separate** fact-check → (revise) → storyboard → render | `screenplay.md`, `factcheck.md`, `storyboard.md` (+ JSON) |

The agent runs as **Claude Code subagents and skills**, with **Python for everything that can be checked mechanically**:

| Piece | Files | Role |
|---|---|---|
| Subagents | `.claude/agents/` | `article-extractor`, `screenplay-writer`, `fact-checker`, `storyboarder`, `comment-rater` |
| Orchestrators | `.claude/skills/` | `learn-style`, `article-to-video` |
| Stage 0 scripts | `scripts/stage0/` | yt-dlp search, performance gate, comment fetch, teaching score, Whisper/FFmpeg analysis, metrics |
| Stage 1 scripts | `scripts/stage1/` | article fetch with sentence IDs, timing, validator, renderer |
| Schemas | `schemas/` | JSON contracts between steps |

## Sample output

Five articles from five modules, covering all four article types the style guide handles:

| Article | Module | Type | Spoken words · runtime | Scenes | Fact-check | Files |
|---|---|---|---|---|---|---|
| [Cliffhangers: 10 types](https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers) | Write your episodes | list | 542 · 3:53 | 16 | clean after your edit (D30) | [screenplay](samples/cliffhangers/screenplay.md) · [**storyboard**](samples/cliffhangers/storyboard.md) · [fact-check](samples/cliffhangers/factcheck.md) |
| [Outline your first 10 episodes](https://sherpa.pocketfm.com/academy/plan-your-story/outline-your-first-10-episodes) | Plan your story | how-to | 537 · 3:48 | 12 | clean | [screenplay](samples/outline-your-first-10-episodes/screenplay.md) · [fact-check](samples/outline-your-first-10-episodes/factcheck.md) |
| [How do I apply for a Gold contract?](https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract) | Earn | how-to | 527 · 3:45 | 12 | clean | [screenplay](samples/how-to-apply-for-a-gold-contract/screenplay.md) · [fact-check](samples/how-to-apply-for-a-gold-contract/factcheck.md) |
| [How does Pocket FM decide who hears my story?](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story) | Grow your audience | concept | 532 · 3:47 | 11 | clean after your edit (D31) | [screenplay](samples/how-listeners-find-your-story/screenplay.md) · [fact-check](samples/how-listeners-find-your-story/factcheck.md) |
| [My Vampire System](https://sherpa.pocketfm.com/academy/learn-from-the-hits/my-vampire-system) | Learn from the hits | case study | 549 · 3:53 | 12 | clean after 1 revision ([pass 1](samples/my-vampire-system/factcheck_pass1.json)) | [screenplay](samples/my-vampire-system/screenplay.md) · [fact-check](samples/my-vampire-system/factcheck.md) |

*Learn from the hits* is used instead of *Genre guides*, so the case-study type is exercised (D9).

Runtimes are computed from word counts at the measured 150 wpm, plus pauses. Lines flagged **UNSURE** are left for a human to decide and listed at the top of each `factcheck.md`. Lines found **UNSUPPORTED** go back to the writer automatically. The two UNSURE lines from the first run were resolved by human edits and re-checked (D30, D31). The earlier verdicts are kept in each `factcheck_pass1.json`.

**Proof the checker works.** In [tests/planted_error](tests/planted_error/README.md), two invented facts were planted in a script. A fresh checker caught both and raised no false alarms on the other 88 lines.

## Running it

Requirements:
- Windows or macOS/Linux with **Python 3.12**, **FFmpeg**, **yt-dlp** and **Claude Code**
- `pip install -r requirements.txt` (Whisper is only needed for Stage 0)

```powershell
# Stage 1, in Claude Code, from the repo root
/article-to-video https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers --storyboard --out samples

# deterministic checks on any run folder
python scripts/stage1/validate.py all samples/cliffhangers
```

Stage 0 (`/learn-style`) stops for human approval at the reference shortlist (Step G). Downloaded reference videos, frames, transcripts and raw comments live in `%LOCALAPPDATA%\sherpa-video-agent\cache` and are **never** committed. The references are used to learn style only; no content is copied.

## What's not here
- No rendered video. The storyboard is written so it can be rendered later, for example with HyperFrames.
- Music and SFX in the style guide come from heuristics (loudness and transients). They can't tell you mood or instrumentation.
