# How this was built: process and decisions

This note explains how I approached the brief, what I decided at each fork, and why. Every decision is numbered and dated in [decisions_log.md](decisions_log.md) (D1–D28). This page is the readable version.

## The shape of the agent

```mermaid
flowchart TD
    subgraph S0["Stage 0 · learn the style (run once, refresh occasionally)"]
        A["A. Define 'good'<br/>proven teaching ranks · performance gates"] --> B
        B["B. yt-dlp search<br/>12 queries · metadata only<br/>101 candidates (2–8 min)"] --> C1
        C1["C1. Performance gate<br/>4 equal-weight percentiles<br/>34 pass"] --> C2
        C2["C2. Teaching score<br/>top-80 comments × top 20<br/>comment-rater subagents + endorsements"] --> D
        D["D. Content check (top 7)<br/>Whisper · FFmpeg scene cuts<br/>contact sheets reviewed by eye"] --> E
        E["E. Reproducibility ≥ 0.4<br/>+ pre-screen of ranks 8–16"] --> F
        F["F. Map to article types<br/>concept · how-to · list · case study"] --> G
        G{{"G. Human gate<br/>4 references approved"}} --> H
        H["H. Measure → style_guide.md<br/>+ style_params.json"]
    end

    subgraph S1["Stage 1 · per article (/article-to-video URL)"]
        P1["1. fetch_article.py<br/>sentences with IDs S001…"] --> P2
        P2["2. article-extractor<br/>core idea · points · examples<br/>+ article type"] --> V1
        V1(["validate: quotes verbatim"]) --> P3
        P3["3. screenplay-writer<br/>follows style guide section"] --> V2
        V2(["validate: 450–600 words<br/>180–240 s · ids · hook timing"]) --> P4
        P4["4. fact-checker (separate, fresh context)<br/>sees ONLY article + script"] --> Q
        Q{"UNSUPPORTED?"} -- yes --> P3
        Q -- no --> P5
        P5["5. storyboarder<br/>timing.json → shots, text, VO, transitions, cues"] --> V3
        V3(["validate: contiguous timeline<br/>VO identical to screenplay"]) --> P6
        P6["6. fact-check on-screen text → render .md"]
    end

    H -. "style_guide.md · style_params.json" .-> P3
    H -.-> P5
```

## Key decisions, in order

**1. What "good" means (Step A, D4).** I recommended **proven teaching**, measured by comments saying the viewer understood or applied the lesson, as the ranking signal, with **performance** used only as a gate. Views and likes mostly reflect thumbnails, algorithms and channel size. They say little about whether a writer learnt anything. Performance still matters as a minimum bar, because a video with no reach has too few comments to judge. You approved this, and also cut the budget: 12 queries, top-80 comments for the top 20, endorsement search for the top 10, a shortlist of 5–7, and equal gate weights (D5, D6).

**2. Correcting for channel size and age (D5).** Outperformance is views ÷ the channel's median over its last 30 uploads, which beats views ÷ subscribers. Velocity is log(views)/log(days+1). Videos under 30 days old are excluded.

**3. LLMs judge, scripts verify (D1, D3).** LLM subagents do the work that needs judgement: labelling comments, extracting ideas, writing, checking, storyboarding. Anything that can be checked mechanically is checked by Python: verbatim quotes, sentence IDs, word counts, runtime, timeline continuity, and the screenplay's VO matching the storyboard's VO. That caught real errors:
- a dropped comma in a quote
- a mistyped comment ID
- a silent FFmpeg failure

**4. Writer ≠ checker (D2).** The fact-checker is a fresh subagent that reads only the article and the script. It never sees the writer's notes or the extraction. A **planted-error test** ([tests/planted_error](../tests/planted_error/README.md)) inserted two invented facts. The checker caught both and raised no false alarms on the other 88 lines.

**5. The surprise in Step E (D23).** Five of the top 7 by teaching evidence were **presenter-led**, including the closest topic match, "How to Write a Cliffhanger", which an AI pipeline can't reproduce. Rather than lower the bar for teaching, I pre-screened ranks 8–16 by sampling frames and set an explicit rule: a video must be **≥ 0.4 reproducible**, and qualifiers are then ranked by teaching. For presenter-led qualifiers, we borrow structure, cards and diagrams, never the presenter.

**6. Honest limits of measurement (D13, D20, D24).**
- Community endorsement turned out to be a thin signal: no Reddit recommendations were found for any of the top 10.
- Audio measurement is heuristic. It can show how loud the music is and how often SFX play, but not their mood.
- Scene detection can't measure morphing motion graphics. That was one reason Kurzgesagt was dropped at Step G.

**7. From references to rules (D26–D28).**
- **Pace:** 150 wpm, between the narrated reference (142) and the presenters (155–204). It also maps the brief's 450–600 words onto 3–4 minutes.
- **Hooks:** promise deadlines per type, from 15.5–25 s measured.
- **Music:** set *below* the references' level, because the only critical comments on one video were about loud music.
- **SFX:** only on card entrances.

**8. Media hygiene (D7, D12).** Search is metadata-only. Only the shortlisted videos were downloaded, at 360p, into a cache outside the repo. Transcripts, frames and raw comment text stay local. The repo holds only numbers, labels and my notes.

## Results

The sample outputs and their fact-check results are listed in the [README](../README.md#sample-output).
