---
name: yt-shorts-director
description: Generate a complete English YouTube Shorts production pack (3D Animation or Realistic/Cinematic), scaffold the episode folder, write prompt_pack.md, and update STUDIO_MAP.md with zero-waste routing.
---
# /yt-shorts-director

Create a complete, studio-ready English YouTube Short production pack directly inside `01_EPISODES/`.

## Steps
1. **Confirm Scope:** Check style (`realistic`, `anime`, or `3d`), episode ID (check `STUDIO_MAP.md` for next `EP##`), and shot architecture (primary Colab route: `241f+121f` single-location or Location Blocks at **24 fps**; optional Omni 1.2 Flash / Google Flow fallback: up to 10–15s clips).
2. **Scaffold Episode Folder:** Run:
   ```powershell
   python scripts\yt_shorts_pipeline.py new-episode <EP##_short_slug> --style "<Style>"
   ```
3. **Generate Pack (Delegate or Execute):**
   - Check `memory-bank/characters_registry.md` if reusing an existing character.
   - Write the full English pack to `01_EPISODES\<EP##_short_slug>\00_prompts\prompt_pack.md` containing:
     1. **Scenario & Shot Plan** (3-5 beats + Zero-Waste tool route per shot).
     2. **Reference & Keyframe Prompts (Primary: FLUX 3 Image Klein, up to 10 refs):** Short natural-language requests into `pup` referencing `"the first image"`, `"the second image"`, etc. (repeat key outfit/prop traits in words; no raw `[y_min, ...]` brackets into `pup`). *(Optional fallback: Nano Banana 3 `[location_style_image_0/1]`, `[character_X_image_0/1/2]`.)*
     3. **Master Video Prompts (Primary: LTX-2.5 `241f+121f` or Location Blocks @ 24 fps):** Flowing present-tense prompt with Shot/Camera, Scene, Action, locked Characters, audible `0.0s` Audio, Dialogue (2.2-2.8 wps + silent tail), and 1:1 Zero-Drift Lock. *(Optional fallback: Omni 1.2 Flash / Google Flow, max 6 refs.)*
     4. **YouTube Packaging** (Title <60 chars, 2-line Description + 5 Hashtags, Thumbnail prompt).
4. **Update State:** Update `memory-bank/active_context.md` and `STUDIO_MAP.md` status to `PROMPTS_READY`.