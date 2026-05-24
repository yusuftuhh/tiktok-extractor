"""Detect scene changes and extract one keyframe per scene with ffmpeg."""
from __future__ import annotations

import subprocess
from pathlib import Path

from scenedetect import ContentDetector, detect, open_video


class FrameExtractionError(RuntimeError):
    """Raised when frame extraction fails."""


def extract_keyframes(video_path: Path, out_dir: Path) -> list[tuple[Path, float]]:
    """Detect scenes and write one JPEG per scene start.

    Returns a list of (frame_path, timestamp_seconds), in scene order.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    open_video(str(video_path))  # validate readable; raises if not
    scenes = detect(str(video_path), ContentDetector())

    results: list[tuple[Path, float]] = []
    for idx, (start, _end) in enumerate(scenes, start=1):
        ts = float(start.get_seconds())
        frame_path = out_dir / f"scene_{idx:03d}_t{ts:05.1f}s.jpg"
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{ts:.3f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(frame_path),
        ]
        completed = subprocess.run(cmd, capture_output=True, text=True)
        if completed.returncode != 0:
            raise FrameExtractionError(
                f"ffmpeg konnte Frame nicht extrahieren: {completed.stderr.strip()}"
            )
        results.append((frame_path, ts))

    return results
