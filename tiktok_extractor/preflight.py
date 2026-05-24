"""Preflight checks for system dependencies."""
import shutil


class MissingDependencyError(RuntimeError):
    """Raised when a required system tool is missing."""


_BASE_TOOLS = ("yt-dlp", "ffmpeg")
_FRAME_TOOLS = ("tesseract",)


def check_dependencies(*, require_frames: bool) -> None:
    """Verify all required system tools are on PATH.

    Raises MissingDependencyError with a clear install hint if anything is missing.
    """
    tools = list(_BASE_TOOLS)
    if require_frames:
        tools.extend(_FRAME_TOOLS)

    missing = [t for t in tools if shutil.which(t) is None]
    if missing:
        raise MissingDependencyError(
            f"Fehlende System-Abhängigkeiten: {', '.join(missing)}. "
            f"Installiere mit: brew install ffmpeg tesseract tesseract-lang "
            f"&& pip install yt-dlp"
        )
