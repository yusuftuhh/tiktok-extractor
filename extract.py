"""CLI entry point: python extract.py <url> [--frames] [--out PATH]."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tiktok_extractor.downloader import DownloadError
from tiktok_extractor.pipeline import run_pipeline
from tiktok_extractor.preflight import MissingDependencyError


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extrahiere Metadaten, Transkript und optional Frames/OCR aus einem TikTok-Video."
    )
    parser.add_argument("url", help="TikTok-Link (auch vm.tiktok.com Kurzlinks)")
    parser.add_argument(
        "--frames",
        action="store_true",
        help="Keyframes + OCR extrahieren (sonst nur Audio/Transkript)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("output"),
        help="Output-Verzeichnis (Default: ./output)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    try:
        summary_path = run_pipeline(args.url, args.out, with_frames=args.frames)
    except MissingDependencyError as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 1
    except DownloadError as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 2

    print(f"Fertig: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
