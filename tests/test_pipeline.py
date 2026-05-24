"""Tests for the orchestration pipeline."""
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from tiktok_extractor.pipeline import run_pipeline
from tiktok_extractor.downloader import DownloadResult
from tiktok_extractor.transcriber import TranscriptResult


@pytest.fixture
def mock_components(tmp_path: Path, sample_metadata: dict):
    video_id = sample_metadata["id"]
    target_dir = tmp_path / video_id
    target_dir.mkdir(parents=True)
    video_path = target_dir / "video.mp4"
    video_path.write_bytes(b"fake")
    audio_path = target_dir / "audio.wav"

    download_result = DownloadResult(
        video_path=video_path,
        metadata=sample_metadata,
        metadata_path=target_dir / "metadata.json",
        video_id=video_id,
    )
    transcript_result = TranscriptResult(
        plain_text="Hallo Welt",
        segments=[(0.0, 2.0, "Hallo Welt")],
        language="de",
    )

    with patch(
        "tiktok_extractor.pipeline.check_dependencies"
    ) as preflight, patch(
        "tiktok_extractor.pipeline.download_video", return_value=download_result
    ) as download, patch(
        "tiktok_extractor.pipeline.resolve_video_id", return_value=video_id
    ) as resolve_id, patch(
        "tiktok_extractor.pipeline.extract_audio", return_value=audio_path
    ) as audio, patch(
        "tiktok_extractor.pipeline.transcribe", return_value=transcript_result
    ) as transcribe, patch(
        "tiktok_extractor.pipeline.write_srt"
    ) as srt, patch(
        "tiktok_extractor.pipeline.extract_keyframes",
        return_value=[(target_dir / "frames" / "scene_001_t000.5s.jpg", 0.5)],
    ) as frames, patch(
        "tiktok_extractor.pipeline.ocr_frames", return_value=[(0.5, "OCR Text")]
    ) as ocr, patch(
        "tiktok_extractor.pipeline.write_ocr_file"
    ) as ocr_write, patch(
        "tiktok_extractor.pipeline.write_summary"
    ) as summary:
        yield {
            "preflight": preflight,
            "download": download,
            "resolve_id": resolve_id,
            "audio": audio,
            "transcribe": transcribe,
            "srt": srt,
            "frames": frames,
            "ocr": ocr,
            "ocr_write": ocr_write,
            "summary": summary,
            "target_dir": target_dir,
        }


def test_pipeline_without_frames_skips_frame_and_ocr_steps(
    mock_components, tmp_path: Path
):
    run_pipeline("https://vm.tiktok.com/abc/", tmp_path, with_frames=False)

    mock_components["preflight"].assert_called_once_with(require_frames=False)
    mock_components["download"].assert_called_once()
    mock_components["audio"].assert_called_once()
    mock_components["transcribe"].assert_called_once()
    mock_components["srt"].assert_called_once()
    mock_components["frames"].assert_not_called()
    mock_components["ocr"].assert_not_called()
    mock_components["ocr_write"].assert_not_called()
    mock_components["summary"].assert_called_once()


def test_pipeline_with_frames_runs_all_steps(mock_components, tmp_path: Path):
    run_pipeline("https://vm.tiktok.com/abc/", tmp_path, with_frames=True)

    mock_components["preflight"].assert_called_once_with(require_frames=True)
    mock_components["frames"].assert_called_once()
    mock_components["ocr"].assert_called_once()
    mock_components["ocr_write"].assert_called_once()


def test_pipeline_skips_when_summary_already_exists(tmp_path: Path, sample_metadata: dict):
    video_id = sample_metadata["id"]
    target_dir = tmp_path / video_id
    target_dir.mkdir(parents=True)
    (target_dir / "summary.md").write_text("already there")

    with patch("tiktok_extractor.pipeline.check_dependencies") as preflight, patch(
        "tiktok_extractor.pipeline.download_video"
    ) as download:
        result = run_pipeline(
            f"https://www.tiktok.com/@user/video/{video_id}",
            tmp_path,
            with_frames=False,
        )

    preflight.assert_called_once()
    download.assert_not_called()
    assert result == target_dir / "summary.md"
