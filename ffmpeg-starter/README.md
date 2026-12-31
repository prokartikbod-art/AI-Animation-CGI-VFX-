# FFmpeg Starter

A lightweight helper script and command reference for AI animation, CGI, and VFX video pipelines — including HyperFrames post-processing, image-sequence assembly, frame extraction, audio muxing, and preview GIF export.

## Quick Start

Make sure `ffmpeg` and `ffprobe` are installed and on `PATH`, then run:

```bash
cd ffmpeg-starter
chmod +x ffmpeg-helper.sh

# Show available commands
./ffmpeg-helper.sh help

# Generate a synthetic 3-second test clip (1280x720 @ 30fps with 440Hz tone)
./ffmpeg-helper.sh test-sample out/sample.mp4 3 1280x720 30

# Inspect metadata
./ffmpeg-helper.sh probe out/sample.mp4

# Extract PNG frames at 12fps
./ffmpeg-helper.sh mp4-to-frames out/sample.mp4 out/frames 12

# Re-assemble PNG frames into an H.264 MP4 (override CRF / PRESET via env vars)
CRF=18 ./ffmpeg-helper.sh frames-to-mp4 "out/frames/frame_%04d.png" 12 out/reassembled.mp4

# Combine a silent render with an audio track
./ffmpeg-helper.sh mux-audio silent.mp4 soundtrack.wav out/final.mp4

# Export a palette-optimized preview GIF
./ffmpeg-helper.sh to-gif out/sample.mp4 out/preview.gif 15 640
```

## Extra CGI / VFX One-Liners

### Apple ProRes 422 HQ mezzanine

```bash
ffmpeg -i input.mp4 -c:v prores_ks -profile:v 3 -pix_fmt yuv422p10le -c:a pcm_s16le output.mov
```

### VP9 WebM with alpha channel

```bash
ffmpeg -framerate 30 -i "frames/frame_%04d.png" -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 24 overlay.webm
```

### Trim without re-encoding

```bash
ffmpeg -ss 00:00:02 -to 00:00:08 -i input.mp4 -c copy clip.mp4
```

## Files

- `ffmpeg-helper.sh` — Executable wrapper around `ffmpeg` and `ffprobe` (`set -euo pipefail`)
- `README.md` — Workflow guide and CGI/VFX command cheat sheet
