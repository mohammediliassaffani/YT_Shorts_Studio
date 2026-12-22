---
trigger: always_on
description: "Hard budget protection for the $100 Google Cloud / Gemini API credits and Zero-Waste tool routing."
---
# 01 - Budget Guard ($100 API Credit Protection)

## Free-First & Explicit API Approval Gate (MANDATORY)

1. **ALWAYS default to `$0` free workflows** (Google AI Studio UI / Google Flow / Colab Pro) unless the user explicitly orders API generation (e.g., `"generate via API"` / `"khdem b API"`).
2. **Mandatory Dry-Run -> Quote -> STOP -> Confirm Workflow:** When the user explicitly requests API generation, ALWAYS run:
   ```powershell
   .\.venv\Scripts\python.exe scripts\generate_refs_api.py --episode <EP_NAME> ... --dry-run
   ```
   first, display the exact cost quote (Nano Banana 3 per-size via `scripts/budget.py`: `1K` `$0.0336`, `2K` `$0.0504`, `4K` `$0.113`, `8K` `$0.3402`) + cumulative spend + remaining balance out of the **`$10.00` active API credit slice** (`memory-bank/api_spend_log.json`), and **STOP** to ask for the user's explicit confirmation before running with `--confirm` AND typed `YES`.
3. **Never bypass the gate:** Never run `scripts/generate_refs_api.py --confirm` autonomously or in loops/tests.
4. **Dedicated API Output Isolation:** Route all paid API-generated media by default into per-episode `04_api_generated/` subfolders (auto-created if missing), separate from manual free-UI folders (`01_refs/`, `02_raw_clips/`):
   - Images -> `01_EPISODES/<EP_NAME>/04_api_generated/images/`
   - Videos -> `01_EPISODES/<EP_NAME>/04_api_generated/videos/`

## Colab Pro Bridge Gate — Video & Image (MANDATORY)

1. **Default to `$0` manual/free workflows first;** use `scripts/colab_router.py` ONLY when the user explicitly asks to generate via Colab:
   - `--type video` (default): **LTX-2.5 Distilled FP8 on Colab Pro A100** (`endpoint_video.json` -> `01_EPISODES/<EP_NAME>/04_api_generated/videos/`).
   - `--type image`: **FLUX 3 Image Klein (16-step, up to 10 refs) on Colab Pro L4 24GB** (`endpoint_image.json` -> `01_EPISODES/<EP_NAME>/04_api_generated/images/`).
2. **Mandatory Dry-Run -> Approve -> Confirm:** ALWAYS run `python scripts/colab_router.py --type <video|image> ...` (defaults to `--dry-run`, `$0.00` GCP API) first and wait for explicit user approval before running with `--confirm`.
3. **Mandatory Shutdown Reminder:** After a Colab batch finishes, ALWAYS remind/ask the user to run `python scripts/colab_router.py --type <video|image> --shutdown` so Colab executes `runtime.unassign()` and stops consuming Compute Units immediately.

## Core Budget Rules

1. **Default spend is `$0.00`.** Never call paid Gemini video/image API endpoints (`gemini-omni-1.2-flash`, `gemini-nano-banana-3`, `genie-4`, etc.) automatically inside loops, tests, or autonomous agent runs.
2. **Use Antigravity's Google AI Pro quota** for all coding, prompting, memory updates, and local FFmpeg/Whisper automation (does not spend the $100 API credits).
3. **Zero-Waste Tool Routing Order:**
   - **Images / Character Sheets:** Google AI Studio -> **Nano Banana 3** (Pro daily quota, $0).
   - **Standard 10s Clips:** Google Flow -> **Omni 1.2 Flash 360p** (10 credits) + **0-credit 1080p upscale** (uses 50/day + 1,000/month Flow credits), or **Veo 3.1 Lite 720p** (10 credits).
   - **Prompt Testing:** Google AI Studio Playground (Pro daily quota, no paid key linked).
   - **High-Volume / Multi-Shot:** Google Colab (200 Pro Compute Units/month) with **LTX-2.5** (A100) or **Wan 2.2** (L4).
   - **Paid Gemini API ($100 Credits):** ONLY for final confirmed 15s hero shots after prompts are verified.
4. **Mandatory Paid-Script Gate:** Any script calling a paid Gemini API MUST default to `--dry-run`, display exact token & USD cost, enforce `--max-cost` (default `$2.00`), require `--confirm` AND interactive typed `YES` confirmation, and validate against `memory-bank/api_spend_log.json` (`$10.00` active slice) via `scripts/budget.py`.
5. **Verified Omni 1.2 Flash Paid Rates (for estimates):**
   - Input: `$1.50 / 1M tokens` (~259 tokens per reference image).
   - Video Output: `$12.00 / 1M tokens` -> `360p` (1,931 tok/s, ~$0.23/10s), `720p` (5,792 tok/s, ~$0.70/10s, ~$1.04/15s), `1080p` (8,688 tok/s, ~$1.04/10s), `4K` (17,376 tok/s, ~$2.09/10s).