#!/usr/bin/env bash
set -euo pipefail

# Helper script for local Whisper transcription and caption generation using whisper.cpp + FFmpeg.
# Usage: ./whisper-helper.sh <command> [args...]

MODELS_DIR="${WHISPER_MODELS_DIR:-$HOME/.local/share/whisper-models}"
THREADS="${WHISPER_THREADS:-4}"

resolve_whisper_bin() {
  if [[ -n "${WHISPER_BIN:-}" ]]; then
    echo "$WHISPER_BIN"
    return
  fi
  if command -v whisper-cli >/dev/null 2>&1; then
    command -v whisper-cli
    return
  fi
  if [[ -x "$HOME/.local/bin/whisper-cli" ]]; then
    echo "$HOME/.local/bin/whisper-cli"
    return
  fi
  echo "Error: 'whisper-cli' not found. Build whisper.cpp or set WHISPER_BIN." >&2
  exit 1
}

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Error: '$1' is not installed or not on PATH." >&2
    exit 1
  }
}

usage() {
  cat <<'EOF'
Usage: ./whisper-helper.sh <command> [args...]

Commands:
  download-model [model=tiny.en]
      Download a ggml Whisper model (e.g. tiny.en, base.en, small.en, medium.en, large-v3)
      into $WHISPER_MODELS_DIR (default: ~/.local/share/whisper-models).

  transcribe <input> <output-prefix> [model=tiny.en] [language=en]
      Extract 16 kHz mono WAV via ffmpeg and run whisper-cli, writing:
      <output-prefix>.txt, .srt, .vtt, and .json.

  srt <input> <output.srt> [model=tiny.en] [language=en]
      Generate an SRT subtitle sidecar file.

  vtt <input> <output.vtt> [model=tiny.en] [language=en]
      Generate a WebVTT caption sidecar file.

  help
      Show this message.

Environment variables:
  WHISPER_BIN         Path to whisper-cli binary (auto-detected if omitted)
  WHISPER_MODELS_DIR  Model cache directory (default: ~/.local/share/whisper-models)
  WHISPER_THREADS     CPU threads for inference (default: 4)
EOF
}

extract_wav() {
  local input="$1"
  local wav_out="$2"
  require_cmd ffmpeg
  ffmpeg -y -hide_banner -loglevel warning \
    -i "$input" \
    -vn -ar 16000 -ac 1 -c:a pcm_s16le \
    "$wav_out"
}

resolve_model_path() {
  local model="$1"
  if [[ -f "$model" ]]; then
    echo "$model"
    return
  fi
  local candidate="${MODELS_DIR}/ggml-${model}.bin"
  if [[ -f "$candidate" ]]; then
    echo "$candidate"
    return
  fi
  echo "Error: Model file not found at '$candidate'. Run: ./whisper-helper.sh download-model $model" >&2
  exit 1
}

cmd="${1:-help}"
shift || true

case "$cmd" in
  download-model)
    require_cmd curl
    model="${1:-tiny.en}"
    mkdir -p "$MODELS_DIR"
    dest="${MODELS_DIR}/ggml-${model}.bin"
    url="https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-${model}.bin"
    if [[ -f "$dest" ]]; then
      echo "Model already present: $dest"
    else
      echo "Downloading $url ..."
      curl -fL --progress-bar -o "${dest}.part" "$url"
      mv "${dest}.part" "$dest"
      echo "Saved model to $dest"
    fi
    ;;

  transcribe)
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    input="$1"
    prefix="$2"
    model="${3:-tiny.en}"
    lang="${4:-en}"
    whisper_bin="$(resolve_whisper_bin)"
    model_path="$(resolve_model_path "$model")"
    mkdir -p "$(dirname "$prefix")"
    tmp_wav="$(mktemp --suffix=.wav)"
    trap 'rm -f "$tmp_wav"' EXIT
    extract_wav "$input" "$tmp_wav"
    "$whisper_bin" \
      -m "$model_path" \
      -l "$lang" \
      -t "$THREADS" \
      -f "$tmp_wav" \
      -otxt -osrt -ovtt -oj \
      -of "$prefix"
    echo "Wrote ${prefix}.{txt,srt,vtt,json}"
    ;;

  srt|vtt)
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    input="$1"
    output="$2"
    model="${3:-tiny.en}"
    lang="${4:-en}"
    whisper_bin="$(resolve_whisper_bin)"
    model_path="$(resolve_model_path "$model")"
    mkdir -p "$(dirname "$output")"
    prefix="${output%.*}"
    tmp_wav="$(mktemp --suffix=.wav)"
    trap 'rm -f "$tmp_wav"' EXIT
    extract_wav "$input" "$tmp_wav"
    "$whisper_bin" \
      -m "$model_path" \
      -l "$lang" \
      -t "$THREADS" \
      -f "$tmp_wav" \
      "-o${cmd}" \
      -of "$prefix"
    # If caller specified a filename without the matching extension, normalize it.
    if [[ "${prefix}.${cmd}" != "$output" ]]; then
      mv "${prefix}.${cmd}" "$output"
    fi
    echo "Created $output"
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
