---
trigger: model_decision
description: "Master Editing Style Sheet for YouTube Shorts captions, pacing, audio levels, and cloning viral reference styles from 00_SHARED_ASSETS/style_references/."
---
# 04 - Master Editing Style Sheet

## Default Channel Look (YouTube Shorts 9:16)
- **Resolution & FPS:** 1080x1920, 24 fps.
- **Captions (Whisper `--captions`):** Bold uppercase sans-serif (`Arial` / `Montserrat`), 3 words max per cue, pure white (`#FFFFFF`) with active word highlighted in vibrant yellow (`#FFD700`), thick black outline (`6px`), positioned in the YouTube Shorts safe zone (`MarginV: 360`, clear of right-side icons and bottom title bar).
- **Audio Mix:** Native dialogue at 0 dB reference; optional background music ducked to `0.10 - 0.14` volume (`--music-vol 0.12`).
- **Pacing:** Hook in first `0.0s - 2.5s`, fast cuts every `8s - 10s`, zero dead air at clip start.

## Cloning a New Style from `00_SHARED_ASSETS/style_references/`
When the user drops 2-3 viral reference Shorts into `00_SHARED_ASSETS/style_references/` and asks to clone their style:
1. Inspect pacing, caption placement/colors, transition rhythm, and audio feel.
2. Update this file (`04-editing-style.md`) with the extracted rules and ask the user to confirm before applying to future renders.