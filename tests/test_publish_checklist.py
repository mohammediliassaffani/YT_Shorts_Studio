#!/usr/bin/env python3
"""Unit tests for Task 11 publish checklist doc and blocking validator."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "check_publish_ready.py"
DOC = REPO_ROOT / "publish_checklist.md"


def valid_realistic_checklist() -> dict:
    return {
        "episode": "EP_TEST_01",
        "style_preset": "realistic",
        "audience": "not_made_for_kids",
        "audience_reason": "",
        "ai_labels": {
            "youtube_shorts": True,
            "instagram_reels": True,
            "facebook_reels": True,
            "tiktok": True,
        },
        "written_ai_disclosure_in_bio_and_desc": True,
        "ai_label_reason": "Photorealistic synthetic humans.",
        "story_distinctness_note": "New cafe twist about a dropped phone, completely distinct from the last five episodes.",
        "no_unconsented_likeness_or_voice": True,
        "audio_licenses": [
            {
                "source": "LTX-2.5 native English dialogue",
                "license": "LTX-2.x Community License (<$10M ARR)",
                "ai_music": False,
            }
        ],
        "ai_provenance_preserved": True,
    }


def valid_qa_report() -> dict:
    return {
        "overall_status": "PASS",
        "human_approved": True,
    }


class TestPublishChecklist(unittest.TestCase):
    def _run_validator(self, td: str, checklist: dict, qa_report: dict) -> subprocess.CompletedProcess[str]:
        cl_path = Path(td) / "publish_checklist.json"
        qa_path = Path(td) / "qa_report.json"
        cl_path.write_text(json.dumps(checklist), encoding="utf-8")
        qa_path.write_text(json.dumps(qa_report), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--checklist", str(cl_path), "--qa-report", str(qa_path)],
            capture_output=True,
            text=True,
        )

    def test_valid_realistic_and_anime_checklists_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p1 = self._run_validator(td, valid_realistic_checklist(), valid_qa_report())
            self.assertEqual(p1.returncode, 0, msg=p1.stdout + p1.stderr)
            self.assertIn("READY_TO_PUBLISH", p1.stdout)

            anime = valid_realistic_checklist()
            anime["style_preset"] = "anime"
            anime["ai_labels"] = {k: False for k in anime["ai_labels"]}
            anime["ai_label_reason"] = "Fully stylized non-realistic 2D anime fiction."
            p2 = self._run_validator(td, anime, valid_qa_report())
            self.assertEqual(p2.returncode, 0, msg=p2.stdout + p2.stderr)
            self.assertIn("READY_TO_PUBLISH", p2.stdout)

    def test_any_single_empty_or_missing_field_refused(self) -> None:
        cases = [
            ("empty_audience", lambda c, q: c.__setitem__("audience", "")),
            ("made_for_kids_no_reason", lambda c, q: (c.__setitem__("audience", "made_for_kids"), c.__setitem__("audience_reason", ""))),
            ("missing_platform_label", lambda c, q: c["ai_labels"].pop("tiktok")),
            ("blank_distinctness", lambda c, q: c.__setitem__("story_distinctness_note", "")),
            ("unconsented_face", lambda c, q: c.__setitem__("no_unconsented_likeness_or_voice", False)),
            ("empty_audio_licenses", lambda c, q: c.__setitem__("audio_licenses", [])),
            ("blank_license_text", lambda c, q: c["audio_licenses"][0].__setitem__("license", "   ")),
            ("qa_not_pass", lambda c, q: q.__setitem__("overall_status", "FAIL")),
            ("human_not_approved", lambda c, q: q.__setitem__("human_approved", None)),
            ("provenance_stripped", lambda c, q: c.__setitem__("ai_provenance_preserved", False)),
        ]
        with tempfile.TemporaryDirectory() as td:
            for name, mutate in cases:
                with self.subTest(case=name):
                    cl = copy.deepcopy(valid_realistic_checklist())
                    qa = copy.deepcopy(valid_qa_report())
                    mutate(cl, qa)
                    proc = self._run_validator(td, cl, qa)
                    self.assertEqual(proc.returncode, 1, msg=f"{name} should fail: {proc.stdout}")
                    self.assertIn("BLOCK", proc.stdout)

    def test_realistic_missing_any_platform_ai_label_refused(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for plat in ("youtube_shorts", "instagram_reels", "facebook_reels", "tiktok"):
                with self.subTest(platform=plat):
                    cl = copy.deepcopy(valid_realistic_checklist())
                    cl["ai_labels"][plat] = False
                    proc = self._run_validator(td, cl, valid_qa_report())
                    self.assertEqual(proc.returncode, 1, msg=f"{plat}=False should fail for realistic")
                    self.assertIn(plat, proc.stdout)

    def test_test09_diag_english_currently_blocked(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--episode", "TEST09_diag_english"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 1, msg=proc.stdout + proc.stderr)
        self.assertIn("BLOCK", proc.stdout)

    def test_3d_without_ltx_written_disclosure_refused(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cl = copy.deepcopy(valid_realistic_checklist())
            cl["style_preset"] = "3d"
            cl["ai_labels"] = {k: False for k in cl["ai_labels"]}
            cl["ai_label_reason"] = "Stylized 3D office satire."
            cl["written_ai_disclosure_in_bio_and_desc"] = False
            proc = self._run_validator(td, cl, valid_qa_report())
            self.assertEqual(proc.returncode, 1, msg=f"3d without written LTX disclosure should fail: {proc.stdout}")
            self.assertIn("written_ai_disclosure_in_bio_and_desc", proc.stdout)

    def test_publish_checklist_doc_covers_all_four_platforms_and_deadlines(self) -> None:
        self.assertTrue(DOC.is_file())
        text = DOC.read_text(encoding="utf-8")
        for token in (
            "YouTube",
            "Instagram",
            "Facebook",
            "TikTok",
            "2027",
            "Dec 4, 2026",
            "C2PA",
            "SynthID",
            "LTX-2.x",
            "W-8BEN",
            "Article 12",
        ):
            self.assertIn(token, text, msg=f"Missing required term '{token}' in publish_checklist.md")


if __name__ == "__main__":
    unittest.main()
