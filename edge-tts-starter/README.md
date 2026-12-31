# Edge TTS Starter

Neural text-to-speech voiceovers and timed SRT subtitle generation using [edge-tts](https://github.com/rany2/edge-tts) (Microsoft Edge's online TTS service — no API key required). Useful for narration tracks, rough animatics, and explainer voiceovers paired with HyperFrames and FFmpeg.

> **Note:** `edge-tts` calls Microsoft Edge's online TTS service, so an internet connection is required when listing voices or synthesizing audio.

## Quick Start

```bash
cd edge-tts-starter
chmod +x edge-tts-helper.sh

# List voices (filtered by locale or name)
./edge-tts-helper.sh voices en-US
./edge-tts-helper.sh voices en-IN

# Synthesize inline text to MP3
./edge-tts-helper.sh speak "Welcome to AI Animation, CGI, and VFX." out/intro.mp3

# Synthesize with a custom voice, speed, and pitch
./edge-tts-helper.sh speak "Welcome aboard." out/intro_alt.mp3 en-US-AndrewMultilingualNeural -5% -2Hz

# Synthesize from a script file
./edge-tts-helper.sh speak-file script.txt out/narration.mp3

# Generate MP3 + SRT subtitles together
./edge-tts-helper.sh subtitles "Frame by frame, code becomes cinema." out/vo
```

## Pairing with FFmpeg & HyperFrames

- **Mux narration onto a silent video (FFmpeg):**
  ```bash
  ../ffmpeg-starter/ffmpeg-helper.sh mux-audio silent.mp4 out/vo.mp3 out/with_vo.mp4
  ```
- **Burn generated SRT subtitles onto video (FFmpeg):**
  ```bash
  ffmpeg -i out/with_vo.mp4 -vf "subtitles=out/vo.srt" -c:a copy out/final.mp4
  ```
- **Use inside HyperFrames:** copy `out/vo.mp3` into `hyperframes-starter/assets/` and add an `<audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-volume="1"></audio>` element inside `#root`.

## Files

- `edge-tts-helper.sh` — Executable wrapper around `edge-tts` (`set -euo pipefail`)
- `README.md` — Usage guide and FFmpeg/HyperFrames narration workflows
