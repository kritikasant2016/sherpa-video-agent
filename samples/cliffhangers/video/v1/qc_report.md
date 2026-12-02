# QC report: Cliffhangers video

**File:** `cliffhangers.mp4` · **30.3 MB** · rendered 2026-12-02 by `/render-video` (HyperFrames 0.10.7 + FFmpeg 9.1)
**Inputs:** the voice-timed `storyboard.json` (16 scenes, 63 shots) and the fact-checked `screenplay.json` (542 words, 0 flagged lines)

## Automated checks (`scripts/stage2/qc.py`, `video/qc/qc_metrics.json`)

| Check | Target | Result | |
|---|---|---|---|
| Video | H.264, 1920×1080, 30 fps, yuv420p | h264 1920×1080 30/1 yuv420p | ✅ |
| Audio | AAC 48 kHz | AAC 48 kHz stereo, 192 kbps | ✅ |
| Duration | = measured voiceover (233.018 s) ± 0.1 s | 233.033 s (+0.015 s) | ✅ |
| Loudness | −16 LUFS integrated | −15.9 LUFS (LRA 3.6 LU) | ✅ |
| True peak | ≤ −1.5 dBTP | −1.6 dBTP | ✅ |
| Voice over music | ~15 dB (D28) | median 17.0 dB, min 10.4 dB during speech | ✅ |
| Audio position | final audio = voiceover timeline | offset 0.00 s (envelope cross-correlation) | ✅ |
| Caption sync | median < 0.15 s, max < 0.4 s | median 0.00 s, max 0.12 s, 100% within 0.25 s (105 of 117 captions measured) | ✅ |
| HyperFrames lint | 0 errors | 0 errors, 0 warnings | ✅ |
| HyperFrames check | no runtime/layout errors | runtime ✅, motion ✅, contrast ✅; 1 layout error fixed (D43) | ✅ |

**How caption sync was measured.** A second, independent Whisper pass transcribes the *final mix*, with the music in it. Each caption is matched to its first two words.

Whisper tends to stretch the first word after a pause back over the silence. This had made one real caption appear 0.7 s early, so both the captions and this check now snap word starts to the voiceover's measured pauses (D45). That shares one input with the caption step, so the check isn't fully independent. It was only applied after confirming the final audio sits at exactly the voiceover's position.

12 captions couldn't be measured, because the second transcription heard their opening words differently. They are timed the same way as the rest.

## Visual review: one frame per scene vs the storyboard

Contact sheets are `qc/contact_1.jpg` and `qc/contact_2.jpg`, and every shot of scene 8 is in `qc/scene08_detail.jpg`. Reviewed by eye.

| Scene | Storyboard intent | What's on screen | Verdict |
|---|---|---|---|
| 1 Hook | wedding hall, bride approaches the uncle, quote card, cut to black + play icon | flat hall, bride and suited figure, the proposal on a script card, black with an accent play triangle | ✅ |
| 2 Promise | warning tile, then a 10-card grid | warning tile, "DANGER IS ONLY ONE OPTION", grid of 10 numbered icon cards | ✅ (numerals are the article's own numbering) |
| 3 What a cliffhanger is | dialogue strip cut before the answer, listener in silence | "QUESTION IN. STOP BEFORE THE ANSWER." with scissors at the cut | ✅ |
| 4–13 Items 1–10 | one item card per type, then the example | the same card template on all 10 (numeral · icon · name, progress 1/10–10/10), quote cards with show attributions, flat scene illustrations | ✅ |
| 14 Rotate your endings | wheel of types, same ending repeated goes flat, bedtime | ten heartbeats flattening one by one | ✅ |
| 15 Recap | grid; each type lights up as it's named | 5×2 grid highlighting in step with the VO | ✅ |
| 16 CTA | "Try it on your next episode", writer at a draft, the cut | writer silhouette at a script page, accent marker, scissors cut, fade to black | ✅ |

**Fixed during QC:**
- **Scene 8:** a blank paper panel flashed for 0.28 s as the quote card lifted away. It now fades as it lifts (D44).
- **Scene 4:** a deliberate text overlay (an accent wipe over the clause) was flagged as overlap and opted out.
- **All scenes:** quote attributions were raised from 26 to 28 px, HyperFrames' phone-readability floor.

## What to watch for when you review
1. **Pacing of the list (1:13–3:20).** Ten items in a row on one template is intentional (D-list style). Check it still feels varied, since each item's example shot is different.
2. **Scene 8 (1:28–1:47).**
   - A faint card ghost lifts away at about 1:41.
   - The final profile shot shows the italic story quote just above the caption, which is two lines of text at once. Check it isn't too busy.
3. **Scene 11 (2:22–2:41).** The fork diagram's stem runs down through the caption band behind the caption box. It's legible, but you'll see a line behind the caption.
4. **Scene 13 (3:00–3:21).** The dinner table is drawn at a steep diagonal. Check whether that reads as a table.
5. **Figures are deliberately simple.** Faceless flat cut-outs (D35). Several builder simplifications are logged: silhouettes, blob shapes, a rotate-and-crossfade instead of a shape morph.
6. **Music.** The Pixabay track loops once with a 3 s crossfade at about 3:19. Listen for the seam. Music drops out fully under each quoted show line, by design.
7. **Voice.** Ava (edge-tts) reads "Signed & Bound" as "Signed and Bound", and the system message "Va…" as written. Listen for any odd stress on show names.
8. **Captions** are burnt in, bottom centre. They're timed to Whisper, with words from the fact-checked script.
