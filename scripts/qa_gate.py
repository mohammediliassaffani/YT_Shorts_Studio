#!/usr/bin/env python3
"""
Blocking Technical QA Gate (YT_Shorts_Studio)
=============================================
Python 3 stdlib + local FFmpeg/ffprobe ONLY ($0.00 cost, 100% commercially clean).
Explicitly avoids non-commercial QA weights (no InsightFace/ArcFace, no AV-HuBERT,
no LatentSync).

Writes `03_final_export/qa_report.json` with `"human_approved": null` and exports
3 review frames (`frame_start.png`, `frame_middle.png`, `frame_end.png`) unless
`--no-frames` is passed. Exits 0 on PASS, 1 on FAIL.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent

VALID_STYLE_PRESETS = ("realistic", "anime", "3d")
REELS_MAX_BYTES = 300 * 1024 * 1024
REELS_MAX_VIDEO_BPS = 25_000_000
REELS_COPY_MAX_AUDIO_BPS = 145_000


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"'{name}' not found on PATH.")
    return path


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def parse_fps(fps_str: str | None) -> float:
    if not fps_str:
        return 0.0
    if "/" in fps_str:
        num, den = fps_str.split("/", 1)
        try:
            d = float(den)
            return float(num) / d if d != 0 else 0.0
        except ValueError:
            return 0.0
    try:
        return float(fps_str)
    except ValueError:
        return 0.0


def parse_ass_time(ts: str) -> float:
    m = re.match(r"^\s*(\d+):(\d{2}):(\d{2})\.(\d{2})\s*$", ts)
    if not m:
        raise ValueError(f"Invalid ASS timestamp: {ts!r}")
    h, mn, s, cs = (int(x) for x in m.groups())
    return h * 3600.0 + mn * 60.0 + s + cs / 100.0


def parse_silencedetect(stderr_text: str) -> list[tuple[float, float | None]]:
    intervals: list[tuple[float, float | None]] = []
    pending_start: float | None = None
    for line in stderr_text.splitlines():
        ms = re.search(r"silence_start:\s*(-?\d+(?:\.\d+)?)", line)
        if ms:
            pending_start = max(0.0, float(ms.group(1)))
            continue
        me = re.search(r"silence_end:\s*(-?\d+(?:\.\d+)?)", line)
        if me:
            end_val = max(0.0, float(me.group(1)))
            intervals.append((pending_start if pending_start is not None else 0.0, end_val))
            pending_start = None
    if pending_start is not None:
        intervals.append((pending_start, None))
    return intervals


def parse_blackdetect(stderr_text: str) -> list[dict[str, float]]:
    hits: list[dict[str, float]] = []
    for line in stderr_text.splitlines():
        m = re.search(
            r"black_start:(\d+(?:\.\d+)?)\s+black_end:(\d+(?:\.\d+)?)\s+black_duration:(\d+(?:\.\d+)?)",
            line,
        )
        if m:
            hits.append(
                {
                    "start": float(m.group(1)),
                    "end": float(m.group(2)),
                    "duration": float(m.group(3)),
                }
            )
    return hits


def parse_freezedetect(stderr_text: str) -> list[dict[str, float]]:
    hits: list[dict[str, float]] = []
    current_start = 0.0
    for line in stderr_text.splitlines():
        ms = re.search(r"freeze_start:\s*(\d+(?:\.\d+)?)", line)
        if ms:
            current_start = float(ms.group(1))
            continue
        md = re.search(r"freeze_duration:\s*(\d+(?:\.\d+)?)", line)
        if md:
            hits.append({"start": current_start, "duration": float(md.group(1))})
    return hits


def probe_file(path: Path) -> dict[str, Any]:
    ffprobe = require_tool("ffprobe")
    proc = run_cmd(
        [
            ffprobe,
            "-v",
            "error",
            "-count_frames",
            "-show_entries",
            "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames,nb_frames,bit_rate,duration",
            "-of",
            "json",
            str(path),
        ]
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {path}: {proc.stderr.strip()}")
    data = json.loads(proc.stdout)
    streams = data.get("streams") or []
    fmt = data.get("format") or {}
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise RuntimeError(f"No video stream found in {path}")

    nb_read = v_stream.get("nb_read_frames")
    nb_frames = int(nb_read) if nb_read and str(nb_read).isdigit() else None
    if nb_frames is None and v_stream.get("nb_frames") and str(v_stream.get("nb_frames")).isdigit():
        nb_frames = int(v_stream["nb_frames"])

    size_bytes = int(fmt.get("size") or path.stat().st_size)
    dur_raw = v_stream.get("duration") or fmt.get("duration") or 0.0
    duration = float(dur_raw) if str(dur_raw) not in ("", "N/A") else 0.0

    v_br_raw = v_stream.get("bit_rate") or fmt.get("bit_rate")
    if v_br_raw and str(v_br_raw).isdigit():
        video_bps = int(v_br_raw)
    elif duration > 0:
        video_bps = int((size_bytes * 8) / duration)
    else:
        video_bps = 0

    audio_bps = None
    if a_stream and a_stream.get("bit_rate") and str(a_stream["bit_rate"]).isdigit():
        audio_bps = int(a_stream["bit_rate"])

    return {
        "width": int(v_stream["width"]),
        "height": int(v_stream["height"]),
        "codec_name": v_stream.get("codec_name"),
        "pix_fmt": v_stream.get("pix_fmt"),
        "r_frame_rate": v_stream.get("r_frame_rate"),
        "fps": parse_fps(v_stream.get("r_frame_rate")),
        "nb_read_frames": nb_frames,
        "duration": duration,
        "size_bytes": size_bytes,
        "video_bps": video_bps,
        "audio_bps": audio_bps,
        "has_audio": a_stream is not None,
    }


def check_ass_captions(ass_path: Path, video_duration: float) -> dict[str, Any]:
    text = ass_path.read_text(encoding="utf-8-sig")
    section = ""
    styles: dict[str, dict[str, int]] = {}
    cues_by_layer: dict[int, list[tuple[float, float, str]]] = {}
    earliest_start: float | None = None
    issues: list[str] = []
    used_styles: set[str] = set()
    total_cues = 0

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line.lower()
            continue
        if section == "[v4+ styles]" and line.startswith("Style:"):
            fields = [f.strip() for f in line[len("Style:") :].split(",")]
            if len(fields) >= 22:
                try:
                    styles[fields[0]] = {
                        "margin_l": int(fields[19]),
                        "margin_r": int(fields[20]),
                        "margin_v": int(fields[21]),
                    }
                except ValueError:
                    issues.append(f"Non-integer margins in style '{fields[0]}'")
        elif section == "[events]" and line.startswith("Dialogue:"):
            fields = line[len("Dialogue:") :].split(",", 9)
            if len(fields) < 10:
                issues.append(f"Malformed Dialogue line: {line[:60]}")
                continue
            try:
                layer = int(fields[0].strip())
                st = parse_ass_time(fields[1])
                en = parse_ass_time(fields[2])
            except ValueError as exc:
                issues.append(str(exc))
                continue
            style_name = fields[3].strip()
            used_styles.add(style_name)
            total_cues += 1
            if earliest_start is None or st < earliest_start:
                earliest_start = st
            if en <= st:
                issues.append(f"Cue end <= start ({st:.2f}s -> {en:.2f}s)")
            if video_duration > 0 and en > video_duration + 0.25:
                issues.append(f"Cue ends past video ({en:.2f}s > {video_duration:.2f}s)")
            cues_by_layer.setdefault(layer, []).append((st, en, fields[9].strip()))

    if total_cues == 0:
        issues.append("ASS file contains zero Dialogue cues.")

    # Safe-zone bounds on 1080x1920
    for sname in sorted(used_styles):
        st_cfg = styles.get(sname)
        if not st_cfg:
            issues.append(f"Used style '{sname}' is undefined.")
            continue
        if st_cfg["margin_l"] < 60 or st_cfg["margin_r"] < 60:
            issues.append(f"Style '{sname}' horizontal margin < 60px ({st_cfg})")
        if not (340 <= st_cfg["margin_v"] <= 1500):
            issues.append(f"Style '{sname}' MarginV={st_cfg['margin_v']} outside safe zone [340, 1500]")

    # No overlaps on the SAME Layer (dual-layer primary+secondary at same time is allowed)
    for layer, cues in sorted(cues_by_layer.items()):
        cues_sorted = sorted(cues, key=lambda item: (item[0], item[1]))
        for prev, curr in zip(cues_sorted, cues_sorted[1:]):
            if curr[0] < prev[1] - 0.01:
                issues.append(
                    f"Overlap on Layer {layer}: {prev[0]:.2f}-{prev[1]:.2f}s vs {curr[0]:.2f}-{curr[1]:.2f}s"
                )

    return {
        "pass": len(issues) == 0,
        "measured": {
            "total_cues": total_cues,
            "earliest_start_s": earliest_start,
            "used_styles": sorted(used_styles),
            "issues": issues,
        },
        "rule": "Safe zone MarginL/R>=60, MarginV in [340,1500], no same-layer overlaps, end<=duration+0.25s",
        "detail": "OK" if not issues else "; ".join(issues),
    }


def check_style_and_ai_label(cfg: dict[str, Any] | None) -> dict[str, Any]:
    if cfg is None:
        return {
            "pass": True,
            "measured": {"style_preset": None, "ai_label": None},
            "rule": "style_preset in (realistic, anime, 3d); realistic requires ai_label=true",
            "detail": "Skipped (no export.json provided)",
        }
    preset = str(cfg.get("style_preset") or "").strip().lower()
    ai_label = cfg.get("ai_label")
    issues: list[str] = []
    if preset not in VALID_STYLE_PRESETS:
        issues.append(f"Invalid or missing style_preset={preset!r} (expected one of {VALID_STYLE_PRESETS})")
    if preset == "realistic" and ai_label is not True:
        issues.append("style_preset='realistic' requires ai_label=true")
    return {
        "pass": len(issues) == 0,
        "measured": {"style_preset": preset or None, "ai_label": ai_label},
        "rule": "style_preset in (realistic, anime, 3d); realistic requires ai_label=true",
        "detail": "OK" if not issues else "; ".join(issues),
    }


def compute_planned_frames(cfg: dict[str, Any], episode_dir: Path) -> int | None:
    clips = cfg.get("clips") or []
    if not clips:
        return None
    fps = int(cfg.get("fps", 24))
    total = 0
    for idx, item in enumerate(clips):
        clip_path = episode_dir / str(item["path"])
        if not clip_path.is_file():
            return None
        info = probe_file(clip_path)
        dur = info["duration"]
        if dur <= 0 and info["nb_read_frames"]:
            dur = info["nb_read_frames"] / float(fps)
        ts_raw = item.get("trim_start", 0.0)
        if isinstance(ts_raw, str) and ts_raw.strip().lower() == "auto":
            return None  # auto-trim varies with detected audio; rely on duration check
        trim_start = max(0.0, round(float(ts_raw) * fps) / float(fps))
        trim_end = max(0.0, float(item.get("trim_end", 0.0)))
        join_type = str(item.get("join") or ("cut" if idx > 0 else "start")).lower()
        v_start = trim_start + (1.0 / float(fps) if idx > 0 and join_type == "chain" else 0.0)
        v_end = dur - trim_end
        if v_end <= v_start:
            return None
        total += int(round((v_end - v_start) * fps))
    return total


def export_review_frames(video_path: Path, frames_dir: Path, duration: float) -> list[str]:
    ffmpeg = require_tool("ffmpeg")
    frames_dir.mkdir(parents=True, exist_ok=True)
    targets = [
        ("frame_start.png", min(0.5, max(0.0, duration * 0.1))),
        ("frame_middle.png", max(0.0, duration * 0.5)),
        ("frame_end.png", max(0.0, duration - 0.5)),
    ]
    saved: list[str] = []
    for fname, ts in targets:
        out_path = frames_dir / fname
        proc = run_cmd(
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-ss",
                f"{ts:.3f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                str(out_path),
            ]
        )
        if proc.returncode == 0 and out_path.is_file():
            try:
                saved.append(out_path.resolve().relative_to(PROJECT_ROOT).as_posix())
            except ValueError:
                saved.append(str(out_path))
    return saved


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Blocking technical QA gate for finished 1080x1920 24 fps Shorts/Reels."
    )
    parser.add_argument("--episode", default=None, help="Episode folder name under 01_EPISODES/.")
    parser.add_argument("--video", default=None, help="Explicit video path to inspect.")
    parser.add_argument("--config", default=None, help="Optional export.json path.")
    parser.add_argument("--ass", default=None, help="Optional ASS captions path.")
    parser.add_argument("--speech-stem", default=None, help="Optional isolated speech audio file for silencedetect.")
    parser.add_argument("--report", default=None, help="Output JSON report path.")
    parser.add_argument("--no-frames", action="store_true", help="Skip exporting qa_frames PNGs.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    ffmpeg = require_tool("ffmpeg")
    cfg: dict[str, Any] | None = None
    episode_dir: Path | None = None
    video_path: Path | None = None
    ass_path: Path | None = None
    report_path: Path | None = None

    if args.config:
        cfg_path = Path(args.config).resolve()
        if not cfg_path.is_file():
            print(f"[ERROR] export.json not found: {cfg_path}", file=sys.stderr)
            return 2
        cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        episode_dir = cfg_path.parent.parent if cfg_path.parent.name == "03_final_export" else cfg_path.parent
    elif args.episode:
        episode_dir = (PROJECT_ROOT / "01_EPISODES" / args.episode.strip()).resolve()
        cfg_path = episode_dir / "03_final_export" / "export.json"
        if cfg_path.is_file():
            cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        report_path = episode_dir / "03_final_export" / "qa_report.json"

    if args.video:
        video_path = Path(args.video).resolve()
    elif cfg and episode_dir:
        out_name = str(cfg.get("output_name") or "")
        if out_name:
            video_path = (episode_dir / out_name).resolve()

    if not video_path or not video_path.is_file():
        print(f"[ERROR] Video file not found (provide --episode or --video): {video_path}", file=sys.stderr)
        return 2

    if args.ass:
        ass_path = Path(args.ass).resolve()
    elif cfg and episode_dir and (cfg.get("captions") or {}).get("output_ass"):
        candidate_ass = (episode_dir / str(cfg["captions"]["output_ass"])).resolve()
        if candidate_ass.is_file():
            ass_path = candidate_ass

    if args.report:
        report_path = Path(args.report).resolve()

    vinfo = probe_file(video_path)
    checks: dict[str, dict[str, Any]] = {}

    # 1. Size, FPS, codec, pixel format
    ok_sfc = (
        vinfo["width"] == 1080
        and vinfo["height"] == 1920
        and abs(vinfo["fps"] - 24.0) <= 0.05
        and vinfo["codec_name"] == "h264"
        and vinfo["pix_fmt"] == "yuv420p"
    )
    checks["size_fps_codec"] = {
        "pass": ok_sfc,
        "measured": {
            "width": vinfo["width"],
            "height": vinfo["height"],
            "fps": round(vinfo["fps"], 3),
            "codec": vinfo["codec_name"],
            "pix_fmt": vinfo["pix_fmt"],
        },
        "rule": "1080x1920, 24 fps, h264/yuv420p",
        "detail": "OK" if ok_sfc else "Video format does not match 1080x1920 24 fps h264 yuv420p",
    }

    # 2. Length & frame count
    min_dur = float(cfg.get("min_duration_s", 15.0)) if cfg else 15.0
    max_dur = float(cfg.get("max_duration_s", 60.0)) if cfg else 60.0
    planned_frames: int | None = None
    if cfg and episode_dir:
        planned_out = (episode_dir / str(cfg.get("output_name") or "")).resolve()
        if video_path == planned_out:
            planned_frames = compute_planned_frames(cfg, episode_dir)

    dur_ok = min_dur <= vinfo["duration"] <= max_dur
    frame_ok = True
    frame_detail = []
    if not dur_ok:
        frame_detail.append(f"Duration {vinfo['duration']:.3f}s outside [{min_dur}, {max_dur}]s")
    if planned_frames is not None and vinfo["nb_read_frames"] is not None:
        if abs(vinfo["nb_read_frames"] - planned_frames) > 1:
            frame_ok = False
            frame_detail.append(f"Frames {vinfo['nb_read_frames']} vs planned {planned_frames} (>1 diff)")
    checks["length_and_frames"] = {
        "pass": dur_ok and frame_ok,
        "measured": {
            "duration_s": round(vinfo["duration"], 3),
            "actual_frames": vinfo["nb_read_frames"],
            "planned_frames": planned_frames,
        },
        "rule": f"duration in [{min_dur}, {max_dur}]s, |actual_frames - planned_frames| <= 1",
        "detail": "OK" if (dur_ok and frame_ok) else "; ".join(frame_detail),
    }

    # 3. Post-AAC loudness & true peak (ebur128)
    if vinfo["has_audio"]:
        ebu = run_cmd(
            [ffmpeg, "-hide_banner", "-nostats", "-vn", "-i", str(video_path), "-af", "ebur128=peak=true", "-f", "null", "-"]
        )
        m_i = re.findall(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", ebu.stderr, flags=re.MULTILINE)
        m_p = re.findall(r"^\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", ebu.stderr, flags=re.MULTILINE)
        lufs = float(m_i[-1]) if m_i else None
        peak = float(m_p[-1]) if m_p else None
        ok_loud = (
            lufs is not None
            and -14.5 <= lufs <= -13.5
            and peak is not None
            and peak <= -1.0
        )
        loud_detail = "OK" if ok_loud else f"Measured I={lufs} LUFS, Peak={peak} dBFS"
    else:
        lufs, peak, ok_loud, loud_detail = None, None, False, "No audio stream present"
    checks["loudness_and_peak"] = {
        "pass": ok_loud,
        "measured": {"integrated_lufs": lufs, "true_peak_dbfs": peak},
        "rule": "-14.0 +/- 0.5 LUFS, true peak <= -1.0 dBFS",
        "detail": loud_detail,
    }

    # 4. Opening 0-1s audio level
    if vinfo["has_audio"]:
        vol = run_cmd(
            [ffmpeg, "-hide_banner", "-nostats", "-vn", "-t", "1", "-i", str(video_path), "-af", "volumedetect", "-f", "null", "-"]
        )
        m_mean = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", vol.stderr)
        open_db = float(m_mean.group(1)) if m_mean else None
        ok_open = open_db is not None and open_db > -35.0
        open_detail = "OK" if ok_open else f"Opening 0-1s mean={open_db} dB (must be > -35 dB)"
    else:
        open_db, ok_open, open_detail = None, False, "No audio stream present"
    checks["opening_level"] = {
        "pass": ok_open,
        "measured": {"opening_0_1s_mean_db": open_db},
        "rule": "0-1s mean volume > -35.0 dB",
        "detail": open_detail,
    }

    # 5. First speech onset <= 0.5 s (audio silencedetect + ASS earliest cue)
    speech_source = Path(args.speech_stem).resolve() if args.speech_stem else video_path
    audio_onset: float | None = None
    speech_issues: list[str] = []
    if speech_source.is_file() and (args.speech_stem or vinfo["has_audio"]):
        sd = run_cmd(
            [
                ffmpeg,
                "-hide_banner",
                "-vn",
                "-i",
                str(speech_source),
                "-af",
                "silencedetect=noise=-35dB:d=0.2",
                "-f",
                "null",
                "-",
            ]
        )
        intervals = parse_silencedetect(sd.stderr)
        audio_onset = 0.0
        if intervals and intervals[0][0] <= 0.05 and intervals[0][1] is not None:
            audio_onset = float(intervals[0][1])
        if audio_onset > 0.5:
            speech_issues.append(f"Audio speech onset={audio_onset:.3f}s (>0.5s)")
    else:
        speech_issues.append("No audio source available for speech onset check")

    ass_result: dict[str, Any] | None = None
    ass_earliest: float | None = None
    if ass_path and ass_path.is_file():
        ass_result = check_ass_captions(ass_path, vinfo["duration"])
        ass_earliest = ass_result["measured"]["earliest_start_s"]
        if ass_earliest is not None and ass_earliest > 0.5:
            speech_issues.append(f"First ASS caption starts at {ass_earliest:.2f}s (>0.5s)")

    checks["first_speech"] = {
        "pass": len(speech_issues) == 0,
        "measured": {
            "audio_onset_s": round(audio_onset, 3) if audio_onset is not None else None,
            "ass_first_cue_s": ass_earliest,
            "speech_source": speech_source.name,
        },
        "rule": "First speech <= 0.5s (silencedetect -35dB & ASS earliest cue)",
        "detail": "OK" if not speech_issues else "; ".join(speech_issues),
    }

    # 6. Black or frozen frames (single video decode pass)
    bf = run_cmd(
        [
            ffmpeg,
            "-hide_banner",
            "-nostats",
            "-an",
            "-i",
            str(video_path),
            "-vf",
            "blackdetect=d=0.2:pix_th=0.10,freezedetect=n=-60dB:d=1.0",
            "-f",
            "null",
            "-",
        ]
    )
    blacks = [b for b in parse_blackdetect(bf.stderr) if b["duration"] > 0.2]
    freezes = [f for f in parse_freezedetect(bf.stderr) if f["duration"] > 1.0]
    bf_issues: list[str] = []
    if blacks:
        bf_issues.append(f"{len(blacks)} black segment(s) > 0.2s")
    if freezes:
        bf_issues.append(f"{len(freezes)} frozen segment(s) > 1.0s")
    checks["black_or_frozen"] = {
        "pass": len(bf_issues) == 0,
        "measured": {"black_segments": blacks, "frozen_segments": freezes},
        "rule": "No black segments > 0.2s and no frozen segments > 1.0s",
        "detail": "OK" if not bf_issues else "; ".join(bf_issues),
    }

    # 7. Captions safe zone & overlap
    if ass_result is not None:
        checks["captions"] = ass_result
    else:
        checks["captions"] = {
            "pass": True,
            "measured": {"total_cues": None, "ass_file": None},
            "rule": "Safe zone MarginL/R>=60, MarginV in [340,1500], no same-layer overlaps",
            "detail": "Skipped (no ASS file provided/found)",
        }

    # 8. Reels platform limits (+ Reels copy check when configured)
    reels_issues: list[str] = []
    if vinfo["size_bytes"] >= REELS_MAX_BYTES:
        reels_issues.append(f"Main file {vinfo['size_bytes']} bytes >= 300 MB")
    if vinfo["video_bps"] > REELS_MAX_VIDEO_BPS:
        reels_issues.append(f"Main video bitrate {vinfo['video_bps']} bps > 25 Mbps")

    reels_copy_measured: dict[str, Any] | None = None
    if cfg and episode_dir and cfg.get("make_reels_copy"):
        reels_rel = str(cfg.get("reels_output_name") or "")
        reels_abs = (episode_dir / reels_rel).resolve() if reels_rel else None
        if reels_abs and reels_abs.is_file() and video_path == (episode_dir / str(cfg.get("output_name") or "")).resolve():
            rinfo = probe_file(reels_abs)
            reels_copy_measured = {
                "file": reels_abs.name,
                "size_bytes": rinfo["size_bytes"],
                "video_bps": rinfo["video_bps"],
                "audio_bps": rinfo["audio_bps"],
            }
            if rinfo["size_bytes"] >= REELS_MAX_BYTES:
                reels_issues.append(f"Reels copy >= 300 MB")
            if rinfo["video_bps"] > REELS_MAX_VIDEO_BPS:
                reels_issues.append(f"Reels copy video bitrate > 25 Mbps")
            if rinfo["audio_bps"] is not None and rinfo["audio_bps"] > REELS_COPY_MAX_AUDIO_BPS:
                reels_issues.append(f"Reels copy audio bitrate {rinfo['audio_bps']} bps > 145 kbps")

    checks["reels_limits"] = {
        "pass": len(reels_issues) == 0,
        "measured": {
            "size_mb": round(vinfo["size_bytes"] / (1024 * 1024), 2),
            "video_mbps": round(vinfo["video_bps"] / 1_000_000, 2),
            "reels_copy": reels_copy_measured,
        },
        "rule": "< 300 MB, video <= 25 Mbps (Reels copy audio ~128 kbps)",
        "detail": "OK" if not reels_issues else "; ".join(reels_issues),
    }

    # 9. Style preset & AI label
    checks["style_and_ai_label"] = check_style_and_ai_label(cfg)

    failed_checks = [name for name, res in checks.items() if not res["pass"]]
    overall_status = "PASS" if not failed_checks else "FAIL"

    # Export 3 review frames for human visual checklist
    review_frames: list[str] = []
    if not args.no_frames:
        frames_dir = (episode_dir / "03_final_export" / "qa_frames") if episode_dir else (video_path.parent / "qa_frames")
        review_frames = export_review_frames(video_path, frames_dir, vinfo["duration"])

    try:
        video_disp = video_path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        video_disp = str(video_path)

    report = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "video": video_disp,
        "overall_status": overall_status,
        "failed_checks": failed_checks,
        "human_approved": None,
        "warnings": [
            "Human visual check required on review_frames: verify character traits (hair, outfit, props) with yes/no questions and listen to audio without captions.",
        ],
        "review_frames": review_frames,
        "checks": checks,
    }

    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"\n=== QA Gate: {overall_status} ({video_path.name}) ===")
    for name, res in checks.items():
        tag = "PASS" if res["pass"] else "FAIL"
        print(f"  [{tag}] {name}: {res['detail']}")
    print(f"  human_approved: {report['human_approved']}")
    if review_frames:
        print(f"  review_frames: {', '.join(review_frames)}")
    if report_path:
        print(f"  report: {report_path}")

    return 0 if overall_status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
