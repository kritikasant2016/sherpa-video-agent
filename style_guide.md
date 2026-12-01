# Sherpa explainer style guide

Produced by Stage 0 (`/learn-style`). It sets how every Sherpa article video looks, sounds and moves. The screenplay writer and the storyboarder both follow it, and `style_params.json` holds the numbers the validator enforces.

**Where it comes from.** It's based on four references chosen by *proven teaching* (viewer comments showing people understood the lesson and applied it), then filtered to styles an AI pipeline can make (see [stage0_output/reference_report.md](stage0_output/reference_report.md)):

| Ref | Used for | What we borrow |
|---|---|---|
| **R1** School of Life, *What is Emotional Intelligence?* | concept, plus the house visual style | flat cut-out illustration, everyday metaphors drawn as props, calm narration, near-silent bed |
| **R2** rachel writes, *How to Write a Short Story* | how-to | full-screen numbered step cards on textured paper, a "pain then flip" hook, SFX on card entrances |
| **R3** Joe Webb, *Character Arc guide* | list | one card per item, made of a number, a name and a tiny line diagram, at a quick, even rhythm |
| **R4** Write for Animation, *Paperman in 3 Acts* | case study | a structure diagram with a moving marker set beside the analysed moment, and a central question stated as a title card |

**What we never borrow.** We take style only, never content: no phrasing, examples, jokes or visuals are copied. R2–R4 are presenter-led, but we never use a presenter. Their talking-head segments become illustration or text cards.

---

## 1. Measured numbers (`stage0_output/metrics.json`)

| | R1 concept | R2 how-to | R3 list | R4 case study | → Our target |
|---|---|---|---|---|---|
| Words per minute | **141.6** (narrated) | 204.1 (presenter) | 165.9 (presenter) | 155.0 (presenter) | **150 wpm** |
| Median shot length | 3.4 s | 6.4 s | 3.4 s | 2.4 s | 3–6 s, depending on type |
| Cuts per minute | 9.5 | 5.8 | 11.1 | 16.9 | 10–14 |
| Time to the promise | 15.5 s | 17.0 s | >25 s (skit) | 25.0 s | **by 18–25 s** |
| Music bed | none (gaps at −54 dB) | yes, 12.7 dB under voice | yes, 9.1 dB under | yes, 12.1 dB under | **15 dB under voice** (20 for concept) |
| SFX per minute | 1.1 | 3.0 | 3.3 | 2.7 | 1–3.5, depending on type |
| SFX landing on a cut | 17% | 62% | 38% | 0% | card entrances only |

The audio numbers are heuristics (decision D13). They show how much music and SFX each video uses, not which instruments or moods.

**Why 150 wpm.** R1 is the only narrated reference, and it runs at 142 wpm. The presenters talk faster (155–204 wpm), but they have a face carrying the delivery. Sherpa's viewers are writers for an audio platform, often watching on a phone. 150 wpm sits just above R1 and at the slow end of the presenters, and it maps the brief's 450–600 words onto 3:00–4:00 exactly. In practice, with line and scene pauses included, **480–560 words** lands safely in range.

**Why 15 dB under voice and not ~11.** The references sit at 9–13 dB. But in a gate-passing video from our pool, the *only* critical comments were complaints that the music was too loud (D19 note). A slightly lower bed costs nothing and avoids that.

---

## 2. Rules for every video

**Voice and script**
- One narrator, warm, mid-pace, gender-neutral by default, speaking directly to "you" (the writer).
- Short spoken sentences (under 20 words). No parentheses. Numbers said the way a person says them.
- Every claim comes from the article (see the fact-check stage). Quoted show lines are read word for word, and the show is named.
- Structure: **hook → promise → body → recap → one call to action**. The call to action comes from the article's own closing box ("Try it on your next episode…").

**Hook (scene 1)**
- Open on the article's most concrete moment: a quoted line, a number, a situation or a frustration. Never open with "In this video…".
- Use the device that matches the type:
  - **R1, concept:** state the idea plainly in one sentence.
  - **R2, how-to:** voice the writer's pain in 2–3 blunt lines, then flip it.
  - **R4, case study:** pose the question the case answers.
- R3's comic skit cold open is *not* adopted, because it delays the promise past 25 s.
- The hook must end by `hook_max_s`, and the **promise** ("here's what you'll get") must land by `promise_by_s` (per type, in §3).

**Visual language** (all makeable by an AI or motion-graphics pipeline)
- **Illustration:** flat cut-out characters, simple shapes, visible texture (paper, burlap) as in R1. Characters are generic writers and listeners, never real people. Pocket FM shows appear only as **quote cards**, never as cover art, unless an official asset is supplied.
- **Text cards** (R2): full-screen, bold condensed sans, white on a dark textured background. Use them for step names, list-item names and key terms. Keep them to **3–8 words**, plus an optional one-line subtitle. Each one is on screen for at least 2 s, or 1 s per 3 words, whichever is longer.
- **Diagrams** (R3, R4): one simple diagram per idea, such as a line graph, a wheel, a timeline or two boxes and an arrow. Draw them on, then hold. A moving **marker** shows "where we are" in a structure.
- **Quote cards:** show dialogue set like a script page, with the show name in small caps underneath. Read word for word.
- **Palette:** 1 dark base, 1 paper or light base, 1 accent (Sherpa orange-red recommended), and 2 neutrals. Keep it consistent across the series.
- **Never:** a talking head, stock footage of people, or screen recordings of other platforms.

**Cut rhythm**
- Shots run 3–6 s (per-type ranges in §3). Change at least one thing on screen every 4–6 s, even within a held illustration (a prop enters, a label appears).
- Transitions: hard cuts inside a scene. Between scenes, use a 0.3–0.5 s push or wipe, or a match cut on a shape. A fade only at the very start and end.

**Music and sound**
- One royalty-free bed per video, which may change once at the midpoint or recap. It sits **15 dB under the voice** (20 for concept) and swells to about 6 dB under in gaps of 1 s or more. Duck it fully for quoted show lines.
- **SFX are accents, not wallpaper.** Put them on text-card and list-item entrances (a soft whoosh or paper slide), a "click" when a marker moves, and a single low hit on the hook's turn. Don't put an SFX on every cut. Densities are in §3.

---

## 3. By article type

### Concept explainer, "How does X work?" (reference R1)
- **Scenes:** 7–11. **Hook ≤ 16 s, promise by 20 s.** Shots 3–5 s.
- **Template:**
  1. Hook: the concept in one plain sentence, plus why it matters to *your* story.
  2. Promise.
  3. A common misbelief, set against the reality (from the article).
  4. 2–4 mechanism scenes, one moving part each, each with one diagram.
  5. A concrete example from the article.
  6. What it means for you (the article's advice).
  7. Recap.
  8. Call to action.
- **Visuals:** a recurring illustrated "writer" character who experiences the mechanism. Abstract parts are drawn as everyday props (R1 draws EQ as a magnifying glass on a heart). One diagram builds over the mechanism scenes.
- **Sound:** a near-silent bed, 20 dB under, or none. Allow 0.5–1.5 SFX per minute and keep them gentle.

### How-to guide, "How do I…?" (reference R2)
- **Scenes:** 8–12. **Hook ≤ 15 s, promise by 20 s.** Shots 4–6 s.
- **Template:**
  1. Hook: the writer's pain in 2–3 blunt lines, then the flip.
  2. Promise: "N steps", with the step list flashed as cards.
  3. One scene per step. Each opens on a full-screen **numbered step card** ("1. Name the question"), then an illustration or UI mock-up of the step being done.
  4. One "watch out" scene, if the article lists mistakes.
  5. Recap: all step cards on one screen.
  6. Call to action.
- **Visuals:** numbered step cards are the spine, and their numbering matches the article. Product steps (e.g. Sherpa screens) are shown as clean, simplified UI mock-ups. Labels match the article's own wording exactly.
- **Sound:** bed 15 dB under, 2–3.5 SFX per minute, most of them on step-card entrances (R2 lands 62% of its SFX on cuts).

### List article, "N types of…" (reference R3)
- **Scenes:** 10–16. **Hook ≤ 12 s, promise by 18 s.** Shots 3–4.5 s.
- **Template:**
  1. Hook: the article's single best example of one item.
  2. Promise: "N types", with a grid of N cards appearing.
  3. Items, each with a card showing **number + name + a tiny diagram or icon**, then one line of definition and at most one example. Give each item about the same time (10–20 s), even if that means grouping two short items into one scene. If the scene name says it's merged, every item is still named.
  4. A "how to choose or rotate" scene if the article has one.
  5. Recap grid.
  6. Call to action.
- **Visuals:** a consistent card template for every item, so viewers feel the rhythm. Use a progress indicator (e.g. "4/10") in a corner. Show examples as quote cards.
- **Sound:** bed 15 dB under, 2.5–3.5 SFX per minute. Use the *same* entrance SFX for every item card, so it works as an audio bullet point.

### Case study, "Learn from the hits" (reference R4)
- **Scenes:** 8–12. **Hook ≤ 12 s, promise by 25 s.** Shots 2.5–4 s.
- **Template:**
  1. Hook: the question this show answers for the writer.
  2. Promise: name the show and the lesson(s).
  3. Setup: premise, lead and genre, in 2 lines, exactly as the article states them.
  4. 3–5 moments, each with **a structure diagram plus a marker** showing where in the story we are, set beside a quote card of the moment.
  5. The lesson(s) stated plainly.
  6. How to use it in your own story.
  7. Recap.
  8. Call to action.
- **Visuals:** a persistent split screen, with the structure diagram on the left and the story moment (quote card or illustration) on the right. The marker moves between moments with a "click". Introduce the show with a title card (name, genre), not cover art.
- **Sound:** bed 15 dB under, 2–3 SFX per minute: marker clicks plus a final hit on the lesson. R4 holds its densest SFX for the ending, and we do the same on the recap.

---

## 4. What the storyboard must specify (checked by `validate.py`)
- Exact scene and shot timecodes, contiguous, from `timing.py`.
- For each shot: the visual, the layout, the motion, and the on-screen text with in and out times and a style.
- The VO lines, verbatim from the screenplay.
- The transition into each scene, with its type and duration.
- At least one BGM cue per scene, and SFX cues with times and levels.

The global section covers palette hex codes, fonts, voice direction and a royalty-free music brief.
