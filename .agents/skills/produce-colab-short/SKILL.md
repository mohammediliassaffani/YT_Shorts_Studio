---
name: produce-colab-short
description: Universal multi-style, multi-character, multi-location YouTube Shorts orchestrator with Phase 0 Smart Engine Selector Gate, Colab Pro L4 (FLUX 3 Image Klein), Colab Pro A100 (LTX-2.5), and local FFmpeg NVENC montage.
---
# /produce-colab-short

Run a complete, gated, universal YouTube Short production pipeline supporting **any visual style** (Anime/2D, Stylized 3D, Photorealistic/Live-Action Real Humans, or custom), **1 to 3+ characters**, and **single-location or multi-location** story arcs — combining local `$0` pre-production and FFmpeg mastering with an explicit engine selector gate and on-demand Colab Pro **L4 (FLUX 3 Image Klein)** and **A100 (LTX-2.5)** bridges.

> **Budget & Approval Rule:** Default GCP API spend is `$0.00`. Never skip **Phase 0**, `--dry-run`, or user **OK** gates before running `--confirm`, and always shut down each Colab runtime immediately after its batch completes to stop Compute Unit burn.

## Phase 0 — Mandatory Smart Engine Selector Gate (STOP Before Any Generation)

1. Analyze the user's episode brief across 5 axes: **Visual Style**, **Cast Size**, **Locations (single vs multi)**, **Action Complexity**, and **Speech / Rendered Text Needs**.
2. Present a concise **Engine Recommendation Table** comparing both options and recommending the best fit:

   | Layer | Option A (Colab Pro Automated, `$0` GCP API) | Option B (Google AI Studio / Flow) | Recommendation Criteria |
   | :--- | :--- | :--- | :--- |
   | **Image** | **FLUX 3 Image Klein** (L4, `~2.73 CU/hr`, default `16` steps, up to `10` `<ref_image_N>` refs, FLUX Kommunity v1.0 commercial-safe) | **Nano Banana 3** (AI Studio Free UI, or `$0.0336/img` API) | Default to **FLUX 3** for `$0` API & multi-character consistency; recommend **Nano Banana 3** for crisp rendered text/typography or ultra-specific photorealistic detail without L4 spin-up |
   | **Video** | **LTX-2.5 Distilled FP8** (A100, `~9.59 CU/hr`, native audio/speech, `241+121f`) | **Gemini Omni 1.2 Flash** (Google Flow AI Pro UI free, or paid API) | Default to **LTX-2.5** for automated `$0` pipeline, long continuous shots & multilingual/English lip-sync; recommend **Omni 1.2 Flash** (Flow UI) for complex multi-character physics, fast sports/action, or live-action realism |

3. **STOP and wait for explicit user approval** of the chosen Image and Video engines (before creating paid/Colab jobs).

## Phase 1 — Pre-Production ($0, Colab OFF)

1. **Scaffold Episode Folders:**
   ```powershell
   $ep = "01_EPISODES\<EP_NAME>"
   @("00_prompts","01_refs","02_raw_clips","03_final_export","04_api_generated\images","04_api_generated\videos") | ForEach-Object {
       New-Item -ItemType Directory -Force -Path "$ep\$_" | Out-Null
   }
   ```
   Check `memory-bank/characters_registry.md` and `00_SHARED_ASSETS/characters_library/` for any returning characters.
2. **Adapt Visual Style & Run Full Studio Crew:**
   - Lock the requested aesthetic (**Anime / 2D**, **Pixar / Stylized 3D**, **Photorealistic / Live-Action Real Humans**, or custom style such as cinematic film, claymation, documentary, watercolor) — adapt camera language, lighting, textures, and rendering descriptors automatically.
   - `showrunner`: viral English concept, 0–3s hook, seamless loop, and shot architecture (**single-location 2-clip `241f+121f` default** OR **multi-location Location Blocks**).
   - `prompt-director` (`yt-shorts-director`, `ltx-2-5`, `viral-youtube-shorts`, `cinematic-video-prompt`): write detailed scene captions & timestamped video prompts.
   - `continuity-bible-keeper`: verify every character, wardrobe, prop, and palette lock across all shots (`shot_continuity_diff.md`).
   - `retention-packaging-analyst`: audit 0–3s VVSA hook, `0.0s` immediate audio hook, Shorts UI safe zones, seamless loop, and high-RPM English phrasing (`retention_audit.md`).
   - `compliance-policy-auditor`: pre-publish YPP originality, accurate **GenAI disclosure label** (`ai_disclosure_required: true` for Realistic/Live-Action, `false` for Stylized 3D/Anime unless depicting real people/events), and music clearance (`policy_clearance.json`).
   - **Physics & Spatial Blocking Gate (`film-crew` pre-flight):** enforce prop separation, max 1–2 physical interactions per clip with explicit `start-point -> trajectory -> target-object` wording, and patch any drift/morphing risks.
3. **Write `01_EPISODES\<EP_NAME>\00_prompts\prompt_pack.md`** enforcing `.agents/rules/03-prompt-standards.md`:
   - **(a) Keyframe Prompts — `FLUX 3 Image Klein` (`864x1536`, default `16` steps):**
     - **Individual Character Masters:** `00_char_<name>_master` for every NEW character in the episode (reuse library PNGs for returning cast).
     - **FLUX 3 Prompt Upsampler (`pup`) Always Runs on Diffusers L4:** Send short, clear natural-language requests referencing `"the first image"`, `"the second image"`, etc. Do **NOT** pass raw `[y_min, x_min, y_max, x_max]` bracket arrays into a `pup`-enabled request (because `pup` expects plain prose and can rewrite or break brackets; save structured bounding-box JSON for if/when using an external LLM + `--no-pup`). Because `pup` downscales references when 3+ refs are passed (~512×512), always repeat key outfit and prop traits in words too.
     - **Background-Plate Phrasing (`pup` Anti-Clipping Rule):** When combining a character master with a location plate under `pup`, NEVER write `"inside the exact ... Preserve the [table/objects]..."` — that pixel-locks the plate and clips or drops the character. Always frame the character in the foreground (`"medium close-up portrait from the waist up, eye-level camera, shallow depth of field"`) standing comfortably in a scene matching the decor/atmosphere and lighting of the location reference, with background elements softly blurred behind them.
     - **Multi-Reference Addressing (Up to 10 Refs):** Pass ordered `--ref-image` files and refer to them positionally inside requests sent *into* the upsampler (`"the first image"`, `"the second image"`, ...); `<ref_image_0>`..`<ref_image_9>` are the reference tokens produced inside the *upsampled* final caption (or used directly only when bypassing `pup`).
     - **Single-location default (Lean L4 Gate):** `clip1_start` only (no separate `clip2_start`/`clip3_start`).
     - **Multi-location / multi-scene:** 1 opening keyframe per **Location Block** (e.g., `loc1_start`, `loc2_start`, `loc3_start`), each locking the exact same cast via `<ref_image_0>`, `<ref_image_1>`, ... in the new environment.
   - **(b) Video Prompts — `LTX-2.5 Distilled FP8` (`576x1024`, `num_frames` = `8n + 1`):**
     - **Single-location (15s default):** **2 clips** — `01_clip1` (`241 frames` / 10s) + `02_clip2` (`121 frames` / 5s) instead of `3 x 5s` clips, cutting inter-clip drift risk in half.
     - **Multi-location:** **Location Blocks** — 1 clip (`121`–`241` frames) per distinct location starting from its own approved FLUX 3 keyframe. If any single location spans 2 clips, apply Last-Frame Chaining + Continuous Camera Lock between them.
     - **0.0s Audible Audio Hook & Tight Speech Cue (`0.8s–1.2s` Max Lead-In):** Explicitly specify clearly audible, immediate `0.0s` environmental ambience/foley (e.g., `[footsteps, breeze, murmur, room tone]`) — never `"distant"` or `"quiet"` — and keep the opening ambient lead-in brief (`0.8s–1.2s`) before the first spoken word (avoid `> 2.0s` speech delays).
     - **Multi-Character Framing Lock (Moving/Walking Shots):** For every moving/walking multi-character shot, ALWAYS include:
       `"camera moves backward matching their exact walking speed so all [N] characters remain fully visible side-by-side inside the frame until the very last frame"`
     - **Continuous Camera Lock (Chained Clips):** NEVER request sudden angle/framing jumps (e.g., Medium -> Close-Up) across Last-Frame-Chained clips. Start every chained clip prompt with:
       `"Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only."`
     - **Strict Anti-Drift Character & Prop Lock (Every FLUX 3 & LTX-2.5 Prompt):** Explicitly repeat locked visual anchors and negative guardrails for high-drift elements:
       - *Character lock:* `[locked character traits, facial/anatomy anchors, wardrobe/headgear invariants — with explicit negative guardrails against common morphs]`.
       - *Prop lock:* `[locked hero prop shape, material, color, and key details — with explicit negative guardrails against unwanted prop substitutions]`.
     - Speech pacing `2.2–2.8 wps`, ending with a `0.5–1.0s` silent reaction tail and 1:1 Zero-Drift Lock.
   - **(c) YouTube SEO Packaging (`youtube-seo-optimize`):** title (<60 chars), entity-rich description, tags, hashtags, pinned comment.
4. **Phase 1 Pre-Flight Prevention Checklist:** Verify exact aspect ratio & resolution (`864x1536` FLUX 3, `576x1024` LTX-2.5 two-stage), `8n+1` frame counts, matching cast count across every chained clip prompt, verbatim repeated wardrobe/prop locks, and zero unapproved API calls (`$0.00` default).
5. Update `STUDIO_MAP.md` (`PROMPTS_READY`) and `memory-bank/active_context.md`.

## Phase 2 — Lean Keyframe Images Batch (Colab Pro L4 — FLUX 3 Image Klein)

*(If the user chose Nano Banana 3 in Phase 0, generate via free AI Studio UI into `01_refs/` or via `scripts/generate_refs_api.py --dry-run` into `04_api_generated/images/`, then return here at the Visual Review Gate. Approved keyframes from **either FLUX 3 (`04_api_generated/images/`) or Nano Banana 3 (`01_refs/` or `04_api_generated/images/`)** feed directly into Phase 3.)*

1. **Mandatory Dry-Run Quote:** Run `scripts/colab_router.py --type image` (default `--dry-run`, `--steps 16`):
   ```powershell
   # New character masters only (reuse existing library PNGs for returning cast):
   python scripts\colab_router.py --type image --episode <EP_NAME> --clip 00_char_<name>_master --prompt "<FULL_CHARACTER_CAPTION>"
   # 2 seeds (42 & 108) per required keyframe (clip1_start for single-location, or locN_start per Location Block):
   python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s42 --seed 42 --prompt "<FULL_SCENE_CAPTION_WITH_REF_TAGS>"
   python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s108 --seed 108 --prompt "<FULL_SCENE_CAPTION_WITH_REF_TAGS>"
   ```
   Display the quote table (`$0.00` GCP API, `~0.01-0.05 CU`/img, `~2.73 CU/hr` L4) and **STOP**. Ask the user to start `YT_Shorts_FLUX3_Server.ipynb` on **Colab Pro L4** ("Run all") and reply **OK**.
2. **On User `OK`:**
   - Verify server health:
     ```powershell
     python scripts\colab_router.py --check --type image
     ```
   - Generate `00_char_<name>_master` (`--confirm`) for each new character first.
   - Generate **both seeds (`42` and `108`, `--steps 16` default)** per required keyframe, passing ordered repeatable `--ref-image` files (up to **10** refs matching `<ref_image_0>`, `<ref_image_1>`, ... in the prompt):
     ```powershell
     python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s42 --seed 42 --ref-image "<REF_0>" --ref-image "<REF_1>" --prompt "<FULL_SCENE_CAPTION_WITH_REF_TAGS>" --confirm
     python scripts\colab_router.py --type image --episode <EP_NAME> --clip clip1_start_s108 --seed 108 --ref-image "<REF_0>" --ref-image "<REF_1>" --prompt "<FULL_SCENE_CAPTION_WITH_REF_TAGS>" --confirm
     ```
3. **Auto-Shutdown L4 Immediately After Batch:**
   ```powershell
   python scripts\colab_router.py --shutdown --type image
   ```
4. **Visual Review Gate (STOP):** Inspect all generated seed PNGs in `01_EPISODES\<EP_NAME>\04_api_generated\images\` (verify `[locked character traits]`, `[wardrobe/headgear invariants]`, `[anatomy anchors]`, layout positioning, and `[locked hero prop]` shapes) and ask the user to approve the winning seed per keyframe before Phase 3.

## Phase 3 — Video Clips Batch (Colab Pro A100 — LTX-2.5)

*(Cross-engine support: feed approved keyframes from **EITHER FLUX 3 (`04_api_generated/images/`) OR Nano Banana 3 (`01_refs/` or `04_api_generated/images/`)** into **LTX-2.5 (`--ref-image`) OR Gemini Omni 1.2 Flash**. If the user chose Gemini Omni 1.2 Flash via Google Flow UI in Phase 0, hand over the Flow-ready prompts + keyframes and stage the downloaded MP4s in `02_raw_clips/` for Phase 4.)*

1. **Phase 3 Pre-Flight Prevention Checklist & Mandatory Dry-Run Quote:** Before running `--confirm`, verify exact resolution (`576x1024` LTX-2.5 two-stage), `8n+1` frame counts (`241`/`121`), matching cast count across chained clips, verbatim repeated wardrobe/prop locks, Multi-Character Framing Lock on walking shots, and zero unapproved API calls (`$0.00` default). Then run `scripts/colab_router.py --type video` in default `--dry-run` mode:
   - **Single-location 15s default:** `01_clip1` (`--frames 241`) + `02_clip2` (`--frames 121`).
   - **Multi-location:** 1 clip (`--frames 121` to `241`) per Location Block, each using its approved FLUX 3 keyframe via `--ref-image`.
   Display the quote (`$0.00` GCP API, `~0.2-0.5 CU`/clip, `~9.59 CU/hr` A100) and **STOP**. Ask the user to start `YT_Shorts_LTX25_Server.ipynb` on **Colab Pro A100** ("Run all") and reply **OK**.
2. **On User `OK`:**
   - Verify server health:
     ```powershell
     python scripts\colab_router.py --check --type video
     ```
   - **Single-location Last-Frame Chaining:**
     1. Generate `01_clip1` (`--width 576 --height 1024 --frames 241 --ref-image "<APPROVED_CLIP1_START.png>" --confirm`, with audible `0.0s` ambient/foley audio hook, `0.8s–1.2s` max lead-in, and strict anti-drift locks).
     2. **Mandatory Telemetry Verification Gate (HARD STOP on Mismatch):** Confirm `/status` prints `used_ref_image` matching the intended keyframe (`clip1_start` or `01_refs/` Nano Banana 3 frame) AND `actual_num_frames == 241`. Treat any mismatch as an immediate hard STOP.
     3. Extract last frame locally via FFmpeg (`$0`):
        ```powershell
        ffmpeg -y -sseof -0.1 -i "01_EPISODES\<EP_NAME>\04_api_generated\videos\<clip1.mp4>" -vframes 1 "01_EPISODES\<EP_NAME>\04_api_generated\images\clip1_last_frame.png"
        ```
     4. **Mandatory `clip1_last_frame.png` Visual Framing Gate:** Visually inspect `clip1_last_frame.png` before submitting Clip 2 to verify ALL `[N]` characters from the prompt remain visible inside the frame. If any character drifted out of frame, DO NOT chain a broken frame with a group prompt — either adjust/re-roll Clip 1 or convert Clip 2 into a clean new Location/Angle Block anchored from a fresh FLUX 3 / Nano Banana 3 keyframe.
     5. Generate `02_clip2` (`--width 576 --height 1024 --frames 121 --ref-image "01_EPISODES\<EP_NAME>\04_api_generated\images\clip1_last_frame.png" --confirm`), starting prompt with `"Continuous unbroken shot from the exact starting frame, locked camera angle and framing, smooth subtle motion only."`, then verify `/status` telemetry confirms `used_ref_image` matches `clip1_last_frame.png` AND `actual_num_frames == 121` (hard STOP on mismatch).
   - **Multi-location Location Blocks:** Generate each Location Block clip (`--frames 121`–`241`) from its own approved FLUX 3 / Nano Banana 3 keyframe via `--ref-image` and verify `used_ref_image` + `actual_num_frames` telemetry on every clip; whenever a single location spans 2 clips, apply the `clip1_last_frame.png` Visual Framing Gate + FFmpeg last-frame chaining + Continuous Camera Lock between them.
3. **Auto-Shutdown A100 Immediately After Batch:**
   ```powershell
   python scripts\colab_router.py --shutdown --type video
   ```
4. **Stage Approved Clips:** Copy finished MP4s from `04_api_generated\videos\` into `01_EPISODES\<EP_NAME>\02_raw_clips\` using sequential filenames (`01_clip1.mp4`, `02_clip2.mp4`, ...).

## Phase 4 — Final Montage ($0 Local FFmpeg NVENC)

1. Run `/montage-short` on `01_EPISODES\<EP_NAME>\02_raw_clips\` (trim 1 duplicate boundary frame off the start of Last-Frame-Chained clips only; keep clean hard cuts between distinct Location Blocks):
   - Local FFmpeg NVENC stitch to `1080x1920` (9:16).
   - Two-pass EBU R128 loudness mastering (`-14 LUFS`, `-1.0 dBTP`) via `ffmpeg-lufs-voiceover-mastering` (verify measured LUFS post-export).
   - Silence trimming & safe-zone word-highlighted karaoke captions via `faster-whisper-karaoke-silence-cutter`.
   - Pre-upload QA & metadata strip via `youtube-shorts-originality-firstframe-audit` (0–3.2s black-frame/silence check + 4-frame hook strip PNG). **Audible `0.0s` Audio Floor Gate:** if the raw clip's `0.0s–1.0s` window measures below `-35 dB`, flag it and trim/tighten the lead-in or boost subtle ambient level during FFmpeg mastering (never let the final Short open in near-silence).
2. Output final Short to `01_EPISODES\<EP_NAME>\03_final_export\<EP_NAME>_final.mp4`.
3. Run `/update-memory` to set episode status to `EXPORTED` in `STUDIO_MAP.md` and update `memory-bank/active_context.md`.
