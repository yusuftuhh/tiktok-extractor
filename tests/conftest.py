"""Shared pytest fixtures."""
import json
from pathlib import Path

import pytest


@pytest.fixture
def tmp_output_dir(tmp_path: Path) -> Path:
    """A temporary output directory for one video."""
    out = tmp_path / "output" / "7234567890123456789"
    out.mkdir(parents=True)
    return out


@pytest.fixture
def sample_metadata() -> dict:
    """A representative yt-dlp metadata dict for a TikTok video."""
    return {
        "id": "7234567890123456789",
        "title": "Sample TikTok",
        "description": "Beispieltext mit #fyp #viral #beispiel",
        "uploader": "username",
        "uploader_id": "username",
        "creator": "Display Name",
        "upload_date": "20251115",
        "duration": 47,
        "view_count": 1234567,
        "like_count": 89123,
        "comment_count": 1234,
        "repost_count": 567,
        "webpage_url": "https://www.tiktok.com/@username/video/7234567890123456789",
        "original_url": "https://vm.tiktok.com/ZGdHsw1MQ/",
        "track": "Song Name",
        "artist": "Artist Name",
    }
