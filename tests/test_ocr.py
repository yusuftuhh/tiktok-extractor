"""Tests for the Tesseract OCR wrapper."""
from pathlib import Path
from unittest.mock import patch

from tiktok_extractor.ocr import ocr_frames, write_ocr_file


def test_ocr_frames_returns_text_per_frame(tmp_path: Path):
    f1 = tmp_path / "scene_001_t000.5s.jpg"
    f1.write_bytes(b"jpg")
    f2 = tmp_path / "scene_002_t003.2s.jpg"
    f2.write_bytes(b"jpg")

    frames = [(f1, 0.5), (f2, 3.2)]
    fake_texts = iter(["Erster Text", "Zweiter Text"])

    with patch(
        "tiktok_extractor.ocr.pytesseract.image_to_string",
        side_effect=lambda *a, **kw: next(fake_texts),
    ), patch("tiktok_extractor.ocr.Image.open"):
        result = ocr_frames(frames)

    assert result == [(0.5, "Erster Text"), (3.2, "Zweiter Text")]


def test_ocr_frames_skips_empty_text(tmp_path: Path):
    f1 = tmp_path / "scene_001_t000.5s.jpg"
    f1.write_bytes(b"jpg")
    frames = [(f1, 0.5)]

    with patch(
        "tiktok_extractor.ocr.pytesseract.image_to_string", return_value="   \n"
    ), patch("tiktok_extractor.ocr.Image.open"):
        result = ocr_frames(frames)

    assert result == []


def test_write_ocr_file_formats_correctly(tmp_path: Path):
    out = tmp_path / "ocr.txt"
    write_ocr_file([(0.5, "Hallo"), (3.2, "Welt")], out)
    assert out.read_text(encoding="utf-8") == (
        "[00:00.5] Hallo\n[00:03.2] Welt\n"
    )


def test_write_ocr_file_empty(tmp_path: Path):
    out = tmp_path / "ocr.txt"
    write_ocr_file([], out)
    assert out.read_text() == ""
