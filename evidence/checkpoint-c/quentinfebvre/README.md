# Checkpoint C - quentinfebvre

Team repository: esilv-marketpulse-g02-t07

Status: COMPLETE

## Evidence

- `01_final_market_data.png`: `python src/main.py` on `main`. Data source is the local CSV sample (reproducible APPROVED_SAMPLE path): AAPL and SP500 over 21 common dates (2026-09-01 -> 2026-09-30).
- `02_dash_dashboard.png`: `python src/dashboard.py`. Header (provider, period, interval), 4 KPI cards (AAPL +6.48%, SP500 +2.15%, +4.33 pts, observed period) and base 100 chart.
- `03_final_pull_request.png`: my PR #11 `feat(dashboard): add interactive market view` (`feature/dash-dashboard` -> `main`), reviewed by andreafrt and merged.
- `04_reproducible_run.png`: fresh clone in `/tmp/mp-fresh`, new virtual environment, `pip install -r requirements.txt`, then `python src/main.py`. `python src/dashboard.py` also starts in this environment.

## My contribution

- `src/dashboard.py`: Dash dashboard fed only by `build_market_snapshot()` (no provider call, no financial calculation), light/dark theme toggle, benchmark visibility checklist, observed-period card, category x-axis for trading days.

## Limits

- Bloomberg LIVE is not available from Codespaces; the application uses the local sample data (APPROVED_SAMPLE path).
- The CLI prints "Local CSV" while the snapshot provider label is "APPROVED_SAMPLE": same local data, labels not harmonised.
- The review of PR #11 was submitted as a comment (not a formal Approve) before merge.

No secret appears in the screenshots.