# Stage 0: reference selection report (Steps B–G)

Method (approved, decisions D4–D6): **proven teaching ranks the videos, and performance is only a gate.** Reproducibility is then applied as a filter (D23).

## Funnel

| Step | What happened | Count |
|---|---|---|
| B. Search | 12 queries × 25 results, metadata only, 2–8 min, English, no Shorts | **101** candidates |
| C. Performance gate | Equal-weight percentile of outperformance vs channel median, age-adjusted velocity, like rate and comment rate. Passes at ≥ P40 and ≥ 30 comments (94 scored; 7 were under 30 days old) | **34** pass |
| C. Teaching score | Top 80 comments for the top 20 gate-passers, labelled by `comment-rater` (applied +3, understood +2, generic 0, confused −2), Bayesian shrinkage k = 30. Endorsement web search for the top 10 | **20** ranked |
| D. Content check | Full analysis of the top 7: Whisper transcript, FFmpeg scene cuts, contact sheets, audio heuristics. I reviewed every contact sheet myself | 7 + 3 |
| E. Reproducibility | Style judged from frames. Ranks 8–16 pre-screened from 8 sampled frames each. Qualifies at ≥ 0.4 | **5** qualify |

## Step D/E: content and style check (frames reviewed by eye)

| Teach rank | Video | What's on screen | Repro | Verdict |
|---|---|---|---|---|
| 1 | School of Life: *What is Emotional Intelligence?* | Flat cut-out character illustration, simple props (a chart, a letter, a castle), a labelled bar diagram. 53 scenes, median 3.4 s | **0.95** | ✅ Strong content and fully makeable |
| 2 | rachel writes: *How to Write a Short Story (4 Easy Steps)* | Presenter, intercut with bold white text cards on black paper texture ("1. Character in particular predicament", "What is a theme?") and an article screenshot | **0.40** | ✅ Qualifies for its numbered-step text cards and structure, not the presenter |
| 3 | Exponent: *APIs Explained* | Presenter on a coloured set, 3 cuts in 4 min | 0.15 | ❌ Presenter-led |
| 4 | Megan Maclaine: *Easiest way to outline* | Presenter, end card only | 0.05 | ❌ |
| 5 | Film Courage: *John Truby on characters* | Seated interview, single shot | 0.0 | ❌ |
| 6 | Jenna Moreci: *How to Write a Cliffhanger* | Webcam presenter, 3 scenes in 6.5 min | 0.05 | ❌ (closest topic, but not makeable) |
| 7 | Half as Interesting: *Spotify's system* | Stock footage of real people with genre-word labels | 0.30 | ❌ Our rules ban stock people |
| 8 | Hot Sauce Video: *5 Editing Tips* | Presenter | 0.05 | ❌ |
| 9 | Write for Animation: *Animation vs Live Action* | Presenter, plus flat icon and title cards, film clips | 0.35 | ❌ Just under the bar |
| 10 | World Anvil: *Serial Fiction* | Presenter, plus red caption callouts and screen capture | 0.35 | ❌ Just under the bar |
| 11 | David Webb: *Outline for beginners* | Presenter only | 0.0 | ❌ |
| 12 | Joe Webb: *The No-Nonsense Guide to Character Arcs* | Presenter, intercut with numbered type cards with line-graph diagrams ("2. Negative arc") and icon dialogue cards. 72 scenes, median 3.4 s | **0.45** | ✅ Qualifies for its numbered-type + diagram cards |
| 13 | Write for Animation: *Paperman: an animated short in 3 acts* | Presenter, plus an act-wheel diagram with a moving "turning point" marker beside the analysed scene, and "Dramatic question" title cards. 95 scenes, median 2.4 s | **0.50** | ✅ Qualifies as a **case study** of one work |
| 14 | Wengsome: *How I write my scripts* | Doodle presenter plus screen capture of a script doc | 0.35 | ❌ |
| 15 | TipTut: *Script & storyboard for animation* | Presenter plus document screen capture | 0.30 | ❌ |
| 16 | Kurzgesagt: *The Big Bang* | Flat motion graphics, bold colour fields, labelled era tags ("QUARK ERA 10⁻¹²s"), a branching diagram | **0.95** | ✅ Qualifies on style. ⚠ Weakest teaching evidence (comments are mostly philosophical) |

## Step F: matched to Sherpa article types

| Article type | Primary reference | Secondary | Why it fits |
|---|---|---|---|
| **concept** | School of Life, *EQ* | Kurzgesagt, *Big Bang* (visual vocabulary only) | Both explain an abstract idea with illustration and diagrams, no presenter |
| **how-to** | rachel writes, *Short Story in 4 Steps* | School of Life (visual style) | A numbered step-by-step method, with each step as a full-screen text card |
| **list** | Joe Webb, *Character Arcs* | rachel writes (card style) | Parallel numbered "types" (like *10 types of cliffhanger*), each with its own card and diagram |
| **case-study** | Write for Animation, *Paperman in 3 Acts* | School of Life (illustration) | Analyses one specific work against a structure diagram, like *Learn from the hits* |

## Step G: shortlist for approval

| # | Reference | Teaching score (rank) | Evidence | Performance pct | Repro | Role |
|---|---|---|---|---|---|---|
| 1 | School of Life, *What is Emotional Intelligence?* | **97.5** (#1) | 6 applied, 27 understood, 2 confused of 65. Assigned in a college textbook and on a university media site | 73.9 | 0.95 | concept (primary) + house visual style |
| 2 | rachel writes, *How to Write a Short Story* | **80.6** (#2) | 12 applied, 11 understood, 0 confused of 63 | 93.1 | 0.40 | how-to |
| 3 | Joe Webb, *Character Arc guide* | 43.1 (#12) | 1 applied, 7 understood, 7 confused of 35 | 99.5 | 0.45 | list |
| 4 | Write for Animation, *Paperman in 3 Acts* | 39.4 (#13) | 1 applied, 3 understood, 4 confused of 24 | 97.3 | 0.50 | case-study |
| 5 | Kurzgesagt, *The Big Bang* | 28.1 (#16) | 1 applied, 4 understood, 8 confused of 40 | 72.9 | 0.95 | concept (secondary, visuals only) |

**Caveats, stated honestly:**
- #3–#5 have much weaker teaching evidence than #1–#2. They're here because nothing better-evidenced was reproducible for those article types. Their *style* is what we borrow, not proof that they teach well.
- Kurzgesagt's pacing can't be measured with cut detection, because its scenes morph instead of cutting (tested at thresholds 0.3, 0.15 and 0.1). Its timing numbers won't be used.
- Presenter-led references (#2–#4) talk fast: about 166–204 WPM. Narrated explainers (#1) run at about 142 WPM. The style guide will set narration WPM from the narrated reference, not from the presenters.
