# TikTok Extractor

CLI-Tool, das aus einem TikTok-Link Metadaten, Transkript, Frames und OCR extrahiert und in einer Markdown-Datei für Claude Code zusammenfasst.

## Setup

```bash
brew install ffmpeg tesseract tesseract-lang
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Verwendung

```bash
python extract.py https://vm.tiktok.com/ZGdHsw1MQ/
python extract.py <url> --frames
python extract.py <url> --out ./my-output
```

Ergebnis landet in `output/<video_id>/summary.md`.
