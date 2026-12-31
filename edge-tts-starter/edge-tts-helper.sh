#!/usr/bin/env bash
set -euo pipefail

# Helper script for neural text-to-speech voiceovers and SRT subtitles using edge-tts.
# Usage: ./edge-tts-helper.sh <command> [args...]

DEFAULT_VOICE="${EDGE_TTS_VOICE:-en-US-EmmaMultilingualNeural}"
DEFAULT_RATE="${EDGE_TTS_RATE:-+0%}"
DEFAULT_VOLUME="${EDGE_TTS_VOLUME:-+0%}"
DEFAULT_PITCH="${EDGE_TTS_PITCH:-+0Hz}"

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Error: '$1' is not installed or not on PATH." >&2
    exit 1
  }
}

usage() {
  cat <<'EOF'
Usage: ./edge-tts-helper.sh <command> [args...]

Commands:
  voices [filter]
      List available Microsoft Edge neural voices.
      Optional case-insensitive filter (e.g. en-US, en-IN, hi-IN, Neural).

  speak <text> <output.mp3> [voice] [rate] [pitch]
      Synthesize inline text to an MP3 file.

  speak-file <input.txt> <output.mp3> [voice] [rate] [pitch]
      Synthesize speech from a text script file to an MP3 file.

  subtitles <text> <output-prefix> [voice] [rate] [pitch]
      Generate <output-prefix>.mp3 and <output-prefix>.srt from inline text.

  subtitles-file <input.txt> <output-prefix> [voice] [rate] [pitch]
      Generate <output-prefix>.mp3 and <output-prefix>.srt from a text script file.

  help
      Show this message.

Environment variables:
  EDGE_TTS_VOICE   Default voice (default: en-US-EmmaMultilingualNeural)
  EDGE_TTS_RATE    Default speaking rate, e.g. +10% or -10% (default: +0%)
  EDGE_TTS_VOLUME  Default volume, e.g. +0% or -20% (default: +0%)
  EDGE_TTS_PITCH   Default pitch, e.g. +5Hz or -5Hz (default: +0Hz)
EOF
}

cmd="${1:-help}"
shift || true

case "$cmd" in
  voices)
    require_cmd edge-tts
    filter="${1:-}"
    if [[ -n "$filter" ]]; then
      edge-tts --list-voices | { head -n 2; grep -i -- "$filter" || true; }
    else
      edge-tts --list-voices
    fi
    ;;

  speak)
    require_cmd edge-tts
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    text="$1"
    output="$2"
    voice="${3:-$DEFAULT_VOICE}"
    rate="${4:-$DEFAULT_RATE}"
    pitch="${5:-$DEFAULT_PITCH}"
    mkdir -p "$(dirname "$output")"
    edge-tts --no-progress \
      --voice="$voice" \
      --rate="$rate" \
      --volume="$DEFAULT_VOLUME" \
      --pitch="$pitch" \
      --text="$text" \
      --write-media="$output"
    echo "Created $output"
    ;;

  speak-file)
    require_cmd edge-tts
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    input="$1"
    output="$2"
    voice="${3:-$DEFAULT_VOICE}"
    rate="${4:-$DEFAULT_RATE}"
    pitch="${5:-$DEFAULT_PITCH}"
    mkdir -p "$(dirname "$output")"
    edge-tts --no-progress \
      --voice="$voice" \
      --rate="$rate" \
      --volume="$DEFAULT_VOLUME" \
      --pitch="$pitch" \
      --file="$input" \
      --write-media="$output"
    echo "Created $output"
    ;;

  subtitles)
    require_cmd edge-tts
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    text="$1"
    prefix="$2"
    voice="${3:-$DEFAULT_VOICE}"
    rate="${4:-$DEFAULT_RATE}"
    pitch="${5:-$DEFAULT_PITCH}"
    mkdir -p "$(dirname "$prefix")"
    edge-tts --no-progress \
      --voice="$voice" \
      --rate="$rate" \
      --volume="$DEFAULT_VOLUME" \
      --pitch="$pitch" \
      --text="$text" \
      --write-media="${prefix}.mp3" \
      --write-subtitles="${prefix}.srt"
    echo "Wrote ${prefix}.mp3 and ${prefix}.srt"
    ;;

  subtitles-file)
    require_cmd edge-tts
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    input="$1"
    prefix="$2"
    voice="${3:-$DEFAULT_VOICE}"
    rate="${4:-$DEFAULT_RATE}"
    pitch="${5:-$DEFAULT_PITCH}"
    mkdir -p "$(dirname "$prefix")"
    edge-tts --no-progress \
      --voice="$voice" \
      --rate="$rate" \
      --volume="$DEFAULT_VOLUME" \
      --pitch="$pitch" \
      --file="$input" \
      --write-media="${prefix}.mp3" \
      --write-subtitles="${prefix}.srt"
    echo "Wrote ${prefix}.mp3 and ${prefix}.srt"
    ;;

  help|-h|--help)
    usage
    ;;

  *)
    echo "Error: Unknown command '$cmd'" >&2
    usage >&2
    exit 1
    ;;
esac
