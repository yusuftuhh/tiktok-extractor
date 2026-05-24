"""Tests for system dependency preflight checks."""
from unittest.mock import patch

import pytest

from tiktok_extractor.preflight import (
    MissingDependencyError,
    check_dependencies,
)


def test_check_dependencies_all_present():
    """All binaries and modules available -> returns without raising."""
    with patch("shutil.which", return_value="/usr/local/bin/tool"), patch(
        "importlib.util.find_spec", return_value=object()
    ):
        check_dependencies(require_frames=True)


def test_check_dependencies_missing_ffmpeg_raises():
    """ffmpeg missing -> raises MissingDependencyError mentioning ffmpeg."""
    def which(name):
        return None if name == "ffmpeg" else "/usr/local/bin/" + name

    with patch("shutil.which", side_effect=which), patch(
        "importlib.util.find_spec", return_value=object()
    ):
        with pytest.raises(MissingDependencyError, match="ffmpeg"):
            check_dependencies(require_frames=False)


def test_check_dependencies_missing_ytdlp_module_raises():
    """yt_dlp Python module missing -> raises MissingDependencyError mentioning yt_dlp."""
    def find_spec(name):
        return None if name == "yt_dlp" else object()

    with patch("shutil.which", return_value="/usr/local/bin/tool"), patch(
        "importlib.util.find_spec", side_effect=find_spec
    ):
        with pytest.raises(MissingDependencyError, match="yt_dlp"):
            check_dependencies(require_frames=False)


def test_check_dependencies_tesseract_only_required_with_frames():
    """tesseract missing is OK when require_frames=False."""
    def which(name):
        return None if name == "tesseract" else "/usr/local/bin/" + name

    with patch("shutil.which", side_effect=which), patch(
        "importlib.util.find_spec", return_value=object()
    ):
        check_dependencies(require_frames=False)  # no raise

        with pytest.raises(MissingDependencyError, match="tesseract"):
            check_dependencies(require_frames=True)
