# Whisper Starter

Local speech-to-text transcription and subtitle/caption generation powered by [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and FFmpeg — great for generating `.srt`/`.vtt` captions and word/segment transcripts for AI animation, CGI, VFX, and HyperFrames videos.

## Quick Start

```bash
cd whisper-starter
chmod +x whisper-helper.sh

# Download the tiny English ggml model (~75 MB)
./whisper-helper.sh download-model tiny.en

# Transcribe any audio or video file to .txt, .srt, .vtt, and .json
./whisper-helper.sh transcribe input.mp4 out/transcript tiny.en en

# Export SRT subtitles only
./whisper-helper.sh srt input.mp4 out/captions.srt tiny.en en

# Export WebVTT captions only
./whisper-helper.sh vtt input.mp4 out/captions.vtt tiny.en en
```

## Model Choices

| Model | Size | Notes |
| --- | --- | --- |
| `tiny.en` / `tiny` | ~75 MB | Fastest CPU smoke tests & drafts |
| `base.en` / `base` | ~142 MB | Good speed/accuracy balance |
| `small.en` / `small` | ~466 MB | Higher accuracy for production captions |
| `medium.en` / `medium` | ~1.5 GB | Strong accuracy on CPU with more time |
| `large-v3` | ~2.9 GB | Highest accuracy, multilingual |

## Related Workflows

- **Burn subtitles into video (FFmpeg):**
  ```bash
  ffmpeg -i input.mp4 -vf "subtitles=out/captions.srt" -c:a copy output_subtitled.mp4
  ```
- **HyperFrames built-in transcription:**
  ```bash
  hyperframes transcribe input.mp4 --model small.en --to srt
  ```
- **Python alternative (OpenAI Whisper):**
  ```bash
  pip install openai-whisper
  whisper input.mp4 --model small --output_format srt
  ```

## Files

- `whisper-helper.sh` — Executable wrapper around `whisper-cli` and `ffmpeg` (`set -euo pipefail`)
- `README.md` — Usage guide, model table, and HyperFrames/FFmpeg caption workflows
