#!/usr/bin/env python3
"""
YouTube Shorts Zero-Waste Pipeline (Windows 11 / Google Antigravity)
====================================================================
Local $0-cost studio utilities + strictly guarded Gemini API cost estimator:
  1. `new-episode` : Scaffold a new episode folder (00_prompts, 01_refs,
                     02_raw_clips, 02_voice, 03_final_export,
                     04_api_generated/{images,videos}) and register it in STUDIO_MAP.md.
  2. `estimate`    : Calculate exact token & USD cost for Gemini Omni 1.2 Flash
                     BEFORE spending a single cent of your $100 API credits.
  3. `stitch`      : Combine numbered clips (from Flow / AI Studio / Colab) into
                     a 1080x1920 (9:16) YouTube Short via local FFmpeg ($0 cost),
                     with optional background music and Whisper auto-captions.

Requirements (Windows 11):
  - Python 3.10+
  - FFmpeg (`winget install Gyan.FFmpeg`) for `stitch`
  - Optional: `pip install faster-whisper` for `--captions` ($0 local subtitles)
"""

import argparse
import math
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

# Verified Gemini Omni 1.2 Flash Paid API rates (USD)
INPUT_PRICE_PER_1M = 1.50
VIDEO_OUTPUT_PRICE_PER_1M = 12.00
TOKENS_PER_REF_IMAGE = 259

TOKENS_PER_SECOND = {
    "360p": 1931,
    "720p": 5792,
    "1080p": 8688,
    "4k": 17376,
}


def estimate_clip_cost(
    duration_sec: int,
    resolution: str,
    prompt_words: int = 350,
    ref_images: int = 4,
    clips: int = 1,
) -> dict:
    """Estimate exact tokens and USD cost for Omni 1.2 Flash API calls."""
    res = resolution.lower()
    if res not in TOKENS_PER_SECOND:
        raise ValueError(f"Unsupported resolution '{resolution}'. Choose from: {', '.join(TOKENS_PER_SECOND)}")
    if not (3 <= duration_sec <= 15):
        raise ValueError("Duration must be between 3 and 15 seconds for Omni 1.2 Flash.")
    if not (0 <= ref_images <= 6):
        raise ValueError("Omni 1.2 Flash supports 0 to 6 reference images per request.")

    # ~1.35 tokens per English word
    prompt_tokens = math.ceil(prompt_words * 1.35)
    image_tokens = ref_images * TOKENS_PER_REF_IMAGE
    input_tokens_per_clip = prompt_tokens + image_tokens
    output_tokens_per_clip = duration_sec * TOKENS_PER_SECOND[res]

    input_cost_per_clip = (input_tokens_per_clip / 1_000_000) * INPUT_PRICE_PER_1M
    output_cost_per_clip = (output_tokens_per_clip / 1_000_000) * VIDEO_OUTPUT_PRICE_PER_1M
    total_per_clip = input_cost_per_clip + output_cost_per_clip
    grand_total = total_per_clip * clips

    return {
        "resolution": res,
        "duration_sec": duration_sec,
        "clips": clips,
        "input_tokens_per_clip": input_tokens_per_clip,
        "output_tokens_per_clip": output_tokens_per_clip,
        "input_cost_per_clip": input_cost_per_clip,
        "output_cost_per_clip": output_cost_per_clip,
        "total_per_clip": total_per_clip,
        "grand_total": grand_total,
    }


def cmd_new_episode(args: argparse.Namespace) -> int:
    """Create a standardized episode folder and register it in STUDIO_MAP.md."""
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", args.name.strip()).strip("_")
    if not slug:
        print("[ERROR] Invalid episode name.")
        return 1

    root = Path(args.root).resolve()
    ep_dir = root / "01_EPISODES" / slug
    subfolders = [
        "00_prompts",
        "01_refs",
        "02_raw_clips",
        "02_voice",
        "03_final_export",
        "04_api_generated/images",
        "04_api_generated/videos",
    ]

    if ep_dir.exists() and not args.force:
        print(f"[INFO] Episode folder already exists: {ep_dir}")
        return 0

    for sub in subfolders:
        (ep_dir / sub).mkdir(parents=True, exist_ok=True)

    pack_file = ep_dir / "00_prompts" / "prompt_pack.md"
    if not pack_file.exists():
        pack_file.write_text(
            f"# {slug}\n\n"
            f"- **Date:** {date.today().isoformat()}\n"
            f"- **Style:** {args.style}\n"
            f"- **Target Format:** 9:16, 1080x1920, 24 fps\n"
            f"- **Status:** IDEA\n\n"
            f"## 1. Scenario & Shot Plan\n\n"
            f"(Run `/yt-shorts-director` in Antigravity to populate this pack.)\n\n"
            f"## 2. Nano Banana 3 Reference Prompts (`01_refs/`)\n\n"
            f"## 3. Master Video Prompts (`02_raw_clips/`)\n\n"
            f"## 4. YouTube Packaging (Title, Description, Hashtags, Thumbnail)\n",
            encoding="utf-8",
        )

    studio_map = root / "STUDIO_MAP.md"
    if studio_map.is_file():
        content = studio_map.read_text(encoding="utf-8")
        if slug not in content:
            row = f"| `{slug}` | {args.style} | IDEA | `01_EPISODES/{slug}/` |\n"
            marker = "<!-- EPISODE_ROWS_END -->"
            if marker in content:
                content = content.replace(marker, row + marker, 1)
            else:
                content = content.rstrip() + "\n" + row
            studio_map.write_text(content, encoding="utf-8")
            print(f"[UPDATED] Registered '{slug}' in STUDIO_MAP.md")

    print(f"[DONE] Episode scaffold ready: {ep_dir}")
    for sub in subfolders:
        print(f"  - {ep_dir / sub}")
    return 0


def cmd_estimate(args: argparse.Namespace) -> int:
    stats = estimate_clip_cost(
        duration_sec=args.duration,
        resolution=args.resolution,
        prompt_words=args.words,
        ref_images=args.images,
        clips=args.clips,
    )
    print("\n=== Gemini Omni 1.2 Flash Cost Estimate (DRY RUN - $0.00 SPENT) ===")
    print(f"Clips          : {stats['clips']} x {stats['duration_sec']}s @ {stats['resolution']}")
    print(f"Input / clip   : {stats['input_tokens_per_clip']:,} tokens (${stats['input_cost_per_clip']:.4f})")
    print(f"Output / clip  : {stats['output_tokens_per_clip']:,} tokens (${stats['output_cost_per_clip']:.4f})")
    print(f"Cost / clip    : ${stats['total_per_clip']:.4f}")
    print(f"TOTAL ESTIMATE : ${stats['grand_total']:.2f} USD")
    if stats["grand_total"] > args.max_cost:
        print(f"[BLOCKED] Exceeds safety cap of ${args.max_cost:.2f}! Reduce clips/resolution or raise --max-cost.")
        return 2
    remaining = max(0.0, 100.0 - stats["grand_total"])
    print(f"Safety cap     : OK (under ${args.max_cost:.2f} | ~${remaining:.2f} left out of $100)")
    print("Tip: Test prompts at 360p in Flow (free 1080p upscale <=10s) or AI Studio Pro quota first.\n")
    return 0


def _format_ass_time(seconds: float) -> str:
    """Format seconds as H:MM:SS.cc for ASS subtitle files."""
    seconds = max(0.0, seconds)
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    cs = int(round((seconds - math.floor(seconds)) * 100))
    if cs >= 100:
        secs += 1
        cs = 0
    return f"{hrs}:{mins:02d}:{secs:02d}.{cs:02d}"


def _escape_ffmpeg_filter_path(path: Path) -> str:
    """Escape a file path for FFmpeg's ass= filter (works on Windows & POSIX)."""
    posix = path.resolve().as_posix()
    # Escape drive-letter colon on Windows (e.g. C:/... -> C\:/...) and single quotes
    posix = posix.replace(":", "\\:").replace("'", "\\'")
    return posix


def generate_ass_captions(video_path: Path, ass_path: Path, model_size: str = "base") -> bool:
    """Transcribe video audio locally with faster-whisper ($0) into Shorts-styled ASS captions."""
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        print("[ERROR] 'faster-whisper' is not installed. Run: pip install faster-whisper")
        return False

    print(f"Transcribing audio locally with faster-whisper ({model_size}) [$0.00]...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(video_path), word_timestamps=True, language="en")

    # Styled for 1080x1920 YouTube Shorts safe zone (bottom-center above YouTube UI)
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "WrapStyle: 2\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Shorts,Arial,74,&H00FFFFFF,&H0000D7FF,&H00000000,&H80000000,"
        "-1,0,0,0,100,100,0,0,1,6,3,2,80,80,360,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events = []
    for seg in segments:
        words = getattr(seg, "words", None) or []
        if not words:
            text = seg.text.strip().upper()
            if text:
                events.append(
                    f"Dialogue: 0,{_format_ass_time(seg.start)},{_format_ass_time(seg.end)},Shorts,,0,0,0,,{text}"
                )
            continue

        # Chunk into punchy 3-word Shorts captions with yellow highlight on active word
        chunk_size = 3
        for i in range(0, len(words), chunk_size):
            chunk = words[i : i + chunk_size]
            for active_idx, active_word in enumerate(chunk):
                start = active_word.start
                end = active_word.end
                parts = []
                for j, w in enumerate(chunk):
                    clean = w.word.strip().upper().replace("{", "").replace("}", "")
                    if j == active_idx:
                        parts.append(r"{\c&H0000D7FF&}" + clean + r"{\c&H00FFFFFF&}")
                    else:
                        parts.append(clean)
                line = " ".join(parts).strip()
                if line and end > start:
                    events.append(
                        f"Dialogue: 0,{_format_ass_time(start)},{_format_ass_time(end)},Shorts,,0,0,0,,{line}"
                    )

    if not events:
        print("[WARN] No speech detected for captions; skipping subtitle burn-in.")
        return False

    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    print(f"Generated {len(events)} caption cues -> {ass_path.name}")
    return True


def cmd_stitch(args: argparse.Namespace) -> int:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("[ERROR] FFmpeg not found in PATH. Install on Windows with: winget install Gyan.FFmpeg")
        return 1

    input_dir = Path(args.input_dir)
    if not input_dir.is_dir():
        print(f"[ERROR] Input folder not found: {input_dir}")
        return 1

    clips = sorted(
        p for p in input_dir.iterdir()
        if p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"}
    )
    if not clips:
        print(f"[ERROR] No video files found in: {input_dir}")
        return 1

    print(f"Found {len(clips)} clips to stitch ($0.00 API cost):")
    for idx, c in enumerate(clips, 1):
        print(f"  {idx}. {c.name}")

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        norm_files = []

        # Normalize every clip to 1080x1920 (9:16), 24fps, stereo 48kHz AAC
        for idx, clip in enumerate(clips):
            norm = tmp / f"norm_{idx:03d}.mp4"
            vf = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,fps=24,format=yuv420p"
            )
            cmd = [
                ffmpeg, "-y", "-i", str(clip),
                "-vf", vf,
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                str(norm),
            ]
            print(f"Normalizing {clip.name}...")
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                print(f"[ERROR] FFmpeg failed on {clip.name}:\n{res.stderr[-500:]}")
                return 1
            norm_files.append(norm)

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text(
            "\n".join(f"file '{f.as_posix()}'" for f in norm_files),
            encoding="utf-8",
        )

        stitched = tmp / "stitched.mp4" if (args.music or args.captions) else output_path
        concat_cmd = [
            ffmpeg, "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            str(stitched),
        ]
        print("Stitching clips together...")
        res = subprocess.run(concat_cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[ERROR] FFmpeg concat failed:\n{res.stderr[-500:]}")
            return 1

        current_video = stitched

        if args.captions:
            ass_path = tmp / "captions.ass"
            if generate_ass_captions(current_video, ass_path, model_size=args.whisper_model):
                captioned = tmp / "captioned.mp4" if args.music else output_path
                ass_escaped = _escape_ffmpeg_filter_path(ass_path)
                cap_cmd = [
                    ffmpeg, "-y", "-i", str(current_video),
                    "-vf", f"ass='{ass_escaped}'",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-c:a", "copy",
                    str(captioned),
                ]
                print("Burning Shorts captions into video...")
                res = subprocess.run(cap_cmd, capture_output=True, text=True)
                if res.returncode != 0:
                    print(f"[ERROR] Caption burn-in failed:\n{res.stderr[-500:]}")
                    return 1
                current_video = captioned
            elif not args.music:
                shutil.copy2(current_video, output_path)
                current_video = output_path

        if args.music:
            music_path = Path(args.music)
            if not music_path.is_file():
                print(f"[ERROR] Music file not found: {music_path}")
                return 1
            print(f"Mixing background music ({music_path.name}) at volume {args.music_vol}...")
            mix_cmd = [
                ffmpeg, "-y",
                "-i", str(current_video),
                "-stream_loop", "-1", "-i", str(music_path),
                "-filter_complex",
                f"[1:a]volume={args.music_vol}[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest",
                str(output_path),
            ]
            res = subprocess.run(mix_cmd, capture_output=True, text=True)
            if res.returncode != 0:
                print(f"[ERROR] Music mixing failed:\n{res.stderr[-500:]}")
                return 1

    print(f"\n[DONE] YouTube Short ready: {output_path.resolve()}")
    return 0


def confirm_paid_spend(estimated_usd: float, max_cost: float) -> bool:
    """Reusable safety gate for any future paid Gemini API script."""
    if estimated_usd > max_cost:
        print(f"[BLOCKED] Estimated cost ${estimated_usd:.2f} exceeds --max-cost ${max_cost:.2f}.")
        return False
    answer = input(
        f"CONFIRM PAID API CALL: This will spend ~${estimated_usd:.2f} from your $100 credits. "
        "Type YES to proceed: "
    ).strip()
    return answer == "YES"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-Waste YouTube Shorts Pipeline (Scaffold + Cost Estimator + FFmpeg/Whisper Stitcher)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new-episode", help="Create a new episode folder and register it in STUDIO_MAP.md")
    p_new.add_argument("name", help="Episode folder name (e.g. EP02_moroccan_cat)")
    p_new.add_argument("--style", default="3D Animation", help="Visual style (3D Animation or Realistic/Cinematic)")
    p_new.add_argument("--root", default=".", help="Studio root folder (default: current directory)")
    p_new.add_argument("--force", action="store_true", help="Recreate missing subfolders if episode already exists")
    p_new.set_defaults(func=cmd_new_episode)

    p_est = sub.add_parser("estimate", help="Estimate exact Omni 1.2 Flash API cost (dry run, $0 spent)")
    p_est.add_argument("--duration", type=int, default=10, help="Clip duration in seconds (3-15, default: 10)")
    p_est.add_argument("--resolution", default="720p", choices=["360p", "720p", "1080p", "4k"], help="Target resolution")
    p_est.add_argument("--clips", type=int, default=4, help="Number of clips in your Short (default: 4)")
    p_est.add_argument("--words", type=int, default=350, help="Approx prompt word count (default: 350)")
    p_est.add_argument("--images", type=int, default=4, help="Reference images per clip (0-6, default: 4)")
    p_est.add_argument("--max-cost", type=float, default=3.00, help="Hard safety cap in USD (default: 3.00)")
    p_est.set_defaults(func=cmd_estimate)

    p_stitch = sub.add_parser("stitch", help="Stitch clips in a folder into a 1080x1920 9:16 YouTube Short ($0 cost)")
    p_stitch.add_argument("--input-dir", required=True, help="Folder containing numbered clips (e.g. 01_hook.mp4)")
    p_stitch.add_argument("--output", default="output/short_final.mp4", help="Output MP4 path")
    p_stitch.add_argument("--music", default=None, help="Optional background music MP3/WAV path")
    p_stitch.add_argument("--music-vol", type=float, default=0.12, help="Background music volume (default: 0.12)")
    p_stitch.add_argument("--captions", action="store_true", help="Burn local Whisper auto-captions ($0)")
    p_stitch.add_argument("--whisper-model", default="base", help="Whisper model size: tiny, base, small (default: base)")
    p_stitch.set_defaults(func=cmd_stitch)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())