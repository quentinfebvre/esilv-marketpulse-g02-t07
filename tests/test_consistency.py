import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.dashboard import create_base_100_figure
from src.main import build_market_snapshot, filter_prices, load_instruments, load_prices


class TestCliAndDashboardConsistency(unittest.TestCase):
    def test_snapshot_and_dashboard_series_match(self):
        instruments = load_instruments()
        prices = load_prices()

        inst = instruments["instrument"]
        bench = instruments["benchmark"]

        snapshot = build_market_snapshot(
            filter_prices(prices, inst["ticker"]),
            filter_prices(prices, bench["ticker"]),
            instrument_ticker=inst["ticker"],
            benchmark_ticker=bench["ticker"],
        )

        inst_series = snapshot["instrument_base_100"]
        bench_series = snapshot["benchmark_base_100"]

        inst_dates = [row["date"] for row in inst_series]
        bench_dates = [row["date"] for row in bench_series]
        self.assertEqual(inst_dates, bench_dates)
        self.assertGreaterEqual(len(inst_dates), 2)
        self.assertTrue(math.isclose(inst_series[0]["value"], 100.0, abs_tol=1e-9))
        self.assertTrue(math.isclose(bench_series[0]["value"], 100.0, abs_tol=1e-9))

        self.assertTrue(
            math.isclose(
                snapshot["instrument_return"] - snapshot["benchmark_return"],
                snapshot["relative_performance"],
                abs_tol=1e-9,
            )
        )

        fig = create_base_100_figure(snapshot, theme="dark", show_benchmark=True)
        self.assertEqual(len(fig.data), 2)
        self.assertEqual(list(fig.data[0].x), inst_dates)
        self.assertEqual(
            [float(v) for v in fig.data[0].y],
            [float(r["value"]) for r in inst_series],
        )
        self.assertEqual(list(fig.data[1].x), bench_dates)
        self.assertEqual(
            [float(v) for v in fig.data[1].y],
            [float(r["value"]) for r in bench_series],
        )


if __name__ == "__main__":
    unittest.main()
