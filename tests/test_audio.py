"""Tests for ffmpeg-based audio extraction."""
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from tiktok_extractor.audio import AudioExtractionError, extract_audio


def test_extract_audio_builds_correct_ffmpeg_command(tmp_path: Path):
    """extract_audio invokes ffmpeg with expected args and returns the wav path."""
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")
    expected_audio = tmp_path / "audio.wav"

    completed = MagicMock(returncode=0, stderr="")
    with patch("subprocess.run", return_value=completed) as run:
        result = extract_audio(video)

    assert result == expected_audio
    args = run.call_args.args[0]
    assert args[0] == "ffmpeg"
    assert "-i" in args and str(video) in args
    assert "-ar" in args and "16000" in args
    assert "-ac" in args and "1" in args
    assert str(expected_audio) in args


def test_extract_audio_raises_on_ffmpeg_failure(tmp_path: Path):
    """Non-zero ffmpeg exit -> AudioExtractionError."""
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")

    completed = MagicMock(returncode=1, stderr="ffmpeg blew up")
    with patch("subprocess.run", return_value=completed):
        with pytest.raises(AudioExtractionError, match="blew up"):
            extract_audio(video)


def test_extract_audio_returns_none_for_video_without_audio(tmp_path: Path):
    """Video without audio stream -> returns None (silent clip handling)."""
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")

    completed = MagicMock(
        returncode=1,
        stderr="[out#0/wav @ 0x000] Output file does not contain any stream\nError opening output file audio.wav.",
    )
    with patch("subprocess.run", return_value=completed):
        result = extract_audio(video)

    assert result is None
