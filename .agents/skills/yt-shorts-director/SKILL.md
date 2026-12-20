---
name: yt-shorts-director
description: Generate a complete English YouTube Shorts production pack (3D Animation or Realistic/Cinematic), scaffold the episode folder, write prompt_pack.md, and update STUDIO_MAP.md with zero-waste routing.
---
# /yt-shorts-director

Create a complete, studio-ready English YouTube Short production pack directly inside `01_EPISODES/`.

## Steps
1. **Confirm Scope:** Check style (`3D Animation` or `Realistic/Cinematic`), episode ID (check `STUDIO_MAP.md` for next `EP##`), and clip count (default: `4 x 10s` for Flow free 1080p upscale).
2. **Scaffold Episode Folder:** Run:
   ```powershell
   python scripts\yt_shorts_pipeline.py new-episode <EP##_short_slug> --style "<Style>"
   ```
3. **Generate Pack (Delegate or Execute):**
   - Check `memory-bank/characters_registry.md` if reusing an existing character.
   - Write the full English pack to `01_EPISODES\<EP##_short_slug>\00_prompts\prompt_pack.md` containing:
     1. **Scenario & Shot Plan** (3-5 beats + Zero-Waste tool route per shot).
     2. **Nano Banana 3 Reference Prompts** (`[location_style_image_0]`, `[location_style_image_1]`, `[character_X_image_0/1/2]`).
     3. **Master Video Prompts** (6-part Omni 1.2 Flash / Flow structure: Camera/Set Lock, Room Acoustics, Cast & Scale Binding <=6 refs, Timestamped Lip-Sync Dialogue at 2.2-2.8 wps + silent tail, Micro-Expressions, 1:1 Zero-Drift Lock).
     4. **YouTube Packaging** (Title <60 chars, 2-line Description + 5 Hashtags, Nano Banana 3 Thumbnail prompt).
4. **Update State:** Update `memory-bank/active_context.md` and `STUDIO_MAP.md` status to `PROMPTS_READY`.