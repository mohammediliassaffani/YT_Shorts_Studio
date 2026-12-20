---
trigger: always_on
description: "Production prompt standards and Zero-Waste Physics & Spatial Blocking Gate for Nano Banana 3 and Gemini Omni 1.2 Flash / Flow / LTX-2.5."
---
# 03 - YouTube Shorts Prompt Standards

- All prompts, spoken dialogue, titles, descriptions, and hashtags MUST be in **English** (high YouTube RPM).
- **6-Image Hard Cap:** Never reference more than **6 reference images** in a single Omni 1.2 Flash clip prompt (`[location_style_image_0]`, `[location_style_image_1]`, plus active speakers' `[character_X_image_0/1/2]`).
- **Speech Pacing:** Keep dialogue between **2.2 and 2.8 words per second** so speech finishes cleanly before the end of the clip.
- **Silent Tail:** Always end every clip with a **0.5s to 1.0s silent reaction hold** so FFmpeg cuts cleanly between clips.
- **Zero-Drift Lock:** Every master video prompt MUST end with an explicit 100% 1:1 reference consistency lock.

## Zero-Waste Physics & Spatial Blocking Gate
1. **Prop Separation:** Never crowd two similar small containers or targets (e.g., tea glass + sugar bowl) in the same active interaction zone. Explicitly anchor the exact target object and place secondary props far to the side or completely out of frame during pours and hand/flipper actions.
2. **Action Budget:** Limit each 10s video clip to at most **1–2 clear physical interactions**, written with explicit `start-point -> trajectory -> target-object` wording.
3. **Mandatory `film-crew` Pre-Flight Check:** Before marking any `prompt_pack.md` ready for Google Flow or LTX-2.5, run a `film-crew` physics & object-collision audit (liquid/pour targets, hand/flipper grip, prop morphing, species anatomy) and patch any drift risk before the user spends a single credit.
