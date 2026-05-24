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


def _format_srt_timestamp(seconds: float) -> str:
    """Format seconds as HH:MM:SS,mmm for SRT."""
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(segments: list[tuple[float, float, str]], srt_path: Path) -> None:
    """Write segments as SRT subtitle file."""
    lines: list[str] = []
    for idx, (start, end, text) in enumerate(segments, start=1):
        lines.append(str(idx))
        lines.append(f"{_format_srt_timestamp(start)} --> {_format_srt_timestamp(end)}")
        lines.append(text)
        lines.append("")
    srt_path.write_text("\n".join(lines), encoding="utf-8")
