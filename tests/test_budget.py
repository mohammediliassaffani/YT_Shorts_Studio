#!/usr/bin/env python3
"""Unit tests for unified budget guard (scripts/budget.py, generate_refs_api.py, yt_shorts_pipeline.py)."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import budget  # noqa: E402
import generate_refs_api as gra  # noqa: E402
import yt_shorts_pipeline as ysp  # noqa: E402


class TestBudgetGuard(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.spend_log = Path(self.tmp.name) / "api_spend_log.json"
        self.env_path = Path(self.tmp.name) / ".env"
        self.spend_log.write_text(
            json.dumps({"credit_slice_usd": 10.0, "total_spent_usd": 0.0, "calls": []}),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_price_tables_and_metadata(self) -> None:
        self.assertEqual(budget.nano_banana_image_price("1K"), 0.0336)
        self.assertEqual(budget.nano_banana_image_price("2K"), 0.0504)
        self.assertEqual(budget.nano_banana_image_price("4K"), 0.113)
        self.assertEqual(budget.nano_banana_image_price("8K"), 0.3402)
        self.assertEqual(budget.OMNI_12_FLASH_USD_PER_SEC["360p"], 0.023)
        self.assertEqual(budget.OMNI_12_FLASH_USD_PER_SEC["720p"], 0.07)
        self.assertEqual(budget.OMNI_12_FLASH_USD_PER_SEC["1080p"], 0.104)
        self.assertEqual(budget.OMNI_12_FLASH_USD_PER_SEC["4k"], 0.209)
        self.assertTrue(budget.PRICING_DATE)
        self.assertIn("nano_banana_3", budget.PRICING_SOURCES)
        self.assertIn("omni_1_2_flash", budget.PRICING_SOURCES)

    def test_dry_run_2k_prints_0_0504_and_no_network(self) -> None:
        out = io.StringIO()
        with (
            mock.patch.object(gra, "SPEND_LOG_PATH", self.spend_log),
            mock.patch.object(gra, "ENV_PATH", self.env_path),
            mock.patch.dict(sys.modules, {"google": None, "google.genai": None}),
            contextlib.redirect_stdout(out),
        ):
            rc = gra.main(["--episode", "EP_T", "--prompt", "test", "--resolution", "2K", "--dry-run"])
        self.assertEqual(rc, 0)
        self.assertIn("$0.0504", out.getvalue())
        self.assertIn("DRY RUN", out.getvalue())

    def test_job_over_2_00_refused(self) -> None:
        input_called = False

        def fail_if_called(_: str) -> str:
            nonlocal input_called
            input_called = True
            return "YES"

        allowed, msg = budget.check_and_confirm_paid_spend(
            est_usd=2.01,
            max_cost=budget.DEFAULT_MAX_COST_USD,
            is_live=True,
            spend_log_path=self.spend_log,
            input_fn=fail_if_called,
        )
        self.assertFalse(allowed)
        self.assertFalse(input_called)
        self.assertIn("$2.00", msg)

        # 6 x 8K = $2.0412 > $2.00
        err = io.StringIO()
        with (
            mock.patch.object(gra, "SPEND_LOG_PATH", self.spend_log),
            mock.patch.object(gra, "ENV_PATH", self.env_path),
            mock.patch.dict(sys.modules, {"google": None, "google.genai": None}),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(err),
        ):
            rc = gra.main(
                ["--episode", "EP_T", "--prompt", "test", "--resolution", "8K", "--count", "6", "--confirm"],
                input_fn=fail_if_called,
            )
        self.assertEqual(rc, 1)
        self.assertFalse(input_called)
        self.assertIn("exceeds --max-cost $2.00", err.getvalue())

    def test_confirm_without_yes_refused(self) -> None:
        err = io.StringIO()
        with (
            mock.patch.object(gra, "SPEND_LOG_PATH", self.spend_log),
            mock.patch.object(gra, "ENV_PATH", self.env_path),
            mock.patch.dict(sys.modules, {"google": None, "google.genai": None}),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(err),
        ):
            rc = gra.main(
                ["--episode", "EP_T", "--prompt", "test", "--resolution", "2K", "--confirm"],
                input_fn=lambda _: "no",
            )
        self.assertEqual(rc, 1)
        self.assertIn("YES", err.getvalue())

    def test_credit_slice_cap_enforced(self) -> None:
        self.spend_log.write_text(
            json.dumps(
                {
                    "credit_slice_usd": 10.0,
                    "total_spent_usd": 9.5,
                    "calls": [{"est_usd": 9.5}],
                }
            ),
            encoding="utf-8",
        )
        allowed, msg = budget.check_and_confirm_paid_spend(
            est_usd=0.60,
            max_cost=2.00,
            is_live=True,
            spend_log_path=self.spend_log,
            input_fn=lambda _: "YES",
        )
        self.assertFalse(allowed)
        self.assertIn("remaining credit slice", msg)

    def test_pipeline_estimate_defaults_to_2_usd_and_reads_spend_log(self) -> None:
        parsed = ysp.build_parser().parse_args(["estimate"])
        self.assertEqual(parsed.max_cost, 2.00)

        self.spend_log.write_text(
            json.dumps(
                {
                    "credit_slice_usd": 10.0,
                    "total_spent_usd": 8.0,
                    "calls": [{"est_usd": 8.0}],
                }
            ),
            encoding="utf-8",
        )
        out = io.StringIO()
        with (
            mock.patch.object(budget, "SPEND_LOG_PATH", self.spend_log),
            contextlib.redirect_stdout(out),
        ):
            rc = ysp.cmd_estimate(
                ysp.build_parser().parse_args(
                    ["estimate", "--duration", "5", "--resolution", "720p", "--clips", "1"]
                )
            )
        self.assertEqual(rc, 0)
        self.assertIn("$8.0000 / $10.00", out.getvalue())
        self.assertIn("remaining: $2.0000", out.getvalue())


if __name__ == "__main__":
    unittest.main()
