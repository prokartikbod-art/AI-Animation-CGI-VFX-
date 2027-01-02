#!/usr/bin/env python3
"""Detect shot cuts in a reference video using PySceneDetect and write cuts JSON."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
from scenedetect import ContentDetector, detect


def main() -> None:
    parser = argparse.ArgumentParser(description="Export shot cuts JSON from a video using PySceneDetect")
    parser.add_argument("video", help="Input video file")
    parser.add_argument("output", help="Output JSON path")
    parser.add_argument("--threshold", type=float, default=27.0, help="ContentDetector threshold (default: 27.0)")
    args = parser.parse_args()

    video_path = Path(args.video)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {video_path}")
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()

    scene_list = detect(str(video_path), ContentDetector(threshold=args.threshold))
    shots = []
    if scene_list:
        for i, (start, end) in enumerate(scene_list):
            s_sec = round(float(start.get_seconds()), 4)
            e_sec = round(float(end.get_seconds()), 4)
            shots.append(
                {
                    "index": i,
                    "start_frame": int(start.get_frames()),
                    "end_frame": int(end.get_frames()),
                    "start_sec": s_sec,
                    "end_sec": e_sec,
                    "duration_sec": round(e_sec - s_sec, 4),
                }
            )
    else:
        dur = round(total_frames / fps, 4) if fps > 0 else 0.0
        shots.append(
            {
                "index": 0,
                "start_frame": 0,
                "end_frame": total_frames,
                "start_sec": 0.0,
                "end_sec": dur,
                "duration_sec": dur,
            }
        )

    payload = {
        "video": str(video_path),
        "fps": round(fps, 4),
        "total_frames": total_frames,
        "threshold": args.threshold,
        "shots": shots,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(shots)} shots)")


if __name__ == "__main__":
    main()
