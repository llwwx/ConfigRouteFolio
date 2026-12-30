"""Regressions for retire and default."""

import json
import unittest
from pathlib import Path

from configroutefolio import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="retire_and_default"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class RetireAndDefaultTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("retire_and_default.report"))
        self.assertEqual(data, example())

    def test_mappings_override_defaults_and_only_fill_missing_leaves(self):
        report = analyze(example(), ROOT)
        self.assertEqual(
            report["details"]["preview"], {"runtime": {"model": "local", "timeout": 30}}
        )
        self.assertEqual(report["details"]["defaulted"], ["/runtime/timeout"])
        self.assertEqual(report["summary"]["mapped_leaves"], 1)
        self.assertEqual(report["summary"]["omitted"], 0)

    def test_unknown_and_mapped_retirements_block_preview(self):
        result = analyze(dict(example(), retire={"/missing": "bad", "/model": "oops"}), ROOT)
        self.assertIsNone(result["details"]["preview"])
        self.assertEqual(result["details"]["omitted"], ["/legacy_flag"])
        self.assertEqual(
            [v["reason"] for v in result["details"]["errors"]],
            ["unknown_retirement", "mapped_and_retired"],
        )

    def test_default_prefix_collision_and_pointer_escaping(self):
        data = example()
        data["defaults"]["/runtime"] = None
        self.assertFalse(analyze(data, ROOT)["ok"])
        del data["defaults"]["/runtime"]
        data["defaults"]["/extras/a~1b~0"] = []
        self.assertEqual(analyze(data, ROOT)["details"]["preview"]["extras"], {"a/b~": []})

    def test_reject_unknown_structure_and_depth(self):
        for extra in [
            {"retire": {"/legacy_flag": " "}},
            {"defaults": {"/x": {"y": 1}}},
            {"defaults": {"/a" * 61: None}},
            {"defaults": []},
            {"retire": None},
        ]:
            with self.assertRaises(ValueError):
                analyze({**example(), **extra}, ROOT)
