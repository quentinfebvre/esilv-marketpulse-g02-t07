# Checkpoint B - quentinfebvre

Team repository: esilv-marketpulse-g02-t07

## Evidence

- `01_pull_request.png`: my PR #7 `test(analytics): add validation script for analytics functions` (`feature/analytics-validation` -> `main`, merged after review).
- `02_code_review.png`: my review approving PR #4 (analytics module). I found that `python src/main.py` failed with an import error and printed the summaries twice, fixed it in commit `e4c8edf`, then re-checked the expected values.
- `03_yahoo_market_data.png`: real Yahoo Finance retrieval through `fetch_prices_for_ticker` for AAPL and SP500.
- `04_instrument_benchmark.png`: AAPL and SP500 over the same period (`1mo`) and frequency (`1d`), with identical dates.

## My contributions

- `index_by_date` and `calculate_period_return` in `src/analytics.py` (commit `b6672cd`).
- Import and duplicate-output fix in `src/main.py` (commit `e4c8edf`).
- `validate_analytics.py` (PR #7).
- Reviews of PR #4 and PR #6.

No secret appears in the screenshots.
