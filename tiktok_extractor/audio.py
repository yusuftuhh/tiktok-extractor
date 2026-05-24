"""Extract audio track from a video using ffmpeg."""
from __future__ import annotations

import subprocess
from pathlib import Path


class AudioExtractionError(RuntimeError):
    """Raised when ffmpeg fails to extract audio."""


def extract_audio(video_path: Path) -> Path:
    """Extract 16kHz mono WAV next to the video. Returns the wav path."""
    audio_path = video_path.parent / "audio.wav"

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-ar",
        "16000",
        "-ac",
        "1",
        "-vn",
        str(audio_path),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise AudioExtractionError(
            f"ffmpeg konnte Audio nicht extrahieren: {result.stderr.strip()}"
        )

    return audio_path
