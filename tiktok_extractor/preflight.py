"""Preflight checks for system dependencies."""
import importlib.util
import shutil


class MissingDependencyError(RuntimeError):
    """Raised when a required system tool is missing."""


_BASE_BINARIES = ("ffmpeg",)
_FRAME_BINARIES = ("tesseract",)
_BASE_PYTHON_MODULES = ("yt_dlp",)


def check_dependencies(*, require_frames: bool) -> None:
    """Verify all required system tools and Python modules are available.

    Raises MissingDependencyError with a clear install hint if anything is missing.
    """
    binaries = list(_BASE_BINARIES)
    if require_frames:
        binaries.extend(_FRAME_BINARIES)

    missing_bins = [b for b in binaries if shutil.which(b) is None]
    missing_mods = [
        m for m in _BASE_PYTHON_MODULES if importlib.util.find_spec(m) is None
    ]
    missing = missing_bins + missing_mods
    if missing:
        raise MissingDependencyError(
            f"Fehlende System-Abhängigkeiten: {', '.join(missing)}. "
            f"Installiere mit: brew install ffmpeg tesseract tesseract-lang "
            f"&& pip install yt-dlp"
        )
