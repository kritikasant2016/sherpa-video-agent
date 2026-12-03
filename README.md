# Sherpa video agent

Turns any [Sherpa Academy](https://sherpa.pocketfm.com/academy) article into a video-ready package:
- an **explainer screenplay**, scene by scene, with voiceover, BGM, SFX and visual notes. Its length follows the content: 3–4 min by default, up to 7 min for dense articles, or a short series of 3–5 min parts. Every section and list item is covered in the article's order
- a **storyboard** detailed enough to build the video without guessing

Every line is traced to the exact sentence of the article it came from, and an independent fact-check pass flags anything the article doesn't support.

- **How it was built and why:** [docs/process.md](docs/process.md), which includes a flowchart.
- **Every decision, as it was made:** [docs/decisions_log.md](docs/decisions_log.md).

## Three stages

| Stage | Runs | What it does | Output |
|---|---|---|---|
| **2 · storyboard → video** `/render-video <dir>` | per storyboard | The voiceover is generated first, and its measured length sets every scene's timing. Scenes are HyperFrames motion graphics (kinetic type, flat illustration, icons; no AI video or avatars). Licensed music follows the storyboard's cues, SFX are synthesized, and captions are timed by Whisper with words from the script. FFmpeg assembles the result, then a QC pass checks it | `video/<slug>.mp4`, `video/qc_report.md` |
| **0 · learn the style** `/learn-style` | once, refresh occasionally | Finds explainer videos with *proven teaching* (YouTube comments showing viewers understood and applied the lesson, gated on performance). Checks their content and style with Whisper + FFmpeg, keeps styles an AI pipeline can make, and measures them | [style_guide.md](style_guide.md), [style_params.json](style_params.json), [stage0_output/reference_report.md](stage0_output/reference_report.md) |
| **1 · article → video** `/article-to-video <url> [--storyboard]` | per article | fetch → **plan the length** (`length_plan.json`) → extract → write → **separate** fact-check → (revise) → storyboard → render. The validator enforces full coverage in the article's order | `screenplay.md`, `factcheck.md`, `storyboard.md` (+ JSON) |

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
| [Cliffhangers: 10 types](https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers) | Write your episodes | list | 881 · 6:18 (extended) | 20 | clean | [screenplay](samples/cliffhangers/screenplay.md) · [**storyboard**](samples/cliffhangers/storyboard.md) · [fact-check](samples/cliffhangers/factcheck.md) |
| [Outline your first 10 episodes](https://sherpa.pocketfm.com/academy/plan-your-story/outline-your-first-10-episodes) | Plan your story | how-to | 559 · 3:58 | 12 | clean | [screenplay](samples/outline-your-first-10-episodes/screenplay.md) · [fact-check](samples/outline-your-first-10-episodes/factcheck.md) |
| [How do I apply for a Gold contract?](https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract) | Earn | how-to | 535 · 3:47 | 12 | clean | [screenplay](samples/how-to-apply-for-a-gold-contract/screenplay.md) · [fact-check](samples/how-to-apply-for-a-gold-contract/factcheck.md) |
| [How does Pocket FM decide who hears my story?](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story) | Grow your audience | concept | 556 · 3:56 | 11 | 1 flagged for review (the approved D31 card) | [screenplay](samples/how-listeners-find-your-story/screenplay.md) · [fact-check](samples/how-listeners-find-your-story/factcheck.md) |
| [My Vampire System](https://sherpa.pocketfm.com/academy/learn-from-the-hits/my-vampire-system) | Learn from the hits | case study | 612 · 4:22 (extended) | 12 | clean | [screenplay](samples/my-vampire-system/screenplay.md) · [fact-check](samples/my-vampire-system/factcheck.md) |

*Learn from the hits* is used instead of *Genre guides*, so the case-study type is exercised (D9).

Runtimes are computed from word counts at the measured 150 wpm, plus pauses. **Length rules (D49):** 3–4 min by default, up to 7 min when the article is dense, or a split into 3–5 min parts. Each run's decision and reason are in its `length_plan.json`. **Coverage (D50):** `validate.py` fails a script that skips, reorders or rushes (under 15 s) any section or list item.

**Cliffhangers versions:**
- **v1:** `v1/`, `video/v1/cliffhangers_v1.mp4`
- **v2:** `v2/`, `video/cliffhangers_v2.mp4`, with the narrative fixes D47–D48
- **v3:** the current script and storyboard in `samples/cliffhangers/`; the video is `video/cliffhangers_v3.mp4` (6:13, all 10 types in order, QC in `video/qc_report.md`, D52)

The four other samples were written before D47–D50 and don't pass the new coverage checks yet; see the decisions log. Lines flagged **UNSURE** are left for a human to decide and listed at the top of each `factcheck.md`. Lines found **UNSUPPORTED** go back to the writer automatically. The two UNSURE lines from the first run were resolved by human edits and re-checked (D30, D31). The earlier verdicts are kept in each `factcheck_pass1.json`.

**Proof the checker works.** In [tests/planted_error](tests/planted_error/README.md), two invented facts were planted in a script. A fresh checker caught both and raised no false alarms on the other 88 lines.

## Videos

The rendered Cliffhangers videos are hosted on Google Drive: **[watch them here](https://drive.google.com/drive/folders/1a9RELKgUyjFx6vPneDHfNLCMZLOiZcSA?usp=sharing)**. They're kept out of the repo because of their size. The latest version is v3 (6:13, all ten types in the article's order; QC in [samples/cliffhangers/video/qc_report.md](samples/cliffhangers/video/qc_report.md)). v1 and v2 are earlier iterations; see the decisions log, D47–D52.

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

## Rendering a video (Stage 2)

One-time setup, from the repo root:

```powershell
npm install
npx hyperframes browser ensure
pip install edge-tts
```

Then, in Claude Code:

```powershell
/render-video samples/cliffhangers
```

What happens, in order:
1. It auditions voices, and you pick one.
2. It asks for a music track in `assets/music/` with its licence note.
3. It builds and renders everything else.
4. You review the MP4 and `video/qc_report.md` before anything is committed.

The step-by-step version is in [.claude/skills/render-video/SKILL.md](.claude/skills/render-video/SKILL.md), and the decisions are D34–D43.

**Where the inputs come from:**
- Fonts are OFL, in `assets/fonts/`.
- SFX are synthesized and CC0, in `assets/sfx/`.
- The music file is not committed. Its licence forbids redistributing it as a standalone file, so download it from the link in [assets/music/LICENSE.txt](assets/music/LICENSE.txt).

## What's not here
- Music and SFX in the style guide come from heuristics (loudness and transients). They can't tell you mood or instrumentation.
- The voice is edge-tts, Microsoft's free online read-aloud service. Use a licensed TTS for production (D36).
