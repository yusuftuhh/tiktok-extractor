"""Download TikTok videos + metadata via yt-dlp."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError as YtDlpDownloadError


class DownloadError(RuntimeError):
    """Raised when the video cannot be downloaded."""


@dataclass
class DownloadResult:
    video_path: Path
    metadata: dict
    metadata_path: Path
    video_id: str


def resolve_video_id(url: str) -> str:
    """Resolve the canonical video ID via yt-dlp WITHOUT downloading.

    Useful for idempotency checks on shortlinks that don't expose the ID inline.
    Raises DownloadError on failure.
    """
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "skip_download": True,
    }
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except YtDlpDownloadError as exc:
        raise DownloadError(f"yt-dlp konnte das Video nicht auflösen: {exc}") from exc

    return str(info["id"])


def download_video(url: str, base_out_dir: Path) -> DownloadResult:
    """Download a TikTok video into base_out_dir/<video_id>/.

    Returns paths and parsed metadata. Raises DownloadError on failure.
    """
    base_out_dir.mkdir(parents=True, exist_ok=True)

    opts = {
        "outtmpl": str(base_out_dir / "%(id)s" / "video.%(ext)s"),
        # Prefer h264 muxed formats: on TikTok, h265/bytevc1 formats are advertised
        # with acodec=aac but the actual download is video-only. h264 variants
        # reliably ship a muxed audio track.
        "format": "best[vcodec=h264]/bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except YtDlpDownloadError as exc:
        raise DownloadError(f"yt-dlp konnte das Video nicht laden: {exc}") from exc

    video_id = str(info["id"])
    target_dir = base_out_dir / video_id
    video_path = target_dir / "video.mp4"
    metadata_path = target_dir / "metadata.json"

    metadata_path.write_text(json.dumps(info, indent=2, default=str, ensure_ascii=False))

    return DownloadResult(
        video_path=video_path,
        metadata=info,
        metadata_path=metadata_path,
        video_id=video_id,
    )
