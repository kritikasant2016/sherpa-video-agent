# Decisions log

> See [decisions_log_post_submission.md](decisions_log_post_submission.md) for changes made after the 3 Dec submission.

Numbering has gaps where minor implementation entries were removed.

## Key turning points
- **D47:** you reviewed v1 and found it lacked context and a clear call to action → every screenplay now follows a viewer-and-goal brief and one narrative arc (hook on the writer's problem, context, method, examples, recap, call to action).
- **D4:** proven teaching ranks the reference videos and performance only gates them → references were chosen on comment evidence, not views.
- **D23:** reproducibility became a filter (≥ 0.4) → presenter-led videos were dropped, and the four references are styles an AI pipeline can make.
- **D34:** the voiceover sets the timing → visuals are re-timed to the measured audio and can't drift out of sync.
- **D49–D50:** length follows content, and coverage in the article's order is enforced by the validator → Cliffhangers v3 covers all ten types in order at 6:13.
- **D51:** the four other samples were rewritten under these rules → every sample now passes the coverage checks.

A running record of every decision made while building the Sherpa article → screenplay + storyboard agent.
Each entry gives the decision, the alternatives considered, and the reason. Newest entries go at the bottom.

---

## 2026-12-02 — Planning

### D1. Agent runtime: Claude Code subagents + skills, with Python for the deterministic parts
- **Alternatives:** a standalone Python CLI calling the Claude API; both.
- **Why:** this machine has no API key set, and you chose Claude Code. LLM judgement (extraction, writing, fact-checking, storyboarding, comment labelling) goes in subagents. Anything that must be exact (fetching, sentence IDs, word counts, timing, schema checks) goes in Python scripts, so those parts are repeatable and testable.

### D2. Writer and fact-checker are separate subagents with separate contexts
- **Alternatives:** one agent that writes and then self-reviews.
- **Why:** a self-review tends to approve its own reasoning. The checker only sees `article.json` and `screenplay.json`, never the writer's notes or the extraction, so it judges each line against the source alone.

### D3. Every extracted point and every voiceover line cites sentence IDs
- **Alternatives:** citing by section, or no citations.
- **Why:** the brief asks to link each point to "the exact sentence it came from". The fetcher gives each sentence a stable ID (`S014`), and a script checks that every quote appears verbatim in the sentence it cites.

### D4. Definition of a "good" explainer: proven teaching ranks, performance gates
- **Alternatives:** performance only; teaching only.
- **Why:** we want writers to understand and apply craft. Views mostly reflect thumbnails, the algorithm, channel brand and how viral the topic is. Comments that report applying or understanding the lesson are the best public proof of teaching. Performance is still useful as a minimum bar, because without enough reach there aren't enough comments to judge.
- **Method:**
  - **Gate:** performance at or above the 40th percentile, plus at least 30 English comments.
  - **Rank:** by teaching score, which is 0.75 × comment evidence + 0.25 × community endorsement, both as percentiles.
  - **Comment labels:** Applied +3, Understood +2, Generic 0, Confused/critical −2, Irrelevant dropped.
  - **Shrinkage:** Bayesian, with k = 30, so videos with few comments are pulled toward the pool average.

### D5. Performance gate weights: equal (25% each)
- **Metrics:** outperformance vs the channel (median of recent uploads, or views ÷ subscribers as a fallback); age-adjusted velocity log(views)/log(days+1); like rate; comment rate.
- **Alternatives:** 35/25/25/15, which favoured outperformance.
- **Why:** you asked for equal weights unless each could be justified in one line. Because performance is only a pass/fail gate here, not the ranking, fine-tuning the weights wouldn't change much, so equal weights are the honest default.

### D6. Search budget reduced (your change)
- About **12 queries**, targeting **70–100 candidates**. Duration filter **2–8 min**, Shorts excluded.
- Comments: top **80** per video, for the **top 20** gate-passers only. The plan had said 300 for 50–60.
- Community endorsement search: top **10** only.
- Step D shortlist: **5–7** videos. The plan had said 10–12.
- **Why:** this keeps Stage 0 fast and keeps yt-dlp traffic low. The top 80 comments by rank carry most of the signal.

### D7. Media handling: metadata-only search; low-res downloads only for the shortlist, kept outside the repo
- Step B uses `--skip-download`. Step D downloads the 5–7 shortlisted videos at 360p into `%LOCALAPPDATA%\sherpa-video-agent\cache`, which is outside the repo (and outside OneDrive), because Whisper and scene detection need the media. Frames stay in the cache too. The repo only holds metrics and notes.

### D8. Four article types: how-to, list, case study, concept explainer
- **Alternatives:** only the three in the brief.
- **Why:** many Sherpa articles answer "How does X work?" (e.g. *How does Pocket FM decide who hears my story?*). These fit neither how-to nor list. You approved this addition.

### D9. Sample articles: one each from five modules, covering all four types
- *Write your episodes*: Cliffhangers, 10 types (list). This one also gets the **storyboard**, since its ten concrete examples make it the most visual.
- *Plan your story*: Outline your first 10 episodes (how-to).
- *Earn*: How do I apply for a Gold contract? (how-to).
- *Grow your audience*: How does Pocket FM decide who hears my story? (concept).
- *Learn from the hits*: My Vampire System (case study). This replaces *Genre guides* so the case-study type gets tested.

### D10. Build order
- Stage 1 code is built while Stage 0's slow steps run. The five samples are **not** run until `style_guide.md` is final, so that every sample follows the approved style.

### D11. Tooling
- Installed Git, GitHub CLI and Node.js LTS with winget. Node is only for your later HyperFrames rendering; this agent doesn't use it.
- HyperFrames is out of scope. The storyboard is detailed enough to render later.
- Python 3.12 is called by its full path, because `python` on PATH is the Microsoft Store stub.
- The repo is private: `kritikasant2016/sherpa-video-agent`. It lives in Documents, which is synced by OneDrive. That's why the media cache sits in LocalAppData instead.

## 2026-12-02 — Building Stage 0

### D12. Reference transcripts and comment text are not committed as content
- Whisper transcripts and frames stay in the cache. The repo gets only measured numbers (WPM, scene lengths, audio levels) and my own notes.
- Comment files go to `stage0_output/comments/` for scoring. They are gitignored, and only the labels with short reasons are committed, so the scoring can still be audited.
- **Why:** the brief says to learn style from the references, not copy their content.

### D13. Audio is measured with heuristics
- **Music bed:** the median level in non-speech gaps (taken from Whisper word timings), compared with the speech level.
- **SFX:** transients at least 10 dB above the previous 300 ms, outside speech, and how many of them land within 0.3 s of a scene cut.
- **Alternatives:** source separation (e.g. Demucs, which isn't installed and is heavy on CPU), or listening by ear, which this pipeline can't do.
- **Why:** the brief asks for this to be measured. These numbers show roughly how loud the music is and how often SFX are used. They can't name instruments or moods, so the style guide marks them as approximate.

### D14. Contact sheets for visual review
- FFmpeg tiles one frame per scene into 5×4 contact sheets, so I can review a whole video in 2–4 images instead of 60+ single frames.

### D15. Search depth raised to 25 results per query (same 12 queries)
- The first run, at 15 results per query, kept only 61 candidates, because the 2–8 min filter drops many results. At 25 per query it kept **101**, which is close to the 70–100 target, so I didn't trim.
- **Alternatives:** adding more queries, which would break the "about 12 queries" budget; or loosening the duration filter, which would go against your 2–8 min choice.

### D16. Stage 1 article parsing
- Sherpa pages are server-rendered, so plain `requests` + BeautifulSoup is enough, with no browser needed. A `--from-text` fallback exists in case that changes.
- Sentences are tagged by kind. `excerpt` marks quotes from Pocket FM shows (script cards) and `ui` marks product screen mock-ups, so they aren't mistaken for the article's own advice.
- Site chrome is skipped: the TOC rail, "Was this helpful?", "Up next", the sample-episode editor widget and the CTA buttons.

### D17. A provisional style_params.json lets Stage 1 be tested before Stage 0 finishes
- It's marked `"provisional": true`. The orchestrator refuses to write into `samples/` until Step H replaces it with measured values (D10).

### D18. Dry run of Stage 1, plus a planted-error test of the checker
- I ran a dry run on the Gold contract article using provisional parameters:
  - extraction: validator OK
  - screenplay: 549 words, 238 s, 12 scenes, validator OK
  - fact-check: 0 UNSUPPORTED, 1 UNSURE
- In a copy of the screenplay, I planted two invented claims and kept the original citations. A fresh fact-checker flagged **both** as UNSUPPORTED, with wrong citations noted, and raised no false alarms. Evidence is in `tests/planted_error/`.
- Finding: borderline paraphrases can get a different verdict on different runs, so UNSURE always goes to a human. Change made: the writer prompt already says to keep hedges. I'm adding "keep the article's specific qualifiers (whose listeners, which genre)" to the writer's rules.

### D19. Comment labelling: checks and known inconsistencies
- Four `comment-rater` subagents labelled 20 videos, 5 videos each, in parallel.
- One rater mistyped a comment ID. A deterministic check (`check_labels` in `score_teaching.py`) now refuses to score unless every comment has exactly one valid label. The typo was fixed by matching the rater's reason to the missing comment.
- Inconsistencies between raters that I'm aware of:
  - Batch 1 counted "clearest explanation" as *understood*, while batch 2 counted vague "very clear" as *generic*.
  - All batches counted viewer questions about the lesson as *confused*, which penalises videos that start discussion.
- I'm not re-labelling. Shrinkage and percentile ranking soften both effects, and the shortlist is checked by eye in Step D anyway. A future refresh should give the raters a shared set of worked examples.

### D20. Community endorsement was a thin signal
- No Reddit threads recommending any of the top 10 were found. I counted three real endorsements: School of Life × 2 (a college textbook and a university media platform) and Megan Maclaine × 1 (a writing-advice guide). Auto-generated summary and SEO pages weren't counted. Links are in `stage0_output/endorsements.json`.
- Effect: the 25% endorsement weight lifted the School of Life video and the outlining video a little. Otherwise the ranking follows comment evidence.

### D21. Step D shortlist: the top 7 by teaching score, with no style pre-filter
- These are School of Life (EQ), rachel writes (short story), Exponent (APIs), Megan Maclaine (outlining), Film Courage/Truby (characters), Jenna Moreci (cliffhangers) and Half as Interesting (Spotify).
- **Alternatives:** dropping likely talking-head videos up front.
- **Why:** you asked that taste not drive the picks. Style is judged openly in Step E, from the frames.
- Whisper runs with the `base` model rather than `small`. We only need word counts and timings, not a perfect transcript, and `base` is about 3× faster on CPU.

### D23. Step E: reproducibility decided most of the shortlist
- Judged by eye from the contact sheets, 5 of the top 7 by teaching score are **presenter-led**: Exponent, Megan Maclaine, Film Courage/Truby, Jenna Moreci, and the presenter half of rachel writes. Half as Interesting uses **stock footage of real people**, which our storyboard rules forbid. Only School of Life is fully AI-makeable.
- So I pre-screened ranks 8–16 from 8 sampled frames each (`sample_frames.py`, frames kept in the cache). Two were strong on style:
  - **Kurzgesagt *Big Bang***: flat motion graphics.
  - **Write for Animation *Paperman in 3 Acts***: an annotated diagram case study.
- **Rule adopted:** a video qualifies as a style reference only if its reproducibility is **≥ 0.4**, meaning at least about 40% of the screen time is makeable (text cards, diagrams, illustration). Qualifiers are then ranked by teaching score.
- **Alternatives:**
  - Multiply teaching by reproducibility. That lets a talking head with great comments outrank a reproducible video with good comments.
  - Ignore teaching for the style references. That breaks the approved method.
- **Consequence:** for the presenter-led qualifiers (rachel writes, Joe Webb, Paperman), we learn **structure, pacing, text-card and diagram style**, and never the presenter.

### D25. Step G: you approved the original 5 references
- These are School of Life *EQ* (concept), rachel writes *Short Story* (how-to), Joe Webb *Character Arcs* (list), Write for Animation *Paperman* (case study) and Kurzgesagt *Big Bang* (concept, visual vocabulary only).
- I suggested an alternative: drop Kurzgesagt, and swap Joe Webb for World Anvil *Serial Fiction* under a 0.35 exception. You chose to keep the original 5.
- **Update (same day):** you then dropped #5, Kurzgesagt. **Final set: 4 references, one per article type.** Kurzgesagt had the weakest teaching evidence (28.1), and its pacing couldn't be measured. School of Life alone covers concept articles.

### D26. Narration pace: 150 wpm
- The narrated reference (R1) runs at 141.6 wpm and the presenters at 155–204 wpm. I chose 150: just above R1, at the slow end of the presenters, for a phone-first audience. It also maps 450–600 words onto 180–240 s.
- Line and scene pauses are now 0.25 s and 0.5 s. With them, about 480–560 words fits the runtime.

### D27. Hook rules come from the references, except R3's skit
- The promise lands at 15.5–25 s in the references. Per-type limits are set from the matching reference: concept 20 s, how-to 20 s, list 18 s, case study 25 s.
- R3's comic cold open isn't adopted, because it pushes the promise past 25 s.
- The validator now warns when the hook runs long or the promise is late.

### D28. Music bed set 15 dB under voice, below the references' 9–13 dB
- The only critical comments on one gate-passing video were about loud music. For concept videos the bed is 20 dB under, or absent, following R1, which has near-silent gaps.
- SFX go on card entrances and marker moves, not on every cut. The per-type densities (1–3.5 per minute) are the measured ones.

## 2026-12-02: Running the samples

### D29. Sample-run findings and fixes
- **Validator catches:**
  - My Vampire System: a quote with a missing comma. It went back to the extractor once and was fixed.
  - My Vampire System: two lines with citations that didn't back them. One was "Every shortcut creates a debt", which turned the article's instruction into a universal rule. They went back to the writer, and a fresh pass-2 checker came back clean. Pass 1 is kept as `factcheck_pass1.json`.
- **UNSURE lines are left for a human, not auto-rewritten:**
  - Cliffhangers s10.vo3 drops "for eighteen years".
  - How listeners find s8.txt2 has a card that could be misread after "Biggest drop".
  - The pipeline rewrites only UNSUPPORTED lines or broken citations. Judgement calls stay visible.
- **Design gap found by the storyboard checker:** on-screen text in the storyboard has no `sources`, so `cited_ids_ok` was meaningless there and came back `false` on 72 lines. It's now "not applicable" in storyboard mode, in `validate.py`, `render.py` and the checker prompt. The checker's own evidence IDs are still recorded.
- **Close call accepted:** the Outline s1.txt3 caption drops "should", but the VO beside it keeps it.

## 2026-12-02: Resolving the two flags for human review

### D30. Cliffhangers s10.vo3: restore the eighteen-year limit (your decision)
- **Was:** "The catch: if the father ever wants to be present, she and the child must live in his home." The checker rated it UNSURE, because "ever" drops the article's limit of "at any point in the next eighteen years" (S238).
- **Now:** "The catch: if the father wants to be present at any point in the next eighteen years, she and the child must live in his home." It cites S227, S230 and S238.
- **Effect:** +7 words, so 535 becomes 542 and the runtime goes from 3:50.25 to 3:53.05, still inside 180–240 s.
- **Storyboard:** re-timed with the new `scripts/stage1/retime_storyboard.py`, which maps each old time onto the new VO anchors and shifts scenes 10–16. There's no re-drawing.
  - The stretched VO span in scene 10 (11 s) was split into three shots of about 3.7 s each, to stay inside the list type's 3–4.5 s shot length. The beats are: clause unfolds, then the adult and child icons appear, then the house stamp.
  - The second clause stays wordless on screen, and the VO carries the full condition.
- **Re-check:** a fresh `fact-checker` checked s10.vo3 alone and rated it **FAITHFUL_PARAPHRASE**, with its citations confirmed. It leaves out "immediate shared custody", which doesn't change the meaning.
- Because the split repeated two on-screen strings in the new shot, all of scene 10's on-screen text was re-checked in storyboard mode too.

### D31. How listeners find your story s8.txt2: make the number impossible to misread (your decision)
- **Was:** the on-screen card "About 45 to 80 of every 100". It was rated UNSURE because, straight after the "Biggest drop" card, it could be read as the share who *leave*.
- **Now:** "About 45 to 80 of every 100 press play on Episode 2". It cites S060. Only the on-screen text changed, so word count and runtime are unchanged.
- **Re-check:** a fresh `fact-checker` checked s8.txt2 alone and rated it **FAITHFUL_PARAPHRASE**. It noted that the card doesn't say the figure is from shows that earned over a million dollars, but the VO said over that card (s8.vo2) does. Keep the card with that VO.

### D32. How re-checks are recorded
- Targeted re-checks write `factcheck_recheck.json`, and `scripts/stage1/merge_recheck.py` merges them into the full fact-check by ref. The previous version is kept as `factcheck_pass1.json`, and `validate.py` still requires exactly one verdict per current line.

### D33. `runs/` is not committed (your decision)
- `/article-to-video` writes to `runs/<slug>/` by default. Those are ad-hoc or test runs, such as the *Villains and rivals* run found in the folder, so `runs/` is now gitignored and stays local.
- Published examples go to `samples/` (`--out samples`).

## 2026-12-02: Stage 2, rendering the video (`/render-video`)

### D34. The voiceover sets the timing, and the visuals follow it
- Every VO line is synthesized first and its real length is measured with ffprobe. `timing_actual.json` is built from those lengths, keeping the style guide's pauses (0.25 s between lines, 0.5 s between scenes). The storyboard is then re-timed onto those anchors (`retime_storyboard.py --timing`). Every shot, text window and cue moves with its VO line.
- **Alternatives:**
  - Fit the audio to the storyboard's word-count clock by speeding up or slowing down lines.
  - Leave the clocks apart and sync by eye.
- **Why:**
  - Speech can't be stretched without sounding wrong, but motion graphics can be re-timed for free.
  - Anchoring the visuals to measured audio means they can't drift.
  - The measurements proved it mattered. Ava came out at exactly 150.0 wpm and the total was 233.02 s vs 233.05 s planned, yet individual scenes moved by up to 3.7 s mid-video, and the recap ran 4.9 s longer than estimated, since lists of names read slower. Without this step the second half would have been out of sync.
  - Per-scene planned vs actual is in `samples/cliffhangers/video/timing_changes.md`.
- **Shot lengths after the retime:** 16 shots fall slightly outside the list type's 3–4.5 s. I didn't split them, because they track speech. The scene-builder rule instead is that a shot over 4.5 s must change something on screen at least every 4.5 s.

### D35. Motion graphics in HyperFrames, not AI-generated video or avatars
- Everything is HTML, CSS, inline SVG and GSAP: kinetic type, flat cut-out figures, icons and simple diagrams, rendered frame by frame by HyperFrames 0.10.7 (Apache-2.0) in headless Chrome.
- **Why:**
  - It follows the style guide's AI-makeable visual language from Stage 0. It's deterministic, so the same input gives the same video. Every on-screen word comes verbatim from the fact-checked storyboard.
  - It carries no likeness or rights risk: no real people, no cover art, no talking-head avatar.
  - AI video would add invented visual details, can't be edited, and can't guarantee the exact text.
- **How it was built:**
  - A shared kit (`render/kit/`: `kit.css`, `kit.js`, `icons.svg`) holds the house style.
  - Scene 1 was hand-built as the worked example.
  - Four `scene-builder` subagents built scenes 2–16 in parallel. Scene 4 then became the item-card template, and the other builders aligned to it so all ten list items match.
- **Simplifications the builders logged:** flat silhouettes instead of detailed figures, a plain blob instead of a horned shape (it looked like a logo), and rotate-and-crossfade instead of a true shape morph.

### D36. Voice: Ava (en-US-AvaMultilingualNeural) via edge-tts, your choice from 3 auditions
- Ava, Andrew and Neerja each read the same 74 words. At default rate: Ava 147.5 wpm, Andrew 151.4, Neerja 127.1. Neerja would have needed a 15% speed-up to fit under 4:00.
- You picked Ava. The full read is 150.0 wpm, which matches the style guide (D26) without rate tweaks.
- **Caveat:** edge-tts is free but uses Microsoft's online Edge read-aloud service. The script text is sent to Microsoft, and the commercial-use terms are informal. That's fine for this prototype. For production, a licensed TTS would replace it (the voice is one argument to `tts.py`).

### D37. Music from Pixabay, sound effects synthesized
- **Music:** "Tutorial Explainer" by atlasaudio, under the Pixabay Content License. You downloaded it, and it's recorded in `assets/music/LICENSE.txt` with its page URL.
  - The licence allows use in videos without attribution, but not redistribution as a standalone file. So the MP3 is **not committed**, only the licence note.
  - The track is 202 s and the video 233 s, so it's looped with a 3 s equal-power crossfade.
- **SFX:** synthesized in numpy by `scripts/stage2/sfx.py`: paper-slide whoosh, longer slide, low hit, click and chime. They're released as CC0, so there's no licence question.
  - The storyboard has 12 cues (about 3.1 per minute). Cue descriptions are matched to sounds by keyword, and every list item uses the identical whoosh as an "audio bullet point" (style guide §3).

### D38. Caption-safe band: the bottom 14% (151 px)
- Burnt-in captions sit at the bottom, so nothing readable is allowed there. This **deviates from the storyboard**, which put lower thirds in "the bottom 12%"; lower thirds are lifted above the band in the kit (`.sk-lower-third`).
- **Alternative:** captions at the top, which is unusual and fights the cards.

### D39. Mix levels
- The VO and the music are each loudness-matched to −16 LUFS first.
- A BGM cue's `level_db` is read the way the storyboard's global note defines it, with VO peaks around −9 dBFS. So the bed gain is `level_db + 9`: −24 becomes −15 dB, 15 dB under the voice (D28), and −60 means silent under quoted lines.
- The gain changes are smoothed with 120 ms ramps. SFX sit at their cue time and peak level.
- The final mix goes through a two-pass `loudnorm` (linear) to **−16 LUFS integrated, −1.5 dBTP**, a common web and mobile target.
- **Measured:** −15.9 LUFS and −1.6 dBTP. The voice sits a median 17 dB above the music during speech (minimum 10.4 dB).
- **Not used:** the planned sidechain compressor, because the explicit cue envelope already keeps the bed under the voice, and a compressor would pump. The +6 dB swell in gaps of 1 s or more never triggers in this script, since no pause is that long.

### D40. Captions: words from the script, timing from Whisper
- Whisper (`small`, word timestamps) runs on the exact VO track. Its words are aligned to the script with difflib, so show names and spellings always come from the fact-checked script.
  - 536 of 543 script words were matched. The other 7 were timed by interpolation inside their line.
- **Grouping:**
  - Breaks fall at sentence ends, long-clause commas or pauses. Each phrase is then split into the fewest balanced chunks of at most 42 characters, with no orphan words, and a spoken "One." stays with its item name.
  - The result is 117 captions, the longest 41 characters.
- **Style:** Inter SemiBold 46 px, paper colour on a 60% charcoal box, bottom centre inside the safe band. Burnt in with FFmpeg's `ass` filter.

### D41. Delivery format
- H.264 High, yuv420p, 1920×1080, 30 fps constant, CRF 18 (`-preset slow`), AAC 192 kbps at 48 kHz, `+faststart` for web playback.
- HyperFrames renders a high-quality silent intermediate (`--quality looks`, CRF 16). FFmpeg then muxes the mix and burns in the captions with one final encode.

### D42. Storyboard prose times are re-anchored to the JSON times
- Times written inside the storyboard's `motion` prose (e.g. "at 5.25 s…") came from the word-count estimate, and some fall outside their own voice-timed shot.
- The builders were told that the JSON fields (`in_s`/`out_s`, VO and cue times) are authoritative, and to re-anchor prose beats to the nearest JSON event. Every tween stays inside its shot.
- **Fix for next time:** have the storyboarder write motion beats relative to a JSON event, not as absolute seconds.

### D43. HyperFrames `check` findings and how they were handled
- **Fixed:**
  - A `content_overlap` error in scene 4 was an intended effect (an accent copy of the clause wiping over the charcoal one), so it was opted out with `data-layout-allow-overlap`.
  - Quote attributions at 26 px were under HyperFrames' 28 px phone-readability floor, so the kit now uses 28 px.
- **Accepted:**
  - "Film is silent": audio is mixed in FFmpeg.
  - "First frame empty": the storyboard opens with a fade from black.
  - Quote cards "under the reading floor": the narrator reads each quote aloud while it's on screen.
  - Holds of 3.5–4.3 s: under our 4.5 s limit.
- **Accepted, but not in `on_screen_text`:** numerals 1–10 on the grid and recap cards. They're the article's own numbering, not new claims.

### D44. QC fix: no blank card flashes
- In scene 8 the quote card's text window closes at its `out_s`, but the storyboard then has the card "lift away", which showed a blank paper panel for 0.28 s. It now fades from 60% to 0 while lifting.
- **Rule for the scene-builder:** an exiting card either carries its content or fades. It never moves as a blank shape.

### D45. Captions: snap word starts to the measured pauses
- Whisper stretched the first word after a pause back over the silence, so "The listener is waiting" was captioned 0.7 s before it was spoken.
- Both `captions.py` and the QC check now move such word starts to the end of the pause, using the voiceover's `silencedetect` map. That moved 72 of 543 word starts.
- QC first confirms that the final audio sits at the voiceover's exact position (cross-correlation offset 0.00 s), so the pause map applies to it.
- **Result:** every measured caption within 0.12 s of speech.
- QC also matches captions on their first *two* words, because matching on one common word ("the", "in") paired captions with an earlier occurrence.

### D46. Render performance
- HyperFrames rendered 6,991 frames in about 5 minutes (4 workers, hardware GPU capture).
- Assembly, with one x264 encode, CRF 18, slow preset, takes under a minute.
- Total voice-to-MP4 time for a re-render after a scene edit is about 7 minutes.

## 2026-12-02: v2, storytelling fixed at the screenplay stage

### D47. Reviewed v1 as the target viewer; found no context, rushed pacing and no call to action; added a viewer-and-goal brief and narrative structure to the writer, applying to all articles.

**What the v1 review found** (you watched it as a new writer would):
1. **No context.** It opened inside *Signed & Bound* without saying it's a Pocket FM show or why the viewer was watching. The old style-guide hook rule, "open on the article's most concrete moment: a quoted line…", caused this.
2. **Rushed pacing.** Ten types at about 18 s each felt like a catalogue, and the article's "four steps to build an ending" method was squeezed into about 11 s.
3. **No call to action.** The article ends with "Open your draft in Sherpa" and "Pick an ending type", but the fetcher had dropped those buttons as page clutter (D16). The writer never saw them.

**What changed** (Stage 0 untouched; the fixes apply to every article):
- **Viewer-and-goal brief** in `.claude/agents/screenplay-writer.md`.
  - The viewer is a new or early writer who may not know Pocket FM's shows.
  - The script states one learning goal and one action, both cited.
  - The action is taken from the article itself, preferring its CTA or closing box, and no claims are invented.
  - The goal of every video: after watching, the writer understands the idea and opens Sherpa to apply it.
  - The brief is stored in `screenplay.json` (`brief`) and checked by `validate.py`. It's an error if the script mentions Sherpa while neither the article nor its cited action does.
- **Narrative structure** for all article types, in `style_guide.md` §3:
  1. hook on the writer's problem
  2. context: what this is and why it matters on Pocket FM
  3. the core method
  4. examples, each show introduced as "a Pocket FM hit" with its genre
  5. recap
  6. call to action to open Sherpa
  
  The four type templates (§4) now fill in that arc, and the per-type hook rules were rewritten to match.
- **Pacing for long lists.**
  - 2–4 items in depth (about 20–30 s each).
  - The rest in one fast recap (2–4 s each, the grid lighting up).
  - Nothing is dropped: all 10 cliffhanger types still appear in VO and on screen.
  - The list type's scene range is now 8–14 (was 10–16).
- **The article's CTA is now captured.** `fetch_article.py` keeps the closing box's button labels as a new sentence kind `cta`, one sentence per button (Cliffhangers: S328 "Open your draft in Sherpa", S329 "Pick an ending type"). Re-fetching showed all 327 earlier sentence IDs unchanged, so existing citations stay valid.

- **The call to action stays readable:** the final card holds for 2 s after the last line, with the music tail (`end_hold_s` in `style_params.json`).

**Rejected:**
- Fixing it only in the Cliffhangers script. That would repeat on the next article.
- Redoing Stage 0. The problem was narrative, not visual style.

**v1 is kept:**
- The script, fact-checks and storyboard are in `samples/cliffhangers/v1/`.
- The video, composition, captions and QC are in `samples/cliffhangers/video/v1/`.

### D48. Shows are introduced as "a Pocket FM <genre> show", not "a hit" (your decision after the v2 fact-check)
- The v2 brief asked for each show to be introduced as "a Pocket FM hit". The fresh fact-checker marked all four instances **UNSUPPORTED**.
  - S073 says the ten ending *types* "keep turning up in our biggest hits", but describes each example only as "a real example from a Pocket FM show".
  - S277's "romantasy hits" is general, not about The Alpha's Bride.
  - The genres were fine, each from its excerpt's attribution line.
- **Options offered:** keep "hit" as a logged override; "a Pocket FM \<genre\> show"; or "hit" only in one S073 framing line.
- **You chose "a Pocket FM \<genre\> show".** The "our biggest hits" framing stays as one S073 line before the examples.
- **Rule updated** in the writer brief and style guide §3: "hit" only where the article says that show is a hit.
- **Same pass:** "A reader glances ahead" was restored to the article's hedge ("can glance"), and a missing S009 citation was added.

## 2026-12-02: v3 rules, length follows content and coverage is complete

### D49. The brief asked for 3 to 4 minutes. Dense articles were coming out rushed and incomplete, so length now follows content: 3 to 4 minutes by default, up to 7 minutes for dense articles, and a split into parts beyond that. Full coverage in the article's order is now enforced by the validator.

**What the v2 review found** (yours): at 0:17 it previewed "4 steps and 10 cliffhangers", covered types 1, 2, 3, 8 and 9 in depth, and skipped or rushed the rest. The article covers all 10 in order. The root cause was length: 3–4 minutes can't hold context, a method and 10 examples.

**What changed** (it applies to every article):
- **New pre-writing step `scripts/stage1/plan_length.py`.** It estimates the content load and writes `length_plan.json` with a tier, target seconds and words, the number of parts, a one-line reason, and the ordered coverage units. Measured at 150 wpm:

  | Tier | Seconds | Words |
  |---|---|---|
  | default | 180–240 | 450–600 |
  | extended | up to 420, target set from the estimate | about 2.3 words per second of target |
  | parts | 3–5 min each, each with its own recap and CTA | per part |

  - **The estimate:** 60 s fixed for hook, context, recap and CTA, plus about 20 s per list item, about 12 s per method step, and 10–25 s per other section.
  - **What counts as a list item:** an H2 with more than 5 sub-sections, or a run of more than 5 numbered top-level sections ("1. …", as in My Vampire System).
- **Parameters** in `style_params.json`: `length`.
- **`validate.py` and the timing checks** now take word and second limits from the plan. The expected scene range scales with the length, and the storyboard limit allows for the end-card hold.
- **Writer, storyboarder, skill (step 1b), style guide** (§1b length; §3 and §4 rewritten): every unit is covered in order, there are no previews, and the method and each item are introduced when we reach them.

**Cliffhangers result:** extended, 5.4–6.6 min target (745–905 words). The reason given: 10 list items and 4 method steps need about 352 s. The v3 script (20 scenes, about 6:18, all 10 types in order) and its storyboard are in `samples/cliffhangers/`. v1 and v2 are kept unchanged for comparison (`v1/`, `v2/`, `video/`). No v3 video yet; that's a separate step.

### D50. The coverage check: how "every section and item, in order" is enforced
- **Units** are every H2 and H3 heading in article order.
  - Skipped: the "In short" box, which may be cited anywhere (e.g. in the hook), and headings whose content is only product-screen UI (Gold's interactive screen viewer).
  - Same-named headings merge after numbering is stripped: Cliffhangers' quick-look strip with its full sections, and Gold's "Step N:" duplicates.
- **A unit is covered** when any VO line or on-screen text cites one of its sentence IDs. Its position is the first scene that does.
- **Errors:**
  - a unit never appears
  - a later unit first appears before an earlier one (this is also what forbids up-front previews)
  - a list item gets under 15 s of VO, or is never named
- **Warning:** a method step under 8 s.
- **Supersedes D47's list rule** ("2–4 in depth and a fast recap"). Items may differ in depth, but none may be skipped, merged or reordered.

### D51. The four other samples rewritten under D47–D50
- How listeners find your story, How to apply for a Gold contract, My Vampire System and Outline your first 10 episodes were written before the narrative and coverage rules, and all four failed the new checks:
  - each missed at least one article section
  - three introduced later sections before earlier ones
  - My Vampire System (7 numbered decisions) needed the extended length
- **Each was rewritten with the current agent:** a length plan, the viewer-and-goal brief, complete coverage in the article's order, and a fresh fact-check. The previous scripts are kept in each sample's `v1/` folder.
- **Articles re-fetched first**, so closing-box buttons are captured. Every existing sentence ID was unchanged. Only Gold has buttons ("Open Sherpa", "Contract FAQ").
- **Sherpa only where the article mentions it.** Three of the four articles never mention Sherpa, so their videos end on the article's own closing advice, with no Sherpa logo or end card. The writer rule and the validator now enforce this.
- **Genres come from each article.** My Vampire System's article gives no genre, so it's introduced the way that article describes it, as Pocket FM's biggest show, with no "fantasy".

| Sample | Length plan | Result | Fact-check |
|---|---|---|---|
| How listeners find your story | default | 556 words · 3:56 · all 6 units | 1 UNSURE: the approved "45 to 80 of every 100" card (D31), listed for review |
| How to apply for a Gold contract | default | 535 words · 3:47 · all 15 units | clean |
| My Vampire System | extended, 4.0–4.5 min | 612 words · 4:22 · all 10 units | clean after one citation fix |
| Outline your first 10 episodes | default | 559 words · 3:58 · all 7 units | clean after two citation fixes |

## 2026-12-03: Cliffhangers v3 rendered

### D52. v3 video: the full article, in order, at 6:13
- `samples/cliffhangers/video/cliffhangers_v3.mp4` is built from the v3 screenplay and storyboard:
  - context first, then the four-step method
  - all ten cliffhanger types in the article's order, each with its name, a definition and its example (16–27 s each)
  - mistakes to avoid, recap, and the article's own Sherpa call to action
- **Same pipeline and visual style as v2** (D34–D41), with the storyboard's on-screen text fact-checked (238 strings, clean). All 20 scenes were rebuilt from the v1 and v2 scene designs.
- **QC passes** on format, duration (+0.013 s), loudness (−16.0 LUFS, −1.5 dBTP) and audio sync.
  - Caption sync: the automated check reported a 0.42 s maximum. A manual check against the voiceover's pauses showed that reading was the checker's error.
  - The real issue is 4 of 199 captions starting 0.3–0.4 s off on a short opening word after a comma. That's within normal tolerance, so they weren't re-timed. Details are in `video/qc_report.md`.
- **v1 and v2 fell short.** v1 lacked context and a clear call to action, and v2 rushed or skipped types. The changes in D47 and D49–D50 produced v3, the version that is shared.
- **Hosted, not committed:** the MP4 is 51.6 MB, over the 50 MB limit for committing, so the v3 video is hosted on Google Drive (https://drive.google.com/drive/folders/1a9RELKgUyjFx6vPneDHfNLCMZLOiZcSA?usp=sharing) and linked from the README.

## 2026-12-03: Runs on Windows, macOS and Linux

### D53. The agent is cross-platform, with no change to the pipeline's logic
- **Why:** it was built on one Windows laptop. Scripts, skills and the scene-builder had hardcoded `%LOCALAPPDATA%`, the full Python 3.12 path, `C:\Program Files
odejs` and PowerShell-only command syntax, so it couldn't run on a Mac, on Linux, or on another Windows machine set up differently.
- **What changed:**
  - **`scripts/sherpa_env.py`** is one shared helper.
    - **Cache folder:** `SHERPA_CACHE` if set, otherwise the OS's standard user cache folder via `platformdirs`:
      - Windows: `%LOCALAPPDATA%\sherpa-video-agent\Cache` (the same folder as before)
      - macOS: `~/Library/Caches/sherpa-video-agent`
      - Linux: `~/.cache/sherpa-video-agent`
      
      If `platformdirs` is missing, the same rules are applied by hand.
    - **Tool lookup:** on PATH first; the Windows Store Python stub is ignored. Known install folders are only a fallback, with a clear error if the tool still isn't found.
  - **`scripts/doctor.py`** checks Python (3.10+), the Python packages, FFmpeg/FFprobe, yt-dlp, Node/npx and HyperFrames. It prints install commands for each OS (winget, Homebrew, apt), plus the Python command to use (**PY**) and the cache folder. `--stage N` checks only what that stage needs.
  - **Skills and the scene-builder** have no hardcoded paths. Each skill starts by running the doctor, and commands are written once (`PY -I scripts/...`, forward slashes), with the bash and PowerShell forms noted.
  - **`requirements.txt`** adds `platformdirs` and `edge-tts`. The README setup now covers all three OSes.
  - **GitHub Actions (`.github/workflows/ci.yml`)** runs on Ubuntu. It runs the doctor, compiles every script, checks the cache folder, regenerates every sample's length plan (they must match the committed ones exactly), then re-times, renders and validates all five samples, and synthesizes the SFX. There's no network, media, LLM or rendering in CI.
- **Not changed:** every script's logic, the validator, the timing rules and the outputs. All five samples validate, and their length plans regenerate byte-identically.
- **Limits:**
  - The media steps (Whisper, HyperFrames rendering, edge-tts) aren't exercised in CI, because they need network, media and a browser.
  - They only call tools by name, so they work wherever `doctor.py` passes, but they've only been run end to end on Windows.


### D54. A regression suite with no AI calls
- `tests/test_regression.py` (standard-library `unittest` plus `jsonschema`) runs in about 4 s, with no AI model, API, network or credits. It checks three things:
  1. Every sample passes the validator.
  2. The planted-error fixtures are still flagged, with no false alarms.
  3. The schemas are valid, and every sample file matches its schema.
- **The limit:** without an AI checker it can't judge whether a new claim is true. What it catches deterministically:
  - a line edited after its fact-check
  - a missing or reordered section
  - a broken citation or schema
- `.github/workflows/regression.yml` runs it on Windows and macOS on every push, with a README badge.
- **Proof:** a broken copy of Cliffhangers (one invented claim, the dilemma item removed) failed with "coverage: unit 15 'The dilemma' … never appears" and "s8.vo4: checked text differs from the screenplay text". Deleting it made the suite pass again.
