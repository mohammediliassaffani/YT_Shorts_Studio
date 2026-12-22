#!/usr/bin/env python3
"""Unit tests for style presets, new-episode validation, and shared library (Task 8)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "yt_shorts_pipeline.py"


class TestStylePresetsAndLibrary(unittest.TestCase):
    def test_style_presets_json_valid(self) -> None:
        presets_path = REPO_ROOT / "00_SHARED_ASSETS" / "style_presets.json"
        self.assertTrue(presets_path.is_file())
        raw = presets_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        presets = data["presets"]
        self.assertEqual(set(presets.keys()), {"realistic", "anime", "3d"})
        self.assertIs(presets["realistic"]["ai_label"], True)
        self.assertIs(presets["anime"]["ai_label"], False)
        self.assertIs(presets["3d"]["ai_label"], False)
        low = raw.lower()
        for banned in ("pixar", "ghibli", "disney"):
            self.assertNotIn(banned, low, msg=f"Trademarked name '{banned}' found in style_presets.json")

    def test_new_episode_refuses_unknown_style(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "new-episode", "TEST_BAD", "--style", "pixar", "--root", td],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse((Path(td) / "01_EPISODES" / "TEST_BAD").exists())

    def test_new_episode_accepts_all_three_presets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for style in ("realistic", "anime", "3d"):
                ep_name = f"EP_{style.upper()}"
                proc = subprocess.run(
                    [sys.executable, str(SCRIPT), "new-episode", ep_name, "--style", style, "--root", td],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, msg=proc.stderr)
                ep_dir = Path(td) / "01_EPISODES" / ep_name
                for sub in (
                    "00_prompts",
                    "01_refs",
                    "02_raw_clips",
                    "02_voice",
                    "03_final_export",
                    "04_api_generated/images",
                    "04_api_generated/videos",
                ):
                    self.assertTrue((ep_dir / sub).is_dir(), msg=f"Missing {sub} for {style}")

    def test_shared_library_realistic_masters(self) -> None:
        lib = REPO_ROOT / "00_SHARED_ASSETS" / "characters_library" / "realistic"
        for cid in ("char_karim_01", "char_salma_01"):
            self.assertTrue((lib / cid / "master.png").is_file(), msg=f"Missing master.png for {cid}")
            self.assertTrue((lib / cid / "traits.md").is_file(), msg=f"Missing traits.md for {cid}")

    def test_shared_library_realistic_locations(self) -> None:
        locs = REPO_ROOT / "00_SHARED_ASSETS" / "locations" / "realistic"
        for lid in ("loc_kitchen_01", "loc_street_01"):
            self.assertTrue((locs / lid / "plate.png").is_file(), msg=f"Missing plate.png for {lid}")


if __name__ == "__main__":
    unittest.main()
