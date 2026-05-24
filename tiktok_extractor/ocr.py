"""Run Tesseract OCR over a list of frames."""
from __future__ import annotations

from pathlib import Path

import pytesseract
from PIL import Image

_OCR_LANG = "deu+eng"


def ocr_frames(frames: list[tuple[Path, float]]) -> list[tuple[float, str]]:
    """Run OCR on each frame; return (timestamp, text) for non-empty results."""
    results: list[tuple[float, str]] = []
    for frame_path, ts in frames:
        image = Image.open(str(frame_path))
        raw = pytesseract.image_to_string(image, lang=_OCR_LANG)
        text = raw.strip()
        if text:
            results.append((ts, text))
    return results


def _format_short_ts(seconds: float) -> str:
    minutes = int(seconds // 60)
    secs = seconds - minutes * 60
    return f"{minutes:02d}:{secs:04.1f}"


def write_ocr_file(items: list[tuple[float, str]], out_path: Path) -> None:
    """Write OCR results as plain text, one entry per line."""
    lines = [f"[{_format_short_ts(ts)}] {text}" for ts, text in items]
    content = "\n".join(lines)
    if content:
        content += "\n"
    out_path.write_text(content, encoding="utf-8")
