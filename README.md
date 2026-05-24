# tiktok-extractor

Turn any TikTok link into a single Markdown file that an AI assistant can read in one shot. Metadata, full transcript, scene keyframes, on-screen OCR text. All offline after the initial download.

Built for the workflow where you want to ask a question about a TikTok without watching it. Paste the link, run one command, hand the resulting Markdown file to your AI tool of choice.

## What you get

For every video, the tool produces a folder under `output/<video_id>/`:

```
output/7642361054068051218/
├── summary.md         consolidated report, this is what you feed your AI
├── metadata.json      raw yt-dlp metadata
├── transcript.txt     plain transcript
├── transcript.srt     transcript with timestamps
├── video.mp4          original video
├── audio.wav          16 kHz mono extraction
└── frames/            only when run with --frames
    ├── scene_001_t000.5s.jpg
    ├── scene_002_t003.9s.jpg
    └── ocr.txt        on-screen text per frame
```

The `summary.md` is the only file you usually care about. Everything else is there if you want to dig deeper.

## Setup

You need Python 3.10 or newer.

```bash
brew install ffmpeg tesseract tesseract-lang
git clone https://github.com/yusuftuhh/tiktok-extractor.git
cd tiktok-extractor
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The first run downloads a Whisper model (around 140 MB). After that everything runs offline.

## Usage

```bash
# Metadata and transcript only (fast)
python3 extract.py https://vm.tiktok.com/ZGdHsw1MQ/

# Full extraction including keyframes and OCR
python3 extract.py https://vm.tiktok.com/ZGdHsw1MQ/ --frames

# Custom output directory
python3 extract.py <url> --out ./my-clips
```

Re-running the same URL is idempotent. If `output/<video_id>/summary.md` already exists, the tool prints a skip message and exits without re-downloading. Delete the folder if you want a fresh extraction.

## Use it as a Claude Code skill

If you use Claude Code, drop `skill/SKILL.md` into your skill directory and the agent can call the tool itself when you paste a TikTok link.

```bash
mkdir -p ~/.claude/skills/tiktok-extract
cp -r skill/* ~/.claude/skills/tiktok-extract/
```

After that, prompts like "summarize this TikTok: https://vm.tiktok.com/..." trigger the skill automatically.

## Why h264 instead of h265 on TikTok

TikTok serves both h264 and h265 (bytevc1) variants of most videos. yt-dlp advertises both as having an AAC audio track, but the h265 download is video-only on a lot of accounts. The downloader pins the format selector to `best[vcodec=h264]/bestvideo+bestaudio/best` so you actually get audio. If you ever see `(no audio detected)` in a `summary.md` for a video that clearly has sound, that fallback is what failed.

## What gets ignored

`output/`, transcripts, downloaded videos, virtualenvs, Python caches, common editor folders, and AI assistant files like `CLAUDE.md`, `AGENTS.md`, `.cursor/`, plus any local `notes/`, `prompts/`, `drafts/`, `scratch/` directories. See `.gitignore` for the full list.

## Limitations

* Single URL per run. No batch mode (yet).
* Whisper runs locally with the `base` model. Good enough for most clips, slower and less accurate than `large-v3`.
* Scene detection sometimes produces too many keyframes on rapid-cut content. Tune `ContentDetector` in `tiktok_extractor/frames.py` if you need finer control.
* OCR uses `deu+eng` language packs. Add more via `brew install tesseract-lang` and edit `_OCR_LANG` in `tiktok_extractor/ocr.py` if your clips are in another language.
* Some private or region-locked TikToks cannot be downloaded. yt-dlp surfaces the error and the tool exits with code 2.

## Tests

```bash
pip install -r requirements-dev.txt
python3 -m pytest
```

The test suite is fully mocked. No network calls, no system tool invocations. Runs in about a second.

## Support the project

If this saved you time, a small tip helps keep more tools like this coming:

* Buy Me a Coffee: https://buymeacoffee.com/yusuftuhh
* GitHub Sponsors: https://github.com/sponsors/yusuftuhh

Stars on the repo are free and also appreciated.

## License

MIT. See [LICENSE](LICENSE).
