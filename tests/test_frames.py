"""Tests for scene-based frame extraction."""
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from tiktok_extractor.frames import FrameExtractionError, extract_keyframes


def test_extract_keyframes_calls_ffmpeg_per_scene(tmp_path: Path):
    """Each detected scene produces one ffmpeg call and one frame file."""
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")
    out_dir = tmp_path / "frames"

    # Fake scene list: list of (start, end) FrameTimecode-like objects.
    start1 = MagicMock(get_seconds=lambda: 0.5)
    end1 = MagicMock(get_seconds=lambda: 3.0)
    start2 = MagicMock(get_seconds=lambda: 3.0)
    end2 = MagicMock(get_seconds=lambda: 6.5)
    fake_scenes = [(start1, end1), (start2, end2)]

    completed = MagicMock(returncode=0, stderr="")

    def fake_run(cmd, **kwargs):
        # Touch the output file so the function thinks ffmpeg wrote it.
        Path(cmd[-1]).parent.mkdir(parents=True, exist_ok=True)
        Path(cmd[-1]).write_bytes(b"jpg")
        return completed

    with patch(
        "tiktok_extractor.frames.detect", return_value=fake_scenes
    ), patch("tiktok_extractor.frames.open_video"), patch(
        "subprocess.run", side_effect=fake_run
    ):
        result = extract_keyframes(video, out_dir)

    assert len(result) == 2
    assert result[0][1] == pytest.approx(0.5)
    assert result[1][1] == pytest.approx(3.0)
    assert result[0][0].name == "scene_001_t000.5s.jpg"
    assert result[1][0].name == "scene_002_t003.0s.jpg"
    assert result[0][0].exists()


def test_extract_keyframes_no_scenes_returns_empty_list(tmp_path: Path):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")
    out_dir = tmp_path / "frames"

    with patch("tiktok_extractor.frames.detect", return_value=[]), patch(
        "tiktok_extractor.frames.open_video"
    ):
        result = extract_keyframes(video, out_dir)

    assert result == []


def test_extract_keyframes_ffmpeg_failure_raises(tmp_path: Path):
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake")
    out_dir = tmp_path / "frames"

    start1 = MagicMock(get_seconds=lambda: 0.5)
    end1 = MagicMock(get_seconds=lambda: 3.0)
    fake_scenes = [(start1, end1)]

    failed = MagicMock(returncode=1, stderr="boom")
    with patch("tiktok_extractor.frames.detect", return_value=fake_scenes), patch(
        "tiktok_extractor.frames.open_video"
    ), patch("subprocess.run", return_value=failed):
        with pytest.raises(FrameExtractionError, match="boom"):
            extract_keyframes(video, out_dir)
