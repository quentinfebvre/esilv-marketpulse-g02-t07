import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from main import build_market_snapshot


def test_snapshot_less_than_two_common_dates():
    p_a = [{"date": "2026-01-01", "close": 100.0}]
    p_b = [{"date": "2026-01-02", "close": 200.0}]

    # 0 date commune
    with pytest.raises(ValueError):
        build_market_snapshot(p_a, p_b)

    # 1 date commune
    with pytest.raises(ValueError):
        build_market_snapshot(p_a, p_a)


def test_snapshot_two_common_dates():
    p_a = [
        {"date": "2026-01-01", "close": 100.0},
        {"date": "2026-01-02", "close": 110.0},
    ]
    p_b = [
        {"date": "2026-01-01", "close": 200.0},
        {"date": "2026-01-02", "close": 200.0},
    ]

    snap = build_market_snapshot(p_a, p_b)
    assert len(snap["instrument_base_100"]) == 2
    assert len(snap["benchmark_base_100"]) == 2
    assert snap["instrument_return"] == pytest.approx(10.0)
    assert snap["benchmark_return"] == pytest.approx(0.0)
    assert snap["relative_performance"] == pytest.approx(10.0)