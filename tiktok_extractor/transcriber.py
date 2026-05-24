"""Transcribe audio using faster-whisper (offline, base model)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from faster_whisper import WhisperModel

_MODEL_NAME = "base"


@dataclass
class TranscriptResult:
    plain_text: str
    segments: list[tuple[float, float, str]] = field(default_factory=list)
    language: str = ""


def transcribe(audio_path: Path) -> TranscriptResult:
    """Run faster-whisper on the audio file.

    Returns plain text, list of (start, end, text) segments, and detected language.
    """
    model = WhisperModel(_MODEL_NAME, device="auto", compute_type="auto")
    segments_iter, info = model.transcribe(str(audio_path))

    segments: list[tuple[float, float, str]] = []
    for seg in segments_iter:
        text = seg.text.strip()
        segments.append((float(seg.start), float(seg.end), text))

    plain_text = " ".join(text for _, _, text in segments).strip()

    return TranscriptResult(
        plain_text=plain_text,
        segments=segments,
        language=info.language,
    )
