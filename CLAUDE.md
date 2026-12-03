# Handoff: Sherpa video agent (as of 2026-12-02, evening)

The agent turns a Sherpa Academy article URL into a fact-checked screenplay, a storyboard, and now a rendered MP4. Read `README.md` for the overview, `docs/process.md` for the why, and `docs/decisions_log.md` (D1–D47) for every decision. Private repo: `kritikasant2016/sherpa-video-agent`, branch `main`.


> **Latest (v3, 2026-12-03 07:00):** all 20 v3 HyperFrames scenes are built (`samples/cliffhangers/video/composition/`, lint and check clean); the storyboard fact-check is clean; v2's build files are in `video/v2/`. v3 is rendered: `video/cliffhangers_v3.mp4` (6:13, 51.6 MB, QC passed, see `video/qc_report.md`, D52); the MP4 isn't committed; the videos are hosted on Google Drive (https://drive.google.com/drive/folders/1a9RELKgUyjFx6vPneDHfNLCMZLOiZcSA?usp=sharing), linked from the README. On a new machine, regenerate the gitignored voiceover, audio, captions and render (see the next-steps prompt), then report `cliffhangers_v3.mp4` and any QC failures. Don't push until the user has watched v3.

## Environment (Windows)
- **Python:** `$env:LOCALAPPDATA\Programs\Python\Python312\python.exe`. The `python` on PATH is the Microsoft Store stub. Run scripts with `-I`.
- **Node:** prepend `C:\Program Files\nodejs` to PATH. HyperFrames 0.10.7 is pinned in `package.json`; run it with `npx hyperframes …` from a composition folder. Chrome is installed via `hyperframes browser ensure`.
- **Other tools:** FFmpeg 9.1 (use `-fps_mode`, not `-vsync`), yt-dlp, Whisper (Python), edge-tts 7.4.2, gh (signed in as kritikasant2016).
- **Cache** (videos, frames, transcripts): `%LOCALAPPDATA%\sherpa-video-agent\cache`. It's outside the repo and never committed.

## Stages
- **Stage 0, `/learn-style`:** done. 4 references, then `style_guide.md` and `style_params.json`. Don't redo it.
- **Stage 1, `/article-to-video <url>`:** fetch, extract, write, **separate** fact-check, storyboard, render .md. Subagents are in `.claude/agents/`.
- **Stage 2, `/render-video <dir>`:** edge-tts voice (the voice sets the timing), HyperFrames scenes (shared kit `render/kit/` + `scene-builder` subagents), mix, Whisper captions, FFmpeg, QC. Scripts are in `scripts/stage2/`.

## Status (21:00)
- **Cliffhangers**
  - **v1:** `samples/cliffhangers/v1/` and `video/v1/cliffhangers_v1.mp4`
  - **v2:** `samples/cliffhangers/v2/` and `video/cliffhangers_v2.mp4` (3:54; QC passed)
  - **v3**, the current script and storyboard in `samples/cliffhangers/`:
    - length plan: extended, 5.4–6.6 min
    - script: 20 scenes, 881 words, about 6:18; all 10 types in order; fact-check clean
    - storyboard: rebuilt for v3. Its on-screen-text fact-check was **not run**, at your request; do it before rendering v3.
    - no v3 video yet; that's a separate step.
- **The other four samples** are rewritten under D47–D50 and validated, with fresh fact-checks (D51). Their old scripts are in each sample's `v1/`. None has a storyboard or video.

## Decisions made today (summary; full text in decisions_log.md)
- **D1–D33 (Stages 0–1):** proven teaching ranks the references and performance only gates them; 4 references; 150 wpm; writer and checker separate; sentence-ID citations; `runs/` is gitignored, and published examples go in `samples/`.
- **D34–D46 (Stage 2):**
  - the voice sets the timing
  - HyperFrames motion graphics, never AI video or avatars
  - voice Ava (en-US-AvaMultilingualNeural)
  - Pixabay music, not committed because of its licence; SFX synthesized (CC0)
  - bottom 14% kept free for captions
  - mix: bed 15 dB under the voice, −16 LUFS
  - captions: script words with Whisper timing, snapped to pauses
  - H.264 CRF 18, AAC 192k
- **D47:** "Reviewed v1 as the target viewer; found no context, rushed pacing and no call to action; added a viewer-and-goal brief and narrative structure to the writer, applying to all articles."
  - writer brief: viewer, learning goal, one action from the article
  - `style_guide.md` §3 arc: problem hook, Pocket FM context, method, examples, recap, Sherpa CTA
  - long lists: 2–4 items in depth, the rest in a fast recap, none dropped
  - the fetcher keeps closing-box buttons as kind `cta` (S328, S329)
- **D48 (your choice):** shows are introduced as "a Pocket FM \<genre\> show", not "hit". The article doesn't call each example a hit.
- **D47:** a 2 s end-card hold after the last line, so the CTA buttons are readable. It's `end_hold_s` in `style_params.json`. **D47 is not written up in the log yet.**

## Unfinished / open
1. **Nothing since commit `ae1ec9a` is committed**: all of Stage 2 and v2 (about 32 changed or untracked paths). Ask before committing or pushing.
   - `.gitignore` keeps Stage 2 intermediates out and whitelists `qc/frames`, `qc/contact_*.jpg` and `assets/sfx/*.wav`.
   - **Video files:** the v1 and v2 MP4s are each about 30 MB and still gitignored. The plan was to add a whitelist line for each MP4 under 50 MB, and only with your OK. Otherwise host them unlisted and link from the README.
   - The licensed music (`assets/music/*.mp3`) must never be committed.
2. Write D47 in `docs/decisions_log.md`. Also add the v2 notes: the promise lands at 18.9 s vs the 18 s target, which is accepted.
3. **README / process.md:** the README's sample table still describes v1 (535 words · 3:53). Add the v2 video row and the D47–D47 changes to process.md once v2 is accepted.
4. **v2 QC report** (`samples/cliffhangers/video/qc_report.md`) isn't written. Keep it short; you'll review the video yourself.
5. **Known cosmetic issues:**
   - v1: scene 11's fork line runs behind the caption box, and the scene 13 table is at a steep angle.
   - v2: contrast warnings on step 3's numeral and tag mid-fade (65 s), and a short hold on "One missing word carries the episode".
6. **The four other samples were written before D47.** They have no `brief`, and they'd need re-writing to get the new arc and the Sherpa CTA. Re-fetch their articles first, so their `cta` sentences are captured.
7. **edge-tts** is an informal service. Use a licensed TTS for production (D36).

## Next steps
1. When the render finishes: give you the v2 path and any QC failures (one short message).
2. Your review of v2, then fixes if needed: edit `video/composition/scenes/sceneNN.html` and re-run render, `assemble.py --out cliffhangers_v2.mp4` and `qc.py --video …`.
3. On approval:
   - finish the docs (items 2–4 above)
   - ask about committing the MP4s
   - commit with the attribution trailer
   - ask before pushing
4. Optional: re-run the other four samples through the D47 writer.

## Working rules you set
- Plan first, and wait for approval on big changes.
- Log every decision in `docs/decisions_log.md`.
- Ask before any download, push or commit of large or licensed files.
- No invented facts. Anything unsure is flagged to you, not fixed silently.
- Be concise to save usage.
