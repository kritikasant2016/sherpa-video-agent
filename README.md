# Sherpa video agent

[![regression](https://github.com/kritikasant2016/sherpa-video-agent/actions/workflows/regression.yml/badge.svg)](https://github.com/kritikasant2016/sherpa-video-agent/actions/workflows/regression.yml)

Turns any [Sherpa Academy](https://sherpa.pocketfm.com/academy) article into a fact-checked explainer video (a screenplay, a storyboard and a rendered MP4), so a writer understands the idea and opens Sherpa to apply it.

- **How it was built and why:** [docs/process.md](docs/process.md), which includes a flowchart.
- **Every decision, as it was made:** [docs/decisions_log.md](docs/decisions_log.md).

## Three stages

| Stage | Runs | What it does | Output |
|---|---|---|---|
| **0 · learn the style** `/learn-style` | once, refresh occasionally | Finds explainer videos with *proven teaching* (YouTube comments showing viewers understood and applied the lesson, gated on performance). Checks their content and style with Whisper and FFmpeg, keeps styles an AI pipeline can make, and measures them | [style_guide.md](style_guide.md), [style_params.json](style_params.json), [stage0_output/reference_report.md](stage0_output/reference_report.md) |
| **1 · article → screenplay and storyboard** `/article-to-video <url> [--storyboard]` | per article | Sets **the video's goal** first: who is watching, what they should be able to do afterwards, and the one action taken from the article's own call to action. Then: fetch → plan the length → extract → write → **separate** fact-check → (revise) → storyboard. The validator enforces full coverage in the article's order | `screenplay.md`, `factcheck.md`, `storyboard.md` (+ JSON) |
| **2 · storyboard → video** `/render-video <dir>` | per storyboard | The voiceover is generated first, and its measured length sets every scene's timing. Scenes are HyperFrames motion graphics (kinetic type, flat illustration, icons; no AI video or avatars). Licensed music follows the storyboard's cues, SFX are synthesized, and captions are timed by Whisper with words from the script. FFmpeg assembles the result, then a QC pass checks it | `video/<slug>.mp4`, `video/qc_report.md` |

> *Stage 1 has changed since the submission: sentence labels, a fixed hook → preview → body order, and a blind evaluation. See [Update: after the submission](#update-after-the-submission).*

The agent runs as **Claude Code subagents and skills**, with **Python for everything that can be checked mechanically**:

| Piece | Files | Role |
|---|---|---|
| Subagents | `.claude/agents/` | `comment-rater`, `article-extractor`, `screenplay-writer`, `fact-checker`, `storyboarder`, `scene-builder` |
| Orchestrators | `.claude/skills/` | `learn-style`, `article-to-video`, `render-video` |
| Stage 0 scripts | `scripts/stage0/` | yt-dlp search, performance gate, comment fetch, teaching score, Whisper/FFmpeg analysis, metrics |
| Stage 1 scripts | `scripts/stage1/` | article fetch with sentence IDs, length plan, timing, validator, renderer |
| Stage 2 scripts | `scripts/stage2/` | text-to-speech, audio timing, composition scaffold, SFX, mix, captions, assembly, QC |
| Schemas | `schemas/` | JSON contracts between steps |

## Sample output

Five articles from five modules, covering all four article types the style guide handles:

| Article | Module | Type | Spoken words · runtime | Scenes | Fact-check | Files |
|---|---|---|---|---|---|---|
| [Cliffhangers: 10 types](https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers) | Write your episodes | list | 881 · 6:13 (extended) | 20 | clean | [screenplay](samples/cliffhangers/screenplay.md) · [**storyboard**](samples/cliffhangers/storyboard.md) · [fact-check](samples/cliffhangers/factcheck.md) |
| [Outline your first 10 episodes](https://sherpa.pocketfm.com/academy/plan-your-story/outline-your-first-10-episodes) | Plan your story | how-to | 559 · 3:58 | 12 | clean | [screenplay](samples/outline-your-first-10-episodes/screenplay.md) · [fact-check](samples/outline-your-first-10-episodes/factcheck.md) |
| [How do I apply for a Gold contract?](https://sherpa.pocketfm.com/academy/earn/how-to-apply-for-a-gold-contract) | Earn | how-to | 535 · 3:47 | 12 | clean | [screenplay](samples/how-to-apply-for-a-gold-contract/screenplay.md) · [fact-check](samples/how-to-apply-for-a-gold-contract/factcheck.md) |
| [How does Pocket FM decide who hears my story?](https://sherpa.pocketfm.com/academy/grow-your-audience/how-listeners-find-your-story) | Grow your audience | concept | 556 · 3:56 | 11 | 1 line flagged for review | [screenplay](samples/how-listeners-find-your-story/screenplay.md) · [fact-check](samples/how-listeners-find-your-story/factcheck.md) |
| [My Vampire System](https://sherpa.pocketfm.com/academy/learn-from-the-hits/my-vampire-system) | Learn from the hits | case study | 612 · 4:22 (extended) | 12 | clean | [screenplay](samples/my-vampire-system/screenplay.md) · [fact-check](samples/my-vampire-system/factcheck.md) |

*Learn from the hits* is used instead of *Genre guides*, so the case-study type is exercised.

> *These are the samples as submitted on 3 Dec. Rewritten versions are in [post-submission/samples/](post-submission/samples/); see [Update: after the submission](#update-after-the-submission).*

Runtimes are computed from word counts at the measured 150 wpm, plus pauses (Cliffhangers shows its rendered length). `validate.py` fails a script that skips, reorders or rushes (under 15 s) any section or list item.

Lines flagged **UNSURE** are left for a human to decide and listed at the top of each `factcheck.md`. Lines found **UNSUPPORTED** go back to the writer automatically. Earlier verdicts are kept in each `factcheck_pass1.json`.

## Videos

The final Cliffhangers video (v3) is hosted on Google Drive: **[watch it here](https://drive.google.com/drive/folders/1a9RELKgUyjFx6vPneDHfNLCMZLOiZcSA?usp=sharing)**. It's kept out of the repo because of its size. It's 6:13 long and covers all ten types in the article's order (QC in [samples/cliffhangers/video/qc_report.md](samples/cliffhangers/video/qc_report.md)). Two earlier versions fell short: the first lacked context and a clear call to action, and the second rushed or skipped types. The decisions that fixed this (D47, D49–D50) produced v3, the version shared here.

## Time per video

The unit time to turn one article into a finished video. Stage 0 isn't included: it runs once, not per article.

| Part | What happens | Default article (3–4 min video) | Extended article (up to 7 min, e.g. Cliffhangers) | Source |
|---|---|---|---|---|
| **A · Screenplay** | fetch → plan length → extract → write → fact-check → revise | **7–12 min** (measured) | **12–15 min** (measured) | Step run times from the sample runs: extraction 1–1.5 min, writing 3.5–5.5 min (8.7 min for Cliffhangers v3), fact-check 1.5–2.5 min, a revision round about 1 min |
| **B · Storyboard** | screenplay → storyboard, plus a fact-check of its on-screen text | **10–15 min** (measured) | **12–15 min** (measured) | Storyboard runs: Cliffhangers v1 9.6 min, v2 13 min, v3 10.6 min; on-screen fact-checks 2–3 min |
| **C · Video** | voiceover → scene building → render → music, SFX and captions → assembly → QC | **25–30 min** (measured) | **30–35 min** (measured) | v3 file times: voiceover 06:35, QC done 07:07 (32 min). Scene builders run in parallel (7–13 min). Renders: 4:49 (v1), 6:50 (v2), 7:55 (v3), per the decisions log and render output. Assembly about 2 min, QC 2–3 min |
| **Total** | one article → finished MP4 | **about 45–55 min** | **about 55–65 min** | sum of the rows above |

Time spent waiting on you (choosing the voice, approving the music, reviewing UNSURE lines) is not included.

## Unit cost per video

| Metric | Per video | Source |
|---|---|---|
| **Time, article to finished video** | 45–55 min (60–65 min for long articles): screenplay 7–15 min, storyboard 10–15 min, video 25–35 min | Measured across the sample runs |
| **Human review time** | 10–15 min: checking flagged lines and watching the final cut | Estimate |
| **AI usage** | Not yet measured. The run logs record tokens for every step, so totalling them per stage is the next step | — |
| **Tools** | No per-video cost: FFmpeg, Whisper and HyperFrames are open-source, the voice is free, and music is a one-off licence | Tool licences |
| **Fix rounds per script** | At most two fact-check rounds; most scripts needed one fix | Fact-check logs |
| **Errors reaching the viewer** | 0 unsupported lines across all five scripts after checks | Fact-check results |

## Running it

Requirements: **Windows, macOS or Linux** with **Python 3.10+**, **FFmpeg**, **yt-dlp** and **Claude Code**; **Node 22+** for Stage 2.

```
pip install -r requirements.txt      # use python3 -m pip on macOS/Linux
python scripts/doctor.py             # checks every tool and prints how to install anything missing
```

The commands below work the same in bash and PowerShell. Use `python3` instead of `python` on macOS/Linux, or the **PY** path that `doctor.py` prints.

```
# Stage 1, in Claude Code, from the repo root
/article-to-video https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers --storyboard --out samples

# deterministic checks on any run folder
python scripts/stage1/validate.py all samples/cliffhangers
```

Stage 0 (`/learn-style`) stops for human approval at the reference shortlist (Step G). Downloaded reference videos, frames, transcripts and raw comments live in the cache folder `doctor.py` prints (`SHERPA_CACHE` if set, else the OS cache folder: `%LOCALAPPDATA%\sherpa-video-agent\Cache` on Windows, `~/Library/Caches/sherpa-video-agent` on macOS, `~/.cache/sherpa-video-agent` on Linux) and are **never** committed. The references are used to learn style only; no content is copied.

## Rendering a video (Stage 2)

One-time setup, from the repo root:

```
npm install
npx hyperframes browser ensure
pip install edge-tts
```

Then, in Claude Code:

```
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

## Update: after the submission

This section covers work done **after the 3 Dec submission**, in response to feedback that the videos **took the articles too literally and lacked creative craft**. Everything above describes the submitted version, which is tagged [`submission-3-dec`](https://github.com/kritikasant2016/sherpa-video-agent/tree/submission-3-dec).

**What changed**
- **Every sentence is labelled** by type (Information, Supporting, Scene-setting, Question, Preview, Page leftover) and given a place in the video. The agent drafted labels for Gold contract and Cliffhangers; I reviewed and corrected every line and made the rule decisions (Preview, second summary boxes, show attribution, excerpt kinds). Those sheets became the examples for a rubric; the agent then labelled three more articles from it, and I reviewed them.
- **Every video has the same shape:** the article's opening as the hook, a short preview of the summary box, the body in order, a recap, and a call to action. This replaces the earlier "no previews" rule (D50).
- **Lines are delivered by type:** show excerpts are read as narration, dialogue, inner thought or system message. Sentences are kept short for the ear.
- **The article's own images** are the first choice for visuals.
- **Every video ends on one clear action:** the article's own, then a fixed Sherpa line if the article doesn't name Sherpa.
- **Quality is measured.** Every script must pass four gates: accuracy, coverage, order and length. Then a separate judge scores the new script and the original blind, as A and B.

**Evidence: original vs new script, same five articles.** Scores (1–3) are in the order Not too literal / Hook / Delivery / Clarity / Writer respect / One clear action.

| Article | Copied word for word, original → new | Original | New | Gates (original / new) |
|---|---|---|---|---|
| Cliffhangers | 29.2% → **7.1%** | 2 2 2 3 3 3 | 3 3 3 2 3 3 | fail / pass |
| Gold contract | 13.2% → **5.2%** | 3 2 1 2 3 2 | 3 3 3 2 3 3 | fail / pass |
| How listeners find your story | 37.8% → **18.3%** | 2 2 1 3 3 2 | 3 3 2 2 3 3 | fail / pass |
| My Vampire System | 26.9% → **9.8%** | 2 1 1 3 3 1 | 3 3 2 2 3 3 | fail / pass |
| Outline your first 10 episodes | 22.7% → **4.3%** | 2 2 2 3 3 2 | 3 3 3 2 3 3 | fail / pass |

The originals fail the Coverage and Order gates because they have no preview, and some speak page text. The new scripts are less literal and win on hook, delivery and action. They score lower on clarity for the ear: within the length cap, the preview and the added context make the scripts denser. Each score is from one judge and varies by about ±1. Full results are in [post-submission/evaluation.md](post-submission/evaluation.md). No new video was rendered.

**Where to look**
- **How it works now:** [docs/process_post_submission.md](docs/process_post_submission.md), with an updated flowchart.
- **Every decision since the submission:** [docs/decisions_log_post_submission.md](docs/decisions_log_post_submission.md), P0–P11.
- **The labelled spreadsheets:** [post-submission/labels/](post-submission/labels/).
- **The new screenplays**, plus the Cliffhangers storyboard: [post-submission/samples/](post-submission/samples/).
- **The original submission:** tag [`submission-3-dec`](https://github.com/kritikasant2016/sherpa-video-agent/tree/submission-3-dec). The original samples are unchanged in `samples/`.
