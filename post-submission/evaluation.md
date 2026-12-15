# P6 evaluation: before and after

How the scripts were evaluated (P6 in `decisions.md`):
- **Gates** (pass or fail): `scripts/eval/evaluate.py`. A script that fails any gate is rejected and not scored.
- **Scores** (1 = low, 2 = mediocre, 3 = great): the separate `script-judge` subagent. It saw the article, the labels, both scripts as A and B in random order, and the calculated metrics, never the writer's notes.

## Cliffhangers (screenplay)

- **Before:** the original v3, `samples/cliffhangers/screenplay.json`.
- **After:** `post-submission/samples/cliffhangers/screenplay.json`, revision 2.

The judge saw them in this order (seed 915989): A = before, B = after. The key is in `post-submission/samples/cliffhangers/judge_key.json`, kept outside the judge's folder.

### Gates

| Gate | Before (v3) | After |
|---|---|---|
| 1 Accuracy | Pass | Pass. Pass 1 found 1 unsupported line, 1 unsure line and 3 lines citing the wrong sentences; all were fixed, and pass 2 found 0 flags. |
| 2 Coverage | **Fail.** 6 of 7 summary-box items and about 30 Information lines never appear. | Pass |
| 3 Order | **Fail.** No preview scene. | Pass |
| 4 Length | Pass: 881 words | Pass: 887 words, about 6:16, inside 745–905 |
| **Result** | **Rejected** | **Passed** |

### Scores

The before script is rejected under P6, so its scores are shown for comparison only.

| Criterion | Before (A) | After (B) |
|---|---|---|
| Not too literal | 2 (29.2%: 21 of 72 lines copied) | **3** (8.9%: 5 of 56 lines copied) |
| Hook strength | 2 | **3** |
| Delivery fidelity | 2 | **3** |
| Clarity for the ear | **3** | 2 |
| Writer respect | 2 | 2 |
| Visual fit | n/a (screenplay) | n/a (screenplay) |
| One clear action | 3 | 3 |

**The judge's comparison:** B is the stronger script. It's less literal, has a proper scene hook and preview, and delivers each line by its label and excerpt kind. A is clearer to the ear, but it skips the preview, reads Page-leftover widget text and lifts definitions word for word.

### What the after script still needs

The judge's fixes for B:
- **Clarity:** the four step lines in scene 4, and s1.vo5, are dense. Split them into short spoken sentences.
- **Writer respect:** the genres of The Eclipse Princess and The Royal Accident aren't spoken. Your labels put the genre sentences (S214, S239) at Skip, so the genres appear only in the on-screen credits.

Also for your review:
- **Call to action:** the voice doesn't say "Sherpa". Your labels mark the button sentences S328 and S329 as Page leftover, so Sherpa appears only on the end card's buttons.
- **Validator warnings:**
  - the hook runs about 33 s, against the style guide's 12 s for this kind of article
  - three of the four steps get 6.4–6.8 s of VO, against an 8 s target
