"""Tests for the faster-whisper transcription wrapper."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from tiktok_extractor.transcriber import TranscriptResult, transcribe


def _segment(start: float, end: float, text: str) -> SimpleNamespace:
    return SimpleNamespace(start=start, end=end, text=text)


def test_transcribe_returns_plain_text_and_segments(tmp_path: Path):
    audio = tmp_path / "audio.wav"
    audio.write_bytes(b"fake wav")

    fake_segments = iter([
        _segment(0.0, 3.0, " Hallo Welt"),
        _segment(3.0, 7.0, " Das ist ein Test"),
    ])
    fake_info = SimpleNamespace(language="de", language_probability=0.99, duration=7.0)

    mock_model = MagicMock()
    mock_model.transcribe.return_value = (fake_segments, fake_info)

    with patch(
        "tiktok_extractor.transcriber.WhisperModel", return_value=mock_model
    ) as ctor:
        result = transcribe(audio)

    ctor.assert_called_once_with("base", device="auto", compute_type="auto")
    assert isinstance(result, TranscriptResult)
    assert result.plain_text == "Hallo Welt Das ist ein Test"
    assert result.language == "de"
    assert len(result.segments) == 2
    assert result.segments[0] == (0.0, 3.0, "Hallo Welt")


def test_transcribe_empty_audio_returns_empty_result(tmp_path: Path):
    audio = tmp_path / "audio.wav"
    audio.write_bytes(b"fake wav")

    fake_info = SimpleNamespace(language="en", language_probability=0.0, duration=0.0)
    mock_model = MagicMock()
    mock_model.transcribe.return_value = (iter([]), fake_info)

    with patch("tiktok_extractor.transcriber.WhisperModel", return_value=mock_model):
        result = transcribe(audio)

    assert result.plain_text == ""
    assert result.segments == []
    assert result.language == "en"


from tiktok_extractor.transcriber import write_srt


def test_write_srt_formats_segments_correctly(tmp_path: Path):
    segments = [
        (0.0, 3.0, "Hallo Welt"),
        (3.5, 7.25, "Zweiter Satz"),
    ]
    srt_path = tmp_path / "transcript.srt"

    write_srt(segments, srt_path)

    content = srt_path.read_text(encoding="utf-8")
    assert "1\n00:00:00,000 --> 00:00:03,000\nHallo Welt\n" in content
    assert "2\n00:00:03,500 --> 00:00:07,250\nZweiter Satz\n" in content


def test_write_srt_empty_segments(tmp_path: Path):
    srt_path = tmp_path / "transcript.srt"
    write_srt([], srt_path)
    assert srt_path.read_text() == ""
