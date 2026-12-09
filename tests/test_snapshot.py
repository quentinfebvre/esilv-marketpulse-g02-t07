import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from main import build_market_snapshot


class TestMarketSnapshot(unittest.TestCase):
    def test_snapshot_less_than_two_common_dates(self):
        p_a = [{"date": "2026-01-01", "close": 100.0}]
        p_b = [{"date": "2026-01-02", "close": 200.0}]

        with self.assertRaises(ValueError):
            build_market_snapshot(p_a, p_b)

        with self.assertRaises(ValueError):
            build_market_snapshot(p_a, p_a)

    def test_snapshot_two_common_dates(self):
        p_a = [
            {"date": "2026-01-01", "close": 100.0},
            {"date": "2026-01-02", "close": 110.0},
        ]
        p_b = [
            {"date": "2026-01-01", "close": 200.0},
            {"date": "2026-01-02", "close": 200.0},
        ]

        snap = build_market_snapshot(p_a, p_b)
        self.assertEqual(len(snap["instrument_base_100"]), 2)
        self.assertEqual(len(snap["benchmark_base_100"]), 2)
        self.assertAlmostEqual(snap["instrument_return"], 10.0)
        self.assertAlmostEqual(snap["benchmark_return"], 0.0)
        self.assertAlmostEqual(snap["relative_performance"], 10.0)


if __name__ == "__main__":
    unittest.main()
