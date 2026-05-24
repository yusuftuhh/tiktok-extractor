"""Extract audio track from a video using ffmpeg."""
from __future__ import annotations

import subprocess
from pathlib import Path


class AudioExtractionError(RuntimeError):
    """Raised when ffmpeg fails to extract audio for a reason other than no audio."""


def extract_audio(video_path: Path) -> Path | None:
    """Extract 16kHz mono WAV next to the video.

    Returns the wav path on success, or None if the video has no audio stream
    (a real TikTok edge case for silent clips).
    """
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
        stderr = result.stderr or ""
        if "does not contain any stream" in stderr or "Output file #0 does not contain any stream" in stderr:
            return None
        raise AudioExtractionError(
            f"ffmpeg konnte Audio nicht extrahieren: {stderr.strip()}"
        )

    return audio_path
