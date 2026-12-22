---
name: montage-short
description: Assemble numbered clips in an episode's 02_raw_clips/ folder into a 1080x1920 9:16 YouTube Short using local FFmpeg ($0) with optional Whisper auto-captions and background music.
---
# /montage-short

Assemble a finished YouTube Short locally at `$0.00` API cost.

## Steps
1. Identify the target episode from the user's message or `memory-bank/active_context.md`.
2. List `01_EPISODES\<episode>\02_raw_clips\` and confirm clips are numbered in sequence (`01_`, `02_`, `03_`, `04_`).
3. Ask the user if they want:
   - Whisper auto-captions (`--captions`)
   - Background music from `00_SHARED_ASSETS\music\` (`--music`)
4. Run `yt_shorts_pipeline.py stitch` (basic local 24 fps `libx264` stitcher; full Phase 4 mastering — NVENC, two-pass `-14 LUFS`, dual captions, and technical QA audit — will be handled by dedicated mastering/QA steps in upcoming `export_short.py` / `qa_gate.py`):
   ```powershell
   python scripts\yt_shorts_pipeline.py stitch --input-dir "01_EPISODES\<episode>\02_raw_clips" --output "01_EPISODES\<episode>\03_final_export\<episode>_final.mp4" --captions
   ```
5. Update `STUDIO_MAP.md` status for this episode to `EXPORTED` and update `memory-bank/active_context.md`.