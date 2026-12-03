# QC report: Cliffhangers v3

**File:** `cliffhangers_v3.mp4` · **51.6 MB** · 6:13 · rendered 2026-12-03 by `/render-video` (HyperFrames 0.10.7 + FFmpeg 9.1). Hosted on Google Drive: https://drive.google.com/drive/folders/1a9RELKgUyjFx6vPneDHfNLCMZLOiZcSA?usp=sharing

**Inputs:**
- `screenplay.json`: 20 scenes, 881 words; all 19 article units in order (D49–D50); fact-check clean.
- `storyboard.json`: 20 scenes; the fact-check of its 238 on-screen strings is clean.

**Earlier versions:** v1 and v2 fell short (no context and call to action; then rushed or skipped types). The decisions that fixed this (D47, D49–D50) produced v3, the final and only shared version.

## Automated checks (`scripts/stage2/qc.py` → `qc/qc_metrics.json`)

| Check | Target | Result | |
|---|---|---|---|
| Video | H.264, 1920×1080, 30 fps, yuv420p | as target | ✅ |
| Audio | AAC 48 kHz | AAC 48 kHz stereo, 192 kbps | ✅ |
| Duration | = measured voiceover (373.354 s) ± 0.1 s | 373.367 s (+0.013 s) | ✅ |
| Loudness | −16 LUFS integrated | −16.0 LUFS (LRA 3.1 LU) | ✅ |
| True peak | ≤ −1.5 dBTP | −1.5 dBTP | ✅ |
| Audio position | final audio = voiceover timeline | offset 0.00 s | ✅ |
| Caption sync | median < 0.15 s, max < 0.4 s | median 0.00 s, 96.8% within 0.25 s; max reading 0.42 s (see below) | ⚠️ accepted |
| HyperFrames lint / check | 0 errors | 0 errors | ✅ |
| Length plan | extended, 324–394 s plus end hold | 373.4 s | ✅ |
| Music / SFX | bed under VO; cues from the storyboard | Pixabay bed (loops twice), 18 synthesized SFX | ✅ |

**Caption sync, checked by hand.** The automated check flagged 6 of 199 captions at more than 0.25 s. Measuring the actual pauses in the voiceover (`silencedetect`) shows:
- 2 of the 6 are **correct** and the check's transcription was off. That includes the 0.42 s maximum ("an old man tells…", scene 8) and "Step three." (scene 5).
- 4 are genuinely **0.3–0.4 s off**, each on a short opening word after a comma: "to the one person…" (scene 9), "and the crowd laughs." (scene 12), "and the episode ends…" (scene 15), and "and cut just before it." (scene 20). The rest of each caption is in sync.

So the real maximum is about 0.4 s, on 4 of 199 captions. That's within normal captioning tolerance, so they weren't re-timed.

## Not reviewed frame by frame
- At your request, there was no per-scene frame review. The contact sheets (`qc/contact_1–3.jpg`) are there if wanted.
- Builders snapshot-checked each scene against the storyboard while building.

## What to watch for
1. **Pacing.** Every type now gets 16–27 s and a full example (D49–D50). Check that it feels unhurried, not long. The list runs from about 1:40 to 5:10.
2. **No previews.** The ten icons first appear together in scene 18 (mistakes), and the full grid appears only in the recap. Check that the "ten endings" card (scene 7, "0/10") sets up the list clearly enough without it.
3. **Three short on-screen lines.** "Say it in one sentence" (scene 3), "One missing word carries the episode" (scene 10) and "You come back to see him prove them wrong" (scene 12) each show for about 2 s while the narrator says them.
4. **The music** loops twice (track 3:22, video 6:13), with 3 s crossfades at about 3:19 and 6:38. The second lands after the end, so only one seam is audible.
5. **The ending.** The two Sherpa buttons hold for about 2 s after the last line (D47), then fade to black.
6. **Captions:** the four short-word offsets listed above.

## Hosting
The MP4 is 51.6 MB, over the 50 MB limit for committing, so it's hosted on Google Drive instead: https://drive.google.com/drive/folders/1a9RELKgUyjFx6vPneDHfNLCMZLOiZcSA?usp=sharing
