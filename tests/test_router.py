#!/usr/bin/env python3
"""Unit tests for strict validation and ffprobe verification in scripts/colab_router.py."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import colab_router as cr  # noqa: E402

FAKE_TOKEN = "test-secret-token-xyz123"


def _make_media_fixtures(fixture_dir: Path) -> dict[str, Path]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to build test fixtures for tests/test_router.py")

    video_121 = fixture_dir / "video_121.mp4"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=blue:s=576x1024:r=24",
            "-frames:v",
            "121",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            str(video_121),
        ],
        check=True,
    )

    image_864 = fixture_dir / "image_864x1536.png"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=green:s=864x1536",
            "-frames:v",
            "1",
            str(image_864),
        ],
        check=True,
    )

    ref1 = fixture_dir / "ref1.png"
    ref2 = fixture_dir / "ref2.png"
    for ref, color in ((ref1, "red"), (ref2, "yellow")):
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"color=c={color}:s=64x64",
                "-frames:v",
                "1",
                str(ref),
            ],
            check=True,
        )
    return {"video_121": video_121, "image_864": image_864, "ref1": ref1, "ref2": ref2}


class FakeColabServer:
    def __init__(self, bridge_dir: Path, fixtures: dict[str, Path]) -> None:
        self.bridge_dir = bridge_dir
        self.fixtures = fixtures
        self.submit_requests: list[dict[str, Any]] = []
        self.status_override: dict[str, Any] = {}
        self.output_fixture: Path = fixtures["video_121"]
        self.output_subdir: str = "videos"
        self.output_filename: str = "fake_output.mp4"
        self.jobs: dict[str, dict[str, Any]] = {}

        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return

            def _send_json(self, code: int, body: dict[str, Any]) -> None:
                raw = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_POST(self) -> None:
                if self.path != "/submit":
                    self._send_json(404, {"detail": "not found"})
                    return
                if self.headers.get("Authorization") != f"Bearer {FAKE_TOKEN}":
                    self._send_json(401, {"detail": "unauthorized"})
                    return
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                outer.submit_requests.append(payload)

                dest_dir = outer.bridge_dir / "outputs" / outer.output_subdir
                dest_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(outer.output_fixture, dest_dir / outer.output_filename)

                job_id = f"job-{len(outer.submit_requests)}"
                status_body = {
                    "job_id": job_id,
                    "status": "done",
                    "output_filename": outer.output_filename,
                }
                status_body.update(outer.status_override)
                outer.jobs[job_id] = status_body
                self._send_json(202, {"job_id": job_id, "status": "queued"})

            def do_GET(self) -> None:
                if self.path.startswith("/status/"):
                    if self.headers.get("Authorization") != f"Bearer {FAKE_TOKEN}":
                        self._send_json(401, {"detail": "unauthorized"})
                        return
                    job_id = self.path.split("/status/", 1)[1]
                    if job_id not in outer.jobs:
                        self._send_json(404, {"detail": "missing"})
                        return
                    self._send_json(200, outer.jobs[job_id])
                    return
                self._send_json(404, {"detail": "not found"})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


class TestColabRouterStrict(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture_tmp = tempfile.TemporaryDirectory()
        cls.fixtures = _make_media_fixtures(Path(cls.fixture_tmp.name))

    @classmethod
    def tearDownClass(cls) -> None:
        cls.fixture_tmp.cleanup()

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "studio"
        self.bridge = Path(self.tmp.name) / "bridge"
        self.root.mkdir(parents=True, exist_ok=True)
        self.bridge.mkdir(parents=True, exist_ok=True)
        self.spend_log = self.root / "memory-bank" / "api_spend_log.json"
        self.env_path = self.root / ".env"
        self.env_path.write_text(
            f"GDRIVE_BRIDGE_DIR={self.bridge}\nCOLAB_API_TOKEN={FAKE_TOKEN}\n",
            encoding="utf-8",
        )
        self.fake = FakeColabServer(self.bridge, self.fixtures)
        (self.bridge / "endpoint_video.json").write_text(
            json.dumps({"base_url": self.fake.base_url}), encoding="utf-8"
        )
        (self.bridge / "endpoint_image.json").write_text(
            json.dumps({"base_url": self.fake.base_url}), encoding="utf-8"
        )

    def tearDown(self) -> None:
        self.fake.close()
        self.tmp.cleanup()

    def _run_router(self, argv: list[str]) -> tuple[int, str, str]:
        fast_media_cfg = {
            "video": {**cr.MEDIA_CONFIG["video"], "poll_interval": 0.02},
            "image": {**cr.MEDIA_CONFIG["image"], "poll_interval": 0.02},
        }
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with (
            mock.patch.object(cr, "PROJECT_ROOT", self.root),
            mock.patch.object(cr, "ENV_PATH", self.env_path),
            mock.patch.object(cr, "SPEND_LOG_PATH", self.spend_log),
            mock.patch.object(cr, "MEDIA_CONFIG", fast_media_cfg),
            mock.patch.dict("os.environ", {}, clear=False),
            contextlib.redirect_stdout(out_buf),
            contextlib.redirect_stderr(err_buf),
        ):
            rc = cr.main(argv)
        return rc, out_buf.getvalue(), err_buf.getvalue()

    def _assert_no_token_leak(self, *texts: str) -> None:
        for t in texts:
            self.assertNotIn(FAKE_TOKEN, t)

    def test_valid_video_job(self) -> None:
        self.fake.output_subdir = "videos"
        self.fake.output_fixture = self.fixtures["video_121"]
        self.fake.output_filename = "valid_clip.mp4"
        expected_ref = "EP_T_clip1_ref1.png"
        self.fake.status_override = {
            "used_ref_image": expected_ref,
            "actual_num_frames": 121,
        }

        rc, out, err = self._run_router(
            [
                "--type", "video",
                "--episode", "EP_T",
                "--clip", "clip1",
                "--frames", "121",
                "--frame-rate", "24",
                "--ref-strength", "0.85",
                "--ref-image", str(self.fixtures["ref1"]),
                "--prompt", "A friendly walk down a sunny street",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 0, msg=f"stderr={err}")
        self.assertEqual(len(self.fake.submit_requests), 1)
        req = self.fake.submit_requests[0]
        self.assertEqual(req["ref_image_strength"], 0.85)
        self.assertEqual(req["frame_rate"], 24.0)
        self.assertEqual(req["ref_image_filename"], expected_ref)

        ledger_text = self.spend_log.read_text(encoding="utf-8")
        ledger = json.loads(ledger_text)
        entry = ledger["calls"][-1]
        self.assertEqual(entry["requested_frames"], 121)
        self.assertEqual(entry["actual_frames"], 121)
        self.assertTrue(entry["verification_passed"])

        sidecar_path = self.root / "01_EPISODES" / "EP_T" / "04_api_generated" / "videos" / "valid_clip.json"
        self.assertTrue(sidecar_path.is_file())
        sidecar_text = sidecar_path.read_text(encoding="utf-8")
        sidecar = json.loads(sidecar_text)
        self.assertEqual(sidecar["actual"]["frames"], 121)
        self.assertIn("--ref-strength 0.85", sidecar["command"])
        self.assertTrue(sidecar["verification_passed"])
        self._assert_no_token_leak(out, err, ledger_text, sidecar_text)

    def test_video_frame_mismatch_returns_nonzero(self) -> None:
        self.fake.output_subdir = "videos"
        self.fake.output_fixture = self.fixtures["video_121"]
        self.fake.output_filename = "short_clip.mp4"
        # Server lies and reports 241 frames even though the MP4 really has 121 frames.
        self.fake.status_override = {"actual_num_frames": 241}

        rc, out, err = self._run_router(
            [
                "--type", "video",
                "--episode", "EP_T",
                "--clip", "clip_short",
                "--frames", "241",
                "--prompt", "A continuous walk",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 1)
        self.assertIn("Frame count mismatch", err)
        entry = json.loads(self.spend_log.read_text(encoding="utf-8"))["calls"][-1]
        self.assertEqual(entry["requested_frames"], 241)
        self.assertEqual(entry["actual_frames"], 121)
        self.assertFalse(entry["verification_passed"])

        sidecar = json.loads(
            (self.root / "01_EPISODES" / "EP_T" / "04_api_generated" / "videos" / "short_clip.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertFalse(sidecar["verification_passed"])
        self.assertTrue(any("Frame count mismatch" in m for m in sidecar["mismatches"]))
        self._assert_no_token_leak(out, err)

    def test_video_missing_ref_returns_nonzero(self) -> None:
        self.fake.output_subdir = "videos"
        self.fake.output_fixture = self.fixtures["video_121"]
        self.fake.output_filename = "missing_ref_vid.mp4"
        self.fake.status_override = {
            "used_ref_image": None,
            "actual_num_frames": 121,
        }

        rc, out, err = self._run_router(
            [
                "--type", "video",
                "--episode", "EP_T",
                "--clip", "clip_noref",
                "--frames", "121",
                "--ref-image", str(self.fixtures["ref1"]),
                "--prompt", "Should fail ref check",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 1)
        self.assertIn("Reference mismatch", err)
        entry = json.loads(self.spend_log.read_text(encoding="utf-8"))["calls"][-1]
        self.assertFalse(entry["verification_passed"])
        self._assert_no_token_leak(out, err)

    def test_image_missing_ref_returns_nonzero(self) -> None:
        self.fake.output_subdir = "images"
        self.fake.output_fixture = self.fixtures["image_864"]
        self.fake.output_filename = "missing_ref_img.png"
        self.fake.status_override = {
            "used_refs": ["EP_T_img_bad_ref1_ref1.png"],
            "final_caption": "Only one ref used",
        }

        rc, out, err = self._run_router(
            [
                "--type", "image",
                "--episode", "EP_T",
                "--clip", "img_bad",
                "--ref-image", str(self.fixtures["ref1"]),
                "--ref-image", str(self.fixtures["ref2"]),
                "--prompt", "Two characters together",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 1)
        self.assertIn("Reference list mismatch", err)
        entry = json.loads(self.spend_log.read_text(encoding="utf-8"))["calls"][-1]
        self.assertFalse(entry["verification_passed"])
        self._assert_no_token_leak(out, err)

    def test_invalid_frames_240_rejected(self) -> None:
        rc, _, err = self._run_router(
            [
                "--type", "video",
                "--episode", "EP_T",
                "--clip", "bad_nf",
                "--frames", "240",
                "--prompt", "Invalid frame count",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 2)
        self.assertEqual(len(self.fake.submit_requests), 0)
        self.assertIn("(frames - 1) % 8 == 0", err)

    def test_invalid_video_size_not_div_64_rejected(self) -> None:
        rc, _, err = self._run_router(
            [
                "--type", "video",
                "--episode", "EP_T",
                "--clip", "bad_size",
                "--width", "600",
                "--height", "1024",
                "--prompt", "Invalid width",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 2)
        self.assertEqual(len(self.fake.submit_requests), 0)
        self.assertIn("multiples of 64", err)

    def test_valid_image_job_default_864x1536(self) -> None:
        self.fake.output_subdir = "images"
        self.fake.output_fixture = self.fixtures["image_864"]
        self.fake.output_filename = "valid_img.png"
        expected_refs = ["EP_T_img_ok_ref1_ref1.png", "EP_T_img_ok_ref2_ref2.png"]
        self.fake.status_override = {
            "used_refs": expected_refs,
            "final_caption": "The man from the first image and the woman from the second image.",
        }

        rc, out, err = self._run_router(
            [
                "--type", "image",
                "--episode", "EP_T",
                "--clip", "img_ok",
                "--ref-image", str(self.fixtures["ref1"]),
                "--ref-image", str(self.fixtures["ref2"]),
                "--prompt", "Two friends smiling",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 0, msg=f"stderr={err}")
        req = self.fake.submit_requests[0]
        self.assertEqual(req["width"], 864)
        self.assertEqual(req["height"], 1536)

        sidecar_path = self.root / "01_EPISODES" / "EP_T" / "04_api_generated" / "images" / "valid_img.json"
        sidecar_text = sidecar_path.read_text(encoding="utf-8")
        sidecar = json.loads(sidecar_text)
        self.assertTrue(sidecar["verification_passed"])
        self.assertEqual(sidecar["actual"]["width"], 864)
        self.assertEqual(sidecar["actual"]["height"], 1536)
        self.assertEqual(sidecar["actual"]["used_refs"], expected_refs)
        self.assertIn("first image", sidecar["actual"]["final_caption"])

        ledger_text = self.spend_log.read_text(encoding="utf-8")
        entry = json.loads(ledger_text)["calls"][-1]
        self.assertEqual(entry["requested_resolution"], "864x1536")
        self.assertEqual(entry["actual_resolution"], "864x1536")
        self.assertTrue(entry["verification_passed"])
        self._assert_no_token_leak(out, err, ledger_text, sidecar_text)

    def test_invalid_image_steps_rejected(self) -> None:
        rc, _, err = self._run_router(
            [
                "--type", "image",
                "--episode", "EP_T",
                "--clip", "bad_steps",
                "--steps", "20",
                "--prompt", "Too many steps",
                "--confirm",
            ]
        )
        self.assertEqual(rc, 2)
        self.assertEqual(len(self.fake.submit_requests), 0)
        self.assertIn("between 4 and 16", err)


if __name__ == "__main__":
    unittest.main()
