# AI Animation, Action & Multi-Format Video Tools Matrix

A complete breakdown of tools for creating **anime**, **action/fighting scenes**, **CGI/VFX**, **AMVs/trailers**, **explainers**, **vertical reels**, **3D previz**, and **remakes** — clearly separated by whether each tool runs locally on CPU, needs a GPU, is a desktop GUI studio, or uses a cloud API.

---

## 1. Local CPU Tools (Installed & Ready in This Stack)

| Tool | Role | Starter / Entry |
| --- | --- | --- |
| **HyperFrames** (`0.10.84`) | Deterministic HTML/CSS/JS/GSAP/Three.js/shader-to-MP4 engine, Studio timeline, captions, transitions, `measure`/`diff` | [`hyperframes-starter/`](hyperframes-starter/) |
| **FFmpeg / FFprobe** (`6.1.1`) | Encoding (`libx264`, `prores_ks`, `libvpx-vp9`, `aac`), trimming, audio muxing, subtitle burn-in, GIF export | [`ffmpeg-starter/`](ffmpeg-starter/) |
| **Whisper (`whisper.cpp` `v1.9.6`)** | Fast offline ASR transcription to `.txt`, `.srt`, `.vtt`, and `.json` | [`whisper-starter/`](whisper-starter/) |
| **Edge TTS** (`7.4.3`) | Online neural voiceovers (English, Japanese, Hindi, etc.) + timed `.srt` subtitles | [`edge-tts-starter/`](edge-tts-starter/) |
| **Blender** (`4.0.2`, Cycles CPU) | Headless 3D fight choreography previz, low-angle camera orbits, Grease Pencil / toon rim shaders, CGI VFX | [`anime-action-toolkit/blender_fight_previz.py`](anime-action-toolkit/blender_fight_previz.py) |
| **OpenCV / NumPy / SciPy / Pillow** | Speed lines, impact frames, hitstop freeze frames, damped camera shake, cel-shading & ink outlines (`cv2 5.1.0`, `numpy 2.5.5`, `pillow 13.0.0`) | [`anime-action-toolkit/anime_fx.py`](anime-action-toolkit/anime_fx.py) |
| **librosa + soundfile** | BPM, beat tracking, and audio onset detection for beat-synced AMVs and fight cuts (`librosa 1.0.1`) | [`anime-action-toolkit/anime_fx.py`](anime-action-toolkit/anime_fx.py) (`beat-map`) |
| **PySceneDetect** | Automatic shot/cut boundary export to JSON for editing & reference breakdowns (`0.7.4`) | [`anime-action-toolkit/scene_detect.py`](anime-action-toolkit/scene_detect.py) |
| **ImageMagick** (`6.9.12-98`) | Batch frame conversion, manga ink thresholds, halftone effects, contact/sprite sheets | [`anime-action-toolkit/README.md`](anime-action-toolkit/README.md) |
| **yt-dlp** (`2026.12.12`) | Fetch authorized reference clips for study, editing, and `reverse-any-video` | [`anime-action-toolkit/README.md`](anime-action-toolkit/README.md) |

---

## 2. HyperFrames Agent Skills (Every Video Type)

Install/refresh any skill with `npx hyperframes skills update <name>` (core 6 install together via `npx hyperframes skills update`).

| Skill | Video Types & Use Case | Status |
| --- | --- | --- |
| `hyperframes` | Launch films, trailers, AMVs, explainers, 3D, vertical clips, kinetic type, captions, overlays | Core (installed) |
| `hyperframes-cli` | Scaffold, `check`, `snapshot`, `timeline`, `preview`, `render`, `share`, recovery | Core (installed) |
| `hyperframes-registry` | ~450 ready-made blocks/components (transitions, titles, overlays, charts, maps, 3D, camera moves) | Core (installed) |
| `media-use` | Music, SFX, images, logos, voiceover, cutouts, color grades & treatments | Core (installed) |
| `reverse-any-video` | Remake any reference video frame-by-frame (vendored in [`skills/reverse-any-video/`](skills/reverse-any-video/)) | Core (installed + vendored) |
| `style-sampling` | Episodes in proven styles (Collage, Finance, Animated Science, 3D Brand, 3D True Crime) | Core (installed) |
| `remotion-to-hyperframes` | Convert Remotion, Motion Canvas, Lottie, Three.js, canvas, or external renders | On-demand (installed) |
| `slideshow` | Interactive pitch decks and slide presentations | On-demand (installed) |
| `figma` | Import Figma designs, brand tokens, components, and storyboards | On-demand (installed) |
| `agent-wrapped` | Personal recap/Wrapped film from coding-agent history | On-demand (optional) |

---

## 3. AI Anime & Action Character Generation (GPU or Cloud API Required)

These tools generate **brand-new anime characters, fight choreography, motion, and 4K/60fps upscaled frames** from text/keyframes/pose guides — they are *not* runnable on a CPU-only VM without a GPU or external API credentials.

| Tool | Best For | Link |
| --- | --- | --- |
| **ComfyUI** | Node-based local GPU pipeline for anime keyframes (SDXL/Flux/Illustrious), ControlNet (OpenPose/LineArt/Depth fight poses), IP-Adapter (character consistency), AnimateDiff, Wan, LTX-Video | [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) |
| **Wan 2.1 / Wan 2.2** | Open-weights image-to-video & text-to-video motion generation (GPU) | [Wan-Video](https://github.com/Wan-Video) |
| **LTX-Video** | Fast open-weights video generation with keyframe control (GPU) | [Lightricks/LTX-Video](https://github.com/Lightricks/LTX-Video) |
| **Kling AI** | Cloud image-to-video, motion control, and omni-reference anime shots (account/credits required) | [klingai.com](https://klingai.com/) |
| **Google Gemini Omni / Veo** | Cloud text/image/video-referenced shots, transitions, and sound regeneration (API key/billing) | [ai.google.dev](https://ai.google.dev/) |
| **RIFE** | AI frame interpolation to boost 12/24fps anime or action shots to smooth 60fps (GPU) | [megvii-research/ECCV2022-RIFE](https://github.com/megvii-research/ECCV2022-RIFE) |
| **Real-ESRGAN** (`realesr-animevideov3`) | Anime-tuned super-resolution upscaling to 2K/4K (GPU) | [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) |
| **Kokoro ONNX** | Optional offline neural TTS voice fallback (`pip install kokoro-onnx soundfile`) | [thewh1teagle/kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) |

---

## 4. Desktop GUI Studios (2D Anime, Rigging, VFX & Sound)

| Tool | Best For | License |
| --- | --- | --- |
| **OpenToonz / Tahoma2D** | Traditional 2D cel anime, X-sheet timing, effects, ink-and-paint | BSD-3-Clause |
| **Krita** | Anime illustration, storyboards, rough frame-by-frame animation | GPLv3 |
| **Blender (GUI)** | 2D **Grease Pencil** anime, 3D modeling/rigging, action cameras, Geometry Nodes, VFX | GPLv3 |
| **Live2D Cubism** | 2D anime character rigging & expressive dialogue cutscenes | Proprietary (Free tier) |
| **DaVinci Resolve** | Editing, Fusion node VFX, color grading, Fairlight audio mixing | Proprietary (Free tier) |
| **Natron** | Open-source node-based VFX compositing (Nuke-style) | GPLv2 |
| **Audacity / Reaper** | Action SFX layering (sword clashes, whooshes, punches, sub-bass drops) | GPL / Commercial eval |

---

## 5. Recommended Recipe by Video Type

| Video Type | Core Stack |
| --- | --- |
| **Anime Fight Scene / AMV** | Reference clips (`yt-dlp`) + `scene_detect.py` + `anime_fx.py` (`beat-map`, `action-cut`, `impact-frame`, `speed-lines`) + `hyperframes` + `ffmpeg-helper.sh` (plus Kling/ComfyUI/Wan for newly generated fight shots) |
| **Original 3D/2D Anime Short** | `blender_fight_previz.py` / OpenToonz / Krita keyframes → AI I2V (ComfyUI/Kling/Veo) → RIFE + Real-ESRGAN → `edge-tts` → `hyperframes` + `ffmpeg` |
| **Narrated Explainer / Story** | `edge-tts-helper.sh` + `whisper-helper.sh` + `style-sampling` / `hyperframes` + `ffmpeg-helper.sh` |
| **Reference Remake / Shot Study** | `reverse-any-video` + `hyperframes measure`/`diff` + `scene_detect.py` + `whisper-helper.sh` |
| **Vertical Reel / TikTok / Shorts** | `hyperframes init --resolution portrait` + `edge-tts` + `whisper` SRT captions + `anime_fx.py` |
| **Launch Film / Kinetic Type** | `hyperframes` + `hyperframes-registry` + `remotion-to-hyperframes` + `figma` |
| **Interactive Pitch Deck** | `hyperframes` + `slideshow` skill |
