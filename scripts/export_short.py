#!/usr/bin/env python3
"""
Reproducible YouTube Shorts & Reels Export Pipeline (YT_Shorts_Studio)
======================================================================
Python 3 stdlib + local FFmpeg/ffprobe ($0.00 cost).

Subcommands:
  1. `last-frame`    : Extract the exact final frame from a video (fixes -sseof -0.1 bug).
  2. `detect-speech` : Run silencedetect to report silence ranges & recommended trim_start.
  3. `export`        : Rebuild a 1080x1920 24 fps Short from `03_final_export/export.json`
                       with deterministic frame trims, cut/chain seam handling, optional
                       licensed ambience/music bed, script-driven UTF-8 ASS captions
                       (Arabic RTL + English), two-pass EBU R128 loudnorm (-14 LUFS),
                       optional audio offset (for A2V sync), NVENC with libx264 fallback,
                       and optional Instagram Reels copy (128k AAC, -use_editlist 0).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Rule 8.9: never overwrite TEST01 original exports or caption files.
PROTECTED_FILENAMES = {
    "TEST01_three_friends_street_final.mp4",
    "TEST01_three_friends_street_final_v2.mp4",
    "test01_captions.ass",
    "test01_captions_v2.ass",
}


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"'{name}' not found on PATH.")
    return path


def run_ffmpeg(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and proc.returncode != 0:
        tail = (proc.stderr or proc.stdout)[-1200:]
        raise RuntimeError(f"Command failed (rc={proc.returncode}): {' '.join(cmd[:6])}...\n{tail}")
    return proc


def format_ass_time(seconds: float) -> str:
    seconds = max(0.0, float(seconds))
    total_cs = int(round(seconds * 100))
    hrs = total_cs // 360000
    rem = total_cs % 360000
    mins = rem // 6000
    rem %= 6000
    secs = rem // 100
    cs = rem % 100
    return f"{hrs}:{mins:02d}:{secs:02d}.{cs:02d}"


def parse_silencedetect(stderr_text: str) -> list[tuple[float, float | None]]:
    """Parse ffmpeg silencedetect output into (start, end) intervals."""
    intervals: list[tuple[float, float | None]] = []
    pending_start: float | None = None
    for line in stderr_text.splitlines():
        m_start = re.search(r"silence_start:\s*(-?\d+(?:\.\d+)?)", line)
        if m_start:
            pending_start = max(0.0, float(m_start.group(1)))
            continue
        m_end = re.search(r"silence_end:\s*(-?\d+(?:\.\d+)?)", line)
        if m_end:
            end_val = max(0.0, float(m_end.group(1)))
            intervals.append((pending_start if pending_start is not None else 0.0, end_val))
            pending_start = None
    if pending_start is not None:
        intervals.append((pending_start, None))
    return intervals


def detect_speech_onset(
    media_path: Path,
    noise_db: float = -35.0,
    min_silence: float = 0.2,
    cwd: Path | None = None,
) -> tuple[float, list[tuple[float, float | None]]]:
    """Return (first_speech_seconds, silence_intervals)."""
    ffmpeg = require_tool("ffmpeg")
    proc = run_ffmpeg(
        [
            ffmpeg,
            "-hide_banner",
            "-vn",
            "-i",
            media_path.as_posix(),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_silence}",
            "-f",
            "null",
            "-",
        ],
        cwd=cwd,
        check=True,
    )
    intervals = parse_silencedetect(proc.stderr)
    onset = 0.0
    if intervals and intervals[0][0] <= 0.05 and intervals[0][1] is not None:
        onset = float(intervals[0][1])
    return onset, intervals


def parse_loudnorm_json(stderr_text: str) -> dict[str, str]:
    """Extract the loudnorm JSON block printed by FFmpeg pass 1."""
    blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, flags=re.DOTALL)
    if not blocks:
        raise RuntimeError("Could not find loudnorm JSON measurements in FFmpeg output.")
    data = json.loads(blocks[-1])
    required = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
    for key in required:
        if key not in data:
            raise RuntimeError(f"loudnorm JSON missing required key '{key}'.")
    return {k: str(data[k]) for k in required}


def probe_video_info(path: Path, cwd: Path | None = None) -> dict[str, Any]:
    ffprobe = require_tool("ffprobe")
    proc = run_ffmpeg(
        [
            ffprobe,
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,codec_name,pix_fmt,r_frame_rate,nb_read_frames,nb_frames,duration:format=duration",
            "-of",
            "json",
            path.as_posix(),
        ],
        cwd=cwd,
        check=True,
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams") or []
    if not streams:
        raise RuntimeError(f"No video stream found in {path}")
    s = streams[0]
    nb_read = s.get("nb_read_frames")
    nb_frames = int(nb_read) if nb_read and str(nb_read).isdigit() else None
    if nb_frames is None and s.get("nb_frames") and str(s.get("nb_frames")).isdigit():
        nb_frames = int(s["nb_frames"])
    dur_raw = s.get("duration") or (data.get("format") or {}).get("duration")
    duration = float(dur_raw) if dur_raw not in (None, "N/A", "") else 0.0
    return {
        "width": int(s["width"]),
        "height": int(s["height"]),
        "codec_name": s.get("codec_name"),
        "pix_fmt": s.get("pix_fmt"),
        "r_frame_rate": s.get("r_frame_rate"),
        "nb_read_frames": nb_frames,
        "duration": duration,
    }


def measure_final_audio(path: Path, cwd: Path | None = None) -> dict[str, Any]:
    ffmpeg = require_tool("ffmpeg")
    ebu = run_ffmpeg(
        [ffmpeg, "-hide_banner", "-nostats", "-vn", "-i", path.as_posix(), "-af", "ebur128=peak=true", "-f", "null", "-"],
        cwd=cwd,
        check=True,
    )
    lufs = None
    peak_dbfs = None
    m_i = re.findall(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", ebu.stderr, flags=re.MULTILINE)
    if m_i:
        lufs = float(m_i[-1])
    m_p = re.findall(r"^\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", ebu.stderr, flags=re.MULTILINE)
    if m_p:
        peak_dbfs = float(m_p[-1])

    vol = run_ffmpeg(
        [ffmpeg, "-hide_banner", "-nostats", "-vn", "-t", "1", "-i", path.as_posix(), "-af", "volumedetect", "-f", "null", "-"],
        cwd=cwd,
        check=True,
    )
    m_mean = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", vol.stderr)
    opening_mean_db = float(m_mean.group(1)) if m_mean else None
    return {
        "integrated_lufs": lufs,
        "true_peak_dbfs": peak_dbfs,
        "opening_0_1s_mean_db": opening_mean_db,
    }


def write_ass_file(ass_path: Path, captions_cfg: dict[str, Any], title: str = "YT_Short") -> int:
    """Write a UTF-8 ASS subtitle file from script lines (supports Arabic RTL + English)."""
    font_name = str(captions_cfg.get("font_name") or "Arial")
    primary_size = int(captions_cfg.get("primary_size", 64))
    secondary_size = int(captions_cfg.get("secondary_size", 42))
    primary_margin_v = int(captions_cfg.get("primary_margin_v", 535))
    secondary_margin_v = int(captions_cfg.get("secondary_margin_v", 455))
    primary_color = str(captions_cfg.get("primary_color") or "&H0026C8FF")
    secondary_color = str(captions_cfg.get("secondary_color") or "&H00FFFFFF")
    speaker_b_color = str(captions_cfg.get("speaker_b_color") or "&H00FFF0B8")
    punch_color = str(captions_cfg.get("punch_color") or "&H003888FF")
    punch_size = primary_size + 14
    margin_l = int(captions_cfg.get("margin_l", 80))
    margin_r = int(captions_cfg.get("margin_r", 80))

    header = (
        "[Script Info]\n"
        f"Title: {title}\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "WrapStyle: 0\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Primary,{font_name},{primary_size},{primary_color},&H00FFFFFF,&H00121218,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,6,3,2,{margin_l},{margin_r},{primary_margin_v},1\n"
        f"Style: SpeakerB,{font_name},{primary_size},{speaker_b_color},&H00FFFFFF,&H00121218,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,6,3,2,{margin_l},{margin_r},{primary_margin_v},1\n"
        f"Style: Punch,{font_name},{punch_size},{punch_color},&H00FFFFFF,&H00121218,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,7,4,2,{margin_l},{margin_r},{primary_margin_v},1\n"
        f"Style: Secondary,{font_name},{secondary_size},{secondary_color},&H00FFFFFF,&H00121218,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,5,2,2,{margin_l},{margin_r},{secondary_margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    lines_cfg = captions_cfg.get("lines") or []
    default_pop = bool(captions_cfg.get("pop_in", False))
    events: list[str] = []
    for item in lines_cfg:
        start = format_ass_time(float(item["start"]))
        end = format_ass_time(float(item["end"]))
        primary = str(item.get("primary") or "").replace("\n", r"\N").strip()
        secondary = str(item.get("secondary") or "").replace("\n", r"\N").strip()
        style = str(item.get("style") or "Primary").strip()
        if style not in ("Primary", "SpeakerB", "Punch"):
            style = "Primary"
        pop = bool(item.get("pop", default_pop))
        if primary:
            if pop:
                primary = r"{\fscx88\fscy88\t(0,80,\fscx105\fscy105)\t(80,150,\fscx100\fscy100)}" + primary
            events.append(f"Dialogue: 1,{start},{end},{style},,0,0,0,,{primary}")
        if secondary:
            events.append(f"Dialogue: 0,{start},{end},Secondary,,0,0,0,,{secondary}")

    ass_path.parent.mkdir(parents=True, exist_ok=True)
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return len(events)


def snap_to_frame(seconds: float, fps: int) -> float:
    return max(0.0, round(seconds * fps) / float(fps))


def _ensure_not_protected(path_str: str) -> None:
    name = Path(path_str).name
    if name in PROTECTED_FILENAMES:
        raise ValueError(
            f"Refusing to overwrite protected TEST01 original file: {name}"
        )


def _validate_licensed_bed(bed_cfg: dict[str, Any], label: str, episode_dir: Path) -> Path:
    lic = str(bed_cfg.get("license") or "").strip()
    if not lic:
        raise ValueError(
            f"'{label}' audio bed requires a non-empty 'license' field in export.json."
        )
    raw_path = str(bed_cfg.get("path") or "").strip()
    if not raw_path:
        raise ValueError(f"'{label}' audio bed is missing 'path'.")
    candidate = Path(raw_path)
    resolved = candidate if candidate.is_absolute() else (episode_dir / candidate)
    if not resolved.is_file():
        raise FileNotFoundError(f"'{label}' audio file not found: {resolved}")
    return resolved


def cmd_last_frame(args: argparse.Namespace) -> int:
    ffmpeg = require_tool("ffmpeg")
    inp = Path(args.input)
    if not inp.is_file():
        print(f"[ERROR] Input video not found: {inp}", file=sys.stderr)
        return 1
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg([ffmpeg, "-y", "-sseof", "-1", "-i", str(inp), "-update", "1", "-q:v", "1", str(out)])
    print(f"[DONE] Exact last frame saved: {out}")
    return 0


def cmd_detect_speech(args: argparse.Namespace) -> int:
    inp = Path(args.input)
    if not inp.is_file():
        print(f"[ERROR] Input media not found: {inp}", file=sys.stderr)
        return 1
    onset, intervals = detect_speech_onset(inp, noise_db=args.noise_db, min_silence=args.min_silence)
    print(f"Input: {inp}")
    print(f"Threshold: {args.noise_db} dB, min duration: {args.min_silence} s")
    for s, e in intervals:
        e_str = "EOF" if e is None else f"{e:.3f}s"
        print(f"  silence: {s:.3f}s -> {e_str}")
    rec_trim = max(0.0, round(onset - args.target_onset, 3))
    print(f"Detected speech onset: {onset:.3f}s")
    print(f"Recommended trim_start (for {args.target_onset:.2f}s lead-in): {rec_trim:.3f}s")
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    ffmpeg = require_tool("ffmpeg")

    if args.config:
        cfg_path = Path(args.config).resolve()
    elif args.episode:
        cfg_path = (PROJECT_ROOT / "01_EPISODES" / args.episode.strip() / "03_final_export" / "export.json").resolve()
    else:
        print("[ERROR] Provide --config <export.json> or --episode <EP_NAME>.", file=sys.stderr)
        return 2

    if not cfg_path.is_file():
        print(f"[ERROR] export.json not found: {cfg_path}", file=sys.stderr)
        return 1

    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    episode_dir = cfg_path.parent.parent if cfg_path.parent.name == "03_final_export" else cfg_path.parent
    out_dir_rel = Path("03_final_export")
    (episode_dir / out_dir_rel).mkdir(parents=True, exist_ok=True)

    clips_cfg = cfg.get("clips") or []
    if not clips_cfg:
        print("[ERROR] export.json 'clips' list is empty.", file=sys.stderr)
        return 2

    fps = int(cfg.get("fps", 24))
    width = int(cfg.get("width", 1080))
    height = int(cfg.get("height", 1920))
    loud_cfg = cfg.get("loudness") or {}
    target_i = float(loud_cfg.get("I", -14.0))
    target_tp = float(loud_cfg.get("TP", -1.5))
    target_lra = float(loud_cfg.get("LRA", 11.0))

    output_rel = str(cfg.get("output_name") or f"03_final_export/{episode_dir.name}_rebuilt.mp4").replace("\\", "/")
    reels_rel = str(cfg.get("reels_output_name") or str(Path(output_rel).with_name(Path(output_rel).stem + "_reels.mp4")).replace("\\", "/"))
    captions_cfg = cfg.get("captions") or {}
    ass_rel = str(captions_cfg.get("output_ass") or "03_final_export/captions_rebuilt.ass").replace("\\", "/")

    try:
        _ensure_not_protected(output_rel)
        if cfg.get("make_reels_copy", False):
            _ensure_not_protected(reels_rel)
        if captions_cfg.get("lines"):
            _ensure_not_protected(ass_rel)
    except ValueError as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2

    # Validate optional audio beds & timestamped SFX cues BEFORE running FFmpeg
    ambience_cfg = cfg.get("ambience")
    music_cfg = cfg.get("music")
    sfx_list = cfg.get("sfx") or []
    bed_inputs: list[tuple[str, Path, float]] = []
    sfx_inputs: list[tuple[Path, float, float]] = []
    try:
        if ambience_cfg:
            amb_path = _validate_licensed_bed(ambience_cfg, "ambience", episode_dir)
            bed_inputs.append(("ambience", amb_path, float(ambience_cfg.get("volume_db", -26.0))))
        if music_cfg:
            mus_path = _validate_licensed_bed(music_cfg, "music", episode_dir)
            bed_inputs.append(("music", mus_path, float(music_cfg.get("volume_db", -20.0))))
        if sfx_list:
            if not isinstance(sfx_list, list):
                raise ValueError("'sfx' must be a list of licensed sound-effect cues.")
            for sfx_i, sfx_item in enumerate(sfx_list):
                if not isinstance(sfx_item, dict):
                    raise ValueError(f"'sfx[{sfx_i}]' must be an object.")
                sfx_path = _validate_licensed_bed(sfx_item, f"sfx[{sfx_i}]", episode_dir)
                at_s = max(0.0, float(sfx_item.get("at_s", 0.0)))
                vol_db = float(sfx_item.get("volume_db", -8.0))
                sfx_inputs.append((sfx_path, at_s, vol_db))
    except (ValueError, FileNotFoundError) as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2

    # Resolve trims and verify clip files
    resolved_clips: list[dict[str, Any]] = []
    for idx, item in enumerate(clips_cfg):
        raw_rel = str(item["path"]).replace("\\", "/")
        clip_abs = episode_dir / raw_rel
        if not clip_abs.is_file():
            print(f"[ERROR] Clip not found: {clip_abs}", file=sys.stderr)
            return 1
        info = probe_video_info(clip_abs, cwd=episode_dir)
        dur = info["duration"]
        if dur <= 0 and info["nb_read_frames"]:
            dur = info["nb_read_frames"] / float(fps)

        trim_start_raw = item.get("trim_start", 0.0)
        if isinstance(trim_start_raw, str) and trim_start_raw.strip().lower() == "auto":
            onset, _ = detect_speech_onset(Path(raw_rel), cwd=episode_dir)
            target_onset = float(item.get("target_onset_s", 0.30))
            trim_start = snap_to_frame(max(0.0, onset - target_onset), fps)
            print(f"[AUTO-TRIM] {raw_rel}: onset={onset:.3f}s -> trim_start={trim_start:.4f}s")
        else:
            trim_start = snap_to_frame(float(trim_start_raw), fps)

        trim_end = max(0.0, float(item.get("trim_end", 0.0)))
        join_type = str(item.get("join") or ("cut" if idx > 0 else "start")).lower()
        if idx > 0 and join_type not in ("cut", "chain"):
            print(f"[ERROR] Invalid join type '{join_type}' on clip {raw_rel}. Use 'cut' or 'chain'.", file=sys.stderr)
            return 2

        eff_end = dur - trim_end
        if eff_end <= trim_start + (1.0 / fps):
            print(f"[ERROR] Trims leave no usable frames for {raw_rel} (start={trim_start}, end={eff_end}).", file=sys.stderr)
            return 2

        zoom_start = float(item.get("zoom_start", 1.0))
        zoom_end = float(item.get("zoom_end", zoom_start))
        zoom_y = float(item.get("zoom_y", 0.38))
        if not (1.0 <= zoom_start <= 2.0) or not (1.0 <= zoom_end <= 2.0):
            print(
                f"[ERROR] zoom_start ({zoom_start}) and zoom_end ({zoom_end}) must be in [1.0, 2.0] for {raw_rel}.",
                file=sys.stderr,
            )
            return 2

        resolved_clips.append(
            {
                "rel": raw_rel,
                "trim_start": trim_start,
                "trim_end": trim_end,
                "eff_end": eff_end,
                "dur": dur,
                "join": join_type,
                "zoom_start": zoom_start,
                "zoom_end": zoom_end,
                "zoom_y": zoom_y,
            }
        )

    # Step A: Join clips into lossless-ish intermediate MKV (relative paths, cwd=episode_dir)
    temp_files: list[Path] = []
    joined_rel = "03_final_export/_tmp_joined.mkv"
    temp_files.append(episode_dir / joined_rel)

    cmd_join = [ffmpeg, "-y", "-hide_banner"]
    filter_parts: list[str] = []
    concat_inputs: list[str] = []

    for i, clip in enumerate(resolved_clips):
        cmd_join.extend(["-i", clip["rel"]])
        v_start = clip["trim_start"]
        v_end = clip["eff_end"]
        extra_frame_drop = (i > 0 and clip["join"] == "chain")
        if extra_frame_drop:
            v_start += 1.0 / float(fps)

        if v_end <= v_start:
            print(f"[ERROR] Clip {clip['rel']} has no frames left after chain frame drop.", file=sys.stderr)
            return 2

        clip_len = v_end - v_start
        z_st = clip["zoom_start"]
        z_en = clip["zoom_end"]
        z_y = clip["zoom_y"]
        if z_st != 1.0 or z_en != 1.0:
            n_frames = max(1, int(round(clip_len * fps)))
            v_chain = (
                f"[{i}:v]fps={fps},trim=start={v_start:.6f}:end={v_end:.6f},"
                f"setpts=PTS-STARTPTS,"
                f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={width}:{height},"
                f"zoompan=z='{z_st:.4f}+({z_en - z_st:.4f})*min(1,on/{n_frames})':"
                f"x='iw/2-(iw/zoom/2)':y='ih*{z_y:.3f}-(ih/zoom*{z_y:.3f})':"
                f"d=1:s={width}x{height}:fps={fps},setpts=PTS-STARTPTS[v{i}]"
            )
        else:
            v_chain = (
                f"[{i}:v]fps={fps},trim=start={v_start:.6f}:end={v_end:.6f},"
                f"setpts=PTS-STARTPTS[v{i}]"
            )
        a_filters = [
            f"aformat=sample_rates=48000:channel_layouts=stereo",
            f"atrim=start={v_start:.6f}:end={v_end:.6f}",
            "asetpts=PTS-STARTPTS",
            f"apad=whole_dur={clip_len:.6f}",
            f"atrim=duration={clip_len:.6f}",
        ]
        if i > 0 and clip["join"] == "cut":
            a_filters.append("afade=t=in:d=0.02")
        elif extra_frame_drop:
            a_filters.append("afade=t=in:d=0.005")
        if i + 1 < len(resolved_clips) and resolved_clips[i + 1]["join"] == "cut":
            fade_st = max(0.0, clip_len - 0.02)
            a_filters.append(f"afade=t=out:st={fade_st:.6f}:d=0.02")

        a_chain = f"[{i}:a]" + ",".join(a_filters) + f"[a{i}]"
        filter_parts.append(v_chain)
        filter_parts.append(a_chain)
        concat_inputs.append(f"[v{i}][a{i}]")

    n_clips = len(resolved_clips)
    filter_parts.append(f"{''.join(concat_inputs)}concat=n={n_clips}:v=1:a=1[v][a]")
    cmd_join.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-crf",
            "12",
            "-preset",
            "fast",
            "-c:a",
            "pcm_s16le",
            joined_rel,
        ]
    )
    print(f"[1/4] Joining {n_clips} clip(s) -> {joined_rel}")
    run_ffmpeg(cmd_join, cwd=episode_dir)
    work_rel = joined_rel

    # Step B: Mix optional licensed ambience/music beds and timestamped SFX (normalize=0 preserves voice level)
    if bed_inputs or sfx_inputs:
        mixed_rel = "03_final_export/_tmp_mixed.mkv"
        temp_files.append(episode_dir / mixed_rel)
        cmd_mix = [ffmpeg, "-y", "-hide_banner", "-i", work_rel]
        mix_filters: list[str] = []
        mix_labels: list[str] = ["[0:a]"]
        next_idx = 1
        for _, bed_path, vol_db in bed_inputs:
            cmd_mix.extend(["-stream_loop", "-1", "-i", str(bed_path)])
            mix_filters.append(
                f"[{next_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol_db}dB[b{next_idx}]"
            )
            mix_labels.append(f"[b{next_idx}]")
            next_idx += 1
        for sfx_path, at_s, vol_db in sfx_inputs:
            delay_ms = int(round(at_s * 1000.0))
            cmd_mix.extend(["-i", str(sfx_path)])
            delay_part = f"adelay={delay_ms}|{delay_ms}," if delay_ms > 0 else ""
            mix_filters.append(
                f"[{next_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                f"{delay_part}volume={vol_db}dB[s{next_idx}]"
            )
            mix_labels.append(f"[s{next_idx}]")
            next_idx += 1
        mix_filters.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0[aout]"
        )
        cmd_mix.extend(
            [
                "-filter_complex",
                ";".join(mix_filters),
                "-map",
                "0:v",
                "-map",
                "[aout]",
                "-c:v",
                "copy",
                "-c:a",
                "pcm_s16le",
                mixed_rel,
            ]
        )
        print(
            f"[2/4] Mixing {len(bed_inputs)} bed(s) + {len(sfx_inputs)} SFX cue(s) -> {mixed_rel}"
        )
        run_ffmpeg(cmd_mix, cwd=episode_dir)
        work_rel = mixed_rel
    else:
        print("[2/4] No ambience/music bed configured; skipping mix.")

    # Step C: Generate script-driven UTF-8 ASS subtitles
    has_ass = bool(captions_cfg.get("lines"))
    if has_ass:
        cue_count = write_ass_file(episode_dir / ass_rel, captions_cfg, title=episode_dir.name)
        print(f"[ASS] Wrote {cue_count} caption cue(s) -> {ass_rel}")

    # Step D: Two-pass EBU R128 loudness
    print(f"[3/4] Measuring loudness (pass 1): I={target_i}, TP={target_tp}, LRA={target_lra}")
    pass1 = run_ffmpeg(
        [
            ffmpeg,
            "-hide_banner",
            "-i",
            work_rel,
            "-af",
            f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
            "-f",
            "null",
            "-",
        ],
        cwd=episode_dir,
    )
    ln = parse_loudnorm_json(pass1.stderr)
    af_parts: list[str] = []

    audio_offset_ms = (
        float(args.audio_offset_ms)
        if args.audio_offset_ms is not None
        else float(cfg.get("audio_offset_ms", 0.0))
    )
    if audio_offset_ms > 0:
        ms_int = int(round(audio_offset_ms))
        af_parts.append(f"adelay={ms_int}|{ms_int}")
    elif audio_offset_ms < 0:
        abs_s = abs(audio_offset_ms) / 1000.0
        af_parts.append(f"atrim=start={abs_s:.6f},asetpts=PTS-STARTPTS")

    af_parts.append(
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
        f":measured_I={ln['input_i']}:measured_TP={ln['input_tp']}"
        f":measured_LRA={ln['input_lra']}:measured_thresh={ln['input_thresh']}"
        f":offset={ln['target_offset']}:linear=true"
    )
    af_parts.append("aresample=48000")
    af_str = ",".join(af_parts)

    # Step E: Final encode (relative ass path avoids Windows colon escaping bugs)
    vf_parts = [
        f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos",
        f"crop={width}:{height}",
    ]
    if has_ass:
        vf_parts.append(f"ass={ass_rel}")
    vf_str = ",".join(vf_parts)

    def _build_encode_cmd(use_nvenc: bool) -> list[str]:
        v_args = (
            ["-c:v", "h264_nvenc", "-preset", "p7", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-pix_fmt", "yuv420p"]
            if use_nvenc
            else ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]
        )
        return [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-i",
            work_rel,
            "-vf",
            vf_str,
            "-af",
            af_str,
            "-r",
            str(fps),
            *v_args,
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            output_rel,
        ]

    use_nvenc = not bool(args.no_nvenc)
    print(f"[4/4] Encoding final Short ({'h264_nvenc' if use_nvenc else 'libx264'}) -> {output_rel}")
    enc_res = run_ffmpeg(_build_encode_cmd(use_nvenc), cwd=episode_dir, check=False)
    if enc_res.returncode != 0 and use_nvenc:
        print("[WARN] h264_nvenc failed; falling back to libx264...", file=sys.stderr)
        run_ffmpeg(_build_encode_cmd(False), cwd=episode_dir, check=True)
    elif enc_res.returncode != 0:
        raise RuntimeError(f"Final encode failed:\n{enc_res.stderr[-1200:]}")

    # Step F: Optional Reels copy (Instagram API compliant: 128k AAC, no edit lists)
    made_reels = False
    if cfg.get("make_reels_copy", False):
        print(f"[REELS] Creating Reels copy (128k AAC, -use_editlist 0) -> {reels_rel}")
        run_ffmpeg(
            [
                ffmpeg,
                "-y",
                "-hide_banner",
                "-i",
                output_rel,
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-use_editlist",
                "0",
                "-movflags",
                "+faststart",
                reels_rel,
            ],
            cwd=episode_dir,
        )
        made_reels = True

    # Step G: Clean temporary MKVs unless --keep-temp
    if not args.keep_temp:
        for tf in temp_files:
            tf.unlink(missing_ok=True)

    # Measure final output
    final_abs = episode_dir / output_rel
    vinfo = probe_video_info(final_abs, cwd=episode_dir)
    ainfo = measure_final_audio(final_abs, cwd=episode_dir)
    onset_final, _ = detect_speech_onset(Path(output_rel), noise_db=-35.0, min_silence=0.2, cwd=episode_dir)

    print("\n=== Export Summary ===")
    print(f"Final MP4       : {final_abs}")
    print(f"Size / FPS      : {vinfo['width']}x{vinfo['height']} @ {vinfo['r_frame_rate']} ({vinfo['codec_name']}, {vinfo['pix_fmt']})")
    print(f"Frames / Dur    : {vinfo['nb_read_frames']} frames / {vinfo['duration']:.3f}s")
    print(f"Loudness / Peak : {ainfo['integrated_lufs']} LUFS / {ainfo['true_peak_dbfs']} dBFS")
    print(f"Opening 0-1s dB : {ainfo['opening_0_1s_mean_db']} dB")
    print(f"Speech onset    : {onset_final:.3f}s (at -35 dB)")
    if audio_offset_ms:
        print(f"Audio offset    : {audio_offset_ms:+.0f} ms")
    if made_reels:
        print(f"Reels copy      : {episode_dir / reels_rel}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Reproducible 24 fps YouTube Shorts & Reels export pipeline (stdlib + FFmpeg)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_lf = sub.add_parser("last-frame", help="Extract the exact final frame from a video.")
    p_lf.add_argument("--input", required=True, help="Source video path.")
    p_lf.add_argument("--output", required=True, help="Destination PNG path.")
    p_lf.set_defaults(func=cmd_last_frame)

    p_ds = sub.add_parser("detect-speech", help="Detect silence ranges and recommended trim_start.")
    p_ds.add_argument("--input", required=True, help="Source media path.")
    p_ds.add_argument("--noise-db", type=float, default=-35.0, help="Silence threshold in dB (default: -35).")
    p_ds.add_argument("--min-silence", type=float, default=0.2, help="Min silence duration in s (default: 0.2).")
    p_ds.add_argument("--target-onset", type=float, default=0.30, help="Desired speech start time in s (default: 0.30).")
    p_ds.set_defaults(func=cmd_detect_speech)

    p_ex = sub.add_parser("export", help="Build final 1080x1920 24 fps Short from export.json.")
    p_ex.add_argument("--config", default=None, help="Path to export.json.")
    p_ex.add_argument("--episode", default=None, help="Episode folder name under 01_EPISODES/.")
    p_ex.add_argument("--audio-offset-ms", type=float, default=None, help="Optional audio delay/shift in ms (e.g. 175).")
    p_ex.add_argument("--no-nvenc", action="store_true", help="Force libx264 instead of h264_nvenc.")
    p_ex.add_argument("--keep-temp", action="store_true", help="Keep intermediate MKV files in 03_final_export/.")
    p_ex.set_defaults(func=cmd_export)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
