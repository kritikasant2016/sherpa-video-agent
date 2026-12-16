# How it works now: after the 3 Dec submission

## What changed from [process.md](process.md), and why

The feedback on the submission was that **the videos took the articles too literally and lacked creative craft.** The facts were right, but every sentence was handled the same way. A key rule, a warm scene-setting line and a rhetorical question got the same pace and weight, and page text such as "Step 1 of 3" was read aloud.

So the process gained four things:
1. **Labels:** every sentence is labelled by type and assigned a place in the video.
2. **A fixed video shape:** hook → preview → body → recap → call to action.
3. **An evaluation:** pass/fail gates, then scores from a separate blind judge, comparing each new script with its original.
4. **Two content rules:** the article's own images are the first choice for visuals, and every video ends on one clear Sherpa action.

Stage 0 (learning the style) and Stage 2 (rendering) are unchanged. Every decision is in [decisions_log_post_submission.md](decisions_log_post_submission.md), P1–P11.

## The shape of the process now

New or changed steps are marked ★.

```mermaid
flowchart TD
    A["1. fetch_article.py<br/>sentences with IDs S001…<br/>★ + article images with captions"] --> L
    L["★ 2. Label every sentence<br/>6 labels · a Why · a video section<br/>(by hand, or by the agent from the rubric, then reviewed)"] --> P
    P["3. plan_length.py<br/>length range + coverage units<br/>★ units made only of Skip sentences removed"] --> I
    I["★ 4. match_images.py<br/>image → section, confirmed by looking"] --> W
    W["5. screenplay-writer<br/>★ hook → preview → body → recap → CTA<br/>★ delivery per label · short sentences for the ear<br/>★ Sherpa line if the article has none"] --> V
    V(["validate.py<br/>length · ids · coverage in order<br/>★ opening order · images used · CTA · clarity warnings"]) --> F
    F["6. fact-checker (separate, fresh context)<br/>sees only article + script<br/>★ accepts the approved Sherpa line only as an exact match"] --> Q
    Q{"UNSUPPORTED or UNSURE?"} -- "yes (pass 1)" --> W
    Q -- "still flagged after pass 2" --> H{{"to the user"}}
    Q -- no --> G
    G{"★ 7. Gates<br/>accuracy · coverage · order · length"} -- fail --> W
    G -- pass --> J
    J["★ 8. script-judge (separate, fresh context)<br/>new vs original, blind as A/B<br/>scores 1–3 on 6–7 criteria"] --> S
    S["9. storyboarder<br/>★ article images first · quotes and system messages on screen<br/>★ Sherpa line on the end card"] --> SF
    SF["10. fact-check of on-screen text"] --> R
    R["11. Stage 2 render (unchanged)"]
```

## Labelling

Each sentence gets a **label**, a **Why**, and a **video section**. Two articles were labelled by hand by the user (Gold contract, Cliffhangers). Those sheets taught the agent, and the rules they show are written down in [labelling_rubric.md](../post-submission/labelling_rubric.md). The agent then labelled three more from the rubric alone, and the user reviewed each one.

**Six labels: how a line is delivered**

| Label | What it is | How it's used |
|---|---|---|
| Information | facts, numbers, rules, steps | must be spoken (Coverage gate) |
| Supporting | explains or backs up information, including show excerpts | spoken where it helps |
| Scene-setting | mood, warmth, story set-up | kept, delivered lightly |
| Question | a rhetorical question | asked as a question |
| Preview | an item from the article's summary box | one short line each, in the preview |
| Page leftover | text that only works on a web page | never spoken; its image can still be shown |

**Video sections: where a line goes**, always in this order:
1. **Hook:** the article's opening, moved first even if the summary box comes before it.
2. **Preview:** the summary-box items.
3. **Body:** the rest of the article, in its order.

A **Recap** and the **Call to action** follow the body. **Skip** holds page leftovers. A **Title card** shows the subtitle.

**Show excerpts.** A Pocket FM show excerpt has a lead-in in the article's words, then lines read word for word. Each line's kind sets its voice:

| Kind | Voice | On screen |
|---|---|---|
| Narration | the narrator's voice | – |
| Dialogue | the character's line, with emotion | shown as a quote |
| Inner thought | softer and more private than dialogue | – |
| System message | read word for word | shown as the show's pop-up |

**Spoilers.** A spoiler line is never the hook and never dropped; it becomes an on-screen note. In a case study, the note is the very first thing on screen. In other article types, it comes right after the hook.

## The evaluation

**Gates (pass or fail).** These are run by `scripts/eval/evaluate.py gates`. A script that fails any gate goes back to the writer and isn't scored.

| Gate | Passes when |
|---|---|
| Accuracy | the separate fact-checker finds no unsupported claim and no wrong citation |
| Coverage | every Information and Preview line is cited, and no Page leftover is spoken |
| Order | hook → preview → body → recap → call to action |
| Length | within the planned range, and every list item gets 15 s or more |

**Scores (1–3).** These come from `script-judge`, a separate subagent with a fresh context. It sees only the article, the labels, the scripts and the measured numbers, never the writer's notes. It scores the new script and the original blind, as A and B in random order.

| Score | What it measures |
|---|---|
| Not too literal | the share of spoken lines copied word for word (measured: 3 = under 20%) |
| Hook | does the opening make a writer want to keep watching? |
| Delivery fidelity | is each line delivered as its label and excerpt kind say? |
| Clarity for the ear | short sentences, one number at a time, names introduced first |
| Writer respect | writer to writer, the show's writer credited, no invented author, no hype |
| Visual fit | storyboards only: article images, quotes and pop-ups on screen |
| One clear action | the article's action, then Sherpa |

**How to read the scores.** A single judge varies by about ±1 point on the same text. So treat the gates and the measured copied share as firm evidence, and a one-point score change as a signal, not proof.

## Article images

1. The fetcher saves every image in the article body with its caption, its section and the sentence next to it, and lists them in `images.json`.
2. `match_images.py` matches images to sections, by caption first and by position second. The agent opens each match and confirms or rejects it.
3. A scene covering a section with a confirmed image must use it as its main visual, with simple motion (zoom, pan, highlight). A visual is invented only when no image fits.

Image files stay in the run folder or the local cache and are never committed. `images.json` records `<cache>/…`, not a personal path.

## The call-to-action rule

The article's own action always comes first. Then, if none of the last five voiceover lines names Sherpa, the video ends on one fixed line:

| Article type, by module | Line |
|---|---|
| Craft (writing, characters, genre, case studies) | "Open your draft in Sherpa and try it on your next episode." |
| Platform (earning, audience, safety, support, reviews) | "Open Sherpa and take your next step." |

The line is marked `cta_added`. It's the only spoken line allowed without an article source. The fact-checker and the Accuracy gate accept it only as an exact match, so it can't grow into a claim about a feature. It's also shown on the end card.

## Testing

`tests/test_regression.py` and CI check each sample set against the rules it was written for (P9):
- `samples/`, the 3 Dec submission, uses `--rules submission`.
- `post-submission/samples/` uses the full rules, plus the four gates.

They also check the planted-error fixtures and every schema. None of these checks calls an AI model.
