---
name: tiktok-extract
description: "Extract metadata, transcript, keyframes and OCR from a TikTok video link and summarize it in a single Markdown file. Use when the user shares a TikTok URL (tiktok.com or vm.tiktok.com) and asks what is in the video, what is said, or to summarize, transcribe, analyze or describe it."
---

# tiktok-extract

Turn a TikTok URL into a `summary.md` you can read and reason about without watching the video.

## When to invoke

Trigger this skill whenever the user pastes a link matching `tiktok.com/*` or `vm.tiktok.com/*` together with any request to:

* Summarize, transcribe, translate or analyze the video
* Describe what is happening or what is being said
* Pull metadata (creator, views, hashtags, music)
* Extract on-screen text or visual content

If the user only shares the link without a question, ask once whether they want a summary or a full extraction.

## How to run

The tool lives at the project root the user cloned, usually `tiktok-extractor/`. Use `python3`, not `python`.

**Basic run (metadata and transcript only, fast):**

```bash
python3 extract.py <url>
```

**Full run (adds keyframes and OCR, slower):**

```bash
python3 extract.py <url> --frames
```

Use `--frames` when the user asks anything about visual content, on-screen text, charts, gestures, products shown, captions burned into the video, or scene-by-scene description. Skip it for transcript-only questions to save time.

Output lands in `output/<video_id>/summary.md`. The tool is idempotent: re-running on the same URL does nothing if that file already exists.

## After extraction

1. Read `output/<video_id>/summary.md` to get metadata, transcript and (optionally) OCR.
2. If `--frames` was used, the markdown contains image references like `![Scene 1 @ 0.5s](frames/scene_001_t000.5s.jpg)`. Read those image files directly when the user asks about visual content. Your vision capabilities cover the rest.
3. Answer the user's actual question. Do not just paste the summary back at them.

## Handling failures

The tool exits non-zero on errors:

* Exit code 1: missing system dependency (ffmpeg, tesseract, yt-dlp). Tell the user the exact `brew install ...` command from stderr.
* Exit code 2: yt-dlp could not download the video. Usually means the clip is private, deleted, or region-locked. Surface the stderr message verbatim.

For silent clips (TikToks with no audio track), the transcript section reads `(kein Audio erkannt)`. Use the OCR and frames in that case if `--frames` was set.

## Do not

* Do not attempt to download the video with `curl`, `wget`, or browser tools. The yt-dlp pipeline handles authentication, format negotiation and the h264 audio fix.
* Do not paraphrase the transcript when the user asks for the literal wording. Quote from `transcript.txt` or the timestamped lines in `summary.md`.
* Do not run the tool with elevated privileges. It only needs write access to its own `output/` directory.
