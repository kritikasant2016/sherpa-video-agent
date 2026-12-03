---
name: render-video
description: Stage 2. Render any sample/run folder that has a fact-checked storyboard into a finished 1920x1080 30 fps MP4 with voiceover, music, SFX and burnt-in captions, using HyperFrames motion graphics. Usage - /render-video samples/<slug> [--voice en-US-AvaMultilingualNeural]
---

# /render-video

Turns `<dir>/storyboard.json` into `<dir>/video/<slug>.mp4`.
- **Runs on Windows, macOS and Linux (D53).** First run `python scripts/doctor.py` (`python3` on macOS/Linux; `python` or `py -3` on Windows). It checks the tools and prints **PY**, the Python to use, plus the cache folder. Commands below are written `PY -I scripts/...` with forward slashes, which every shell accepts. In bash, write `"$PY" -I scripts/...`; in PowerShell, `& $PY -I scripts/...`. If doctor shows a plain `python3`/`python` on PATH, just type that. `npx` must be on PATH for HyperFrames, and doctor checks it.
- Decisions D34–D43 explain the choices.

**Before you start:**
- `<dir>/storyboard.json` must pass `scripts/stage1/validate.py all <dir>`.
- One-time setup:
  - `npm install` at the repo root (HyperFrames is pinned in package.json)
  - `npx hyperframes browser ensure`
  - `pip install edge-tts`
- Fonts are in `assets/fonts/`.

## Gates (stop and ask the user)
1. **Voice:** unless `--voice` was given, run an audition (step 1a) and let the user pick.
2. **Music:** a track with its licence note must be in `assets/music/`. If none is there, ask the user to download one (e.g. Pixabay Content License) or to confirm "no music". Never fetch music yourself.
3. **Review:** show the MP4 and the QC report before any commit or push. Ask before committing a video file.

## Steps
1. **Voiceover first.**
   - a. (audition) `PY -I scripts/stage2/tts.py <dir> --audition <v1>,<v2>,<v3> --scenes 1,2,4`
   - b. `PY -I scripts/stage2/tts.py <dir> --voice <voice>`. This writes one MP3 per VO line plus `video/vo/lines.json`.
2. **Measure:** `PY -I scripts/stage2/audio_timing.py <dir>`. This writes `video/timing_actual.json`, `video/vo/voiceover.wav` and `video/timing_changes.md`. If the total is outside 180–240 s, re-run 1b with `--rate` (e.g. `+5%`). Never cut words.
3. **Re-time the storyboard to the real audio:**
   - `PY -I scripts/stage1/retime_storyboard.py <dir> --timing <dir>/video/timing_actual.json --backup <dir>/video/storyboard_planned.json`
   - then `validate.py storyboard <dir>`
   - then `render.py <dir>` to refresh `storyboard.md`.
   - Log the timing summary in `docs/decisions_log.md`.
4. **Visuals:**
   - `PY -I scripts/stage2/build_composition.py <dir>` (scaffold, kit, fonts, and local-time `scenes/sceneNN.json`).
   - Build scene 1 by hand, or copy an existing worked example (`samples/cliffhangers/video/composition/scenes/scene01.html`), as the reference.
   - Then launch `scene-builder` subagents in parallel, about 4 scenes each.
   - When the first item or step card is built, send the other builders its file as the template, so all cards match.
5. **Check:** from `<dir>/video/composition`, run `npx hyperframes lint`, then `npx hyperframes check --json`. Fix every error. Opt out only deliberate overlaps (`data-layout-allow-overlap`), and log what you accept.
6. **Render (silent):** `npx hyperframes render --fps 30 --quality looks --workers 4 --output ../render/silent.mp4`. Run it in the background; it takes tens of minutes.
7. **Audio:** `PY -I scripts/stage2/sfx.py`, then `PY -I scripts/stage2/mix_audio.py <dir>`. That gives −16 LUFS / −1.5 dBTP, with the bed following the storyboard cues.
8. **Captions:** `PY -I scripts/stage2/captions.py <dir>`. Timing comes from Whisper and words from the script.
9. **Assemble:** `PY -I scripts/stage2/assemble.py <dir>`, which writes `video/<slug>.mp4`.
10. **QC:** `PY -I scripts/stage2/qc.py <dir>`.
    - Then **look at every `video/qc/contact_*.jpg` frame** against its storyboard scene, and write `video/qc_report.md`: metrics, a per-scene verdict, issues, and what the reviewer should watch for.
    - Pass marks: duration within 0.1 s, about −16 LUFS, ≤ −1.5 dBTP, caption median offset under 0.15 s.

## Never
- AI-generated video or imagery, avatars or talking heads, real people's likenesses, or show cover art.
- Music or SFX without a clear licence.
- Committing the licensed music file, or video over 50 MB, to git.
