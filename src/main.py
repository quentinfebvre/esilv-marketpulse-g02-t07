from pathlib import Path
import csv
import json

try:
    from src.analytics import (
        align_series,
        calculate_base_100,
        calculate_period_return,
        calculate_relative_performance,
    )
except ModuleNotFoundError:
    from analytics import (
        align_series,
        calculate_base_100,
        calculate_period_return,
        calculate_relative_performance,
    )

DATA_DIR = Path("data/sample")

LOOKBACK_LABEL = "1 month"
INTERVAL_LABEL = "Daily"

def load_instruments():
    with open(DATA_DIR / "instruments.json", encoding="utf-8") as file:
        return json.load(file)


def load_prices():
    with open(DATA_DIR / "prices.csv", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def filter_prices(prices, ticker):
    return [row for row in prices if row["ticker"] == ticker]


def get_first_close(prices):
    return float(prices[0]["close"])


def get_last_close(prices):
    return float(prices[-1]["close"])

def get_first_date(prices):
    return prices[0]["date"]

def get_last_date(prices):
    return prices[-1]["date"]


def display_market_summary(asset, prices, show_currency=True):
    print(f"Instrument" if show_currency else "Benchmark")
    print(f"{asset['ticker']} {asset['name']}")
    print(f"Market      : {asset['market']}")
    print(f"Observations: {len(prices)}")

    print(f"First date  : {get_first_date(prices)}")
    print(f"Last date   : {get_last_date(prices)}")
    
    currency_str = f" {asset['currency']}" if show_currency else ""
    print(f"First close : {get_first_close(prices):.2f}{currency_str}")
    print(f"Last close  : {get_last_close(prices):.2f}{currency_str}")
    print()

def _to_base_100(rows: list[dict], ticker: str, common_dates: list[str]) -> list[dict]:
    by_date = {row["date"]: float(row["close"]) for row in rows}
    first_close = by_date[common_dates[0]]
    return [
        {
            "date": d,
            "ticker": ticker,
            "value": (by_date[d] / first_close) * 100.0,
        }
        for d in common_dates
    ]


def build_market_snapshot(
    instrument_prices: list[dict],
    benchmark_prices: list[dict],
    instrument_ticker: str = "AAPL",
    benchmark_ticker: str = "SP500",
    provider: str = "APPROVED_SAMPLE",
    period: str = "1 month",
    interval: str = "Daily",
) -> dict:
    inst_dates = {row["date"] for row in instrument_prices}
    bench_dates = {row["date"] for row in benchmark_prices}
    common_dates = sorted(inst_dates & bench_dates)

    if len(common_dates) < 2:
        raise ValueError(
            f"At least 2 common dates are required to build snapshot, got {len(common_dates)}."
        )

    inst_series = _to_base_100(instrument_prices, instrument_ticker, common_dates)
    bench_series = _to_base_100(benchmark_prices, benchmark_ticker, common_dates)

    inst_return = inst_series[-1]["value"] - 100.0
    bench_return = bench_series[-1]["value"] - 100.0
    rel_perf = inst_return - bench_return

    return {
        "provider": provider,
        "period": period,
        "interval": interval,
        "instrument": instrument_ticker,
        "benchmark": benchmark_ticker,
        "instrument_return": inst_return,
        "benchmark_return": bench_return,
        "relative_performance": rel_perf,
        "instrument_base_100": inst_series,
        "benchmark_base_100": bench_series,
    }


def main():
    instruments = load_instruments()
    prices = load_prices()

    instrument = instruments["instrument"]
    benchmark = instruments["benchmark"]

    instrument_prices = filter_prices(prices, instrument["ticker"])
    benchmark_prices = filter_prices(prices, benchmark["ticker"])

    print("=== MarketPulse ===")
    print ("Data source: Local CSV")

    aligned_instrument, aligned_benchmark = align_series(instrument_prices, benchmark_prices)
    instrument_return = calculate_period_return(aligned_instrument)
    benchmark_return = calculate_period_return(aligned_benchmark)
    relative_performance = calculate_relative_performance(instrument_return, benchmark_return)

    instrument_base_100 = calculate_base_100(aligned_instrument)
    benchmark_base_100 = calculate_base_100(aligned_benchmark)

    print()
    print(f"Aligned sessions: {len(aligned_instrument)}")
    print(f"Instrument return: {instrument_return:+.2f}%")
    print(f"Benchmark return: {benchmark_return:+.2f}%")
    print(f"Relative performance: {relative_performance:+.2f} percentage points")
    print(f"Instrument base 100 end: {instrument_base_100[-1]['value']:.2f}")
    print(f"Benchmark base 100 end: {benchmark_base_100[-1]['value']:.2f}")

    print()
    print(f"Market configuration")
    print(f"Period : {LOOKBACK_LABEL}")
    print(f"Interval: {INTERVAL_LABEL}")
    print()
    
    display_market_summary(instrument, instrument_prices, show_currency=True)
    display_market_summary(benchmark, benchmark_prices, show_currency=False)


if __name__ == "__main__":
    main()
    #Feature: market analysis update
    
    