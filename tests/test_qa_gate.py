#!/usr/bin/env python3
"""Unit tests for scripts/qa_gate.py."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import qa_gate as qg  # noqa: E402


class TestQaGate(unittest.TestCase):
    def test_ass_parser_detects_overlap_and_unsafe_margin(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # Dual-layer at same timestamp (valid)
            ok_ass = Path(td) / "ok.ass"
            ok_ass.write_text(
                "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n\n"
                "[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
                "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                "Alignment, MarginL, MarginR, MarginV, Encoding\n"
                "Style: Primary,Arial,64,&H0026C8FF,&H00FFFFFF,&H00121218,&H80000000,-1,0,0,0,100,100,0,0,1,6,3,2,80,80,535,1\n"
                "Style: Secondary,Arial,42,&H00FFFFFF,&H00FFFFFF,&H00121218,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,455,1\n\n"
                "[Events]\n"
                "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                "Dialogue: 1,0:00:00.25,0:00:01.85,Primary,,0,0,0,,Line 1\n"
                "Dialogue: 0,0:00:00.25,0:00:01.85,Secondary,,0,0,0,,(Line 1 EN)\n",
                encoding="utf-8",
            )
            res_ok = qg.check_ass_captions(ok_ass, video_duration=12.0)
            self.assertTrue(res_ok["pass"], msg=res_ok["detail"])

            # Same-layer overlap + unsafe MarginV=100 (invalid)
            bad_ass = Path(td) / "bad.ass"
            bad_ass.write_text(
                "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n\n"
                "[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
                "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                "Alignment, MarginL, MarginR, MarginV, Encoding\n"
                "Style: Low,Arial,64,&H0026C8FF,&H00FFFFFF,&H00121218,&H80000000,-1,0,0,0,100,100,0,0,1,6,3,2,80,80,100,1\n\n"
                "[Events]\n"
                "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                "Dialogue: 0,0:00:00.20,0:00:02.00,Low,,0,0,0,,First\n"
                "Dialogue: 0,0:00:01.50,0:00:03.00,Low,,0,0,0,,Overlap\n",
                encoding="utf-8",
            )
            res_bad = qg.check_ass_captions(bad_ass, video_duration=12.0)
            self.assertFalse(res_bad["pass"])
            self.assertIn("MarginV=100", res_bad["detail"])
            self.assertIn("Overlap on Layer 0", res_bad["detail"])

    def test_style_and_ai_label_rules(self) -> None:
        self.assertFalse(qg.check_style_and_ai_label({"style_preset": "realistic", "ai_label": False})["pass"])
        self.assertTrue(qg.check_style_and_ai_label({"style_preset": "realistic", "ai_label": True})["pass"])
        self.assertTrue(qg.check_style_and_ai_label({"style_preset": "anime", "ai_label": False})["pass"])
        self.assertFalse(qg.check_style_and_ai_label({"style_preset": "pixar", "ai_label": False})["pass"])

    def test_black_and_freeze_parsers(self) -> None:
        sample = (
            "[blackdetect @ 000] black_start:0.0 black_end:0.45 black_duration:0.45\n"
            "[freezedetect @ 000] freeze_start: 2.10\n"
            "[freezedetect @ 000] freeze_duration: 1.55\n"
        )
        blacks = qg.parse_blackdetect(sample)
        freezes = qg.parse_freezedetect(sample)
        self.assertEqual(len(blacks), 1)
        self.assertAlmostEqual(blacks[0]["duration"], 0.45)
        self.assertEqual(len(freezes), 1)
        self.assertAlmostEqual(freezes[0]["duration"], 1.55)
        self.assertEqual(qg.parse_blackdetect("no events"), [])
        self.assertEqual(qg.parse_freezedetect("no events"), [])

    def test_qa_gate_fails_old_test01_v2_and_passes_rebuilt(self) -> None:
        ep_out = REPO_ROOT / "01_EPISODES" / "TEST01_three_friends_street" / "03_final_export"
        old_mp4 = ep_out / "TEST01_three_friends_street_final_v2.mp4"
        old_ass = ep_out / "test01_captions_v2.ass"
        rebuilt_mp4 = ep_out / "TEST01_three_friends_street_rebuilt.mp4"
        cfg = ep_out / "export.json"
        if not (old_mp4.is_file() and rebuilt_mp4.is_file()):
            self.skipTest("TEST01 exports not present locally")

        with tempfile.TemporaryDirectory() as td:
            old_rep = Path(td) / "old_qa.json"
            with contextlib.redirect_stdout(io.StringIO()):
                rc_old = qg.main(
                    ["--video", str(old_mp4), "--ass", str(old_ass), "--report", str(old_rep), "--no-frames"]
                )
            self.assertEqual(rc_old, 1)
            old_data = json.loads(old_rep.read_text(encoding="utf-8"))
            self.assertEqual(old_data["overall_status"], "FAIL")
            self.assertIn("opening_level", old_data["failed_checks"])
            self.assertIn("first_speech", old_data["failed_checks"])

            new_rep = Path(td) / "new_qa.json"
            with contextlib.redirect_stdout(io.StringIO()):
                rc_new = qg.main(
                    ["--video", str(rebuilt_mp4), "--config", str(cfg), "--report", str(new_rep), "--no-frames"]
                )
            self.assertEqual(rc_new, 0)
            new_data = json.loads(new_rep.read_text(encoding="utf-8"))
            self.assertEqual(new_data["overall_status"], "PASS")
            self.assertIsNone(new_data["human_approved"])


if __name__ == "__main__":
    unittest.main()
