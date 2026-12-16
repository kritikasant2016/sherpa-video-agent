# Post-submission decisions

Entries are numbered P1, P2, P3 and so on, in order.

## P1 — Hand-label article sentences by type (2026-12-15)

**Feedback.** The submitted videos take the articles too literally and lack creative craft.

**Diagnosis.** The facts are not the problem; the handling of each sentence is. The pipeline treats every sentence the same way: a key rule, a warm scene-setting line and a rhetorical question get the same pace, tone and weight in the script and voiceover. Page text such as "Step 1 of 3" is even read aloud. The articles are conversational, but the videos come out flat.

**Decision.** The user labels every sentence of the articles by hand, by type. The labels will later be used to teach the agent this judgement, and will decide how each line is delivered (pace, pauses, emphasis, tone, visuals) and what is cut. Only page leftovers are cut; scene-setting lines stay but are delivered differently.

| Label | Meaning | Example |
|---|---|---|
| Information | The actual content: facts, numbers, rules and steps. | "We aim to reply within 15 days." |
| Supporting | Explains or backs up an information line. | "Editors read it alongside the story you've published." |
| Scene-setting | Adds mood or warmth but no information. | "That's a lot of late nights, a lot of cliffhangers, and probably a lot of coffee." |
| Question | A rhetorical question. | "Can I apply?" |
| Page leftover | Text that only makes sense on a web page. | "Step 1 of 3" |

**Sheets.** Blank labelling sheets are in `post-submission/labels/` for Gold contract and Cliffhangers (to be labelled by the user) and for "How does Pocket FM decide who hears my story?" (`how-listeners-find-your-story`), which is a blind test: the agent must not see the user's labels for the other two when it labels this one. The agent labels nothing itself.

## P2 — A sixth label, Preview, and a fixed opening for every video (2026-12-15)

**Problem.** Almost every Sherpa article has three parts: an opening (a story scene from a Pocket FM show, or an editorial introduction), an "In short" summary box, and the full article. The summary box was treated as ordinary content, so videos ended up with scattered fragments of it.

**The labels are now six** (P1 plus Preview):

| Label | Meaning |
|---|---|
| Information | The actual content: facts, numbers, rules, steps. |
| Supporting | Explains or backs up an information line. |
| Scene-setting | Adds mood or warmth, not information. |
| Question | A rhetorical question. |
| Preview | An item from the article's summary box ("In short" or similar). It tells the viewer what the video will cover. The box's heading itself stays a Page leftover. |
| Page leftover | Text that only makes sense on a web page. |

**What the user found across all 58 written articles on Sherpa Academy:** every one has a summary box. In 52 the box comes first and the opening after it; in 6 the opening comes first. About 36 openings are story scenes from Pocket FM shows and about 22 are editorial. Several begin with a "Spoilers ahead…" line. Writer-story pages are videos with no article text, and FAQ answers are short paragraphs.

**How every video opens:**
1. **Hook:** the article's opening, the editorial or story lines outside the summary box, reordered to come first. Never a "Spoilers ahead…" line.
2. If the hook is a Pocket FM show scene, its first line introduces the show by name and genre (existing rule, D48).
3. **Preview:** what the video will cover, using every Preview line and nothing else. One short line per item that names the topic without explaining it. No time limit; the number of items sets the length.
4. **Body:** the rest of the article in its order. Preview topics are explained in full where the article covers them, not repeated as separate points. The closing recap may reuse the Preview lines.
5. **Out of scope:** writer-story pages (already videos) and FAQ answers (too short for this format).
6. **Spoiler warnings** are never the hook and never dropped: a short on-screen note right after the hook.
7. **Credit the writer's craft, writer to writer.** The articles don't name show authors, so never invent one. Describe a technique as the show's writer's decision and its effect on listeners ("Notice the choice the writer of [show] makes: … That's what keeps listeners pressing play"), speaking to the viewer as a fellow writer.

**This replaces D50's "no previews" rule.** D50 banned previews because v2 previewed "4 steps and 10 cliffhangers" and then delivered only some of them. That can't recur: full coverage in order is still enforced by the validator, and the preview may use only the summary box, which the article itself delivers on.

**What changed in the agent:**
- `scripts/stage1/validate.py`: new `check_opening`, applied to **every** screenplay. It fails a run if:
  - scene 1 isn't the hook, or the hook opens on the summary box or a spoiler line
  - a spoiler line is read in the hook, or isn't an on-screen note in the scene after it
  - there's no `preview` scene, or it comes after the body
  - the preview cites anything outside the summary box, or leaves out any summary-box item

  It warns on preview lines over 15 words and on body lines that only repeat a preview item.
- **The five published samples now fail this check**, so the regression suite fails until they are rewritten. The user's decision: every old script must be redone under P2, but only after the user has hand-labelled the articles. Until then the failures are expected.
- `schemas/screenplay.schema.json`: a `preview` scene purpose.
- `.claude/agents/screenplay-writer.md` (rules 5, 7 and 7b), `.claude/agents/storyboarder.md` (rule 0), `style_guide.md` §3/§4, and the `article-to-video` skill (out-of-scope pages).
- The summary box is identified by the fetcher's existing `In short` section, which covers boxes with other headings too. In code, Preview means every non-heading sentence in that section.

**Labelling sheets.** The earlier sheets were edited outside the chat and are set aside; the blind-test sheet ("How does Pocket FM decide who hears my story?") was deleted. Gold contract and Cliffhangers were rebuilt blank, with one tab each: sentence ID, section, text, label (six-label dropdown) and why. The user labels both. The agent adds no draft labels, label guide or summary tab.

## P3 — Use the article's own images as visuals (2026-12-16)

*(Recorded after P4, which already refers to it.)*

**Why.** Many Sherpa articles include screenshots and graphics, like the Gold contract article's seven form screens. The article's own images are the most accurate visuals possible, cost nothing to generate, and can't misrepresent the product, so the video uses them before inventing anything. **Labels are separate from visuals:** a line labelled Page leftover isn't spoken, but its image can still be used.

**What changed:**
- **Fetch** (`scripts/stage1/fetch_article.py`): every image in the article body is downloaded, with its alt text, its caption, the section it sits in, and the sentence ID it's next to. The list goes to `images.json` in the run folder.
  - Image files go in the run folder's `images/` when the run folder is outside the repo, and otherwise in the cache (`<cache>/images/<slug>/`), so they're never committed.
  - **Carousel captions:** where images sit in one strip with their captions in a parallel list ("Screen k of N"), image k gets caption k.
  - **Repeats:** the same asset used again is recorded once. The closing box's decorative image is skipped, as its text already was.
  - Sentences are unchanged.
- **Matching** (`scripts/stage1/match_images.py`):
  1. **Caption first:** an image matches a section when its caption matches that section's heading ("Fill in every field" → "Step 3: Fill in every field").
  2. **Section second:** an image with no caption match matches the section it sits in, if the script cites that section.
  3. **Confirm by looking:** the agent opens each matched image and records yes or no with a note (`--confirm`). Only confirmed matches count; "no" drops the match.
  - Matches are stored per section, with the scenes citing that section, so they survive screenplay revisions. Every match and its reason is in `images.json`.
- **Script:** a scene lists the images it uses in a new `images` field, and makes a confirmed image its main visual, with simple motion (zoom, pan, highlight, step-by-step reveal). A visual is invented only when no image matches.
  - Updated: `screenplay-writer.md`, `storyboarder.md` (rule 1b), the `article-to-video` skill, and `screenplay.schema.json`.
- **Validator** (`check_images`): fails any scene that covers a section with a confirmed matching image but doesn't use it, and warns about matches not yet checked. Recap and preview scenes only summarise, so they're exempt.

**Test on Gold contract** (run folder in the cache; the existing pre-P2 screenplay):
- 7 images fetched. 5 matched by caption, all 5 confirmed by looking: img01 → Step 1, img02 → Step 2, img03 → Step 3, img04 → Step 5, img06 → "If it's not a yes yet".
- img05 ("While we review") and img07 ("Read the editor's note") have no match. Their captions don't match any section heading the script cites, and their own section (the carousel) isn't cited.
- On that screenplay, the validator flags scenes 6–10 for not using their images.
- No video was rendered.

## P4 — How labels and video order work (2026-12-16)

The user finished hand-labelling Gold contract and Cliffhangers (`labels/`). Each sentence has a **Label** (how it's delivered), a **Why**, and a **Video section** (where it goes). These two sheets are the examples the agent learns from; `labelling_rubric.md` records what it learnt.

**Six labels** (how a line is delivered):
- **Information:** facts, numbers, rules, steps, techniques.
- **Supporting:** explains or backs up an information line, including excerpts from Pocket FM shows used as examples.
- **Scene-setting:** mood, warmth or story set-up, not information.
- **Question:** a rhetorical question.
- **Preview:** an item from the article's main summary box.
- **Page leftover:** text that only makes sense on a web page.

**Video sections** (where a line goes), always in this order:
1. **Hook:** the article's opening (scene set-up, any excerpt box, and the lines explaining it), wherever it sits. The summary box usually comes first, so reorder.
2. **Preview:** the main summary-box items, one short line each, naming the topic.
3. **Body:** the rest of the article, in its order.

There are three more sections: **Title card** (the subtitle), **Call to action** (the closing box, which isn't read word for word but whose action ends the video) and **Skip** (page leftovers).

**Rules shown in the sheets:**
- Only one summary box is used. A second box that previews part of the article is a Page leftover, because the main box takes precedence and the body covers those points in full. Examples: Gold's three-step path and Cliffhangers' carousel of the ten types.
- Pocket FM show attribution lines (e.g. "Signed & Bound, Episode 1, Romance") are Supporting, not Page leftover. They're the only source of a show's name and genre. They're spoken at the start of that show's scene set-up, the first time it appears ("In Signed & Bound, a Pocket FM romance show…"), not where they sit in the article.
- Spoiler lines are never the hook and never dropped. They're a short on-screen note right after the hook.
- Screenshot captions can be Page leftovers for the voiceover, but their images are still used as visuals (P3).

**Next:** the agent labels My Vampire System alone (`labels/my-vampire-system.xlsx`). Its version is committed before the user reviews it, so `git diff` shows the user's corrections. No screenplay yet.


## P5 — Show excerpts: lead-in, box, and four kinds of line (2026-12-16)

**Pattern.** Sherpa articles often teach through excerpt boxes from Pocket FM shows, and each one follows the same pattern:
1. **Lead-in:** the article sets up the scene in its own words. Label: **Scene-setting**.
2. **Excerpt box:** labelled **Supporting** and read word for word. Each line inside the box is one of four kinds, and its **Why** must say which.
3. **Explanation:** the article explains what the excerpt shows. Labelled Information or Supporting as usual.

**The four kinds of excerpt line:**

| Kind | Voice | On screen |
|---|---|---|
| Narration | The narrator's voice | — |
| Dialogue | The character's line, with their emotion | Shown as a quote |
| Inner thought | Softer and more private than dialogue | — |
| System message | Read word for word | Shown as the show's system pop-up |

**Wording of the Why**, as the user applied it in Cliffhangers:
- "Lead-in: sets up the excerpt in the article's own words, before the box."
- "Excerpt, narration: read word for word in the narrator's voice."
- "Excerpt, dialogue: read word for word as the character's line, with their emotion; show it on screen as a quote." Add "(The speaker tag is narration.)" when the line includes "she said" or similar.
- "Excerpt, system message: show it on screen as the show's system pop-up, and read it word for word."
- For inner thought, the agent uses: "Excerpt, inner thought: read word for word, softer and more private than dialogue."
- A rhetorical question in narration stays a Question: "Excerpt, narration: the narrator's rhetorical question; read word for word as a question." (Cliffhangers S254)

**Applies to** every article the agent labels. The storyboard uses the kind of line to choose voice and visuals (`storyboarder.md`, rule 1c). The user has applied this to Cliffhangers. Gold contract has no show excerpts, so it is unchanged.

## P6 — Rewrite the samples under the new rules, with an evaluation (2026-12-16)

**Goal.** P1–P5, the labels, the video sections and `labelling_rubric.md` must show up in the actual output.
- **Articles:** the same five as the original submission (Cliffhangers, Outline your first 10 episodes, How to apply for a Gold contract, How listeners find your story, My Vampire System). Cliffhangers also gets the storyboard.
- **Where the output goes:** `post-submission/samples/<article>/`. The originals in `samples/` are never overwritten, so both versions can be compared.

**Step 1: labels.** The agent labels My Vampire System and Outline your first 10 episodes using the rubric. Gold contract, Cliffhangers and How listeners find your story are already labelled by the user and are used as they are.

**Step 2: evaluation**, in two stages:
- **Gates** (pass or fail). A script that fails any gate is rejected, rewritten and not scored.
  1. **Accuracy:** zero unsupported claims, from the separate fact-checker.
  2. **Coverage:** every Information line and every Preview item appears, and no Page leftover is spoken.
  3. **Order:** Hook, Preview, Body, Recap, Call to action.
  4. **Length:** within the planned range, and no list item under 15 seconds.
- **Scores** (1 = low, 2 = mediocre, 3 = great, never 0), only for scripts that pass every gate:
  - **Not too literal:** the share of non-excerpt voiceover lines copied word for word from the article, calculated and reported with the score.
  - **Hook strength**
  - **Delivery fidelity:** each line delivered per its label and excerpt kind
  - **Clarity for the ear**
  - **Writer respect**
  - **Visual fit:** storyboard only; the article's own images, and quotes and system messages on screen
  - **One clear action**
- **Who scores:** a separate judge subagent with a fresh context. It sees only the article, the labels, the script and the criteria, never the writer's notes. Anything that can be calculated is calculated and given to the judge as a number. The writer never scores its own work.

**Step 3:** the new Cliffhangers screenplay first, then the gates and scores. The original v3 Cliffhangers screenplay is scored too, shown to the judge blind as A and B in random order. Results go to `post-submission/evaluation.md` as a before-and-after table. Then stop for the user's review.

**Step 4** (after approval): the other four screenplays, then the Cliffhangers storyboard, each through the gates and scores. No video is rendered.

**P6 note (2026-12-16): labels win over the length plan.** The copied `length_plan.json` for Gold had four coverage units made only of sentences labelled Skip: the three-step carousel S016–S027 ("the steps below repeat it") and the closing box S169–S173. Those units were removed from `post-submission/samples/how-to-apply-for-a-gold-contract/length_plan.json`, so the gates don't demand narration the labels forbid. The carousel's screenshots are still used as visuals (P3).

**P6 notes (2026-12-16), from Step 4:**
- **The Order gate requires a Call to action scene only when the labels have a "Call to action" section.** This follows the user's rule: a CTA only where the article has a real closing box. How listeners, My Vampire System and Outline end on their closing advice.
- **The P2 spoiler check now treats a "This covers…" para straight after a spoiler line as part of the spoiler note** (My Vampire System S003).
- **Fact-check loop:** whatever is still flagged after pass 2 goes to the user, not into more rewrites. My Vampire System s4.vo3 is UNSURE at pass 3 and is listed in `evaluation.md`.

## P7: Two rules for all scripts (2026-12-16)

**Rule 1: case studies open on the spoiler note.** In a case-study article, the spoiler line and its scope line ("This covers Episodes…") appear as an on-screen note as the very first thing, before the hook. Viewers need the warning before any part of the show is revealed. Other article types keep the note right after the hook. This came from the user's review of My Vampire System, where S002 and S003 were moved first.

**Rule 2: every video ends with a Sherpa call to action.** If none of the last 5 VO lines mentions Sherpa, the very last VO line is one of these:
- **Craft articles** (writing, characters, genre, case studies): "Open your draft in Sherpa and try it on your next episode."
- **Platform articles** (earning, safety, support, discovery, reviews): "Open Sherpa and take your next step."

Where the article has a call to action of its own, that action comes first, and this line follows it.
- The line is marked `cta_added: true`. It's the only VO line allowed without an article source.
- The fact-checker and the accuracy gate accept it only if it matches one of the two texts exactly. It names no feature, button or claim.
- It's also shown on the end card.

**Which kind of article is which:** decided by the article's module. Modules about earning, audience, discovery, safety, support or reviews (e.g. `earn`, `grow-your-audience`) are platform. Everything else (e.g. `write-your-episodes`, `plan-your-story`, `learn-from-the-hits`) is craft.

**P7 notes (2026-12-16), from applying it:**
- **Platform modules match whole words** in the module name. "earn" had matched inside "learn-from-the-hits", which made My Vampire System a platform article.
- **The older D47 check** (no Sherpa mention unless the article names Sherpa) now exempts only the approved generic line and its end-card copy. Any other Sherpa wording still fails.
- **The accuracy gate and the fact-checker** accept the end-card copy of the approved line, as well as the spoken `cta_added` line.

**P7 follow-up (2026-12-16, the user's call):** Cliffhangers S214 and S239 stay Skip. The Eclipse Princess and The Royal Accident are named in the voiceover as "a Pocket FM show", with their genres in the on-screen credits only. The judges' writer-respect point lost for this is accepted.

## P8: Clarity for the ear (2026-12-16)

**Why.** After P7, the judges scored the new scripts lower on clarity than the originals. Four of five got 2, against 3 for most originals. There were three causes: lines packing several steps or numbers together, people named before they're introduced, and a few lines still close to the article's wording.

**Writer rule:**
- spoken sentences of about 15 words or fewer
- one number per sentence
- one step per line
- every person introduced before they're named
- the share of lines copied word for word kept to 20% or less

**Validator warnings** (not a gate; the judge still scores clarity):
- any spoken non-excerpt sentence over 20 words
- any non-excerpt sentence with two or more numbers

"Named before introduced" isn't checked automatically, because it needs knowing who counts as a character. It's left to the writer and the judge.

**Applied** to the five samples using each judge's notes, then fact-checked, gated and re-judged blind.

**P8 results and notes (2026-12-16):**
- **Results:** all five scripts pass the gates, and all are under 20% copied. Clarity is still 2 on all five, each time for a different single cause. See `evaluation.md`.
- **The number check counts quantities, not number words.** "fifty thousand" counts as one; a range like "8 to 12" counts as one. "one" is not counted, because it's usually a pronoun. "Episode N" and list ordinals are not counted either.
- **Writers may tighten Information-line wording** to stay within the length cap. They cut filler only: every fact, number, hedge and citation stays, and every changed line is fact-checked again.
- **How listeners' S016 recap line is restored** (the user's call). A P8 trim had removed it, which left "that group" dangling.
- **No re-judging after the final fixes** (the user's call: no decision depends on it). One-point score changes from a single judge are treated as within variance.
