"""Orchestrate the full extraction pipeline for one TikTok URL."""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from tiktok_extractor.audio import extract_audio
from tiktok_extractor.downloader import download_video
from tiktok_extractor.frames import extract_keyframes
from tiktok_extractor.markdown_writer import SummaryInput, write_summary
from tiktok_extractor.ocr import ocr_frames, write_ocr_file
from tiktok_extractor.preflight import check_dependencies
from tiktok_extractor.transcriber import transcribe, write_srt


def _extract_video_id_from_url(url: str) -> str | None:
    """Return the numeric video id if the URL has one inline (long-form TikTok URL)."""
    match = re.search(r"/video/(\d+)", url)
    return match.group(1) if match else None


def run_pipeline(url: str, base_out_dir: Path, *, with_frames: bool) -> Path:
    """Run the full extraction pipeline. Returns the path to summary.md.

    Idempotent: if base_out_dir/<video_id>/summary.md exists, returns it immediately
    (without re-downloading). For shortlinks the id is unknown until download, so the
    idempotency check only short-circuits for long-form URLs.
    """
    check_dependencies(require_frames=with_frames)
    base_out_dir = Path(base_out_dir)

    early_id = _extract_video_id_from_url(url)
    if early_id is not None:
        existing = base_out_dir / early_id / "summary.md"
        if existing.exists():
            print(f"[skip] Bereits extrahiert: {existing}")
            return existing

    download = download_video(url, base_out_dir)
    target_dir = download.video_path.parent

    summary_path = target_dir / "summary.md"
    if summary_path.exists() and early_id is None:
        # Shortlink case: only learned the id after download.
        print(f"[skip] Bereits extrahiert: {summary_path}")
        return summary_path

    audio_path = extract_audio(download.video_path)
    transcript = transcribe(audio_path)

    transcript_path = target_dir / "transcript.txt"
    transcript_path.write_text(transcript.plain_text, encoding="utf-8")
    write_srt(transcript.segments, target_dir / "transcript.srt")

    frames: list[tuple[Path, float]] = []
    ocr_entries: list[tuple[float, str]] = []
    if with_frames:
        frames_dir = target_dir / "frames"
        frames = extract_keyframes(download.video_path, frames_dir)
        ocr_entries = ocr_frames(frames)
        write_ocr_file(ocr_entries, frames_dir / "ocr.txt")

    # Make frame paths relative to summary.md location.
    relative_frames = [
        (frame_path.relative_to(target_dir), ts) for frame_path, ts in frames
    ]

    write_summary(
        SummaryInput(
            metadata=download.metadata,
            original_url=url,
            extracted_at=datetime.now(),
            transcript_plain=transcript.plain_text,
            transcript_segments=transcript.segments,
            transcript_language=transcript.language,
            ocr_entries=ocr_entries,
            frames=relative_frames,
        ),
        summary_path,
    )

    return summary_path
