#!/usr/bin/env bash
set -euo pipefail

# Helper script for common AI animation, CGI, and VFX FFmpeg workflows.
# Usage: ./ffmpeg-helper.sh <command> [args...]

usage() {
  cat <<'EOF'
Usage: ./ffmpeg-helper.sh <command> [args...]

Commands:
  probe <input>
      Inspect media metadata (duration, resolution, fps, codecs) with ffprobe.

  frames-to-mp4 <pattern> <fps> <output.mp4>
      Encode an image sequence (e.g. "frames/frame_%04d.png") to H.264 MP4.
      Env vars: CRF (default: 18), PRESET (default: medium).

  mp4-to-frames <input> <output-dir> [fps]
      Extract PNG frames into <output-dir>/frame_%04d.png.
      If [fps] is omitted, keeps the source frame rate.

  mux-audio <video> <audio> <output.mp4>
      Combine a silent video with an audio track (copies video, encodes AAC).

  to-gif <input> <output.gif> [fps=15] [width=720]
      Export a palette-optimized animated GIF using palettegen/paletteuse.

  test-sample <output.mp4> [duration=3] [size=1280x720] [fps=30]
      Generate a synthetic testsrc2 + sine-tone H.264 MP4 for pipeline checks.

  help
      Show this message.
EOF
}

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Error: '$1' is not installed or not on PATH." >&2
    exit 1
  }
}

cmd="${1:-help}"
shift || true

case "$cmd" in
  probe)
    require_cmd ffprobe
    [[ $# -ge 1 ]] || { usage >&2; exit 1; }
    ffprobe -v error -hide_banner \
      -show_format \
      -show_streams \
      -of default=noprint_wrappers=1 \
      "$1"
    ;;

  frames-to-mp4)
    require_cmd ffmpeg
    [[ $# -ge 3 ]] || { usage >&2; exit 1; }
    pattern="$1"
    fps="$2"
    output="$3"
    crf="${CRF:-18}"
    preset="${PRESET:-medium}"
    mkdir -p "$(dirname "$output")"
    ffmpeg -y -hide_banner -loglevel warning \
      -framerate "$fps" \
      -i "$pattern" \
      -c:v libx264 \
      -preset "$preset" \
      -crf "$crf" \
      -pix_fmt yuv420p \
      -movflags +faststart \
      "$output"
    echo "Created $output"
    ;;

  mp4-to-frames)
    require_cmd ffmpeg
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    input="$1"
    outdir="$2"
    fps="${3:-}"
    mkdir -p "$outdir"
    if [[ -n "$fps" ]]; then
      ffmpeg -y -hide_banner -loglevel warning \
        -i "$input" \
        -vf "fps=${fps}" \
        "${outdir%/}/frame_%04d.png"
    else
      ffmpeg -y -hide_banner -loglevel warning \
        -i "$input" \
        "${outdir%/}/frame_%04d.png"
    fi
    echo "Extracted frames to ${outdir%/}/"
    ;;

  mux-audio)
    require_cmd ffmpeg
    [[ $# -ge 3 ]] || { usage >&2; exit 1; }
    video="$1"
    audio="$2"
    output="$3"
    mkdir -p "$(dirname "$output")"
    ffmpeg -y -hide_banner -loglevel warning \
      -i "$video" \
      -i "$audio" \
      -c:v copy \
      -c:a aac \
      -b:a 192k \
      -shortest \
      -movflags +faststart \
      "$output"
    echo "Created $output"
    ;;

  to-gif)
    require_cmd ffmpeg
    [[ $# -ge 2 ]] || { usage >&2; exit 1; }
    input="$1"
    output="$2"
    fps="${3:-15}"
    width="${4:-720}"
    mkdir -p "$(dirname "$output")"
    filter="fps=${fps},scale=${width}:-1:flags=lanczos,split[s0][s1];[s0]palettegen=stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5"
    ffmpeg -y -hide_banner -loglevel warning \
      -i "$input" \
      -vf "$filter" \
      -loop 0 \
      "$output"
    echo "Created $output"
    ;;

  test-sample)
    require_cmd ffmpeg
    [[ $# -ge 1 ]] || { usage >&2; exit 1; }
    output="$1"
    duration="${2:-3}"
    size="${3:-1280x720}"
    fps="${4:-30}"
    mkdir -p "$(dirname "$output")"
    ffmpeg -y -hide_banner -loglevel warning \
      -f lavfi -i "testsrc2=size=${size}:rate=${fps}:duration=${duration}" \
      -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=${duration}" \
      -c:v libx264 \
      -pix_fmt yuv420p \
      -c:a aac \
      -b:a 128k \
      -shortest \
      -movflags +faststart \
      "$output"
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
