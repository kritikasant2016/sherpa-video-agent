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

## 1b. Length follows content (D49)

The original brief asked for 3–4 minutes, but dense articles came out rushed and incomplete in it. So before writing, `scripts/stage1/plan_length.py` estimates the article's content load and decides the length. It writes `length_plan.json` with a one-line reason.

| Tier | When | Length | Words (at 150 wpm) |
|---|---|---|---|
| **default** | the content fits without rushing | 3–4 min (180–240 s) | 450–600 |
| **extended** | dense: e.g. a list of more than 5 items, or a multi-step method plus examples | up to 7 min (target set from the estimate) | about 2.3 words per second of target |
| **parts** | still won't fit in 7 min | a short series, each part 3–5 min | per part |

- **Each part** is a complete video: it has its own hook (part 2 onwards: "Part 2: …"), its own recap and its own call to action.
- **The estimate** uses one fixed allowance for hook, context, recap and call to action (60 s), about 20 s per list item, about 12 s per method step, and 10–25 s per other section, depending on its length.
- **Minimum voiceover per list item: 15 s.** Each needs at least its name, a one-line definition and the article's example, so nothing is rushed.

---

## 2. Rules for every video

**Voice and script**
- One narrator, warm, mid-pace, gender-neutral by default, speaking directly to "you" (the writer).
- Short spoken sentences (under 20 words). No parentheses. Numbers said the way a person says them.
- Every claim comes from the article (see the fact-check stage). Quoted show lines are read word for word, and the show is named.
- Structure: **hook → promise → body → recap → one call to action**. The call to action comes from the article's own closing box ("Try it on your next episode…").

**Hook (scene 1)**
- Open on **the writer's problem**: a frustration or a moment the viewer recognises from their own writing, in the article's terms (see §3). Never open with "In this video…", and never open *inside* a show the viewer hasn't been introduced to (D47).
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

## 3. Narrative structure, for every article type (D47)

Added after reviewing the v1 Cliffhangers video as the target viewer. It had no context, rushed pacing and no call to action.

**Who it's for.** A new or early Pocket FM writer, who may not know any Pocket FM show, the article's terms, or why they matter on Pocket FM.

**The goal of every video.** After watching, the writer understands the idea and opens Sherpa to apply it.

| Beat | Share of runtime | What it does | Rules |
|---|---|---|---|
| **1. Hook: the article's opening** (P2) | ~5–8% | The article's own opening, the editorial or story lines outside the summary box, reordered to come first | Never a "Spoilers ahead…" line. A Pocket FM show scene is introduced in its first line, by name and genre. Ends by `hook_max_s` |
| **1b. Preview** (P2) | as long as the box | What the video will cover: one short line per summary-box ("In short") item, naming the topic only | Every summary-box item, nothing else. A spoiler line, if any, is an on-screen note right after the hook |
| **2. Context** | ~10–15% | What this is, and **why it matters on Pocket FM** specifically (e.g. listeners hear silence and decide in it; endings are what they pay to resolve) | Only what the article says about Pocket FM. Preview topics are explained here and below where the article covers them, not repeated as separate points |
| **3. The core method** | ~20–30% | The article's method or mechanism (its steps, rule or model), given room to land | Never squeezed. If the article has numbered steps, each gets a card |
| **4. Examples** | ~30–40% | The method shown working in real shows | Introduce each show the first time as **"a Pocket FM <genre> show"** (genre from the excerpt attribution), e.g. "Signed & Bound, a Pocket FM romance show". Say "hit" only where the article calls that show a hit (D48). Then set up the moment, then the quote |
| **5. Recap** | ~8–12% | Everything back on one screen | For list articles this is also where non-featured items are named (below) |
| **6. Call to action: open Sherpa** | ~5–8% | The **one** action, from the article's own CTA or closing box, e.g. "Open your draft in Sherpa", "Pick an ending type" | Button labels quoted exactly and shown as a UI-style button. Never an invented feature or claim |

**Complete coverage, in the article's order (D50).** This replaces D47's rule of "2–4 items in depth plus a fast recap".
- Every section and every list item of the article appears, **in the article's order**: the units in `length_plan.json`.
- **Each list item** gets its name, a one-line definition and its example from the article, with **at least 15 s** of voiceover. Items may differ in depth.
- **Nothing is skipped, merged or reordered.** The validator fails the run otherwise.
- **The method and each item are introduced when we reach them.** The only up-front preview is the summary box (P2, replacing D50's "no previews"); no other up-front grid. A recap grid is fine at the end.
- **Credit the writer's craft (P2).** Never invent a show's author. Describe a technique as the show's writer's choice and its effect on listeners ("Notice the choice the writer of … makes"), speaking to the viewer as a fellow writer.
- **If that doesn't fit in 7 min,** split into parts (§1b) rather than cutting items short.

**Signposting.** At each beat change, one short bridge line tells the viewer where they are, e.g. "Here's how to build one." or "Now watch it work." These lines carry no claims (`bridge: true`).

---

## 4. By article type

The templates below fill in beats 3–5 of §3 for each type. Beats 1, 2 and 6 always follow §3.

### Concept explainer, "How does X work?" (reference R1)
- **Scenes:** 7–11. **Hook ≤ 16 s, promise by 20 s.** Shots 3–5 s.
- **Template:**
  1. Hook: the writer's problem the concept explains (§3).
  2. Context and promise: the concept in one plain sentence, and why it matters on Pocket FM.
  3. A common misbelief, set against the reality (from the article).
  4. 2–4 mechanism scenes, one moving part each, each with one diagram.
  5. A concrete example from the article.
  6. What it means for you (the article's advice).
  7. Recap.
  8. Call to action from the article (§3, beat 6).
- **Visuals:** a recurring illustrated "writer" character who experiences the mechanism. Abstract parts are drawn as everyday props (R1 draws EQ as a magnifying glass on a heart). One diagram builds over the mechanism scenes.
- **Sound:** a near-silent bed, 20 dB under, or none. Allow 0.5–1.5 SFX per minute and keep them gentle.

### How-to guide, "How do I…?" (reference R2)
- **Scenes:** 8–12. **Hook ≤ 15 s, promise by 20 s.** Shots 4–6 s.
- **Template:**
  1. Hook: the writer's pain in 2–3 blunt lines, then the flip (§3).
  2. Context and promise: why this matters on Pocket FM, then "N steps", with the step list flashed as cards.
  3. One scene per step. Each opens on a full-screen **numbered step card** ("1. Name the question"), then an illustration or UI mock-up of the step being done.
  4. One "watch out" scene, if the article lists mistakes.
  5. Recap: all step cards on one screen.
  6. Call to action from the article (§3, beat 6).
- **Visuals:** numbered step cards are the spine, and their numbering matches the article. Product steps (e.g. Sherpa screens) are shown as clean, simplified UI mock-ups. Labels match the article's own wording exactly.
- **Sound:** bed 15 dB under, 2–3.5 SFX per minute, most of them on step-card entrances (R2 lands 62% of its SFX on cuts).

### List article, "N types of…" (reference R3)
- **Scenes:** 8–14 at 4 min, scaling with length (the validator scales the range). **Hook ≤ 12 s, promise by 18 s.** Shots 3–4.5 s.
- **Template** (follows §3; D47, revised by D50):
  1. Hook: the article's opening (§3, P2); a show scene is introduced by name and genre in its first line.
  2. Preview: one short line per summary-box item (§3, P2). Then context: what the thing is and why it matters on Pocket FM.
  3. The method: if the article has one (e.g. "four steps to build an ending"), it gets its own scene, with one card per step, introduced as we reach each. It's never squeezed.
  4. Every item, **in the article's order**. Each has an item card showing **number + name + a tiny diagram or icon**, then a one-line definition, then its example: introduce the show as a Pocket FM \<genre\> show, set up the moment, then the quote. At least 15 s each, about 20–30 s for richer examples.
  5. Any later sections in the article's order (e.g. "Mistakes to avoid", "how to rotate").
  6. Recap: the method and the full grid, now that every item has been seen.
  7. Call to action from the article (§3, beat 6).
- **Visuals:** a consistent card template for every item, with a progress indicator (e.g. "4/10") in a corner. Show examples as quote cards.
- **Sound:** bed 15 dB under, 2.5–3.5 SFX per minute. Use the *same* entrance SFX for every item card, so it works as an audio bullet point.

### Case study, "Learn from the hits" (reference R4)
- **Scenes:** 8–12. **Hook ≤ 12 s, promise by 25 s.** Shots 2.5–4 s.
- **Template:**
  1. Hook: the writer's problem this show answers (§3).
  2. Context and promise: introduce the show as a Pocket FM show with its genre, and name the lesson(s).
  3. Setup: premise, lead and genre, in 2 lines, exactly as the article states them.
  4. 3–5 moments, each with **a structure diagram plus a marker** showing where in the story we are, set beside a quote card of the moment.
  5. The lesson(s) stated plainly.
  6. How to use it in your own story.
  7. Recap.
  8. Call to action from the article (§3, beat 6).
- **Visuals:** a persistent split screen, with the structure diagram on the left and the story moment (quote card or illustration) on the right. The marker moves between moments with a "click". Introduce the show with a title card (name, genre), not cover art.
- **Sound:** bed 15 dB under, 2–3 SFX per minute: marker clicks plus a final hit on the lesson. R4 holds its densest SFX for the ending, and we do the same on the recap.

---

## 5. What the storyboard must specify (checked by `validate.py`)
- Exact scene and shot timecodes, contiguous, from `timing.py`.
- For each shot: the visual, the layout, the motion, and the on-screen text with in and out times and a style.
- The VO lines, verbatim from the screenplay.
- The transition into each scene, with its type and duration.
- At least one BGM cue per scene, and SFX cues with times and levels.

The global section covers palette hex codes, fonts, voice direction and a royalty-free music brief.
