---
name: produce-colab-short
description: End-to-end YouTube Shorts orchestration using the full studio crew ($0), Colab Pro L4 (FLUX.2 [klein] 4B keyframes), Colab Pro A100 (LTX-2.5 video clips), and local FFmpeg NVENC montage.
---
# /produce-colab-short

Run a complete, gated, end-to-end English YouTube Short production pipeline combining local `$0` pre-production and FFmpeg mastering with on-demand Colab Pro **L4 (FLUX.2 [klein] 4B)** and **A100 (LTX-2.5)** bridges.

> **Budget & Approval Rule:** Default GCP API spend is `$0.00`. Never skip `--dry-run` or user **OK** gates before running `--confirm`, and always shut down each Colab runtime immediately after its batch completes to stop Compute Unit burn.

## Phase 1 — Pre-Production ($0, Colab OFF)

1. **Scaffold Episode Folders:** Create the full directory layout under `01_EPISODES\<EP_NAME>\`:
   ```powershell
   $ep = "01_EPISODES\<EP_NAME>"
   @("00_prompts","01_refs","02_raw_clips","03_final_export","04_api_generated\images","04_api_generated\videos") | ForEach-Object {
       New-Item -ItemType Directory -Force -Path "$ep\$_" | Out-Null
   }
   ```
   Check `memory-bank/characters_registry.md` if reusing an existing character.
2. **Run Full Studio Crew:**
   - `showrunner`: viral English concept, 0–3s hook, **2-clip longer-shot arc** for 15s single-location Shorts (`241 frames` / 10s + `121 frames` / 5s), seamless loop ending.
   - `prompt-director` (using `yt-shorts-director`, `ltx-2-5`, `viral-youtube-shorts`, `cinematic-video-prompt`): craft keyframes and timestamped LTX-2.5 prompts.
   - `continuity-bible-keeper`: verify character/costume/prop/palette consistency across all clips (`shot_continuity_diff.md`).
   - `retention-packaging-analyst`: audit 0–3s VVSA hook, `0.0s` immediate audio hook, Shorts UI safe zones, seamless loop, and high-RPM English phrasing (`retention_audit.md`).
   - `compliance-policy-auditor`: pre-publish YPP originality, GenAI disclosure, and music clearance (`policy_clearance.json`).
   - **Physics & Spatial Blocking Gate (`film-crew` pre-flight):** enforce prop separation, max 1–2 physical interactions per clip with explicit `start-point -> trajectory -> target-object` wording, and patch any drift/morphing risks.
3. **Write `01_EPISODES\<EP_NAME>\00_prompts\prompt_pack.md`** enforcing all 5 Anti-Drift Standards from `.agents/rules/03-prompt-standards.md`:
   - **(a) Keyframe Prompts — `FLUX.2 [klein] 4B` (`768x1344`, 4 steps):**
     - **Single-location default (Lean L4 Gate):** `00_char_master` (ONLY if introducing a new character; reuse existing library/master PNG for recurring cast) + `clip1_start` only. Do **not** draft separate `clip2_start`/`clip3_start` images.
     - *(Multi-location episodes only: add 1 starting keyframe prompt per new location cut.)*
   - **(b) Video Prompts — `LTX-2.5 Distilled FP8` (`576x1024`, `num_frames` = `8n + 1`):**
     - **2-Clip Longer-Shot Default (15s single-location Shorts):** `01_clip1` (`241 frames` / 10s) + `02_clip2` (`121 frames` / 5s) instead of `3 x 5s` clips, cutting inter-clip drift risk in half.
     - **0.0s Audio Hook Rule (Clip 1):** Explicitly specify gentle ambient/foley audio starting immediately at `0.0s` (e.g., `[subtle environmental ambience]`, `[soft prop/surface foley]`, `[gentle movement sound]`) — zero dead silence in the first `1.5s`.
     - **Continuous Camera Lock (Chained Clips):** NEVER request sudden angle/framing jumps (e.g., Medium -> Close-Up) across Last-Frame-Chained clips. Start every chained clip prompt (`02_clip2`, etc.) with:
       `"Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only."`
     - **Strict Anti-Drift Character & Prop Lock (Every FLUX.2 & LTX-2.5 Prompt):** Explicitly repeat locked visual anchors and negative guardrails for high-drift elements:
       - *Character lock:* `[locked character traits, facial/anatomy anchors, wardrobe/headgear invariants — with explicit negative guardrails against common morphs]`.
       - *Prop lock:* `[locked hero prop shape, material, color, and key details — with explicit negative guardrails against unwanted prop substitutions]`.
     - Speech pacing `2.2–2.8 wps`, ending with a `0.5–1.0s` silent reaction tail and 1:1 Zero-Drift Lock.
   - **(c) YouTube SEO Packaging (`youtube-seo-optimize`):** title (<60 chars), entity-rich description, tags, hashtags, pinned comment.
4. Update `STUDIO_MAP.md` (`PROMPTS_READY`) and `memory-bank/active_context.md`.

## Phase 2 — Lean Keyframe Images Batch (Colab Pro L4 — FLUX.2)

> **Single-Location Default (Lean L4 Gate):** Generate ONLY `00_char_master` (if new character) + **2 seeds (`42` and `108`) of `clip1_start`**. Do NOT waste Compute Units generating separate `clip2_start`/`clip3_start` images — chained clips use FFmpeg last frames from Phase 3.

1. **Mandatory Dry-Run Quote:** Run `scripts/colab_router.py --type image` in default `--dry-run` mode:
   ```powershell
   # Include 00_char_master ONLY if introducing a new character:
   python scripts\colab_router.py --type image --episode <EP_NAME> --clip 00_char_master --prompt "<MASTER_PROMPT>"
   python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s42 --seed 42 --prompt "<CLIP1_KEYFRAME_PROMPT>"
   python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s108 --seed 108 --prompt "<CLIP1_KEYFRAME_PROMPT>"
   ```
   Display the quote table (`$0.00` GCP API, `~0.01-0.05 CU` per image) and **STOP**. Ask the user to start `YT_Shorts_FLUX2_Server.ipynb` on **Colab Pro L4** ("Run all") and reply **OK**.
2. **On User `OK`:**
   - Verify server health:
     ```powershell
     python scripts\colab_router.py --check --type image
     ```
   - *(If new character)* Generate `00_char_master` first with `--confirm`, then pass it via `--ref-image` below (for recurring cast, pass the existing canonical master PNG).
   - Generate **both seeds** (`42` and `108`) of `clip1_start` anchored to the character master PNG:
     ```powershell
     python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s42 --seed 42 --ref-image "<CHAR_MASTER_PNG>" --prompt "<CLIP1_KEYFRAME_PROMPT>" --confirm
     python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s108 --seed 108 --ref-image "<CHAR_MASTER_PNG>" --prompt "<CLIP1_KEYFRAME_PROMPT>" --confirm
     ```
   - *(Multi-location episodes only: also generate 1 keyframe per new location cut passing both `<CHAR_MASTER_PNG>` and approved `clip1_start` via repeatable `--ref-image`.)*
3. **Auto-Shutdown L4 Immediately After Batch:**
   ```powershell
   python scripts\colab_router.py --shutdown --type image
   ```
4. **Visual Review Gate (STOP):** Inspect both `clip1_start_s42` and `clip1_start_s108` in `01_EPISODES\<EP_NAME>\04_api_generated\images\` (verify `[locked character traits]`, `[wardrobe/headgear invariants]`, `[anatomy anchors]`, and `[locked hero prop]` shapes) and ask the user to pick the cleanest seed before starting the A100 server.

## Phase 3 — Video Clips Batch (Colab Pro A100 — 2-Clip Last-Frame Chaining)

> **15s Single-Location Default:** Generate **2 clips (`241 frames` / 10s + `121 frames` / 5s)** instead of `3 x 5s` clips. Keep camera angle/framing locked across the seam — start every chained clip prompt with `"Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only."`

1. **Mandatory Dry-Run Quote:** Run `scripts/colab_router.py --type video` in default `--dry-run` mode:
   ```powershell
   python scripts\colab_router.py --type video --episode <EP_NAME> --clip 01_clip1 --prompt "<CLIP1_LTX25_PROMPT_WITH_0S_AUDIO_HOOK>" --width 576 --height 1024 --frames 241 --ref-image "01_EPISODES\<EP_NAME>\04_api_generated\images\<APPROVED_CLIP1_START.png>"
   python scripts\colab_router.py --type video --episode <EP_NAME> --clip 02_clip2 --prompt "<CONTINUOUS_LOCKED_CLIP2_LTX25_PROMPT>" --width 576 --height 1024 --frames 121
   ```
   Display the quote (`$0.00` GCP API, `~0.2-0.5 CU` per clip) and **STOP**. Ask the user to start `YT_Shorts_LTX25_Server.ipynb` on **Colab Pro A100** ("Run all") and reply **OK**.
2. **On User `OK`:**
   - Verify server health:
     ```powershell
     python scripts\colab_router.py --check --type video
     ```
   - **Generate Clip 1 (`241 frames` / 10s)** from the approved `clip1_start` PNG (with immediate `0.0s` ambient/foley audio hook + strict anti-drift character & prop locks):
     ```powershell
     python scripts\colab_router.py --type video --episode <EP_NAME> --clip 01_clip1 --prompt "<CLIP1_LTX25_PROMPT_WITH_0S_AUDIO_HOOK>" --width 576 --height 1024 --frames 241 --ref-image "01_EPISODES\<EP_NAME>\04_api_generated\images\<APPROVED_CLIP1_START.png>" --confirm
     ```
   - **Extract Clip 1's last frame locally via FFmpeg ($0):**
     ```powershell
     ffmpeg -y -sseof -0.1 -i "01_EPISODES\<EP_NAME>\04_api_generated\videos\<clip1.mp4>" -vframes 1 "01_EPISODES\<EP_NAME>\04_api_generated\images\clip1_last_frame.png"
     ```
   - **Generate Clip 2 (`121 frames` / 5s)** chained from `clip1_last_frame.png` (MUST start with `"Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only."` and repeat strict anti-drift character & prop locks):
     ```powershell
     python scripts\colab_router.py --type video --episode <EP_NAME> --clip 02_clip2 --prompt "<CONTINUOUS_LOCKED_CLIP2_LTX25_PROMPT>" --width 576 --height 1024 --frames 121 --ref-image "01_EPISODES\<EP_NAME>\04_api_generated\images\clip1_last_frame.png" --confirm
     ```
   - *(For longer episodes or multi-location cuts only: repeat extract + chain with the same Continuous Camera Lock, or pass the new location's approved keyframe PNG at a hard scene cut.)*
3. **Auto-Shutdown A100 Immediately After Batch:**
   ```powershell
   python scripts\colab_router.py --shutdown --type video
   ```
4. **Stage Approved Clips:** Copy the finished, approved MP4s from `04_api_generated\videos\` into `01_EPISODES\<EP_NAME>\02_raw_clips\` using sequential filenames (`01_clip1.mp4`, `02_clip2.mp4`).

## Phase 4 — Final Montage ($0 Local FFmpeg NVENC)

1. Run `/montage-short` on `01_EPISODES\<EP_NAME>\02_raw_clips\` (trim 1 duplicate boundary frame off the start of chained clips for seamless motion across the Last-Frame-Chained seam):
   - Local FFmpeg NVENC stitch to `1080x1920` (9:16).
   - Two-pass EBU R128 loudness mastering (`-14 LUFS`, `-1.0 dBTP`) via `ffmpeg-lufs-voiceover-mastering` (verify measured LUFS post-export).
   - Silence trimming & safe-zone word-highlighted karaoke captions via `faster-whisper-karaoke-silence-cutter`.
   - Pre-upload QA & metadata strip via `youtube-shorts-originality-firstframe-audit` (0–3.2s black-frame/silence check + 4-frame hook strip PNG).
2. Output final Short to `01_EPISODES\<EP_NAME>\03_final_export\<EP_NAME>_final.mp4`.
3. Run `/update-memory` to set episode status to `EXPORTED` in `STUDIO_MAP.md` and update `memory-bank/active_context.md`.
