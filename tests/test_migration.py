import unittest
from pathlib import Path

from configroutefolio import analyze


class MigrationInvariant(unittest.TestCase):
    def test_arrays_remain_atomic(self):
        x = {
            "source": {"a": [1, True, {"nested": 0}], "empty": {}},
            "mappings": [
                {"from": "/a", "to": "/out/array"},
                {"from": "/empty", "to": "/out/empty"},
            ],
        }
        self.assertEqual(
            analyze(x, Path("."))["details"]["preview"],
            {"out": {"array": [1, True, {"nested": 0}], "empty": {}}},
        )

    def test_double_destination(self):
        x = {
            "source": {"a": 1, "b": 2},
            "mappings": [{"from": "/a", "to": "/x"}, {"from": "/b", "to": "/x"}],
        }
        self.assertFalse(analyze(x, Path("."))["ok"])
