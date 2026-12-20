#!/usr/bin/env python3
"""
Approval-Gated Gemini API Reference Image Generator (YT_Shorts_Studio)
======================================================================
Generates 1 or more reference images with Nano Banana 3 (`gemini-nano-banana-3`)
using the official `google-genai` SDK.

Safety guarantees:
  - SAFE BY DEFAULT: exits after printing a cost quote ($0.00 spent) unless
    `--confirm` is explicitly passed AND `--dry-run` is NOT set.
  - Enforces `--max-cost` per run (default $2.00) and the $10.00 active API
    credit slice tracked in `memory-bank/api_spend_log.json`.
  - Reads `GEMINI_API_KEY` from `.env` via `python-dotenv` and NEVER prints
    or logs the key.
  - Appends every confirmed run's spend to `memory-bank/api_spend_log.json`.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"
SPEND_LOG_PATH = PROJECT_ROOT / "memory-bank" / "api_spend_log.json"

DEFAULT_MODEL = "gemini-nano-banana-3"
PRICE_PER_IMAGE_USD = 0.0336
ACTIVE_CREDIT_SLICE_USD = 10.00
MAX_REFS = 14
VALID_ASPECTS = ("9:16", "1:1", "3:4")
VALID_RESOLUTIONS = ("1K", "2K", "4K", "8K")
VALID_THINKING_LEVELS = ("minimal", "medium", "high")
API_OUTPUT_SUBDIR = "04_api_generated"
API_MEDIA_SUBDIRS = {
    "image": "images",
    "video": "videos",
}


def default_api_output_dir(episode: str, media_type: str = "image") -> Path:
    """Return the dedicated per-episode API output directory for a media type."""
    if media_type not in API_MEDIA_SUBDIRS:
        raise ValueError(f"Unsupported media_type '{media_type}'.")
    return PROJECT_ROOT / "01_EPISODES" / episode / API_OUTPUT_SUBDIR / API_MEDIA_SUBDIRS[media_type]


def ensure_api_media_dirs(episode: str) -> tuple[Path, Path]:
    """Auto-create both `04_api_generated/images/` and `04_api_generated/videos/`."""
    images_dir = default_api_output_dir(episode, "image")
    videos_dir = default_api_output_dir(episode, "video")
    images_dir.mkdir(parents=True, exist_ok=True)
    videos_dir.mkdir(parents=True, exist_ok=True)
    return images_dir, videos_dir


@dataclass
class ImageJob:
    prompt: str
    out_paths: list[Path]
    aspect: str
    resolution: str
    refs: list[Path]
    thinking_level: str


def detect_episode(paths: list[Path], explicit: str | None) -> str:
    """Return explicit episode slug or infer it from `01_EPISODES/<slug>/`."""
    if explicit and explicit.strip():
        return explicit.strip()
    for p in paths:
        parts = p.resolve().parts
        for idx, part in enumerate(parts):
            if part == "01_EPISODES" and idx + 1 < len(parts):
                return parts[idx + 1]
    return "unspecified"


def resolve_output_paths(
    out_arg: str | None,
    count: int,
    episode: str | None = None,
    media_type: str = "image",
) -> list[Path]:
    """Expand an output path, bare filename, or default episode API dir into `count` PNG paths."""
    if count < 1:
        raise ValueError("--count must be >= 1")
    ep = episode.strip() if episode else None

    if not out_arg or not str(out_arg).strip():
        if not ep:
            raise ValueError(
                "Provide --episode <EP_NAME> (to route into "
                "01_EPISODES/<EP_NAME>/04_api_generated/images/) or an explicit --out path."
            )
        target_dir = default_api_output_dir(ep, media_type)
        return [target_dir / f"image_{i:02d}.png" for i in range(1, count + 1)]

    out_path = Path(str(out_arg).strip())
    is_png_file = out_path.suffix.lower() == ".png"
    if len(out_path.parts) == 1 and is_png_file and ep:
        out_path = default_api_output_dir(ep, media_type) / out_path.name

    if is_png_file:
        if count == 1:
            return [out_path]
        return [
            out_path.parent / f"{out_path.stem}_{i}{out_path.suffix}"
            for i in range(1, count + 1)
        ]
    # Treat as directory
    return [out_path / f"image_{i:02d}.png" for i in range(1, count + 1)]


def validate_refs(ref_paths: list[str] | None) -> list[Path]:
    """Validate optional reference image paths (existence & max 14 limit)."""
    if not ref_paths:
        return []
    if len(ref_paths) > MAX_REFS:
        raise ValueError(f"Too many reference images ({len(ref_paths)}). Max supported is {MAX_REFS}.")
    resolved: list[Path] = []
    for raw in ref_paths:
        p = Path(raw)
        if not p.is_file():
            raise FileNotFoundError(f"Reference image not found: {raw}")
        resolved.append(p)
    return resolved


def guess_mime_type(path: Path) -> str:
    """Infer MIME type for an image file."""
    mime, _ = mimetypes.guess_type(str(path))
    if mime and mime.startswith("image/"):
        return mime
    ext = path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        return "image/jpeg"
    if ext == ".webp":
        return "image/webp"
    return "image/png"


def load_spend_log(path: Path) -> dict[str, Any]:
    """Load spend ledger and recompute exact cumulative spend from recorded calls."""
    if not path.is_file():
        return {
            "credit_slice_usd": ACTIVE_CREDIT_SLICE_USD,
            "total_spent_usd": 0.0,
            "calls": [],
        }
    data = json.loads(path.read_text(encoding="utf-8"))
    calls = list(data.get("calls", []))
    credit_slice = float(data.get("credit_slice_usd", ACTIVE_CREDIT_SLICE_USD))
    cumulative = round(sum(float(c.get("est_usd", 0.0)) for c in calls), 6)
    return {
        "credit_slice_usd": credit_slice,
        "total_spent_usd": cumulative,
        "calls": calls,
    }


def append_spend_log(
    path: Path,
    episode: str,
    model: str,
    count: int,
    est_usd: float,
    resolution: str,
    aspect: str,
    outputs: list[str],
) -> dict[str, Any]:
    """Append a confirmed API spend entry and persist formatted JSON ledger."""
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
    ledger["total_spent_usd"] = round(
        sum(float(c.get("est_usd", 0.0)) for c in ledger["calls"]), 4
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
    return ledger


def build_jobs(args: argparse.Namespace) -> list[ImageJob]:
    """Build generation jobs from either `--batch` JSON or CLI flags."""
    if args.batch:
        batch_path = Path(args.batch)
        if not batch_path.is_file():
            raise FileNotFoundError(f"Batch file not found: {args.batch}")
        raw_jobs = json.loads(batch_path.read_text(encoding="utf-8"))
        if not isinstance(raw_jobs, list) or not raw_jobs:
            raise ValueError("Batch JSON must be a non-empty list of job objects.")
        jobs: list[ImageJob] = []
        for idx, item in enumerate(raw_jobs, start=1):
            if not isinstance(item, dict):
                raise ValueError(f"Batch item #{idx} must be a JSON object.")
            prompt = str(item.get("prompt", "")).strip()
            raw_out = item.get("out")
            out_arg = str(raw_out).strip() if raw_out is not None else None
            item_episode = str(item.get("episode", "")).strip() or args.episode
            if not prompt:
                raise ValueError(f"Batch item #{idx} must define a non-empty 'prompt'.")
            aspect = str(item.get("aspect", args.aspect))
            if aspect not in VALID_ASPECTS:
                raise ValueError(f"Batch item #{idx} invalid aspect '{aspect}'. Valid: {', '.join(VALID_ASPECTS)}")
            resolution = str(item.get("resolution", args.resolution)).upper()
            if resolution not in VALID_RESOLUTIONS:
                raise ValueError(
                    f"Batch item #{idx} invalid resolution '{resolution}'. Valid: {', '.join(VALID_RESOLUTIONS)}"
                )
            thinking = str(item.get("thinking_level", args.thinking_level)).lower()
            if thinking not in VALID_THINKING_LEVELS:
                raise ValueError(
                    f"Batch item #{idx} invalid thinking_level '{thinking}'. "
                    f"Valid: {', '.join(VALID_THINKING_LEVELS)}"
                )
            count = int(item.get("count", 1))
            refs = validate_refs(item.get("refs"))
            jobs.append(
                ImageJob(
                    prompt=prompt,
                    out_paths=resolve_output_paths(
                        out_arg,
                        count,
                        episode=item_episode,
                        media_type="image",
                    ),
                    aspect=aspect,
                    resolution=resolution,
                    refs=refs,
                    thinking_level=thinking,
                )
            )
        return jobs

    if not args.prompt:
        raise ValueError("Provide --prompt (or pass --batch <file.json>).")
    refs = validate_refs(args.refs)
    out_paths = resolve_output_paths(
        args.out,
        args.count,
        episode=args.episode,
        media_type="image",
    )
    return [
        ImageJob(
            prompt=args.prompt.strip(),
            out_paths=out_paths,
            aspect=args.aspect,
            resolution=args.resolution,
            refs=refs,
            thinking_level=args.thinking_level,
        )
    ]


def format_path_display(p: Path) -> str:
    """Display workspace-relative path when possible for cleaner tables."""
    try:
        return str(p.resolve().relative_to(PROJECT_ROOT))
    except ValueError:
        return str(p)


def print_cost_table(
    *,
    is_live: bool,
    model: str,
    episode: str,
    jobs: list[ImageJob],
    total_images: int,
    est_usd: float,
    cumulative_spend: float,
    credit_slice_usd: float,
    api_key_configured: bool,
) -> None:
    """Print an ASCII cost quote table before any API action."""
    remaining_before = round(credit_slice_usd - cumulative_spend, 6)
    remaining_after = round(remaining_before - est_usd, 6)

    all_res = sorted({j.resolution for j in jobs})
    all_aspects = sorted({j.aspect for j in jobs})
    all_refs = [r for j in jobs for r in j.refs]
    all_outputs = [p for j in jobs for p in j.out_paths]

    ref_summary = (
        f"{len(all_refs)} ({', '.join(sorted({r.name for r in all_refs}))})"
        if all_refs
        else "0 (none)"
    )
    mode_label = "CONFIRMED LIVE API CALL" if is_live else "DRY RUN — $0.00 SPENT"
    key_status = "Configured (hidden)" if api_key_configured else "MISSING in .env"

    rows = [
        ("Mode", mode_label),
        ("Model", model),
        ("Episode", episode),
        ("Resolution / Aspect", f"{', '.join(all_res)} / {', '.join(all_aspects)}"),
        ("Reference images", ref_summary),
        ("Number of images", str(total_images)),
        ("Unit price", f"${PRICE_PER_IMAGE_USD:.4f} / image"),
        ("Estimated run cost", f"${est_usd:.4f}"),
        ("Cumulative spend so far", f"${cumulative_spend:.4f}"),
        ("Active API credit slice", f"${credit_slice_usd:.4f}"),
        ("Remaining BEFORE run", f"${remaining_before:.4f}"),
        ("Projected AFTER run", f"${remaining_after:.4f}"),
        ("GEMINI_API_KEY status", key_status),
    ]

    key_w = max(len(k) for k, _ in rows)
    val_w = max(len(v) for _, v in rows)
    border = f"+-{'-' * key_w}-+-{'-' * val_w}-+"

    print("\n" + border)
    title = "Nano Banana 3 API Cost Quote"
    print(f"| {title.center(key_w + val_w + 3)} |")
    print(border)
    for k, v in rows:
        print(f"| {k.ljust(key_w)} | {v.ljust(val_w)} |")
    print(border)
    print("Planned output path(s):")
    for p in all_outputs:
        print(f"  - {format_path_display(p)}")
    print()


def decode_image_bytes(raw_data: str | bytes) -> bytes:
    """Decode base64 string or pass through raw bytes."""
    if isinstance(raw_data, bytes):
        return raw_data
    cleaned = re.sub(r"\s+", "", raw_data)
    return base64.b64decode(cleaned)


def extract_image_bytes(interaction: Any) -> bytes:
    """Extract generated image bytes from a `google-genai` Interaction response."""
    output_image = getattr(interaction, "output_image", None)
    if output_image is not None:
        data = getattr(output_image, "data", None)
        if data:
            return decode_image_bytes(data)

    for step in getattr(interaction, "steps", None) or []:
        if getattr(step, "type", None) != "model_output":
            continue
        for item in getattr(step, "content", None) or []:
            if getattr(item, "type", None) == "image":
                data = getattr(item, "data", None)
                if data:
                    return decode_image_bytes(data)

    raise RuntimeError("API response did not contain any image output bytes.")


def build_input_payload(job: ImageJob) -> Any:
    """Construct Interactions API input payload (string or multimodal list)."""
    if not job.refs:
        return job.prompt
    parts: list[dict[str, Any]] = []
    for ref_path in job.refs:
        encoded = base64.b64encode(ref_path.read_bytes()).decode("utf-8")
        parts.append(
            {
                "type": "image",
                "mime_type": guess_mime_type(ref_path),
                "data": encoded,
            }
        )
    parts.append({"type": "text", "text": job.prompt})
    return parts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Approval-gated Nano Banana 3 image generator for YT_Shorts_Studio. "
            "SAFE BY DEFAULT: prints a cost quote ($0.00 spent) unless --confirm is passed."
        )
    )
    parser.add_argument("--prompt", help="Image generation prompt (required unless --batch is set)")
    parser.add_argument(
        "--out",
        help=(
            "Output PNG filename, path, or directory. Defaults to "
            "01_EPISODES/<EP_NAME>/04_api_generated/images/ when --episode is set."
        ),
    )
    parser.add_argument("--count", type=int, default=1, help="Number of images to generate (default: 1)")
    parser.add_argument(
        "--batch",
        help="Optional JSON file with a list of jobs: [{prompt, out, aspect, resolution, refs, count}]",
    )
    parser.add_argument("--aspect", choices=VALID_ASPECTS, default="9:16", help="Aspect ratio (default: 9:16)")
    parser.add_argument(
        "--resolution",
        choices=VALID_RESOLUTIONS,
        default="2K",
        help="Output image resolution (default: 2K)",
    )
    parser.add_argument(
        "--refs",
        nargs="+",
        default=None,
        help="Optional reference image paths for character consistency (max 14)",
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Model ID (default: {DEFAULT_MODEL})")
    parser.add_argument(
        "--thinking-level",
        choices=VALID_THINKING_LEVELS,
        default="medium",
        help="Nano Banana 3 thinking level: minimal, medium, or high (default: medium)",
    )
    parser.add_argument("--episode", default=None, help="Episode slug for spend log (auto-detected if omitted)")
    parser.add_argument(
        "--max-cost",
        type=float,
        default=2.00,
        help="Hard per-run USD safety cap (default: 2.00)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Quote cost only and exit without calling the API (takes precedence over --confirm)",
    )
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="Explicit approval flag required to call the paid Gemini API",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    # Load .env without printing or overriding existing environment secrets
    load_dotenv(dotenv_path=ENV_PATH, override=False)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    api_key_configured = bool(api_key)

    try:
        jobs = build_jobs(args)
    except Exception as exc:
        print(f"[ERROR] Invalid arguments: {exc}", file=sys.stderr)
        return 1

    all_outputs = [p for j in jobs for p in j.out_paths]
    total_images = len(all_outputs)
    est_usd = round(total_images * PRICE_PER_IMAGE_USD, 4)
    episode = detect_episode(all_outputs, args.episode)

    ledger = load_spend_log(SPEND_LOG_PATH)
    credit_slice_usd = ledger["credit_slice_usd"]
    cumulative_spend = ledger["total_spent_usd"]

    is_live = bool(args.confirm) and not bool(args.dry_run)

    print_cost_table(
        is_live=is_live,
        model=args.model,
        episode=episode,
        jobs=jobs,
        total_images=total_images,
        est_usd=est_usd,
        cumulative_spend=cumulative_spend,
        credit_slice_usd=credit_slice_usd,
        api_key_configured=api_key_configured,
    )

    # Gate 1: Safe-by-default dry run
    if not is_live:
        print(
            "[DRY RUN] No API call made ($0.00 spent). "
            "Review the quote above and re-run with --confirm ONLY after explicit user approval."
        )
        return 0

    # Gate 2: Hard per-run cap
    if est_usd > args.max_cost:
        print(
            f"[BLOCKED] Estimated cost ${est_usd:.4f} exceeds --max-cost ${args.max_cost:.2f}. "
            "No API call made.",
            file=sys.stderr,
        )
        return 1

    # Gate 3: Active $10.00 API credit slice cap
    if cumulative_spend + est_usd > credit_slice_usd + 1e-9:
        remaining = max(0.0, credit_slice_usd - cumulative_spend)
        print(
            f"[BLOCKED] Estimated cost ${est_usd:.4f} exceeds remaining credit slice "
            f"${remaining:.4f} (cap: ${credit_slice_usd:.2f}). No API call made.",
            file=sys.stderr,
        )
        return 1

    # Gate 4: API key presence
    if not api_key_configured:
        print(
            f"[ERROR] GEMINI_API_KEY is missing or empty in {ENV_PATH}. No API call made.",
            file=sys.stderr,
        )
        return 1

    # Lazy import so dry-runs stay fast and offline
    from google import genai

    if episode != "unspecified":
        ensure_api_media_dirs(episode)

    client = genai.Client(
        api_key=api_key,
        http_options={"api_version": "v1beta", "timeout": 300_000},
    )

    completed_outputs: list[str] = []
    res_label = ",".join(sorted({j.resolution for j in jobs}))
    aspect_label = ",".join(sorted({j.aspect for j in jobs}))
    error_occurred = False

    try:
        for job in jobs:
            payload = build_input_payload(job)
            for out_path in job.out_paths:
                print(f"[API] Generating {format_path_display(out_path)} ({job.resolution}, {job.aspect})...")
                interaction = client.interactions.create(
                    model=args.model,
                    input=payload,
                    response_modalities=["image"],
                    generation_config={"thinking_level": job.thinking_level},
                    response_format={
                        "type": "image",
                        "mime_type": "image/png",
                        "aspect_ratio": job.aspect,
                        "image_size": job.resolution,
                    },
                )
                img_bytes = extract_image_bytes(interaction)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(img_bytes)
                rel_out = format_path_display(out_path)
                completed_outputs.append(rel_out)
                print(f"[SAVED] {rel_out} ({len(img_bytes):,} bytes)")
    except Exception as exc:
        error_occurred = True
        err_msg = str(exc)
        if api_key and api_key in err_msg:
            err_msg = err_msg.replace(api_key, "[REDACTED]")
        print(f"[ERROR] Generation failed: {err_msg}", file=sys.stderr)
    finally:
        if completed_outputs:
            actual_est = round(len(completed_outputs) * PRICE_PER_IMAGE_USD, 4)
            updated = append_spend_log(
                path=SPEND_LOG_PATH,
                episode=episode,
                model=args.model,
                count=len(completed_outputs),
                est_usd=actual_est,
                resolution=res_label,
                aspect=aspect_label,
                outputs=completed_outputs,
            )
            rem = round(updated["credit_slice_usd"] - updated["total_spent_usd"], 4)
            print(
                f"[LOGGED] {len(completed_outputs)} image(s), ${actual_est:.4f} -> "
                f"{format_path_display(SPEND_LOG_PATH)} "
                f"(cumulative: ${updated['total_spent_usd']:.4f}, remaining: ${rem:.4f})"
            )

    return 1 if error_occurred else 0


if __name__ == "__main__":
    sys.exit(main())
