"""Tests for the yt-dlp downloader wrapper."""
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from tiktok_extractor.downloader import (
    DownloadError,
    download_video,
)


def test_download_video_returns_paths_and_metadata(tmp_path: Path, sample_metadata: dict):
    """Successful yt-dlp call -> returns video path, metadata dict, video_id."""
    target_dir = tmp_path / "7234567890123456789"
    target_dir.mkdir()
    video_file = target_dir / "video.mp4"
    video_file.write_bytes(b"fake mp4 bytes")
    meta_file = target_dir / "metadata.json"
    meta_file.write_text(json.dumps(sample_metadata))

    mock_ydl = MagicMock()
    mock_ydl.__enter__.return_value = mock_ydl
    mock_ydl.extract_info.return_value = sample_metadata

    with patch("tiktok_extractor.downloader.YoutubeDL", return_value=mock_ydl):
        result = download_video("https://vm.tiktok.com/abc/", tmp_path)

    assert result.video_path == video_file
    assert result.metadata["id"] == "7234567890123456789"
    assert result.video_id == "7234567890123456789"
    assert result.metadata_path == meta_file


def test_download_video_raises_on_ytdlp_error(tmp_path: Path):
    """yt-dlp raises -> downloader wraps as DownloadError."""
    from yt_dlp.utils import DownloadError as YtDlpDownloadError

    mock_ydl = MagicMock()
    mock_ydl.__enter__.return_value = mock_ydl
    mock_ydl.extract_info.side_effect = YtDlpDownloadError("Video is private")

    with patch("tiktok_extractor.downloader.YoutubeDL", return_value=mock_ydl):
        with pytest.raises(DownloadError, match="private"):
            download_video("https://vm.tiktok.com/abc/", tmp_path)
