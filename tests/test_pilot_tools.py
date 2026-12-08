#!/usr/bin/env python3
"""Unit tests for PILOT learning & evaluation scripts (distill_lessons.py & eval_skills.py)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import distill_lessons  # noqa: E402
import eval_skills  # noqa: E402


class TestPilotTools(unittest.TestCase):
    def test_route_to_flagship(self) -> None:
        self.assertEqual(distill_lessons.route_to_flagship("NEVER use delay() on ESP32", ["robotics"]), "titan")
        self.assertEqual(distill_lessons.route_to_flagship("RSMB 6x tmix ffmpeg shutter", ["video"]), "studio")
        self.assertEqual(distill_lessons.route_to_flagship("VRoid glasses QA", ["vroid"]), "kagami")

    def test_distill_filters_subagent_noise(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            skills_dir = root / "skills"
            mem_dir = root / "mem"
            (skills_dir / "titan").mkdir(parents=True)
            (skills_dir / "titan" / "SKILL.md").write_text(
                "---\nname: titan\ndescription: Robotics & ESP32. NOT for APK RE (xray).\n---\n# TITAN\nPitfalls: no delay()\n",
                encoding="utf-8",
            )
            mem_dir.mkdir(parents=True)
            (mem_dir / "lessons.jsonl").write_text(
                json.dumps({"topic": "esp32-no-delay", "verifiedFix": "Use millis()", "tags": ["esp32"]}) + "\n",
                encoding="utf-8",
            )
            (mem_dir / "corrections-inbox.jsonl").write_text(
                json.dumps({"text": "You are a subagent spawned by another session. Test."}) + "\n"
                + json.dumps({"text": "Jangan pakai delay di ESP32 ya!"}) + "\n",
                encoding="utf-8",
            )
            rep = distill_lessons.build_report(skills_dir, mem_dir, root / "missing.db")
            self.assertEqual(rep["summary"]["lessons_count"], 1)
            self.assertEqual(rep["summary"]["clean_inbox_count"], 1)
            self.assertIn("titan", rep["candidates_by_flagship"])

    def test_eval_skills_live_dir_audit(self) -> None:
        skills_dir = Path(__file__).resolve().parent.parent.parent
        aud = eval_skills.run_audit(skills_dir)
        self.assertEqual(aud["yaml_errors"], [])
        self.assertEqual(aud["over_budget_descriptions"], [])
        self.assertEqual(aud["unwired_non_flagships"], [])
        ev = eval_skills.check_evals(skills_dir)
        self.assertEqual(ev["errors"], [])
        self.assertGreaterEqual(len(ev["eval_files"]), 3)


if __name__ == "__main__":
    unittest.main()
