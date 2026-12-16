# Decisions log: after the 3 Dec submission

The original log, [decisions_log.md](decisions_log.md) (D1–D54), ends at the submission. The submitted version is tagged `submission-3-dec`. Everything below came after, in response to one piece of feedback: **the videos took the articles too literally and lacked creative craft.**

Entries are numbered P1, P2 and so on. Each gives the decision, why, and the result. The working notes behind them are in [post-submission/decisions.md](../post-submission/decisions.md), and the evidence is in [post-submission/evaluation.md](../post-submission/evaluation.md).

## Key turning points
- **P1–P2:** the problem was treating every sentence the same way, not the facts → every sentence is hand-labelled by type (six labels). Every video now opens hook → preview → body.
- **P4–P5:** the user's own labels became the teaching examples → a written rubric the agent labels from, including how to read show excerpts aloud.
- **P6:** quality is measured, not asserted → pass/fail gates, then scores from a separate blind judge, comparing each new script with its original.
- **P7:** every video ends on one clear action → a fixed, fact-checkable Sherpa line when the article doesn't name Sherpa.
- **P8:** clarity for the ear → short sentences, one number each. Copied lines fell below 20% on all five scripts, but clarity stayed at 2: the length caps, not the rules, now limit it.
- **P9:** each sample set is tested against the rules it was written for, so the original submission stays a valid, passing record.

---

## 2026-12-12 to 12-15: Setting up

### P0. Post-submission work stays local until it's reviewed
- **Decision:**
  - The submitted commit is tagged `submission-3-dec`.
  - New work goes on a separate `post-submission` branch and in a `post-submission/` folder.
  - Claude Code is blocked from running `git push`.
- **Why:** the submitted version on GitHub mustn't change while the new work is unproven, and a reviewer must be able to see what came before and after.
- **Result:** nothing left the laptop until the user decided to publish (P11).

### P1. Hand-label every sentence by type
- **Decision:** the user labels each article sentence by hand: Information, Supporting, Scene-setting, Question or Page leftover.
- **Why:** the facts weren't the problem; the handling was. The pipeline treated every sentence the same way, so a key rule, a warm scene-setting line and a rhetorical question got the same pace and weight. Page text like "Step 1 of 3" was even read aloud.
- **Result:** labelling sheets in `post-submission/labels/`. Only page leftovers are cut; scene-setting lines stay but are delivered differently.

### P2. A sixth label, Preview, and a fixed opening for every video
- **Decision:**
  - Summary-box items get their own label, Preview.
  - Every video runs **hook** (the article's opening, reordered first) → **preview** (one short line per summary item) → **body** (in the article's order).
  - Spoiler lines are never the hook and never dropped; they become an on-screen note.
- **Why:** across all 58 written Sherpa articles, the user found the same three parts: an opening, an "In short" box, and the article. The box was being scattered through videos as fragments.
- **This replaces D50's "no previews" rule.** That rule existed because v2 previewed things it then skipped. Previews now use only the summary box, which the article itself covers, and full coverage is still enforced.
- **Result:** the validator's new `check_opening` fails any script that breaks the order. The five original samples fail it, which is why P9 exists.

## 2026-12-16: Labels, images and the evaluation

### P3. Use the article's own images as visuals
- **Decision:**
  - The fetcher downloads every article image with its caption and position.
  - A script matches each image to a section, and the agent confirms each match by looking.
  - A scene covering that section must use the image.
- **Why:** the article's own screenshots are the most accurate visuals possible and can't misrepresent the product. They're used before anything is invented. Labels are separate from visuals: an unspoken caption's image can still be shown.
- **Result:** on Gold contract, 5 of 7 images matched and were confirmed. Image files stay in run folders or the cache and are never committed.

### P4. How labels and video sections work
- **Decision:** each sentence gets a **Label** (how it's delivered), a **Why**, and a **Video section** (Hook, Preview, Body, Title card, Call to action or Skip).
- **Why:** the user hand-labelled Gold contract and Cliffhangers, and these two sheets became the examples the agent learns from. The rules they show are written into [labelling_rubric.md](../post-submission/labelling_rubric.md):
  - one summary box only
  - show attribution lines are spoken where the show is first introduced
  - screenshot captions are Skip, but their images are used
- **Result:** the agent then labelled three more articles alone: How listeners find your story, How do I write system fantasy? and My Vampire System. The user reviewed each, and their corrections are in git history and went back into the rubric.

### P5. Show excerpts: lead-in, box, and four kinds of line
- **Decision:** an excerpt from a Pocket FM show is set up in the article's words, then read word for word. Each excerpt line is one of four kinds, and its kind sets the voice and the visual:

  | Kind | Voice | On screen |
  |---|---|---|
  | Narration | the narrator's voice | – |
  | Dialogue | the character's line, with their emotion | shown as a quote |
  | Inner thought | softer and more private than dialogue | – |
  | System message | read word for word | shown as the show's system pop-up |

- **Why:** Sherpa articles teach through these boxes. Read flat, they lose what makes them examples of craft.
- **Result:** applied in the user's Cliffhangers labels and in the storyboarder's rules.

### P6. Rewrite the five samples, with an evaluation
- **Decision:** the same five articles are rewritten under P1–P5, into `post-submission/samples/`. The originals in `samples/` are never touched. Each script must first pass four gates; failing any one means a rewrite.
  1. **Accuracy:** zero unsupported claims, from the separate fact-checker.
  2. **Coverage:** every Information and Preview line is used, and no Page leftover is spoken.
  3. **Order:** Hook, Preview, Body, Recap, Call to action.
  4. **Length:** within plan, with every list item at 15 s or more.

  Then a **separate judge**, with a fresh context, scores the new script and its original blind as A and B, from 1 to 3. The criteria are: Not too literal (measured share of copied lines), Hook, Delivery fidelity, Clarity for the ear, Writer respect, Visual fit (storyboard only) and One clear action.
- **Why:** "less literal" had to be shown, not claimed, and the writer never scores its own work.
- **Result:** every new script passed the gates. Every original fails Coverage and Order. Copied lines fell on all five.
- **Notes:**
  - Labels win over the length plan, so units made only of Skip sentences were removed.
  - A Call to action scene is required only when the article has a closing box.
  - Whatever is still flagged after the second fact-check goes to the user, not into more rewrites.

### P7. Case studies open on the spoiler note; every video ends on Sherpa
- **Decision 1:** in a case study, the spoiler note is the very first thing on screen, before the hook. Other article types show it right after the hook.
- **Decision 2:** if none of the last 5 voiceover lines names Sherpa, the video ends on one fixed line, after the article's own action:
  - Craft articles: "Open your draft in Sherpa and try it on your next episode."
  - Platform articles (earning, audience, safety, support, reviews): "Open Sherpa and take your next step."

  It's marked `cta_added`. It's the only line allowed without a source, it's accepted only as an exact match, and it's shown on the end card.
- **Why:**
  - From the user's review of My Vampire System: viewers need the warning before any part of the show is revealed.
  - Every video should leave the writer one clear action in Sherpa, without inventing claims about it.
- **Result:**
  - The line was added to four scripts; Gold already ends on Sherpa.
  - One clear action went to 3 on all five; the originals score 1–3.
  - A bug was fixed along the way: "earn" had matched inside "learn-from-the-hits".
- **Also decided:**
  - Cliffhangers S214 and S239 stay Skip. Two shows' genres are on screen only, and the writer-respect point this costs is accepted.
  - How listeners keeps its existing ending.

### P8. Clarity for the ear
- **Decision:**
  - **Writer rule:** spoken sentences of about 15 words or fewer, one number per sentence, one step per line, people introduced before they're named, and copied lines at 20% or less.
  - **Validator warnings:** long sentences, and sentences packing two or more quantities. These are warnings, not a gate.
  - **Fixes:** each script was fixed from its own judge's notes.
- **Why:** after P7, four of the five new scripts scored 2 on clarity, below most originals.
- **Result:**
  - All five are under 20% copied, and the specific flaws the judges named are fixed.
  - Clarity stayed at 2 on all five, with a new single cause each time. Comparing lines with P7 showed most one-point drops are judge variance.
  - Four scripts sit at their length cap, so every clarity fix has to be paid for with a cut. One cut removed a needed recap line (How listeners S016), and it was restored.
- **Not done:** re-judging with several judges. It was the user's call, because no decision depended on it.

## 2026-12-16: Publishing

### P9. Each sample set is tested against its own rules
- **Decision:** the validator takes `--rules submission` or `--rules post-submission`. The regression suite and CI check `samples/` against the rules it was written for, and `post-submission/samples/` against the full rules, including the P6 gates.
- **Alternatives:** relax the new rules so the originals pass, or rewrite the originals.
- **Why:** the originals are the record of what was submitted. Failing them against later rules would hide real regressions, and changing them would rewrite the record.
- **Result:** both sets pass locally. The storyboard fact-check's voiceover verdicts moved to their own file, because the storyboard check covers on-screen text only.

### P10. Nothing private in the public history
- **Decision:**
  - The judge's working copies of Gold's 7 screenshots were removed from every post-submission commit.
  - `images.json` records `<cache>/…` rather than a full personal path, in the files and in the fetcher that writes them.
  - Ignore rules now cover any judge folder's images.
- **Why:** P3 says article images stay in run folders. Two earlier commits had picked them up, and untracking them later doesn't remove them from history.
- **Result:** the branch's unpushed history was rewritten. The final files are unchanged, `main` and the tag were untouched, and a local backup branch was kept.

### P11. Publish the post-submission work on `main`
- **Decision:** merge `post-submission` into `main` and push it with the tag `submission-3-dec`. The README gains an "Update: after the submission" section. The original `docs/` files only get a pointer line.
- **Why:** a reviewer should see the current work first, with the exact submitted version one link away.
