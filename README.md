# AI-Animation-CGI-VFX-

A collection of tools, workflows, and starter projects for AI animation, CGI, and VFX.

## Tools

### HyperFrames

- **Repository:** [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (Apache 2.0)
- **Version:** `0.10.84`
- **Docs:** [hyperframes.heygen.com](https://hyperframes.heygen.com/)
- **What it does:** Open-source AI video editor and deterministic HTML-to-MP4 rendering framework by HeyGen. Write HTML, CSS, JavaScript, and seekable animations (e.g. GSAP, Three.js, Lottie, shaders), preview on a frame-accurate timeline, and render MP4 videos locally or in the cloud.

#### Requirements

- Node.js `22.19+`
- FFmpeg & FFprobe (required for video encoding and media probing)

#### Install CLI & Core Agent Skills

```bash
# Install the CLI globally (or invoke with npx hyperframes)
npm install -g hyperframes

# Check environment readiness
hyperframes doctor

# Install the 6 core agent skills
# (hyperframes, hyperframes-cli, hyperframes-registry, media-use, reverse-any-video, style-sampling)
npx hyperframes skills update
```

### FFmpeg

- **Repository:** [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) (LGPL 2.1+ / GPL 2+)
- **Version verified:** `6.1.1` (Ubuntu `6.1.1-3ubuntu5`)
- **Docs:** [ffmpeg.org/documentation.html](https://ffmpeg.org/documentation.html)
- **What it does:** Cross-platform audio/video processing suite (`ffmpeg` and `ffprobe`) used for encoding, decoding, transcoding, image-sequence assembly, frame extraction, audio muxing, filters, and powering HyperFrames MP4 rendering.

#### Install

```bash
# Ubuntu / Debian
sudo apt-get update && sudo apt-get install -y ffmpeg

# macOS (Homebrew)
brew install ffmpeg

# Windows (winget)
winget install Gyan.FFmpeg

# Verify
ffmpeg -version && ffprobe -version
```

### Whisper (`whisper.cpp`)

- **Repositories:** [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) (`v1.9.6`, MIT) · upstream model: [openai/whisper](https://github.com/openai/whisper) (`v20250625`, MIT)
- **What it does:** Fast, offline C/C++ port of OpenAI's Whisper automatic speech recognition (ASR) model for transcribing narration/dialogue into `.txt`, `.srt`, `.vtt`, and `.json` captions for animation, VFX, and HyperFrames videos. Runs efficiently on CPU without requiring PyTorch.

#### Build from source

```bash
git clone --depth 1 --branch v1.9.6 https://github.com/ggml-org/whisper.cpp.git ~/.local/src/whisper.cpp
cmake -S ~/.local/src/whisper.cpp -B ~/.local/src/whisper.cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build ~/.local/src/whisper.cpp/build -j 4 --target whisper-cli
ln -sf ~/.local/src/whisper.cpp/build/bin/whisper-cli ~/.local/bin/whisper-cli
```

Alternative Python CLI: `pip install openai-whisper`.

### Edge TTS (`edge-tts`)

- **Repository:** [rany2/edge-tts](https://github.com/rany2/edge-tts) (`7.4.3`, LGPLv3; `src/edge_tts/srt.py` MIT)
- **What it does:** Python CLI and library for Microsoft Edge's online neural text-to-speech service. Generates MP3 voiceovers and matching SRT subtitles with no Edge browser or API key required (requires outbound internet access).

#### Install

```bash
pip install edge-tts
edge-tts --version
```

### Blender (`4.0.2`), ImageMagick & Python Anime/Action Stack

- **Local CPU tools:**
  - **Blender** `4.0.2` (Cycles CPU headless 3D fight previz, Grease Pencil, toon rim shaders)
  - **ImageMagick** `6.9.12-98` (batch resizing, ink thresholds, sprite strips)
  - **OpenCV** `5.1.0`, **NumPy** `2.5.5`, **SciPy**, **Pillow** `13.0.0` (speed lines, impact frames, hitstop/shake, cel-shading)
  - **PySceneDetect** `0.7.4` (automatic shot/cut boundary export)
  - **librosa** `1.0.1` + **soundfile** (BPM, beat tracking, and audio onset peaks)
  - **yt-dlp** `2026.12.12` (fetch authorized reference clips)
- **Full tool matrix (including GPU/cloud AI video generators & desktop GUI studios):** see [`TOOLS_MATRIX.md`](TOOLS_MATRIX.md).

```bash
sudo apt-get update && sudo apt-get install -y --no-install-recommends blender imagemagick
pip install numpy pillow scipy opencv-python-headless scenedetect soundfile librosa yt-dlp
```

## Agent Skills

### `reverse-any-video`

- **Source:** [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/reverse-any-video) (`v0.10.84`, Apache 2.0)
- **Vendored at:** [`skills/reverse-any-video/`](skills/reverse-any-video/) (`SKILL.md` + `references/{animated,match,people,start}.md` + `NOTICE.md`)
- **What it does:** Teaches coding agents to rebuild any reference video (motion graphics, talking heads, live action, or anime/animated films) as an editable HyperFrames project, checked frame by frame against the original (`hyperframes reverse start`, `measure`, `diff`). Note: `reverse start` requires HyperFrames Pro on HeyGen; local `measure` commands work offline.

```bash
npx hyperframes skills update reverse-any-video
# Additional skills for other video types:
npx hyperframes skills update remotion-to-hyperframes slideshow figma
```

## Starter Projects

### `hyperframes-starter/`

A scaffolded HyperFrames composition (`1920x1080`, `10s`, GSAP paused timeline) configured with `authoringSkill: "hyperframes"`.

```bash
cd hyperframes-starter

npm run dev     # Launch live browser preview (Studio)
npm run check   # Validate composition contract and lint checks
npm run render  # Render composition to MP4
npm run share   # Share a rendered review link (requires sign-in)
```

Key files:

- `index.html` — Root composition (`1920x1080`, `10s`) declaring editable variables and mounting scenes
- `compositions/intro.html` — Animated title-card sub-composition using a seekable GSAP timeline
- `hyperframes.json` — Project configuration and component registry URL
- `meta.json` — Project metadata
- `package.json` — Convenience npm scripts pinned to `hyperframes@0.10.84`
- `AGENTS.md` / `CLAUDE.md` — Agent authoring reference generated by `hyperframes init`

### `ffmpeg-starter/`

An executable wrapper script and cheat sheet for common AI animation, CGI, and VFX FFmpeg tasks (`probe`, `frames-to-mp4`, `mp4-to-frames`, `mux-audio`, `to-gif`, `test-sample`). See [`ffmpeg-starter/README.md`](ffmpeg-starter/README.md) for usage examples and one-liners.

### `whisper-starter/`

An executable wrapper script and workflow guide for offline speech-to-text transcription and caption export using `whisper.cpp` and FFmpeg (`download-model`, `transcribe`, `srt`, `vtt`). See [`whisper-starter/README.md`](whisper-starter/README.md) for usage and model choices.

### `edge-tts-starter/`

An executable wrapper script and workflow guide for Microsoft Edge online neural text-to-speech voiceovers and SRT subtitles (`voices`, `speak`, `speak-file`, `subtitles`, `subtitles-file`). See [`edge-tts-starter/README.md`](edge-tts-starter/README.md) for usage and FFmpeg/HyperFrames narration workflows.

### `reverse-any-video-starter/`

A workflow guide for reversing reference videos (including animated/anime films) into editable HyperFrames projects using [`skills/reverse-any-video/`](skills/reverse-any-video/), `hyperframes measure`/`diff`, FFmpeg, Whisper, and Edge TTS. See [`reverse-any-video-starter/README.md`](reverse-any-video-starter/README.md).

### `anime-action-toolkit/`

Local scripts for stylized anime VFX, action fight hits, beat-synced AMV pacing, shot detection, and headless Blender 3D duel previz (`anime_fx.py`, `scene_detect.py`, `blender_fight_previz.py`). See [`anime-action-toolkit/README.md`](anime-action-toolkit/README.md) and [`TOOLS_MATRIX.md`](TOOLS_MATRIX.md).