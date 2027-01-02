# Reverse Any Video Starter

Workflow guide for rebuilding any reference video (motion graphics, live action, talking head, or anime/animated film) as an editable **HyperFrames** project checked frame by frame against the original — using the vendored [`skills/reverse-any-video/`](../skills/reverse-any-video/SKILL.md) skill.

> **Note:** `hyperframes reverse start` is a **HyperFrames Pro** feature on HeyGen (it checks account entitlement when signed in and blocks Free accounts). The local `hyperframes measure` analysis commands (`probe`, `cuts`, `events`, `frames`, `extract`, `curve`, `ink`, `look`, etc.), FFmpeg, Whisper, and Edge TTS all work locally.

## Install / Refresh the Skill

If you're using this repository in a fresh coding-agent session:

```bash
# Install or refresh from the matching HyperFrames release tag
npx hyperframes skills update reverse-any-video

# Or via skills CLI
npx skills add heygen-com/hyperframes --skill reverse-any-video
```

## Core Workflow

1. **Open the reverse run and probe the source video:**
   ```bash
   hyperframes reverse start ref.mp4 --dir my-rebuild
   ```
2. **Analyze exact timing, cuts, and frames (no guesswork):**
   ```bash
   hyperframes measure probe ref.mp4
   hyperframes measure cuts ref.mp4
   hyperframes measure events ref.mp4 --map
   hyperframes measure frames ref.mp4 --range 0,30
   ```
3. **Inspect consecutive frames around cuts/transitions & extract clean crops/plates:**
   ```bash
   hyperframes measure extract ref.mp4 --at 1.5 --out my-rebuild/assets/plate.png
   ```
4. **Rebuild layers inside HyperFrames:**
   - **Code layers:** text, titles, captions, UI, glows, flashes, and camera parallax over clean plates.
   - **Animated / anime shots** (see [`references/animated.md`](../skills/reverse-any-video/references/animated.md)): keep text/VFX/flashes/camera moves editable in code, and regenerate character-acting shots separately from clean plates.
5. **Check & diff against the original:**
   ```bash
   cd my-rebuild
   hyperframes check
   hyperframes diff ../ref.mp4 . --at 0,1,2
   hyperframes render -o out.mp4
   hyperframes diff ../ref.mp4 out.mp4
   ```

## Pairing with the Other Tools in This Repo

- **FFmpeg (`../ffmpeg-starter/ffmpeg-helper.sh`):** inspect metadata, extract frame sequences, trim reference shots, mux custom audio, or export preview GIFs.
- **Whisper (`../whisper-starter/whisper-helper.sh`):** transcribe reference dialogue into `.txt`, `.srt`, `.vtt`, and `.json` for accurate caption timing.
- **Edge TTS (`../edge-tts-starter/edge-tts-helper.sh`):** generate replacement narration/voiceovers (`.mp3` + `.srt`) when remixing a reference video.

## Files

- `README.md` — Workflow guide and CLI reference
- [`../skills/reverse-any-video/`](../skills/reverse-any-video/) — Vendored `SKILL.md` and `references/{animated,match,people,start}.md` (Apache 2.0)
