---
trigger: always_on
description: "Hard budget protection for the $100 Google Cloud / Gemini API credits and Zero-Waste tool routing."
---
# 01 - Budget Guard ($100 API Credit Protection)

1. **Default spend is `$0.00`.** Never call paid Gemini video/image API endpoints (`gemini-omni-1.2-flash`, `genie-4`, etc.) automatically inside loops, tests, or autonomous agent runs.
2. **Use Antigravity's Google AI Pro quota** for all coding, prompting, memory updates, and local FFmpeg/Whisper automation (does not spend the $100 API credits).
3. **Zero-Waste Tool Routing Order:**
   - **Images / Character Sheets:** Google AI Studio -> **Nano Banana 3** (Pro daily quota, $0).
   - **Standard 10s Clips:** Google Flow -> **Omni 1.2 Flash 360p** (10 credits) + **0-credit 1080p upscale** (uses 50/day + 1,000/month Flow credits), or **Veo 3.1 Lite 720p** (10 credits).
   - **Prompt Testing:** Google AI Studio Playground (Pro daily quota, no paid key linked).
   - **High-Volume / Multi-Shot:** Google Colab (200 Pro Compute Units/month) with **LTX-2.5** (A100) or **Wan 2.2** (L4).
   - **Paid Gemini API ($100 Credits):** ONLY for final confirmed 15s hero shots after prompts are verified.
4. **Mandatory Paid-Script Gate:** Any script calling a paid Gemini API MUST default to `--dry-run`, display exact token & USD cost, enforce `--max-cost` (default `$2.00`), require `--execute`, and prompt for manual `YES` confirmation.
5. **Verified Omni 1.2 Flash Paid Rates (for estimates):**
   - Input: `$1.50 / 1M tokens` (~259 tokens per reference image).
   - Video Output: `$12.00 / 1M tokens` -> `360p` (1,931 tok/s, ~$0.23/10s), `720p` (5,792 tok/s, ~$0.70/10s, ~$1.04/15s), `1080p` (8,688 tok/s, ~$1.04/10s), `4K` (17,376 tok/s, ~$2.09/10s).