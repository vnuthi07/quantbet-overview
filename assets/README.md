# assets

Raw logs, metrics, and the chart built from them. `python ../scripts/build_charts.py` regenerates the MMA chart.

| Path | What it is |
|---|---|
| `trade-logs/wc2026_trades.csv` | My original July 2026 log of the 26 WC2026 knockout bets. It predates the December reconciliation against Kalshi fills and doesn't match them exactly, so I don't quote numbers from it. The reconciled record (12W-14L, about $60 staked, about +$4) is in RESULTS.md |
| `backtests/WC2018.csv`, `WC2022.csv`, `EURO2024.csv`, `COPA2024.csv` | Per-match raw model output from the leak-free tournament backtests, before recalibration |
| `metrics/mma_backtest.json` | MMA walk-forward backtest results, by year and overall |
| `charts/mma_walkforward_by_year.png` | MMA walk-forward log-loss by year |

## Backtest columns

`log_loss` and `brier` are per match, before recalibration. The `clv` and `simulated_roi` columns compare my probability to a de-vigged odds snapshot from the morning of the match. They are not closing line value, and I don't use them for any claim.
