"""Render the consolidated summary.md for a single TikTok video."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class SummaryInput:
    metadata: dict
    original_url: str
    extracted_at: datetime
    transcript_plain: str
    transcript_segments: list[tuple[float, float, str]]
    transcript_language: str
    ocr_entries: list[tuple[float, str]] = field(default_factory=list)
    frames: list[tuple[Path, float]] = field(default_factory=list)


def _format_de_number(n: int | None) -> str:
    if n is None:
        return "—"
    return f"{n:,}".replace(",", ".")


def _format_duration(seconds: float | int | None) -> str:
    if not seconds:
        return "—"
    s = int(seconds)
    return f"{s // 60}:{s % 60:02d}"


def _format_upload_date(yyyymmdd: str | None) -> str:
    if not yyyymmdd or len(yyyymmdd) != 8:
        return "—"
    return f"{yyyymmdd[0:4]}-{yyyymmdd[4:6]}-{yyyymmdd[6:8]}"


def _format_clock(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 60:02d}:{s % 60:02d}"


def _extract_hashtags(description: str) -> list[str]:
    return re.findall(r"#\w+", description or "")


def write_summary(data: SummaryInput, out_path: Path) -> None:
    md = data.metadata
    lines: list[str] = []

    lines.append("# TikTok Video Analysis")
    lines.append("")
    lines.append("## Quelle")
    lines.append(f"- **URL:** {md.get('webpage_url', '—')}")
    lines.append(f"- **Original-Link:** {data.original_url}")
    lines.append(f"- **Video-ID:** {md.get('id', '—')}")
    lines.append(
        f"- **Extrahiert am:** {data.extracted_at.strftime('%Y-%m-%d %H:%M')}"
    )
    lines.append("")

    lines.append("## Metadaten")
    lines.append("| Feld | Wert |")
    lines.append("|------|------|")
    uploader = md.get("uploader") or md.get("uploader_id") or "—"
    display = md.get("creator") or md.get("uploader") or ""
    autor = f"@{uploader} ({display})" if display else f"@{uploader}"
    lines.append(f"| Autor | {autor} |")
    lines.append(f"| Upload-Datum | {_format_upload_date(md.get('upload_date'))} |")
    lines.append(f"| Dauer | {_format_duration(md.get('duration'))} |")
    lines.append(f"| Views | {_format_de_number(md.get('view_count'))} |")
    lines.append(f"| Likes | {_format_de_number(md.get('like_count'))} |")
    lines.append(f"| Kommentare | {_format_de_number(md.get('comment_count'))} |")
    lines.append(f"| Shares | {_format_de_number(md.get('repost_count'))} |")
    lines.append("")

    lines.append("## Caption")
    desc = (md.get("description") or "").strip()
    lines.append(f"> {desc}" if desc else "> _(keine Caption)_")
    lines.append("")

    hashtags = _extract_hashtags(md.get("description") or "")
    lines.append("## Hashtags")
    lines.append(" ".join(f"`{h}`" for h in hashtags) if hashtags else "_(keine)_")
    lines.append("")

    lines.append("## Music")
    track = md.get("track") or "—"
    artist = md.get("artist") or "—"
    lines.append(f"- **Titel:** {track}")
    lines.append(f"- **Künstler:** {artist}")
    lines.append("")

    lines.append("## Transkript")
    if data.transcript_plain:
        lines.append(data.transcript_plain)
    else:
        lines.append("(kein Audio erkannt)")
    lines.append("")

    if data.transcript_segments:
        lines.append("### Transkript mit Zeitstempeln")
        for start, end, text in data.transcript_segments:
            lines.append(
                f"- **[{_format_clock(start)} - {_format_clock(end)}]** {text}"
            )
        lines.append("")

    if data.ocr_entries:
        lines.append("## On-Screen Text (OCR)")
        for ts, text in data.ocr_entries:
            lines.append(f"- **[{_format_clock(ts)}]** {text}")
        lines.append("")

    if data.frames:
        lines.append("## Visuelle Inhalte (Frames)")
        for idx, (frame_path, ts) in enumerate(data.frames, start=1):
            lines.append(f"![Scene {idx} @ {ts:.1f}s]({frame_path.as_posix()})")
        lines.append("")
        lines.append(
            "> Hinweis: Frames können von Claude Code direkt eingelesen und beschrieben werden."
        )
        lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")
