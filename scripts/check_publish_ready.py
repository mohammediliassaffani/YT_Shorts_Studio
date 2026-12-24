#!/usr/bin/env python3
"""Blocking pre-publish checklist validator for YT_Shorts_Studio (Task 11, stdlib only)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VALID_PRESETS = ("realistic", "anime", "3d")
PLATFORMS = ("youtube_shorts", "instagram_reels", "facebook_reels", "tiktok")


def _is_nonempty_str(val: Any, min_len: int = 1) -> bool:
    return isinstance(val, str) and len(val.strip()) >= min_len


def build_blank_template(episode: str) -> dict[str, Any]:
    return {
        "episode": episode,
        "style_preset": "",
        "audience": "",
        "audience_reason": "",
        "ai_labels": {p: None for p in PLATFORMS},
        "written_ai_disclosure_in_bio_and_desc": None,
        "ai_label_reason": "",
        "story_distinctness_note": "",
        "no_unconsented_likeness_or_voice": None,
        "audio_licenses": [],
        "ai_provenance_preserved": None,
    }


def evaluate_publish_readiness(
    checklist: dict[str, Any] | None,
    qa_report: dict[str, Any] | None,
    checklist_error: str | None = None,
    qa_error: str | None = None,
) -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []

    if checklist is None:
        msg = checklist_error or "publish_checklist.json is missing or unreadable"
        for key in (
            "a_audience",
            "b_style_and_ai_labels",
            "c_story_distinctness",
            "d_consent",
            "e_audio_licenses",
            "g_ai_provenance",
        ):
            checks[key] = {"pass": False, "detail": msg}
    else:
        # (a) Audience
        audience = checklist.get("audience")
        aud_reason = checklist.get("audience_reason")
        if not _is_nonempty_str(audience):
            checks["a_audience"] = {"pass": False, "detail": "audience is empty or missing"}
        elif audience.strip() == "not_made_for_kids":
            checks["a_audience"] = {"pass": True, "detail": "not_made_for_kids (general audience)"}
        elif _is_nonempty_str(aud_reason, min_len=5):
            checks["a_audience"] = {
                "pass": True,
                "detail": f"audience='{audience.strip()}' with written audience_reason",
            }
        else:
            checks["a_audience"] = {
                "pass": False,
                "detail": f"audience='{audience.strip()}' requires a non-empty audience_reason",
            }

        # (b) Style preset & AI labels across all 4 platforms
        preset = checklist.get("style_preset")
        labels = checklist.get("ai_labels")
        label_reason = checklist.get("ai_label_reason")
        b_issues: list[str] = []
        if not _is_nonempty_str(preset) or preset.strip() not in VALID_PRESETS:
            b_issues.append(f"style_preset must be one of {VALID_PRESETS} (got {preset!r})")
        if not isinstance(labels, dict):
            b_issues.append("ai_labels must be an object covering all 4 platforms")
        else:
            for plat in PLATFORMS:
                if plat not in labels or not isinstance(labels[plat], bool):
                    b_issues.append(f"ai_labels.{plat} must be an explicit boolean (true/false)")
                elif _is_nonempty_str(preset) and preset.strip() == "realistic" and labels[plat] is not True:
                    b_issues.append(f"realistic preset requires ai_labels.{plat}=true")
        if _is_nonempty_str(preset) and preset.strip() in ("anime", "3d"):
            if not _is_nonempty_str(label_reason, min_len=5):
                b_issues.append(f"{preset.strip()} preset requires a non-empty ai_label_reason")
        if checklist.get("written_ai_disclosure_in_bio_and_desc") is not True:
            b_issues.append(
                "written_ai_disclosure_in_bio_and_desc must be true for ALL styles (LTX-2.x License FAQ [O10])"
            )
        checks["b_style_and_ai_labels"] = {
            "pass": len(b_issues) == 0,
            "detail": "OK (all 4 platforms set)" if not b_issues else "; ".join(b_issues),
        }

        # (c) Story distinctness vs last 5 episodes
        distinct = checklist.get("story_distinctness_note")
        if _is_nonempty_str(distinct, min_len=15):
            checks["c_story_distinctness"] = {"pass": True, "detail": "OK"}
        else:
            checks["c_story_distinctness"] = {
                "pass": False,
                "detail": "story_distinctness_note must be a sentence (>= 15 chars) explaining difference from last 5 episodes",
            }

        # (d) Likeness & voice consent
        consent = checklist.get("no_unconsented_likeness_or_voice")
        if consent is True:
            checks["d_consent"] = {"pass": True, "detail": "OK (no unconsented face/voice)"}
        else:
            checks["d_consent"] = {
                "pass": False,
                "detail": "no_unconsented_likeness_or_voice must be true",
            }

        # (e) Sound & music licenses
        licenses = checklist.get("audio_licenses")
        e_issues: list[str] = []
        if not isinstance(licenses, list) or len(licenses) == 0:
            e_issues.append("audio_licenses must be a non-empty list covering every sound/dialogue/music source")
        else:
            for idx, item in enumerate(licenses):
                if not isinstance(item, dict):
                    e_issues.append(f"audio_licenses[{idx}] must be an object with source and license")
                    continue
                if not _is_nonempty_str(item.get("source")):
                    e_issues.append(f"audio_licenses[{idx}].source is empty")
                if not _is_nonempty_str(item.get("license")):
                    e_issues.append(f"audio_licenses[{idx}].license is empty")
                if item.get("ai_music") is True:
                    warnings.append(
                        f"audio_licenses[{idx}] marked ai_music=true: excluded from YouTube Premium/Music payouts (Dec 4, 2026 rule)."
                    )
        checks["e_audio_licenses"] = {
            "pass": len(e_issues) == 0,
            "detail": f"OK ({len(licenses)} source(s) licensed)" if not e_issues else "; ".join(e_issues),
        }

        # (g) AI provenance preserved
        prov = checklist.get("ai_provenance_preserved")
        if prov is True:
            checks["g_ai_provenance"] = {"pass": True, "detail": "OK (C2PA/SynthID provenance kept)"}
        else:
            checks["g_ai_provenance"] = {
                "pass": False,
                "detail": "ai_provenance_preserved must be true (do not strip C2PA/SynthID marks)",
            }

    # (f) QA gate PASS and human_approved == true
    if qa_report is None:
        checks["f_qa_and_human_approval"] = {
            "pass": False,
            "detail": qa_error or "qa_report.json is missing or unreadable",
        }
    else:
        f_issues: list[str] = []
        if qa_report.get("overall_status") != "PASS":
            f_issues.append(f"qa_report.overall_status must be 'PASS' (got {qa_report.get('overall_status')!r})")
        if qa_report.get("human_approved") is not True:
            f_issues.append(
                f"qa_report.human_approved must be true (got {qa_report.get('human_approved')!r})"
            )
        checks["f_qa_and_human_approval"] = {
            "pass": len(f_issues) == 0,
            "detail": "OK (QA PASS + human_approved=true)" if not f_issues else "; ".join(f_issues),
        }

    # Stable ordered view (a through g)
    ordered_keys = [
        "a_audience",
        "b_style_and_ai_labels",
        "c_story_distinctness",
        "d_consent",
        "e_audio_licenses",
        "f_qa_and_human_approval",
        "g_ai_provenance",
    ]
    ordered_checks = {k: checks[k] for k in ordered_keys}
    failed = [k for k in ordered_keys if not ordered_checks[k]["pass"]]

    warnings.append(
        "YPP reminder: starting Feb 1, 2027, Shorts ad payouts require 10M trailing 90-day views (accept Studio terms by Jan 31, 2027)."
    )

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "READY_TO_PUBLISH" if not failed else "BLOCK",
        "failed_checks": failed,
        "checks": ordered_checks,
        "warnings": warnings,
    }


def _load_json(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    if not path.is_file():
        return None, f"File not found: {path}"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"Unreadable JSON ({path}): {exc}"
    if not isinstance(data, dict):
        return None, f"Expected JSON object in {path}"
    return data, None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate all 7 mandatory pre-publish checks (a-g) across 4 platforms."
    )
    parser.add_argument("--episode", help="Episode folder name under 01_EPISODES/")
    parser.add_argument("--checklist", help="Explicit path to publish_checklist.json")
    parser.add_argument("--qa-report", help="Explicit path to qa_report.json")
    parser.add_argument(
        "--init-template",
        action="store_true",
        help="Write a blank publish_checklist.json template (never overwrites existing file)",
    )
    parser.add_argument(
        "--write-clearance",
        help="Optional output path to save the validation JSON report",
    )
    args = parser.parse_args(argv)

    if args.init_template:
        if not args.episode:
            print("[ERROR] --init-template requires --episode", file=sys.stderr)
            return 2
        target = (
            PROJECT_ROOT
            / "01_EPISODES"
            / args.episode.strip()
            / "03_final_export"
            / "publish_checklist.json"
        )
        if target.exists():
            print(f"[ERROR] Refusing to overwrite existing checklist: {target}", file=sys.stderr)
            return 2
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(build_blank_template(args.episode.strip()), indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"[CREATED] Blank template: {target}")
        return 0

    if args.episode:
        ep_export = PROJECT_ROOT / "01_EPISODES" / args.episode.strip() / "03_final_export"
        checklist_path = Path(args.checklist) if args.checklist else (ep_export / "publish_checklist.json")
        qa_path = Path(args.qa_report) if args.qa_report else (ep_export / "qa_report.json")
    elif args.checklist and args.qa_report:
        checklist_path = Path(args.checklist)
        qa_path = Path(args.qa_report)
    else:
        print(
            "[ERROR] Provide --episode <EP_NAME>, or both --checklist and --qa-report.",
            file=sys.stderr,
        )
        return 2

    checklist, cl_err = _load_json(checklist_path)
    qa_report, qa_err = _load_json(qa_path)
    result = evaluate_publish_readiness(checklist, qa_report, cl_err, qa_err)

    print(f"=== Publish Readiness Check: {result['status']} ===")
    for key, info in result["checks"].items():
        tag = "PASS" if info["pass"] else "FAIL"
        print(f"  [{tag}] {key}: {info['detail']}")
    for warn in result["warnings"]:
        print(f"  [WARN] {warn}")

    if args.write_clearance:
        out_path = Path(args.write_clearance)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"  report: {out_path}")

    return 0 if result["status"] == "READY_TO_PUBLISH" else 1


if __name__ == "__main__":
    raise SystemExit(main())
