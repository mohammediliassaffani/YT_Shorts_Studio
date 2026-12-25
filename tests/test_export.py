#!/usr/bin/env python3
"""Unit tests for scripts/export_short.py."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import export_short as es  # noqa: E402


def _make_tone_clip(path: Path, color: str, frames: int, freq: int, size: str = "320x568") -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg required for tests/test_export.py")
    dur = frames / 24.0
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            f"color=c={color}:s={size}:r=24",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency={freq}:sample_rate=48000",
            "-t",
            f"{dur:.6f}",
            "-frames:v",
            str(frames),
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(path),
        ],
        check=True,
    )


class TestExportShort(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.ep_dir = Path(self.tmp.name) / "EP_TEST"
        (self.ep_dir / "02_raw_clips").mkdir(parents=True, exist_ok=True)
        (self.ep_dir / "03_final_export").mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_last_frame_extracts_exact_final_frame(self) -> None:
        ffmpeg = shutil.which("ffmpeg")
        assert ffmpeg is not None
        red = Path(self.tmp.name) / "red.mp4"
        green = Path(self.tmp.name) / "green.mp4"
        combo = Path(self.tmp.name) / "combo.mp4"
        out_png = Path(self.tmp.name) / "last.png"

        # 23 red frames + 1 green final frame
        _make_tone_clip(red, "red", 23, 440, size="64x64")
        _make_tone_clip(green, "lime", 1, 440, size="64x64")
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(red),
                "-i",
                str(green),
                "-filter_complex",
                "[0:v][1:v]concat=n=2:v=1:a=0[v]",
                "-map",
                "[v]",
                "-c:v",
                "libx264",
                "-preset",
                "ultrafast",
                "-pix_fmt",
                "yuv420p",
                str(combo),
            ],
            check=True,
        )

        with contextlib.redirect_stdout(io.StringIO()):
            rc = es.main(["last-frame", "--input", str(combo), "--output", str(out_png)])
        self.assertEqual(rc, 0)
        self.assertTrue(out_png.is_file())

        # Read single center pixel RGB via ffmpeg rawvideo
        px = subprocess.check_output(
            [
                ffmpeg,
                "-v",
                "error",
                "-i",
                str(out_png),
                "-vf",
                "scale=1:1",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ]
        )
        r, g, b = px[0], px[1], px[2]
        self.assertGreater(g, 180, msg=f"Expected lime/green final frame, got RGB=({r},{g},{b})")
        self.assertLess(r, 80, msg=f"Expected lime/green final frame, got RGB=({r},{g},{b})")

    def test_parse_loudnorm_json(self) -> None:
        sample = """
[Parsed_loudnorm_0 @ 000]
{
    "input_i" : "-18.42",
    "input_tp" : "-2.10",
    "input_lra" : "4.80",
    "input_thresh" : "-28.50",
    "output_i" : "-14.01",
    "output_tp" : "-1.50",
    "output_lra" : "4.70",
    "output_thresh" : "-24.10",
    "normalization_type" : "linear",
    "target_offset" : "0.01"
}
"""
        parsed = es.parse_loudnorm_json(sample)
        self.assertEqual(parsed["input_i"], "-18.42")
        self.assertEqual(parsed["target_offset"], "0.01")

    def test_write_ass_file_arabic_rtl(self) -> None:
        ass_path = self.ep_dir / "03_final_export" / "test_ar.ass"
        count = es.write_ass_file(
            ass_path,
            {
                "lines": [
                    {
                        "start": 0.25,
                        "end": 1.85,
                        "primary": "فين غادين نشربو قهوة اليوم؟",
                        "secondary": "(Where are we grabbing coffee?)",
                    }
                ]
            },
            title="AR_TEST",
        )
        self.assertEqual(count, 2)
        text = ass_path.read_text(encoding="utf-8")
        self.assertIn("فين غادين نشربو قهوة اليوم؟", text)
        self.assertIn("0:00:00.25,0:00:01.85", text)
        self.assertIn("Style: Primary", text)

    def test_unlicensed_ambience_rejected(self) -> None:
        clip1 = self.ep_dir / "02_raw_clips" / "01.mp4"
        _make_tone_clip(clip1, "blue", 48, 440)
        cfg_path = self.ep_dir / "03_final_export" / "export.json"
        cfg_path.write_text(
            json.dumps(
                {
                    "clips": [{"path": "02_raw_clips/01.mp4"}],
                    "ambience": {"path": "02_raw_clips/01.mp4", "volume_db": -26},
                }
            ),
            encoding="utf-8",
        )
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = es.main(["export", "--config", str(cfg_path), "--no-nvenc"])
        self.assertEqual(rc, 2)
        self.assertIn("license", err.getvalue().lower())

    def test_protected_test01_originals_refused(self) -> None:
        cfg_path = self.ep_dir / "03_final_export" / "export.json"
        cfg_path.write_text(
            json.dumps(
                {
                    "output_name": "03_final_export/TEST01_three_friends_street_final_v2.mp4",
                    "clips": [{"path": "02_raw_clips/01.mp4"}],
                }
            ),
            encoding="utf-8",
        )
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = es.main(["export", "--config", str(cfg_path), "--no-nvenc"])
        self.assertEqual(rc, 2)
        self.assertIn("protected TEST01", err.getvalue())

    def test_export_determinism_and_reels_copy(self) -> None:
        c1 = self.ep_dir / "02_raw_clips" / "01.mp4"
        c2 = self.ep_dir / "02_raw_clips" / "02.mp4"
        _make_tone_clip(c1, "blue", 48, 440)
        _make_tone_clip(c2, "green", 48, 550)
        cfg_path = self.ep_dir / "03_final_export" / "export.json"
        cfg_path.write_text(
            json.dumps(
                {
                    "fps": 24,
                    "width": 1080,
                    "height": 1920,
                    "make_reels_copy": True,
                    "output_name": "03_final_export/out.mp4",
                    "reels_output_name": "03_final_export/out_reels.mp4",
                    "clips": [
                        {"path": "02_raw_clips/01.mp4", "trim_start": 0.0, "join": "start"},
                        {"path": "02_raw_clips/02.mp4", "trim_start": 0.0, "join": "chain"},
                    ],
                }
            ),
            encoding="utf-8",
        )

        frame_counts = []
        for _ in range(2):
            with contextlib.redirect_stdout(io.StringIO()):
                rc = es.main(["export", "--config", str(cfg_path), "--no-nvenc"])
            self.assertEqual(rc, 0)
            info = es.probe_video_info(self.ep_dir / "03_final_export" / "out.mp4")
            self.assertEqual((info["width"], info["height"]), (1080, 1920))
            self.assertEqual(info["r_frame_rate"], "24/1")
            frame_counts.append(info["nb_read_frames"])

        self.assertEqual(frame_counts[0], frame_counts[1])
        reels = self.ep_dir / "03_final_export" / "out_reels.mp4"
        self.assertTrue(reels.is_file())
        ffprobe = shutil.which("ffprobe")
        assert ffprobe is not None
        br = subprocess.check_output(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "a:0",
                "-show_entries",
                "stream=bit_rate",
                "-of",
                "csv=p=0",
                str(reels),
            ],
            text=True,
        ).strip()
        self.assertTrue(br.isdigit() and int(br) <= 145000, msg=f"Unexpected Reels audio bitrate: {br}")

    def test_dynamic_pop_captions_speaker_styles_pass_qa_ass_parser(self) -> None:
        import qa_gate as qg

        ass_path = self.ep_dir / "03_final_export" / "test_styles.ass"
        count = es.write_ass_file(
            ass_path,
            {
                "pop_in": True,
                "primary_margin_v": 470,
                "lines": [
                    {"start": 0.10, "end": 1.20, "style": "Primary", "primary": "Nobody leaves."},
                    {"start": 1.30, "end": 2.40, "style": "SpeakerB", "primary": "We charge for chairs."},
                    {"start": 2.50, "end": 3.50, "style": "Punch", "primary": "FORTY DOLLARS."},
                ],
            },
            title="POP_TEST",
        )
        self.assertEqual(count, 3)
        text = ass_path.read_text(encoding="utf-8")
        self.assertIn("Style: SpeakerB,", text)
        self.assertIn("Style: Punch,", text)
        self.assertIn(r"\fscx88\fscy88", text)
        res = qg.check_ass_captions(ass_path, 4.0)
        self.assertTrue(res["pass"], msg=res)
        self.assertEqual(set(res["measured"]["used_styles"]), {"Primary", "SpeakerB", "Punch"})

    def test_per_clip_zoom_preserves_exact_frame_count(self) -> None:
        clip1 = self.ep_dir / "02_raw_clips" / "z1.mp4"
        _make_tone_clip(clip1, "blue", 48, 440)
        cfg_path = self.ep_dir / "03_final_export" / "export_zoom.json"
        cfg_path.write_text(
            json.dumps(
                {
                    "fps": 24,
                    "width": 1080,
                    "height": 1920,
                    "output_name": "03_final_export/out_zoom.mp4",
                    "clips": [
                        {
                            "path": "02_raw_clips/z1.mp4",
                            "trim_start": 0.0,
                            "trim_end": 0.0,
                            "zoom_start": 1.0,
                            "zoom_end": 1.15,
                            "zoom_y": 0.35,
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        with contextlib.redirect_stdout(io.StringIO()):
            rc = es.main(["export", "--config", str(cfg_path), "--no-nvenc"])
        self.assertEqual(rc, 0)
        info = es.probe_video_info(self.ep_dir / "03_final_export" / "out_zoom.mp4")
        self.assertEqual(info["nb_read_frames"], 48)

    def test_sfx_requires_license_and_mixes_cleanly(self) -> None:
        clip1 = self.ep_dir / "02_raw_clips" / "s1.mp4"
        _make_tone_clip(clip1, "green", 48, 440)
        sfx_wav = self.ep_dir / "02_raw_clips" / "hit.wav"
        ffmpeg = shutil.which("ffmpeg")
        assert ffmpeg is not None
        subprocess.run(
            [
                ffmpeg, "-y", "-v", "error", "-f", "lavfi",
                "-i", "sine=frequency=880:duration=0.25",
                "-ar", "48000", "-ac", "2", str(sfx_wav),
            ],
            check=True,
        )

        # Missing license -> exit 2
        bad_cfg = self.ep_dir / "03_final_export" / "export_sfx_bad.json"
        bad_cfg.write_text(
            json.dumps(
                {
                    "clips": [{"path": "02_raw_clips/s1.mp4"}],
                    "sfx": [{"path": "02_raw_clips/hit.wav", "at_s": 0.2, "volume_db": -6}],
                }
            ),
            encoding="utf-8",
        )
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc_bad = es.main(["export", "--config", str(bad_cfg), "--no-nvenc"])
        self.assertEqual(rc_bad, 2)
        self.assertIn("license", err.getvalue().lower())

        # Valid license -> exit 0
        ok_cfg = self.ep_dir / "03_final_export" / "export_sfx_ok.json"
        ok_cfg.write_text(
            json.dumps(
                {
                    "output_name": "03_final_export/out_sfx.mp4",
                    "clips": [{"path": "02_raw_clips/s1.mp4"}],
                    "sfx": [
                        {
                            "path": "02_raw_clips/hit.wav",
                            "at_s": 0.5,
                            "volume_db": -6,
                            "license": "CC0 procedural test tone",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        with contextlib.redirect_stdout(io.StringIO()):
            rc_ok = es.main(["export", "--config", str(ok_cfg), "--no-nvenc"])
        self.assertEqual(rc_ok, 0)
        self.assertTrue((self.ep_dir / "03_final_export" / "out_sfx.mp4").is_file())


if __name__ == "__main__":
    unittest.main()
