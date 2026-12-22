#!/usr/bin/env python3
"""
Unified Paid API Budget & Pricing Guard (YT_Shorts_Studio)
==========================================================
Single source of truth for:
  - Per-size Nano Banana 3 image pricing (1K/2K/4K/8K)
  - Gemini Omni 1.2 Flash video pricing (360p/720p/1080p/4K)
  - Active $10.00 credit slice ledger (`memory-bank/api_spend_log.json`)
  - Unified paid-API confirmation gate (`--confirm` + typed `YES` + `$2.00` cap)

Python 3 standard library only (zero external dependencies).
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPEND_LOG_PATH = PROJECT_ROOT / "memory-bank" / "api_spend_log.json"

DEFAULT_MAX_COST_USD = 2.00
ACTIVE_CREDIT_SLICE_USD = 10.00

PRICING_DATE = "2026-12-21"
PRICING_SOURCES = {
    "nano_banana_3": "https://ai.google.dev/gemini-api/docs/pricing",
    "omni_1_2_flash": "https://ai.google.dev/gemini-api/docs/omni",
}

# Verified Nano Banana 3 per-image pricing (USD) by output resolution
NANO_BANANA_3_USD_BY_SIZE: dict[str, float] = {
    "1K": 0.0336,
    "2K": 0.0504,
    "4K": 0.113,
    "8K": 0.3402,
}

# Verified Gemini Omni 1.2 Flash approximate per-second video output rates (USD)
OMNI_12_FLASH_USD_PER_SEC: dict[str, float] = {
    "360p": 0.023,
    "720p": 0.07,
    "1080p": 0.104,
    "4k": 0.209,
}

# Token-level rates for detailed Omni 1.2 Flash estimates
INPUT_PRICE_PER_1M = 1.50
VIDEO_OUTPUT_PRICE_PER_1M = 12.00
TOKENS_PER_REF_IMAGE = 259

OMNI_TOKENS_PER_SECOND: dict[str, int] = {
    "360p": 1931,
    "720p": 5792,
    "1080p": 8688,
    "4k": 17376,
}


def nano_banana_image_price(resolution: str) -> float:
    """Return USD unit price for a single Nano Banana 3 image at `resolution`."""
    key = resolution.strip().upper()
    if key not in NANO_BANANA_3_USD_BY_SIZE:
        raise ValueError(
            f"Unsupported Nano Banana 3 resolution '{resolution}'. "
            f"Choose from: {', '.join(NANO_BANANA_3_USD_BY_SIZE)}"
        )
    return NANO_BANANA_3_USD_BY_SIZE[key]


def estimate_nano_banana_cost(resolutions: list[str]) -> float:
    """Compute total USD cost for a batch of Nano Banana 3 images by size."""
    return round(sum(nano_banana_image_price(r) for r in resolutions), 4)


def estimate_omni_clip_cost(
    duration_sec: int,
    resolution: str,
    prompt_words: int = 350,
    ref_images: int = 4,
    clips: int = 1,
) -> dict[str, Any]:
    """Estimate exact tokens and USD cost for Omni 1.2 Flash API calls."""
    res = resolution.strip().lower()
    if res not in OMNI_TOKENS_PER_SECOND:
        raise ValueError(
            f"Unsupported resolution '{resolution}'. "
            f"Choose from: {', '.join(OMNI_TOKENS_PER_SECOND)}"
        )
    if not (3 <= duration_sec <= 15):
        raise ValueError("Duration must be between 3 and 15 seconds for Omni 1.2 Flash.")
    if not (0 <= ref_images <= 6):
        raise ValueError("Omni 1.2 Flash supports 0 to 6 reference images per request.")

    prompt_tokens = math.ceil(prompt_words * 1.35)
    image_tokens = ref_images * TOKENS_PER_REF_IMAGE
    input_tokens_per_clip = prompt_tokens + image_tokens
    output_tokens_per_clip = duration_sec * OMNI_TOKENS_PER_SECOND[res]

    input_cost_per_clip = (input_tokens_per_clip / 1_000_000) * INPUT_PRICE_PER_1M
    output_cost_per_clip = (output_tokens_per_clip / 1_000_000) * VIDEO_OUTPUT_PRICE_PER_1M
    total_per_clip = input_cost_per_clip + output_cost_per_clip
    grand_total = total_per_clip * clips

    return {
        "resolution": res,
        "per_sec_usd": OMNI_12_FLASH_USD_PER_SEC[res],
        "duration_sec": duration_sec,
        "clips": clips,
        "input_tokens_per_clip": input_tokens_per_clip,
        "output_tokens_per_clip": output_tokens_per_clip,
        "input_cost_per_clip": input_cost_per_clip,
        "output_cost_per_clip": output_cost_per_clip,
        "total_per_clip": total_per_clip,
        "grand_total": grand_total,
    }


def load_spend_log(path: Path = SPEND_LOG_PATH) -> dict[str, Any]:
    """Load spend ledger and compute cumulative spent + remaining balance."""
    if not path.is_file():
        return {
            "credit_slice_usd": ACTIVE_CREDIT_SLICE_USD,
            "total_spent_usd": 0.0,
            "remaining_usd": ACTIVE_CREDIT_SLICE_USD,
            "calls": [],
        }
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    calls = list(data.get("calls", []))
    credit_slice = float(data.get("credit_slice_usd", ACTIVE_CREDIT_SLICE_USD))
    cumulative = round(sum(float(c.get("est_usd", 0.0)) for c in calls), 6)
    remaining = round(max(0.0, credit_slice - cumulative), 6)
    return {
        "credit_slice_usd": credit_slice,
        "total_spent_usd": cumulative,
        "remaining_usd": remaining,
        "calls": calls,
    }


def append_spend_log(
    path: Path,
    *,
    episode: str,
    model: str,
    count: int,
    est_usd: float,
    resolution: str,
    aspect: str,
    outputs: list[str],
) -> dict[str, Any]:
    """Append a confirmed paid API spend entry and persist the JSON ledger."""
    ledger = load_spend_log(path)
    entry = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "episode": episode,
        "model": model,
        "count": count,
        "est_usd": round(est_usd, 4),
        "resolution": resolution,
        "aspect": aspect,
        "outputs": outputs,
    }
    ledger["calls"].append(entry)
    total = round(sum(float(c.get("est_usd", 0.0)) for c in ledger["calls"]), 4)
    credit_slice = ledger["credit_slice_usd"]
    out_ledger = {
        "credit_slice_usd": credit_slice,
        "total_spent_usd": total,
        "calls": ledger["calls"],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out_ledger, indent=2) + "\n", encoding="utf-8")
    out_ledger["remaining_usd"] = round(max(0.0, credit_slice - total), 4)
    return out_ledger


def check_and_confirm_paid_spend(
    *,
    est_usd: float,
    max_cost: float = DEFAULT_MAX_COST_USD,
    is_live: bool = False,
    spend_log_path: Path = SPEND_LOG_PATH,
    input_fn: Callable[[str], str] = input,
) -> tuple[bool, str]:
    """Unified gate enforcing dry-run, --max-cost, $10 slice cap, and typed YES."""
    if not is_live:
        return False, "dry_run"

    if est_usd > max_cost + 1e-9:
        return (
            False,
            f"Estimated cost ${est_usd:.4f} exceeds --max-cost ${max_cost:.2f}. No API call made.",
        )

    ledger = load_spend_log(spend_log_path)
    credit_slice = ledger["credit_slice_usd"]
    cumulative = ledger["total_spent_usd"]
    remaining = ledger["remaining_usd"]

    if cumulative + est_usd > credit_slice + 1e-9:
        return (
            False,
            f"Estimated cost ${est_usd:.4f} exceeds remaining credit slice "
            f"${remaining:.4f} (cap: ${credit_slice:.2f}). No API call made.",
        )

    prompt_msg = (
        f"CONFIRM PAID API CALL: This will spend ~${est_usd:.4f} from your "
        f"${credit_slice:.2f} active API credit slice "
        f"(remaining before run: ${remaining:.4f}). Type YES to proceed: "
    )
    try:
        answer = input_fn(prompt_msg)
    except (EOFError, KeyboardInterrupt):
        return False, "Confirmation cancelled (did not receive YES). No API call made."

    if answer.strip() != "YES":
        return False, "Confirmation declined (must type exact YES). No API call made."

    return True, "confirmed"
