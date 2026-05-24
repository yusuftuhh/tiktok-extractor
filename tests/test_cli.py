"""Tests for the CLI entry point."""
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest


def test_cli_main_calls_pipeline_with_defaults(tmp_path: Path):
    import extract as cli

    with patch("extract.run_pipeline") as run:
        run.return_value = tmp_path / "summary.md"
        exit_code = cli.main(["https://vm.tiktok.com/abc/"])

    assert exit_code == 0
    args, kwargs = run.call_args
    assert args[0] == "https://vm.tiktok.com/abc/"
    assert args[1] == Path("output")
    assert kwargs == {"with_frames": False}


def test_cli_main_with_frames_and_custom_out(tmp_path: Path):
    import extract as cli

    with patch("extract.run_pipeline") as run:
        run.return_value = tmp_path / "summary.md"
        exit_code = cli.main(
            ["https://vm.tiktok.com/abc/", "--frames", "--out", str(tmp_path)]
        )

    assert exit_code == 0
    args, kwargs = run.call_args
    assert args[1] == tmp_path
    assert kwargs == {"with_frames": True}


def test_cli_main_handles_download_error(tmp_path: Path, capsys):
    import extract as cli
    from tiktok_extractor.downloader import DownloadError

    with patch("extract.run_pipeline", side_effect=DownloadError("Video privat")):
        exit_code = cli.main(["https://vm.tiktok.com/abc/"])

    assert exit_code == 2
    err = capsys.readouterr().err
    assert "Video privat" in err
