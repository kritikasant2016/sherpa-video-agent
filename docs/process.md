# How this was built: process and decisions

> See [process_post_submission.md](process_post_submission.md) for changes made after the 3 Dec submission.

This note explains how I approached the brief, what I decided at each fork, and why. Every decision is numbered and dated in [decisions_log.md](decisions_log.md) (D1–D52). This page is the readable version.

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
        P1["1. fetch_article.py<br/>sentences with IDs S001… (+ cta buttons)"] --> P1b
        P1b["1b. plan_length.py<br/>3–4 min · up to 7 · or parts<br/>+ ordered coverage units"] --> P2
        P2["2. article-extractor<br/>core idea · points · examples<br/>+ article type"] --> V1
        V1(["validate: quotes verbatim"]) --> P3
        P3["3. screenplay-writer<br/>follows style guide section"] --> V2
        V2(["validate: length from plan · ids<br/>coverage in order · ≥15 s per item"]) --> P4
        P4["4. fact-checker (separate, fresh context)<br/>sees ONLY article + script"] --> Q
        Q{"UNSUPPORTED?"} -- yes --> P3
        Q -- no --> P5
        P5["5. storyboarder<br/>timing.json → shots, text, VO, transitions, cues"] --> V3
        V3(["validate: contiguous timeline<br/>VO identical to screenplay"]) --> P6
        P6["6. fact-check on-screen text → render .md"]
    end

    subgraph S2["Stage 2 · storyboard → video (/render-video DIR)"]
        R1["1. edge-tts, one file per VO line<br/>(voice picked from 3 auditions)"] --> R2
        R2["2. measure real audio<br/>→ timing_actual.json"] --> R3
        R3["3. re-time storyboard to the voice<br/>(retime_storyboard.py --timing)"] --> R4
        R4["4. HyperFrames scenes<br/>shared kit + scene-builder subagents"] --> R5
        R5(["lint · check"]) --> R6
        R6["5. render silent 1080p30"] --> R9
        R3 --> R7["6. mix: VO + licensed music (cue envelope)<br/>+ synthesized SFX → −16 LUFS"]
        R3 --> R8["7. Whisper timing + script words<br/>→ ASS captions"]
        R7 --> R9
        R8 --> R9
        R9["8. FFmpeg assemble + burn captions<br/>H.264/AAC MP4"] --> R10
        R10["9. QC: frames vs storyboard,<br/>length, loudness, caption sync"]
    end

    H -. "style_guide.md · style_params.json" .-> P3
    H -.-> P5
    P6 -. "storyboard.json" .-> R1
    H -. "visual language" .-> R4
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

**6. Honest limits of measurement (D13, D20).**
- Community endorsement turned out to be a thin signal: no Reddit recommendations were found for any of the top 10.
- Audio measurement is heuristic. It can show how loud the music is and how often SFX play, but not their mood.
- Scene detection can't measure morphing motion graphics. That was one reason Kurzgesagt was dropped at Step G.

**7. From references to rules (D26–D28).**
- **Pace:** 150 wpm, between the narrated reference (142) and the presenters (155–204). It also maps the brief's 450–600 words onto 3–4 minutes.
- **Hooks:** promise deadlines per type, from 15.5–25 s measured.
- **Music:** set *below* the references' level, because the only critical comments on one video were about loud music.
- **SFX:** only on card entrances.

**8. Media hygiene (D7, D12).** Search is metadata-only. Only the shortlisted videos were downloaded, at 360p, into a cache outside the repo. Transcripts, frames and raw comment text stay local. The repo holds only numbers, labels and my notes.

## Stage 2: from storyboard to video (D34–D43)

**9. The voice sets the clock (D34).** The voiceover is synthesized first, one file per line, and measured. The storyboard is then re-timed onto those real anchors. The total matched the plan to within 0.03 s, yet individual scenes had drifted by up to 3.7 s and the recap by 4.9 s. Timing visuals from measured audio makes them impossible to drift.

**10. Motion graphics, not AI video (D35).** Scenes are HTML/SVG/GSAP rendered by HyperFrames: deterministic, editable, with on-screen text copied verbatim from the fact-checked storyboard, and no likeness or rights risk.
- A shared kit carries the house style.
- I built one scene by hand as the worked example.
- Four `scene-builder` subagents built the rest in parallel, then aligned to one item-card template.

**11. Sound with clear rights (D36, D37, D39).**
- **Voice:** Ava (edge-tts), picked from three auditions.
- **Music:** a Pixabay track you chose, kept out of git because its licence forbids redistributing it as a standalone file.
- **SFX:** synthesized and CC0.
- **Mix:** the music follows the storyboard's own cue envelope and sits about 15–17 dB under the voice, and the whole mix is normalized to −16 LUFS.

**12. Captions you can trust (D40, D45).** Whisper supplies the *timing* and the script supplies the *words*, so names are never misspelled. Word starts are snapped to the voiceover's measured pauses, because Whisper stretches words back over silence. A caption-safe band (D38) keeps captions clear of the visuals.

**13. QC by numbers and by eye (D43, D44).** Automated checks cover format, duration, loudness, music margin, audio offset and caption sync. Then one frame per scene is compared with the storyboard. The review caught a blank card flash and an early caption, and both were fixed before delivery. Results are in `samples/cliffhangers/video/qc_report.md`.

## v2 to v3: length follows content (D49–D50)

**14. Reviewing as the viewer, twice.**
- **v1 → v2:** v1 had no context, rushed pacing and no call to action. That brought in the viewer-and-goal brief and the narrative arc (D47).
- **v2 → v3:** v2 still previewed everything at 0:17, then skipped or rushed half the types. The cause was the 3–4 minute cap, not the writing.

**15. Length follows content (D49).** A new step before writing (`plan_length.py`) estimates each article's content load and picks a tier with a one-line reason:
- **default:** 3–4 min
- **extended:** up to 7 min
- **parts:** each 3–5 min, with its own recap and call to action

Cliffhangers is extended (5.4–6.6 min).

**16. Coverage is enforced, not hoped for (D50).** `validate.py` maps every section and list item to scenes by sentence ID. It fails the run if anything is missing or out of order, if a list item gets under 15 s, or if a list item is never named. Previews fail too, because they cite later sections early.

**17. v3 rendered (D52).** The same pipeline renders the complete, in-order script at 6:13. QC passes, and a manual pause check showed the one caption-sync failure reading was the checker's error.

## Results

The sample outputs and their fact-check results are listed in the [README](../README.md#sample-output).
