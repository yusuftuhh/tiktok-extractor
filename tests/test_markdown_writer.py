"""Tests for summary.md generation."""
from datetime import datetime
from pathlib import Path

from tiktok_extractor.markdown_writer import SummaryInput, write_summary


def test_write_summary_includes_all_sections(tmp_path: Path, sample_metadata: dict):
    out = tmp_path / "summary.md"

    data = SummaryInput(
        metadata=sample_metadata,
        original_url="https://vm.tiktok.com/ZGdHsw1MQ/",
        extracted_at=datetime(2026, 5, 24, 14, 30),
        transcript_plain="Hallo Welt. Dies ist ein Test.",
        transcript_segments=[(0.0, 3.0, "Hallo Welt."), (3.0, 7.0, "Dies ist ein Test.")],
        transcript_language="de",
        ocr_entries=[(2.0, "Eingeblendeter Text")],
        frames=[
            (Path("frames/scene_001_t000.5s.jpg"), 0.5),
            (Path("frames/scene_002_t003.2s.jpg"), 3.2),
        ],
    )
    write_summary(data, out)

    content = out.read_text(encoding="utf-8")
    assert "# TikTok Video Analysis" in content
    assert "https://vm.tiktok.com/ZGdHsw1MQ/" in content
    assert sample_metadata["webpage_url"] in content
    assert "7234567890123456789" in content
    assert "2026-05-24 14:30" in content
    assert "@username" in content
    assert "Display Name" in content
    assert "2025-11-15" in content
    assert "0:47" in content
    assert "1.234.567" in content  # views formatted German style
    assert "Beispieltext mit" in content
    assert "`#fyp`" in content and "`#viral`" in content and "`#beispiel`" in content
    assert "Song Name" in content
    assert "Artist Name" in content
    assert "Hallo Welt. Dies ist ein Test." in content
    assert "**[00:00 - 00:03]** Hallo Welt." in content
    assert "**[00:02]** Eingeblendeter Text" in content
    assert "![Scene 1 @ 0.5s](frames/scene_001_t000.5s.jpg)" in content
    assert "![Scene 2 @ 3.2s](frames/scene_002_t003.2s.jpg)" in content


def test_write_summary_without_frames_or_ocr(tmp_path: Path, sample_metadata: dict):
    out = tmp_path / "summary.md"

    data = SummaryInput(
        metadata=sample_metadata,
        original_url="https://vm.tiktok.com/ZGdHsw1MQ/",
        extracted_at=datetime(2026, 5, 24, 14, 30),
        transcript_plain="Hallo Welt.",
        transcript_segments=[(0.0, 2.0, "Hallo Welt.")],
        transcript_language="de",
        ocr_entries=[],
        frames=[],
    )
    write_summary(data, out)
    content = out.read_text(encoding="utf-8")

    assert "## On-Screen Text" not in content
    assert "## Visuelle Inhalte" not in content
    assert "Hallo Welt." in content


def test_write_summary_empty_transcript(tmp_path: Path, sample_metadata: dict):
    out = tmp_path / "summary.md"

    data = SummaryInput(
        metadata=sample_metadata,
        original_url="https://vm.tiktok.com/ZGdHsw1MQ/",
        extracted_at=datetime(2026, 5, 24, 14, 30),
        transcript_plain="",
        transcript_segments=[],
        transcript_language="en",
        ocr_entries=[],
        frames=[],
    )
    write_summary(data, out)
    content = out.read_text(encoding="utf-8")

    assert "(kein Audio erkannt)" in content
