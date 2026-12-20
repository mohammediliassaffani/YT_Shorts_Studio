---
trigger: glob
globs: "01_EPISODES/**/prompt_pack.md"
description: "Production prompt standards for Nano Banana 3 and Gemini Omni 1.2 Flash / Flow / LTX-2.5."
---
# 03 - YouTube Shorts Prompt Standards

- All prompts, spoken dialogue, titles, descriptions, and hashtags MUST be in **English** (high YouTube RPM).
- **6-Image Hard Cap:** Never reference more than **6 reference images** in a single Omni 1.2 Flash clip prompt (`[location_style_image_0]`, `[location_style_image_1]`, plus active speakers' `[character_X_image_0/1/2]`).
- **Speech Pacing:** Keep dialogue between **2.2 and 2.8 words per second** so speech finishes cleanly before the end of the clip.
- **Silent Tail:** Always end every clip with a **0.5s to 1.0s silent reaction hold** so FFmpeg cuts cleanly between clips.
- **Zero-Drift Lock:** Every master video prompt MUST end with an explicit 100% 1:1 reference consistency lock.