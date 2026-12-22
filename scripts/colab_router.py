#!/usr/bin/env python3
"""
Approval-Gated Google Colab Pro Router — Video & Image (YT_Shorts_Studio)
=========================================================================
Connects C:\\YT_Shorts_Studio to the on-demand Google Colab Pro servers via
Google Drive Bridge using Python 3 standard library only (zero pip installs):
  - `--type video` (default): LTX-2.5 Distilled FP8 on Colab Pro A100
  - `--type image`:           FLUX 3 Image Klein (16-step, up to 10 refs) on Colab Pro L4 24GB

Safety guarantees:
  - SAFE BY DEFAULT: generation exits after printing a cost/budget quote
    ($0.00 GCP API spent, no HTTP request sent) unless `--confirm` is explicitly
    passed AND `--dry-run` is NOT set.
  - Reads `GDRIVE_BRIDGE_DIR` and `COLAB_API_TOKEN` from `.env` and NEVER prints
    or logs `COLAB_API_TOKEN`.
  - Discovers `base_url` automatically from `{GDRIVE_BRIDGE_DIR}\\endpoint_video.json`
    or `{GDRIVE_BRIDGE_DIR}\\endpoint_image.json`.
  - Appends every confirmed Colab run ($0.00 GCP API) to
    `memory-bank/api_spend_log.json`.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"
SPEND_LOG_PATH = PROJECT_ROOT / "memory-bank" / "api_spend_log.json"

DEFAULT_BRIDGE_DIR = r"G:\My Drive\YT_Shorts_Bridge"
DEFAULT_CREDIT_SLICE_USD = 10.00
SYNC_TIMEOUT_SECONDS = 60
JOB_POLL_TIMEOUT_SECONDS = 1800

MEDIA_CONFIG: dict[str, dict[str, Any]] = {
    "video": {
        "endpoint_file": "endpoint_video.json",
        "notebook": "YT_Shorts_LTX25_Server.ipynb",
        "notebook_hint": "in Google Colab",
        "gpu_label": "Colab Pro A100",
        "model_label": "LTX-2.5 Distilled FP8 on Colab Pro A100",
        "model_id": "ltx-2.5-distilled-fp8-colab-a100",
        "provider": "colab_pro_gdrive_bridge_a100",
        "est_cu": "~0.2-0.5 CU",
        "est_cu_short": "~0.2-0.5",
        "default_width": 576,
        "default_height": 1024,
        "dim_multiple": 64,
        "poll_interval": 5,
        "output_subdir": "videos",
        "default_ext": ".mp4",
        "quote_title": "Colab Pro LTX-2.5 Video Router Quote",
    },
    "image": {
        "endpoint_file": "endpoint_image.json",
        "notebook": "YT_Shorts_FLUX3_Server.ipynb",
        "notebook_hint": "on Colab L4",
        "gpu_label": "Colab Pro L4",
        "model_label": "FLUX 3 Image Klein (16-step, up to 10 refs) on Colab Pro L4 24GB",
        "model_id": "flux3-image-klein-colab-l4",
        "provider": "colab_pro_gdrive_bridge_l4",
        "est_cu": "~0.01-0.05 CU",
        "est_cu_short": "~0.01-0.05",
        "default_width": 864,
        "default_height": 1536,
        "dim_multiple": 16,
        "poll_interval": 2,
        "output_subdir": "images",
        "default_ext": ".png",
        "quote_title": "Colab Pro FLUX 3 Image Klein Router Quote",
    },
}


def load_dotenv_file(path: Path) -> dict[str, str]:
    """Minimal stdlib .env parser (no external python-dotenv dependency)."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values

    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def get_config(env_map: dict[str, str]) -> tuple[Path, str]:
    """Return (bridge_dir, colab_api_token) from OS env or .env file."""
    bridge_raw = (
        os.environ.get("GDRIVE_BRIDGE_DIR")
        or env_map.get("GDRIVE_BRIDGE_DIR")
        or DEFAULT_BRIDGE_DIR
    ).strip()
    token = (
        os.environ.get("COLAB_API_TOKEN")
        or env_map.get("COLAB_API_TOKEN")
        or ""
    ).strip()
    return Path(bridge_raw), token


def redact_secret(text: str, secret: str) -> str:
    """Ensure the bearer token is never emitted in logs or error messages."""
    if secret and secret in text:
        return text.replace(secret, "[REDACTED]")
    return text


def endpoint_file_path(bridge_dir: Path, media_type: str) -> Path:
    return bridge_dir / MEDIA_CONFIG[media_type]["endpoint_file"]


def load_endpoint_url(bridge_dir: Path, media_type: str) -> str | None:
    """Read `base_url` from the media type's endpoint JSON if present."""
    ep_path = endpoint_file_path(bridge_dir, media_type)
    if not ep_path.is_file():
        return None
    try:
        data = json.loads(ep_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    raw_url = data.get("base_url")
    if not isinstance(raw_url, str) or not raw_url.strip():
        return None
    return raw_url.strip().rstrip("/")


def require_endpoint_url(bridge_dir: Path, media_type: str) -> str:
    """Return `base_url` or print a friendly Colab startup hint and exit 1."""
    cfg = MEDIA_CONFIG[media_type]
    ep_path = endpoint_file_path(bridge_dir, media_type)
    base_url = load_endpoint_url(bridge_dir, media_type)
    if base_url:
        return base_url

    if not ep_path.is_file():
        print(f"Endpoint file not found: {ep_path}", file=sys.stderr)
    else:
        print(
            f"Endpoint file is unreadable or missing 'base_url': {ep_path}",
            file=sys.stderr,
        )
    print(
        f"\nFriendly hint: Open '{cfg['notebook']}' {cfg['notebook_hint']}, click "
        f'"Run all", wait for Google Drive to sync {cfg["endpoint_file"]}, and retry.',
        file=sys.stderr,
    )
    raise SystemExit(1)


def require_token(token: str) -> None:
    """Abort cleanly if COLAB_API_TOKEN is missing."""
    if not token:
        print(
            f"Error: COLAB_API_TOKEN is missing in {ENV_PATH} (or environment). "
            "Set it before calling the Colab server.",
            file=sys.stderr,
        )
        raise SystemExit(1)


def colab_request(
    method: str,
    url: str,
    token: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 30,
) -> dict[str, Any]:
    """Perform an authenticated JSON HTTP request to the Colab server."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "User-Agent": "YT-Shorts-Studio-ColabRouter/2.0",
    }
    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    elif method.upper() == "POST":
        data = b"{}"
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url=url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_body = resp.read().decode("utf-8", errors="replace").strip()
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace").strip()
        except Exception:
            err_body = ""
        detail = redact_secret(err_body or exc.reason, token)
        raise RuntimeError(f"HTTP {exc.code} from Colab server: {detail}") from None
    except http.client.RemoteDisconnected:
        raise RuntimeError("Connection closed remotely by Colab server.") from None
    except urllib.error.URLError as exc:
        reason = redact_secret(str(exc.reason), token)
        raise RuntimeError(f"Failed to reach Colab server: {reason}") from None
    except TimeoutError:
        raise RuntimeError(f"Request to Colab server timed out after {timeout}s.") from None

    if not raw_body:
        return {}
    try:
        parsed = json.loads(raw_body)
    except json.JSONDecodeError:
        snippet = redact_secret(raw_body[:300], token)
        raise RuntimeError(f"Colab server returned non-JSON response: {snippet}") from None
    if not isinstance(parsed, dict):
        return {"result": parsed}
    return parsed


def output_media_dir(episode: str, media_type: str) -> Path:
    """Return per-episode `04_api_generated/<videos|images>/` directory."""
    return PROJECT_ROOT / "01_EPISODES" / episode / "04_api_generated" / MEDIA_CONFIG[media_type]["output_subdir"]


def format_rel(path: Path) -> str:
    """Display workspace-relative POSIX path when possible."""
    try:
        return path.resolve().relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


def print_quote_table(
    *,
    media_type: str,
    is_live: bool,
    episode: str,
    clip_stem: str,
    width: int,
    height: int,
    frames: int,
    steps: int,
    seed: int,
    ref_strength: float,
    frame_rate: float,
    ref_images: list[Path],
    bridge_dir: Path,
    base_url: str | None,
    token_configured: bool,
) -> None:
    """Print an ASCII quote table (safe on Windows cp1252/cp437 consoles)."""
    cfg = MEDIA_CONFIG[media_type]
    mode_label = (
        "CONFIRMED COLAB RUN ($0.00 GCP API)"
        if is_live
        else "DRY RUN - $0.00 SPENT (no request sent)"
    )
    out_subdir = cfg["output_subdir"]
    out_dir_display = f"01_EPISODES/{episode}/04_api_generated/{out_subdir}/"
    if media_type == "video":
        dims_display = (
            f"{width}x{height} | {frames} frames @ {frame_rate:g} fps | "
            f"ref_strength {ref_strength:g} | seed {seed}"
        )
        default_ref_label = "None (text-to-video)"
        name_label = "Clip"
    else:
        dims_display = f"{width}x{height} | {steps} steps | seed {seed}"
        default_ref_label = "None (text-to-image)"
        name_label = "Image name"

    if ref_images:
        ref_display = ", ".join(str(p) for p in ref_images)
    else:
        ref_display = default_ref_label

    if base_url:
        ep_status = f"Ready ({base_url})"
    else:
        ep_status = (
            f"Missing {cfg['endpoint_file']} "
            f'(click "Run all" in {cfg["notebook"]} {cfg["notebook_hint"]})'
        )
    token_status = "Configured (hidden)" if token_configured else "MISSING in .env"

    rows = [
        ("Type", media_type),
        ("Mode", mode_label),
        ("Model", cfg["model_label"]),
        ("Episode", episode),
        (name_label, clip_stem),
        ("Dimensions / Params", dims_display),
        ("Reference image(s)", ref_display),
        ("GCP API cost", "$0.00"),
        ("Estimated Colab usage", cfg["est_cu"]),
        ("Output folder", out_dir_display),
        ("Bridge directory", str(bridge_dir)),
        ("Endpoint status", ep_status),
        ("COLAB_API_TOKEN status", token_status),
    ]

    key_w = max(len(k) for k, _ in rows)
    val_w = max(len(v) for _, v in rows)
    border = f"+-{'-' * key_w}-+-{'-' * val_w}-+"
    title = cfg["quote_title"]

    print("\n" + border)
    print(f"| {title.center(key_w + val_w + 3)} |")
    print(border)
    for k, v in rows:
        print(f"| {k.ljust(key_w)} | {v.ljust(val_w)} |")
    print(border)


def _parse_int(value: Any) -> int | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.upper() == "N/A":
        return None
    try:
        return int(text)
    except ValueError:
        return None


def probe_media(path: Path, media_type: str) -> dict[str, Any]:
    """Measure real media dimensions (and video frame count) using ffprobe."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe not found on PATH; cannot verify output media.")

    cmd = [ffprobe, "-v", "error"]
    entries = "stream=width,height"
    if media_type == "video":
        cmd.append("-count_frames")
        entries = "stream=width,height,nb_read_frames,nb_frames,r_frame_rate"
    cmd.extend(["-select_streams", "v:0", "-show_entries", entries, "-of", "json", str(path)])

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffprobe failed on {path.name}: {(proc.stderr or proc.stdout).strip()}"
        )
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"ffprobe returned invalid JSON for {path.name}: {exc}") from None

    streams = data.get("streams") or []
    if not streams:
        raise RuntimeError(f"ffprobe found no video/image stream in {path.name}.")

    stream = streams[0]
    width = _parse_int(stream.get("width"))
    height = _parse_int(stream.get("height"))
    frames = None
    if media_type == "video":
        frames = _parse_int(stream.get("nb_read_frames"))
        if frames is None:
            frames = _parse_int(stream.get("nb_frames"))

    return {
        "width": width,
        "height": height,
        "frames": frames,
        "r_frame_rate": stream.get("r_frame_rate") if media_type == "video" else None,
    }


def verify_job_output(
    *,
    media_type: str,
    requested_width: int,
    requested_height: int,
    requested_frames: int | None,
    requested_refs: list[str],
    probed: dict[str, Any],
    status_resp: dict[str, Any],
) -> list[str]:
    """Compare ffprobe-measured output and server ref telemetry against the request."""
    mismatches: list[str] = []
    actual_w = probed.get("width")
    actual_h = probed.get("height")
    if actual_w != requested_width or actual_h != requested_height:
        mismatches.append(
            f"Resolution mismatch: requested {requested_width}x{requested_height}, "
            f"measured {actual_w}x{actual_h} via ffprobe."
        )

    if media_type == "video":
        actual_frames = probed.get("frames")
        if actual_frames != requested_frames:
            mismatches.append(
                f"Frame count mismatch: requested {requested_frames}, "
                f"measured {actual_frames} via ffprobe "
                f"(server reported {status_resp.get('actual_num_frames')!r})."
            )
        if requested_refs:
            used_ref = status_resp.get("used_ref_image")
            if used_ref != requested_refs[0]:
                mismatches.append(
                    f"Reference mismatch: requested {requested_refs[0]!r}, "
                    f"server reported used_ref_image={used_ref!r}."
                )
    else:
        if requested_refs:
            used_refs = status_resp.get("used_refs")
            if not isinstance(used_refs, list) or used_refs != requested_refs:
                mismatches.append(
                    f"Reference list mismatch: requested {requested_refs!r}, "
                    f"server reported used_refs={used_refs!r}."
                )
    return mismatches


def format_command(
    *,
    media_type: str,
    episode: str,
    raw_clip: str,
    width: int,
    height: int,
    frames: int,
    steps: int,
    seed: int,
    ref_strength: float,
    frame_rate: float,
    ref_images: list[Path],
    prompt: str,
    is_live: bool,
    token: str,
) -> str:
    """Build a reproducible CLI command string (never includes COLAB_API_TOKEN)."""
    parts = [
        "python",
        "scripts/colab_router.py",
        "--type",
        media_type,
        "--episode",
        episode,
        "--clip",
        raw_clip,
        "--width",
        str(width),
        "--height",
        str(height),
        "--seed",
        str(seed),
    ]
    if media_type == "video":
        parts.extend(
            [
                "--frames",
                str(frames),
                "--frame-rate",
                f"{frame_rate:g}",
                "--ref-strength",
                f"{ref_strength:g}",
            ]
        )
    else:
        parts.extend(["--steps", str(steps)])
    for ref in ref_images:
        parts.extend(["--ref-image", str(ref)])
    parts.extend(["--prompt", prompt])
    if is_live:
        parts.append("--confirm")
    cmd = " ".join(shlex.quote(p) for p in parts)
    return redact_secret(cmd, token)


def write_sidecar_json(
    sidecar_path: Path,
    payload: dict[str, Any],
    token: str,
) -> None:
    """Persist redacted run metadata beside the downloaded output file."""
    raw = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    sidecar_path.write_text(redact_secret(raw, token), encoding="utf-8")


def append_colab_spend_log(
    path: Path,
    *,
    media_type: str,
    episode: str,
    clip_stem: str,
    requested_width: int,
    requested_height: int,
    actual_width: int | None,
    actual_height: int | None,
    requested_frames: int | None,
    actual_frames: int | None,
    steps: int | None,
    frame_rate: float | None,
    ref_strength: float | None,
    requested_refs: list[str],
    used_refs: list[str],
    seed: int,
    job_id: str,
    output_rel_path: str,
    verification_passed: bool,
    mismatches: list[str],
) -> dict[str, Any]:
    """Append a $0.00 Colab Pro run entry while preserving API spend totals."""
    cfg = MEDIA_CONFIG[media_type]
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        calls = list(data.get("calls", []))
        credit_slice = float(data.get("credit_slice_usd", DEFAULT_CREDIT_SLICE_USD))
    else:
        calls = []
        credit_slice = DEFAULT_CREDIT_SLICE_USD

    actual_res = (
        f"{actual_width}x{actual_height}"
        if actual_width is not None and actual_height is not None
        else "unknown"
    )
    entry: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "episode": episode,
        "media_type": media_type,
        "model": cfg["model_id"],
        "provider": cfg["provider"],
        "clip": clip_stem,
        "count": 1,
        "est_usd": 0.0,
        "est_colab_cu": cfg["est_cu_short"],
        "requested_resolution": f"{requested_width}x{requested_height}",
        "actual_resolution": actual_res,
    }
    if media_type == "video":
        entry["requested_frames"] = requested_frames
        entry["actual_frames"] = actual_frames
        entry["frame_rate"] = frame_rate
        entry["ref_image_strength"] = ref_strength
    elif steps is not None:
        entry["steps"] = steps
    entry["requested_refs"] = requested_refs
    entry["used_refs"] = used_refs
    entry["seed"] = seed
    entry["job_id"] = job_id
    entry["outputs"] = [output_rel_path]
    entry["verification_passed"] = verification_passed
    if mismatches:
        entry["mismatches"] = mismatches

    calls.append(entry)
    ledger = {
        "credit_slice_usd": credit_slice,
        "total_spent_usd": round(sum(float(c.get("est_usd", 0.0)) for c in calls), 4),
        "calls": calls,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
    return ledger


def wait_for_synced_file(src_path: Path, timeout_seconds: int = SYNC_TIMEOUT_SECONDS) -> bool:
    """Wait up to timeout_seconds for Google Drive to sync a non-empty stable file."""
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if src_path.is_file():
            try:
                size_before = src_path.stat().st_size
                if size_before > 0:
                    time.sleep(1.0)
                    if src_path.is_file() and src_path.stat().st_size == size_before:
                        return True
            except OSError:
                pass
        time.sleep(2.0)
    return False


def cmd_check(bridge_dir: Path, token: str, media_type: str) -> int:
    cfg = MEDIA_CONFIG[media_type]
    require_token(token)
    base_url = require_endpoint_url(bridge_dir, media_type)
    print(f"Checking Colab {media_type} server ({cfg['gpu_label']}) health: {base_url}/health")
    try:
        health = colab_request("GET", f"{base_url}/health", token, timeout=20)
    except RuntimeError as exc:
        print(f"Health check failed: {exc}", file=sys.stderr)
        return 1

    print(f"\nColab {media_type.upper()} Server Status ({cfg['model_label']}):")
    if not health:
        print("  status: ok (empty JSON response)")
        return 0
    for key, val in health.items():
        formatted = json.dumps(val) if isinstance(val, (dict, list)) else str(val)
        print(f"  {key}: {redact_secret(formatted, token)}")
    return 0


def cmd_shutdown(bridge_dir: Path, token: str, media_type: str) -> int:
    cfg = MEDIA_CONFIG[media_type]
    require_token(token)
    base_url = require_endpoint_url(bridge_dir, media_type)
    print(
        f"Sending shutdown signal to Colab {media_type} server ({cfg['gpu_label']}): "
        f"{base_url}/shutdown"
    )
    try:
        resp = colab_request("POST", f"{base_url}/shutdown", token, timeout=20)
    except RuntimeError as exc:
        msg = str(exc).lower()
        if "closed remotely" in msg or "connection reset" in msg or "eof" in msg:
            print(
                f"Shutdown signal sent to {media_type} server (Colab closed the connection "
                "while executing runtime.unassign()). Compute Units will stop accruing shortly."
            )
            return 0
        print(f"Shutdown request failed: {exc}", file=sys.stderr)
        return 1

    print(f"Shutdown signal acknowledged by Colab {media_type} server.")
    if resp:
        for key, val in resp.items():
            print(f"  {key}: {redact_secret(str(val), token)}")
    print("Verify in Colab that the runtime disconnected to confirm Compute Units stopped.")
    return 0


def cmd_generate(args: argparse.Namespace, bridge_dir: Path, token: str) -> int:
    media_type = args.type
    cfg = MEDIA_CONFIG[media_type]

    missing: list[str] = []
    if not args.episode or not args.episode.strip():
        missing.append("--episode")
    if not args.clip or not args.clip.strip():
        missing.append("--clip")
    if not args.prompt or not args.prompt.strip():
        missing.append("--prompt")
    if missing:
        print(f"Error: Missing required argument(s): {', '.join(missing)}", file=sys.stderr)
        return 2

    width = args.width if args.width is not None else int(cfg["default_width"])
    height = args.height if args.height is not None else int(cfg["default_height"])
    dim_multiple = int(cfg["dim_multiple"])

    if width <= 0 or height <= 0:
        print("Error: --width and --height must be positive integers.", file=sys.stderr)
        return 2
    if width % dim_multiple != 0 or height % dim_multiple != 0:
        print(
            f"Error: --width ({width}) and --height ({height}) must be multiples of "
            f"{dim_multiple} for {media_type} mode "
            f"(default: {cfg['default_width']}x{cfg['default_height']}).",
            file=sys.stderr,
        )
        return 2

    if media_type == "video":
        if args.frames < 25 or args.frames > 257 or (args.frames - 1) % 8 != 0:
            print(
                f"Error: --frames ({args.frames}) must satisfy (frames - 1) % 8 == 0 "
                "and be in range 25-257 (e.g. 97, 121, 145, 193, 241).",
                file=sys.stderr,
            )
            return 2
        if not (0.1 <= args.ref_strength <= 1.0):
            print(
                f"Error: --ref-strength ({args.ref_strength}) must be between 0.1 and 1.0.",
                file=sys.stderr,
            )
            return 2
        if args.frame_rate <= 0:
            print(
                f"Error: --frame-rate ({args.frame_rate}) must be a positive number.",
                file=sys.stderr,
            )
            return 2
    if media_type == "image" and (args.steps < 4 or args.steps > 16):
        print(
            f"Error: --steps ({args.steps}) must be between 4 and 16 for FLUX 3 Image Klein.",
            file=sys.stderr,
        )
        return 2

    episode = args.episode.strip()
    raw_clip = args.clip.strip()
    clip_stem = Path(raw_clip).stem
    if not clip_stem:
        print("Error: Invalid --clip name.", file=sys.stderr)
        return 2
    prompt = args.prompt.strip()

    ref_images: list[Path] = []
    if args.ref_image:
        if media_type == "video" and len(args.ref_image) > 1:
            print(
                "Error: --type video accepts at most one --ref-image "
                "(repeatable --ref-image is supported for --type image).",
                file=sys.stderr,
            )
            return 2
        if media_type == "image" and len(args.ref_image) > 10:
            print(
                f"Error: --type image supports at most 10 --ref-image inputs "
                f"(FLUX 3 Image Klein limit); received {len(args.ref_image)}.",
                file=sys.stderr,
            )
            return 2
        for raw_ref in args.ref_image:
            candidate = Path(raw_ref.strip())
            if not candidate.is_file():
                print(f"Error: Reference image not found: {candidate}", file=sys.stderr)
                return 1
            ref_images.append(candidate)

    is_live = bool(args.confirm) and not bool(args.dry_run)
    base_url = load_endpoint_url(bridge_dir, media_type)

    print_quote_table(
        media_type=media_type,
        is_live=is_live,
        episode=episode,
        clip_stem=clip_stem,
        width=width,
        height=height,
        frames=args.frames,
        steps=args.steps,
        seed=args.seed,
        ref_strength=args.ref_strength,
        frame_rate=args.frame_rate,
        ref_images=ref_images,
        bridge_dir=bridge_dir,
        base_url=base_url,
        token_configured=bool(token),
    )

    command_str = format_command(
        media_type=media_type,
        episode=episode,
        raw_clip=raw_clip,
        width=width,
        height=height,
        frames=args.frames,
        steps=args.steps,
        seed=args.seed,
        ref_strength=args.ref_strength,
        frame_rate=args.frame_rate,
        ref_images=ref_images,
        prompt=prompt,
        is_live=is_live,
        token=token,
    )
    print(f"Command: {command_str}")

    prompt_preview = prompt if len(prompt) <= 180 else prompt[:177] + "..."
    print(f"Prompt: {prompt_preview}")
    if media_type == "video":
        preview_ref_name = (
            f"{episode}_{clip_stem}_{ref_images[0].name}" if ref_images else None
        )
        print(
            f"Video payload fields: num_frames={args.frames}, "
            f"frame_rate={args.frame_rate:g}, "
            f"ref_image_strength={args.ref_strength:g}, "
            f"ref_image_filename={preview_ref_name!r}"
        )

    if not is_live:
        print(
            "\nNo request was sent. Re-run with --confirm after explicit user approval."
        )
        return 0

    require_token(token)
    if not base_url:
        base_url = require_endpoint_url(bridge_dir, media_type)

    copied_ref_names: list[str] = []
    if ref_images:
        inputs_dir = bridge_dir / "inputs"
        inputs_dir.mkdir(parents=True, exist_ok=True)
        for idx, ref_path in enumerate(ref_images, start=1):
            if media_type == "video":
                ref_filename = f"{episode}_{clip_stem}_{ref_path.name}"
            else:
                ref_filename = f"{episode}_{clip_stem}_ref{idx}_{ref_path.name}"
            dest_ref = inputs_dir / ref_filename
            shutil.copy2(ref_path, dest_ref)
            copied_ref_names.append(ref_filename)
            print(f"Copied reference image to bridge input: {dest_ref}")

    if media_type == "video":
        submit_payload: dict[str, Any] = {
            "episode": episode,
            "clip": clip_stem,
            "clip_name": raw_clip,
            "prompt": prompt,
            "width": width,
            "height": height,
            "num_frames": args.frames,
            "frame_rate": args.frame_rate,
            "seed": args.seed,
            "ref_image_filename": copied_ref_names[0] if copied_ref_names else None,
            "ref_image_strength": args.ref_strength,
        }
    else:
        submit_payload = {
            "episode": episode,
            "clip": clip_stem,
            "image_name": raw_clip,
            "prompt": prompt,
            "width": width,
            "height": height,
            "steps": args.steps,
            "seed": args.seed,
            "ref_images": copied_ref_names,
        }

    print(f"\nSubmitting {media_type} job to {base_url}/submit ...")
    try:
        submit_resp = colab_request("POST", f"{base_url}/submit", token, payload=submit_payload, timeout=60)
    except RuntimeError as exc:
        print(f"Submit failed: {exc}", file=sys.stderr)
        return 1

    job_id = str(submit_resp.get("job_id") or submit_resp.get("id") or "").strip()
    if not job_id:
        print(
            f"Error: Colab server did not return a 'job_id' (response: {redact_secret(json.dumps(submit_resp), token)})",
            file=sys.stderr,
        )
        return 1

    poll_interval = float(cfg["poll_interval"])
    print(f"Job submitted: {job_id} (polling every {poll_interval:g}s)")
    encoded_job_id = urllib.parse.quote(job_id, safe="")
    poll_deadline = time.monotonic() + JOB_POLL_TIMEOUT_SECONDS
    status_resp: dict[str, Any] = {}

    while True:
        time.sleep(poll_interval)
        if time.monotonic() >= poll_deadline:
            print(
                f"Error: Timed out waiting for job '{job_id}' after {JOB_POLL_TIMEOUT_SECONDS}s.",
                file=sys.stderr,
            )
            return 1
        try:
            status_resp = colab_request(
                "GET", f"{base_url}/status/{encoded_job_id}", token, timeout=30
            )
        except RuntimeError as exc:
            print(f"Warning: Status poll error ({exc}); retrying...", file=sys.stderr)
            continue

        status_raw = str(status_resp.get("status") or "unknown").strip()
        status_lower = status_raw.lower()
        progress = status_resp.get("progress")
        msg = status_resp.get("message") or status_resp.get("stage")
        used_ref_image = status_resp.get("used_ref_image")
        actual_num_frames = status_resp.get("actual_num_frames")
        extras = []
        if progress is not None:
            extras.append(f"progress={progress}")
        if used_ref_image is not None:
            extras.append(f"used_ref_image={redact_secret(str(used_ref_image), token)}")
        if actual_num_frames is not None:
            extras.append(f"actual_num_frames={actual_num_frames}")
        if msg:
            extras.append(redact_secret(str(msg), token))
        suffix = f" ({', '.join(extras)})" if extras else ""
        print(f"  [{datetime.now().strftime('%H:%M:%S')}] status={status_raw}{suffix}")

        if status_lower in ("done", "completed", "succeeded"):
            if used_ref_image is not None or actual_num_frames is not None:
                print(
                    f"Status telemetry: used_ref_image={used_ref_image!r}, "
                    f"actual_num_frames={actual_num_frames!r}"
                )
            break
        if status_lower in ("error", "failed"):
            err_detail = redact_secret(
                str(status_resp.get("error") or status_resp.get("detail") or status_resp),
                token,
            )
            print(f"Error: Colab job '{job_id}' failed: {err_detail}", file=sys.stderr)
            return 1

    raw_output_name = str(
        status_resp.get("output_filename")
        or status_resp.get("filename")
        or f"{clip_stem}{cfg['default_ext']}"
    ).strip()
    output_filename = Path(raw_output_name).name
    out_subdir = str(cfg["output_subdir"])
    bridge_output_path = bridge_dir / "outputs" / out_subdir / output_filename

    print(
        f"\nJob done. Waiting up to {SYNC_TIMEOUT_SECONDS}s for Google Drive sync: "
        f"{bridge_output_path}"
    )
    if not wait_for_synced_file(bridge_output_path, timeout_seconds=SYNC_TIMEOUT_SECONDS):
        print(
            f"Error: Output file did not sync within {SYNC_TIMEOUT_SECONDS}s: "
            f"{bridge_output_path}",
            file=sys.stderr,
        )
        return 1

    dest_dir = output_media_dir(episode, media_type)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / output_filename
    shutil.copy2(bridge_output_path, dest_path)
    dest_rel = format_rel(dest_path)

    try:
        probed = probe_media(dest_path, media_type)
    except RuntimeError as exc:
        print(f"Error: Failed to inspect downloaded {media_type}: {exc}", file=sys.stderr)
        return 1

    mismatches = verify_job_output(
        media_type=media_type,
        requested_width=width,
        requested_height=height,
        requested_frames=args.frames if media_type == "video" else None,
        requested_refs=copied_ref_names,
        probed=probed,
        status_resp=status_resp,
    )
    mismatches = [redact_secret(m, token) for m in mismatches]
    verification_passed = not mismatches

    if media_type == "video":
        server_used_ref = status_resp.get("used_ref_image")
        used_refs_list = [str(server_used_ref)] if server_used_ref else []
    else:
        raw_used_refs = status_resp.get("used_refs")
        used_refs_list = [str(r) for r in raw_used_refs] if isinstance(raw_used_refs, list) else []

    sidecar_path = dest_path.with_suffix(".json")
    sidecar_payload: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "command": command_str,
        "media_type": media_type,
        "episode": episode,
        "clip": clip_stem,
        "job_id": job_id,
        "output_file": output_filename,
        "requested": {
            "width": width,
            "height": height,
            "frames": args.frames if media_type == "video" else None,
            "steps": args.steps if media_type == "image" else None,
            "seed": args.seed,
            "frame_rate": args.frame_rate if media_type == "video" else None,
            "ref_strength": args.ref_strength if media_type == "video" else None,
            "ref_images": copied_ref_names,
            "prompt": prompt,
        },
        "actual": {
            "width": probed.get("width"),
            "height": probed.get("height"),
            "frames": probed.get("frames"),
            "r_frame_rate": probed.get("r_frame_rate"),
            "server_actual_num_frames": status_resp.get("actual_num_frames"),
            "used_ref_image": status_resp.get("used_ref_image"),
            "used_refs": status_resp.get("used_refs"),
            "final_caption": status_resp.get("final_caption"),
            "server_status": status_resp.get("status"),
        },
        "verification_passed": verification_passed,
        "mismatches": mismatches,
    }
    write_sidecar_json(sidecar_path, sidecar_payload, token)

    append_colab_spend_log(
        SPEND_LOG_PATH,
        media_type=media_type,
        episode=episode,
        clip_stem=clip_stem,
        requested_width=width,
        requested_height=height,
        actual_width=probed.get("width"),
        actual_height=probed.get("height"),
        requested_frames=args.frames if media_type == "video" else None,
        actual_frames=probed.get("frames"),
        steps=args.steps if media_type == "image" else None,
        frame_rate=args.frame_rate if media_type == "video" else None,
        ref_strength=args.ref_strength if media_type == "video" else None,
        requested_refs=copied_ref_names,
        used_refs=used_refs_list,
        seed=args.seed,
        job_id=job_id,
        output_rel_path=dest_rel,
        verification_passed=verification_passed,
        mismatches=mismatches,
    )

    print(f"\nSaved {media_type} to: {dest_rel}")
    print(f"Saved sidecar metadata to: {format_rel(sidecar_path)}")
    print(f"Logged $0.00 Colab ({cfg['gpu_label']}) run to: {format_rel(SPEND_LOG_PATH)}")
    if media_type == "video":
        print(
            f"ffprobe check: {probed.get('width')}x{probed.get('height')}, "
            f"requested_frames={args.frames}, actual_frames={probed.get('frames')}"
        )
    else:
        print(f"ffprobe check: {probed.get('width')}x{probed.get('height')}")

    if mismatches:
        print("\nVERIFICATION FAILED (hard stop):", file=sys.stderr)
        for m in mismatches:
            print(f"  - {m}", file=sys.stderr)
        return 1

    print(
        "\nReminder: When you finish your Colab batch, run:\n"
        f"  python scripts/colab_router.py --type {media_type} --shutdown\n"
        "to unassign the Colab runtime and stop consuming Compute Units immediately."
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Approval-gated router for on-demand Google Colab Pro servers "
            "(LTX-2.5 video on A100 / FLUX 3 Image Klein on L4) via Google Drive Bridge "
            "(stdlib only)."
        )
    )
    parser.add_argument(
        "--type",
        choices=("video", "image"),
        default="video",
        help="Target Colab server: 'video' (LTX-2.5 A100, default) or 'image' (FLUX 3 Image Klein L4).",
    )

    mode_group = parser.add_argument_group("Server control modes")
    mode_group.add_argument(
        "--check",
        action="store_true",
        help="Call GET {base_url}/health and print server/GPU status (respects --type).",
    )
    mode_group.add_argument(
        "--shutdown",
        action="store_true",
        help="Call POST {base_url}/shutdown to run runtime.unassign() and save Compute Units (respects --type).",
    )

    gen_group = parser.add_argument_group("Generation (dry-run by default)")
    gen_group.add_argument("--episode", help="Episode folder name under 01_EPISODES/.")
    gen_group.add_argument("--clip", help="Clip or image identifier (e.g. 01_hook or char_ref_01).")
    gen_group.add_argument("--prompt", help="English LTX-2.5 or FLUX 3 Image Klein prompt.")
    gen_group.add_argument(
        "--width",
        type=int,
        default=None,
        help="Width (default: 576 multiple of 64 for video; 864 multiple of 16 for image).",
    )
    gen_group.add_argument(
        "--height",
        type=int,
        default=None,
        help="Height (default: 1024 multiple of 64 for video; 1536 multiple of 16 for image).",
    )
    gen_group.add_argument(
        "--frames",
        type=int,
        default=121,
        help="Video frame count for --type video (must satisfy (frames - 1) %% 8 == 0, range 25-257, default: 121).",
    )
    gen_group.add_argument(
        "--steps",
        type=int,
        default=16,
        help="Diffusion step count for --type image (range 4-16, default: 16 for FLUX 3 Image Klein).",
    )
    gen_group.add_argument(
        "--ref-strength",
        type=float,
        default=1.0,
        help="Reference image conditioning strength for --type video (0.1-1.0, default: 1.0).",
    )
    gen_group.add_argument(
        "--frame-rate",
        type=float,
        default=24.0,
        help="Video frame rate for --type video (default: 24.0).",
    )
    gen_group.add_argument("--seed", type=int, default=42, help="Random seed (default: 42).")
    gen_group.add_argument(
        "--ref-image",
        action="append",
        default=None,
        help="Optional local reference image path (up to 10 repeatable refs for --type image; 1 max for --type video).",
    )

    safety_group = parser.add_argument_group("Safety gate")
    safety_group.add_argument(
        "--dry-run",
        action="store_true",
        help="Print cost/budget quote and exit without sending any request (default).",
    )
    safety_group.add_argument(
        "--confirm",
        action="store_true",
        help="Explicit approval flag required to submit a job to Colab.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    env_map = load_dotenv_file(ENV_PATH)
    bridge_dir, token = get_config(env_map)

    if args.check:
        return cmd_check(bridge_dir, token, args.type)
    if args.shutdown:
        return cmd_shutdown(bridge_dir, token, args.type)
    if args.episode or args.clip or args.prompt or args.ref_image:
        return cmd_generate(args, bridge_dir, token)

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
