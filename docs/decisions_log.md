# Decisions log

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

### D22. Two bugs found in Step D and fixed
- FFmpeg 9 removed `-vsync`. Scene detection failed silently and reported "1 scene" for every video. The script now uses `-fps_mode vfr` and stops with an error if FFmpeg fails.
- One video's 360p stream kept stalling, so the downloader now falls back to separate low-res video and audio streams. This isn't bot-evasion: it's the same public stream, in a different format.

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

### D24. Scene-cut detection doesn't work for morphing motion graphics
- At thresholds 0.3, 0.15 and 0.1, Kurzgesagt gave 2, 17 and 27 "scenes", with median lengths under 1 s. That's flicker inside the animation, not real scenes. Its pacing numbers won't be used, and it serves only as a visual-vocabulary reference.

### D25. Step G: you approved the original 5 references
- These are School of Life *EQ* (concept), rachel writes *Short Story* (how-to), Joe Webb *Character Arcs* (list), Write for Animation *Paperman* (case study) and Kurzgesagt *Big Bang* (concept, visual vocabulary only).
- I suggested an alternative: drop Kurzgesagt, and swap Joe Webb for World Anvil *Serial Fiction* under a 0.35 exception. You chose to keep the original 5.
- **Update (same day):** you then dropped #5, Kurzgesagt. **Final set: 4 references, one per article type.** Kurzgesagt had the weakest teaching evidence (28.1), and its pacing couldn't be measured (D24). School of Life alone covers concept articles.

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

### D14. Contact sheets for visual review
- FFmpeg tiles one frame per scene into 5×4 contact sheets, so I can review a whole video in 2–4 images instead of 60+ single frames.
