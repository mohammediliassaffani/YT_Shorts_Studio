---
trigger: glob
globs: "scripts/*.py, **/*.ps1"
description: "Windows 11 PowerShell, Python 3, FFmpeg, and faster-whisper conventions for local $0 video automation."
---
# 02 - Windows 11 & Local FFmpeg Rules

- Target OS is **Windows 11 (PowerShell / Python 3.10+)** on ASUS VivoBook (i5-8300H, 16 GB RAM, GTX 1650 4 GB VRAM).
- Never output Linux-only bash commands without a Windows PowerShell equivalent.
- All local video exports MUST be normalized to **1080x1920 (9:16)**, **24 fps**, `yuv420p`, H.264 (`crf 18`), AAC stereo `192k` `48kHz` (matches LTX-2.5 native 24 fps and Instagram Reels 23–60 fps).
- Always use `yt_shorts_pipeline.py` (`new-episode`, `estimate`, `stitch`) instead of rewriting ad-hoc FFmpeg commands.
- Keep `GEMINI_API_KEY` strictly in `.env` (gitignored). Never hardcode keys.