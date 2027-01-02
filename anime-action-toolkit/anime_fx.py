#!/usr/bin/env python3
"""Anime & action fighting-scene VFX helper CLI.

Subcommands:
  speed-lines   Overlay deterministic radial manga speed lines on an image or video.
  impact-frame  Convert an image into a high-contrast anime impact frame.
  cel-shade     Apply bilateral smoothing, color quantization, and ink outlines.
  action-cut    Add hitstop freeze frames, impact flash + speed lines, and camera shake.
  beat-map      Extract BPM, beat timestamps, and onset peaks JSON from audio/video.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def parse_hex_color_bgr(hex_color: str) -> tuple[int, int, int]:
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color like #38bdf8, got {hex_color!r}")
    r = int(cleaned[0:2], 16)
    g = int(cleaned[2:4], 16)
    b = int(cleaned[4:6], 16)
    return (b, g, r)


def draw_speed_lines(
    frame: np.ndarray,
    num_lines: int = 72,
    inner_ratio: float = 0.28,
    color_bgr: tuple[int, int, int] = (255, 255, 255),
    opacity: float = 0.85,
    seed: int = 42,
    frame_idx: int = 0,
) -> np.ndarray:
    h, w = frame.shape[:2]
    cx, cy = w * 0.5, h * 0.5
    max_r = math.hypot(cx, cy) * 1.15
    rng = np.random.default_rng(seed + frame_idx * 9973)

    overlay = np.zeros_like(frame, dtype=np.uint8)
    mask = np.zeros((h, w), dtype=np.uint8)

    base_angles = np.linspace(0.0, 2.0 * math.pi, num_lines, endpoint=False)
    for angle in base_angles:
        jitter = rng.uniform(-0.02, 0.02)
        a = angle + jitter
        r_start = max_r * rng.uniform(inner_ratio * 0.78, inner_ratio * 1.25)
        half_width = rng.uniform(0.004, 0.018)

        x_in = cx + r_start * math.cos(a)
        y_in = cy + r_start * math.sin(a)
        x_out1 = cx + max_r * math.cos(a - half_width)
        y_out1 = cy + max_r * math.sin(a - half_width)
        x_out2 = cx + max_r * math.cos(a + half_width)
        y_out2 = cy + max_r * math.sin(a + half_width)

        pts = np.array([[x_in, y_in], [x_out1, y_out1], [x_out2, y_out2]], dtype=np.int32)
        cv2.fillConvexPoly(overlay, pts, color_bgr, lineType=cv2.LINE_AA)
        cv2.fillConvexPoly(mask, pts, 255, lineType=cv2.LINE_AA)

    alpha = (mask.astype(np.float32) / 255.0) * float(np.clip(opacity, 0.0, 1.0))
    alpha = alpha[..., None]
    blended = frame.astype(np.float32) * (1.0 - alpha) + overlay.astype(np.float32) * alpha
    return np.clip(blended, 0, 255).astype(np.uint8)


def make_impact_frame(
    frame: np.ndarray,
    threshold: int = 128,
    accent_bgr: tuple[int, int, int] = (248, 189, 56),
    invert: bool = False,
) -> np.ndarray:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    _, bw = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY)

    # Bold ink contours in accent color for anime punch/slash hits.
    edges = cv2.Canny(gray, 80, 180)
    edges = cv2.dilate(edges, np.ones((2, 2), dtype=np.uint8), iterations=1)

    out = cv2.cvtColor(bw, cv2.COLOR_GRAY2BGR)
    out[edges > 0] = accent_bgr
    return out


def apply_cel_shade(
    frame: np.ndarray,
    levels: int = 6,
    edge_block: int = 9,
    edge_c: int = 4,
) -> np.ndarray:
    levels = max(2, int(levels))
    block = int(edge_block)
    if block % 2 == 0:
        block += 1
    block = max(3, block)

    smooth = cv2.bilateralFilter(frame, d=7, sigmaColor=75, sigmaSpace=75)
    step = 255.0 / (levels - 1)
    quantized = np.round(smooth.astype(np.float32) / step) * step
    quantized = np.clip(quantized, 0, 255).astype(np.uint8)

    gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY)
    edges = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY,
        block,
        edge_c,
    )
    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return cv2.bitwise_and(quantized, edges_bgr)


def shift_with_edge_crop(frame: np.ndarray, dx: float, dy: float, zoom: float = 1.06) -> np.ndarray:
    h, w = frame.shape[:2]
    mat = cv2.getRotationMatrix2D((w * 0.5, h * 0.5), 0.0, zoom)
    mat[0, 2] += dx
    mat[1, 2] += dy
    return cv2.warpAffine(frame, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def encode_h264_mp4(raw_video: Path, final_output: Path, crf: int = 18) -> None:
    final_output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(raw_video),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            str(crf),
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(final_output),
        ],
        check=True,
    )


def open_video_writer(path: Path, fps: float, size: tuple[int, int]) -> cv2.VideoWriter:
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(path), fourcc, fps, size)
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open VideoWriter for {path}")
    return writer


def cmd_speed_lines(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    color = parse_hex_color_bgr(args.color)

    if inp.suffix.lower() in IMAGE_EXTS:
        img = cv2.imread(str(inp))
        if img is None:
            raise FileNotFoundError(f"Could not read image: {inp}")
        res = draw_speed_lines(img, args.lines, args.inner, color, args.opacity, args.seed, 0)
        cv2.imwrite(str(out), res)
        print(f"Created {out}")
        return

    cap = cv2.VideoCapture(str(inp))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {inp}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.mp4"
        writer = open_video_writer(raw, fps, (w, h))
        idx = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            writer.write(draw_speed_lines(frame, args.lines, args.inner, color, args.opacity, args.seed, idx))
            idx += 1
        writer.release()
        cap.release()
        encode_h264_mp4(raw, out, args.crf)
    print(f"Created {out} ({idx} frames)")


def cmd_impact_frame(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    img = cv2.imread(str(inp))
    if img is None:
        raise FileNotFoundError(f"Could not read image: {inp}")
    accent = parse_hex_color_bgr(args.accent)
    res = make_impact_frame(img, args.threshold, accent, args.invert)
    if args.speed_lines:
        res = draw_speed_lines(res, 72, 0.25, accent, 0.7, args.seed, 0)
    cv2.imwrite(str(out), res)
    print(f"Created {out}")


def cmd_cel_shade(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    if inp.suffix.lower() in IMAGE_EXTS:
        img = cv2.imread(str(inp))
        if img is None:
            raise FileNotFoundError(f"Could not read image: {inp}")
        res = apply_cel_shade(img, args.levels, args.edge_block, args.edge_c)
        cv2.imwrite(str(out), res)
        print(f"Created {out}")
        return

    cap = cv2.VideoCapture(str(inp))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {inp}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.mp4"
        writer = open_video_writer(raw, fps, (w, h))
        idx = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            writer.write(apply_cel_shade(frame, args.levels, args.edge_block, args.edge_c))
            idx += 1
        writer.release()
        cap.release()
        encode_h264_mp4(raw, out, args.crf)
    print(f"Created {out} ({idx} frames)")


def cmd_action_cut(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out = Path(args.output)
    cap = cv2.VideoCapture(str(inp))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {inp}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    hit_idx = max(0, min(max(0, total - 1), int(round(args.hit_sec * fps))))
    accent = parse_hex_color_bgr(args.accent)
    rng = np.random.default_rng(args.seed)

    written = 0
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.mp4"
        writer = open_video_writer(raw, fps, (w, h))
        idx = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            if idx == hit_idx:
                # 1) Impact flash frame(s) with anime speed lines.
                for i in range(args.impact_frames):
                    impact = make_impact_frame(frame, threshold=120, accent_bgr=accent, invert=(i % 2 == 1))
                    impact = draw_speed_lines(impact, 80, 0.22, accent, 0.85, args.seed, i)
                    writer.write(impact)
                    written += 1
                # 2) Hitstop hold frames with radial lines to sell impact weight.
                for i in range(args.hitstop_frames):
                    hold = draw_speed_lines(frame, 64, 0.30, (255, 255, 255), 0.72, args.seed, 100 + i)
                    writer.write(hold)
                    written += 1
            elif hit_idx < idx <= hit_idx + args.shake_frames:
                # 3) Damped camera shake during recoil/recovery.
                progress = (idx - hit_idx) / max(1, args.shake_frames)
                amp = args.shake_px * (1.0 - progress)
                dx = rng.uniform(-amp, amp)
                dy = rng.uniform(-amp, amp)
                writer.write(shift_with_edge_crop(frame, dx, dy, zoom=1.06))
                written += 1
            else:
                writer.write(frame)
                written += 1
            idx += 1

        writer.release()
        cap.release()
        encode_h264_mp4(raw, out, args.crf)

    print(
        f"Created {out} ({written} frames; hit at frame {hit_idx}, "
        f"+{args.impact_frames} impact, +{args.hitstop_frames} hitstop, {args.shake_frames} shake)"
    )


def cmd_beat_map(args: argparse.Namespace) -> None:
    import librosa

    inp = Path(args.input)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        wav_path = Path(tmp) / "audio.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "warning",
                "-i",
                str(inp),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "22050",
                str(wav_path),
            ],
            check=True,
        )
        y, sr = librosa.load(str(wav_path), sr=22050, mono=True)
        duration = float(len(y) / sr)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        bpm = float(np.atleast_1d(tempo)[0])
        beat_times = [round(float(t), 4) for t in librosa.frames_to_time(beat_frames, sr=sr)]

        onset_frames = librosa.onset.onset_detect(y=y, sr=sr, units="frames")
        onset_raw = librosa.frames_to_time(onset_frames, sr=sr)
        onsets: list[float] = []
        for t in onset_raw:
            ts = round(float(t), 4)
            if not onsets or (ts - onsets[-1]) >= args.min_gap:
                onsets.append(ts)

    payload = {
        "source": str(inp),
        "duration_sec": round(duration, 4),
        "bpm": round(bpm, 2),
        "beats": beat_times,
        "onsets": onsets,
    }
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} (bpm={payload['bpm']}, beats={len(beat_times)}, onsets={len(onsets)})")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Anime & action fighting-scene VFX helper CLI")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("speed-lines", help="Overlay radial manga speed lines on an image or video")
    sp.add_argument("input")
    sp.add_argument("output")
    sp.add_argument("--lines", type=int, default=72)
    sp.add_argument("--inner", type=float, default=0.28)
    sp.add_argument("--color", default="#ffffff")
    sp.add_argument("--opacity", type=float, default=0.85)
    sp.add_argument("--seed", type=int, default=42)
    sp.add_argument("--crf", type=int, default=18)
    sp.set_defaults(func=cmd_speed_lines)

    im = sub.add_parser("impact-frame", help="Convert an image to a high-contrast anime impact frame")
    im.add_argument("input")
    im.add_argument("output")
    im.add_argument("--threshold", type=int, default=128)
    im.add_argument("--accent", default="#38bdf8")
    im.add_argument("--invert", action="store_true")
    im.add_argument("--speed-lines", action="store_true")
    im.add_argument("--seed", type=int, default=42)
    im.set_defaults(func=cmd_impact_frame)

    cs = sub.add_parser("cel-shade", help="Stylize an image or video with cel-shaded colors and ink outlines")
    cs.add_argument("input")
    cs.add_argument("output")
    cs.add_argument("--levels", type=int, default=6)
    cs.add_argument("--edge-block", type=int, default=9)
    cs.add_argument("--edge-c", type=int, default=4)
    cs.add_argument("--crf", type=int, default=18)
    cs.set_defaults(func=cmd_cel_shade)

    ac = sub.add_parser("action-cut", help="Add impact flash, hitstop freeze, and camera shake to a clip")
    ac.add_argument("input")
    ac.add_argument("output")
    ac.add_argument("--hit-sec", type=float, default=0.5)
    ac.add_argument("--impact-frames", type=int, default=1)
    ac.add_argument("--hitstop-frames", type=int, default=3)
    ac.add_argument("--shake-frames", type=int, default=8)
    ac.add_argument("--shake-px", type=float, default=18.0)
    ac.add_argument("--accent", default="#38bdf8")
    ac.add_argument("--seed", type=int, default=42)
    ac.add_argument("--crf", type=int, default=18)
    ac.set_defaults(func=cmd_action_cut)

    bm = sub.add_parser("beat-map", help="Extract BPM, beats, and onset peaks JSON from audio or video")
    bm.add_argument("input")
    bm.add_argument("output")
    bm.add_argument("--min-gap", type=float, default=0.2)
    bm.set_defaults(func=cmd_beat_map)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
