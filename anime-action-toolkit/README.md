# Anime & Action Toolkit

Local CPU-friendly CLI scripts and workflows for building stylized anime edits, action/fighting-scene effects, beat-synced AMVs, shot breakdowns, and 3D duel previz — designed to combine with **HyperFrames**, **FFmpeg**, **Whisper**, **Edge TTS**, and **`reverse-any-video`**.

## Scripts

### 1. `anime_fx.py` — Anime & Action VFX (`OpenCV`, `NumPy`, `Pillow`, `librosa`)

```bash
# Radial manga speed lines (works on images or videos)
python3 anime_fx.py speed-lines input.png out/speed.png --lines 72 --color "#ffffff"
python3 anime_fx.py speed-lines clip.mp4 out/speed.mp4 --lines 80 --opacity 0.75

# High-contrast anime impact frame (for hit/slash beats)
python3 anime_fx.py impact-frame frame.png out/impact.png --accent "#38bdf8" --speed-lines

# Cel-shaded stylized look with ink outlines (images or videos)
python3 anime_fx.py cel-shade clip.mp4 out/cel.mp4 --levels 6 --edge-block 9 --edge-c 4

# Action hit beat: impact flash + speed lines + hitstop freeze + damped camera shake
python3 anime_fx.py action-cut clip.mp4 out/action.mp4 \
  --hit-sec 0.5 --impact-frames 1 --hitstop-frames 3 --shake-frames 8 --shake-px 18

# Extract BPM, beats, and onset peaks JSON for beat-synced AMV/fight editing
python3 anime_fx.py beat-map track.mp3 out/beats.json
```

### 2. `scene_detect.py` — Reference Shot Boundary Export (`PySceneDetect`)

```bash
python3 scene_detect.py reference.mp4 out/cuts.json --threshold 27.0
```

Outputs `fps`, `total_frames`, and per-shot `start_frame`, `end_frame`, `start_sec`, `end_sec`, and `duration_sec`.

### 3. `blender_fight_previz.py` — Headless 3D Anime Duel Previz (`Blender Cycles CPU`)

```bash
# Render a single keyframe
blender --background --python blender_fight_previz.py -- \
  --out out/duel.png --res 960x540 --samples 16 --frames 1

# Render a short orbiting duel animation sequence (PNG frames)
blender --background --python blender_fight_previz.py -- \
  --out out/duel.png --res 640x360 --samples 8 --frames 24 --fps 24

# Assemble rendered PNG frames with ffmpeg-helper.sh
../ffmpeg-starter/ffmpeg-helper.sh frames-to-mp4 "out/duel_%04d.png" 24 out/duel_previz.mp4
```

Uses constant-ramp toon rim shaders and emissive blades/clash sparks with Cycles CPU, so it runs cleanly in headless Linux environments without a GPU.

## Extra Utilities

### `yt-dlp` — Fetch Authorized Reference Clips

Only download media you have permission to use:

```bash
yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]" -o "ref/%(title)s.%(ext)s" "<url>"
```

### ImageMagick — Quick Compositing & Sprites

```bash
# High-contrast manga ink threshold + resize
convert frame.png -resize 1920x1080 -colorspace Gray -threshold 55% ink.png

# Horizontal sprite strip from extracted frames
convert frame_0001.png frame_0002.png frame_0003.png +append strip.png
```

## Full Anime / Action Fighting-Scene Pipeline

1. **Gather references & block shots:** `yt-dlp` (authorized clips) + `scene_detect.py` or `hyperframes measure cuts`.
2. **Previz camera & blocking:** `blender_fight_previz.py` → assemble with `ffmpeg-helper.sh frames-to-mp4`.
3. **Stylize & sell impacts:** `anime_fx.py` (`cel-shade`, `speed-lines`, `impact-frame`, `action-cut`).
4. **Sync cuts to music:** `anime_fx.py beat-map` → drive cut points, flashes, and title pops.
5. **Voiceover & captions:** `edge-tts-helper.sh` (narration + `.srt`) and `whisper-helper.sh` (reference transcription).
6. **Composite, grade & render:** `hyperframes` (timeline, kinetic typography, SFX/music, transitions) → `ffmpeg-helper.sh` (final H.264/ProRes/GIF delivery).

> For GPU/cloud AI video generators that synthesize **brand-new character-acting shots** (ComfyUI + Wan/AnimateDiff/ControlNet, Kling AI, Gemini Omni/Veo, RIFE/Real-ESRGAN) and desktop GUI tools (OpenToonz, Krita, DaVinci Resolve), see [`../TOOLS_MATRIX.md`](../TOOLS_MATRIX.md).
