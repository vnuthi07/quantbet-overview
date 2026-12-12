# quantbet

Quantitative research on sports prediction markets. I model matches, compare my prices to a sharp sportsbook (Pinnacle) and to what Kalshi and Polymarket are charging, log every signal, and measure whether I would actually have beaten the closing line.

Built by Varish Nuthi at 00Capital.

> **Where it stands (Dec 12, 2026).** I don't have an edge I can prove, and this repo says so on purpose. My World Cup bets came out roughly break-even, and when I measured them properly against Pinnacle's closing line the average was +0.18pp, with a confidence interval that includes zero. My football model has not beaten the market on the holdout I trust most. My MMA model clearly beats a ratings-only baseline but hasn't been tested against market odds yet. Nothing gets more real money until a test I wrote before collecting data says it should.

## At a glance

| | Result |
|---|---|
| WC2026 knockout bets (real money, Kalshi) | 26 positions, 12W-14L after reconciling every row against Kalshi's fill history. About $60 staked, about +$4. Roughly break-even |
| Closing line value on those bets (Dec 2026 backfill) | +0.18pp vs Pinnacle's close (n = 19, 95% CI -0.65 to +1.06). -0.20pp vs Kalshi's own close (n = 22). No measurable edge |
| Football model, 4 past tournaments (WC2018, WC2022, Euro 2024, Copa 2024) | Pooled log-loss 1.145 before recalibration, 1.020 after tournament-specific recalibration. Guessing 1/3 each scores about 1.099 |
| Premier League model vs Pinnacle closing line (81-match holdout) | Market **1.0065**, my model 1.0301. The market wins |
| MMA win model (5,497 walk-forward fights, 2012-2026) | Log-loss 0.657 raw vs 0.689 for ratings-only (coin flip is 0.693). 61% accuracy |
| Live paper trading, EPL + MMA | Running since Nov 11, 2026. 26 signals logged as of Nov 12, none settled, $0 staked by design |

Lower log-loss is better. Full tables, caveats, and the raw logs are in [RESULTS.md](RESULTS.md) and [assets/](assets/).

![MMA walk-forward log-loss by year](assets/charts/mma_walkforward_by_year.png)

## What I took from it

- **26 bets prove nothing.** I finished roughly even. The closing-line test is the better read, and it says I didn't beat the market either.
- **The benchmark is the market, not accuracy.** A model that copies the market has no edge. The repeatable edge I'm testing is line-shopping: buy on Kalshi or Polymarket when the price, after fees, is below what Pinnacle says the outcome is worth. On the Premier League holdout the market beat my model, so the model is a reference, not the thing I bet on.
- **I fixed my measurement before trusting any number.** My first version logged the entry price as the "closing" price, which makes closing line value always read zero. Now every signal is snapshotted every minute near kickoff, and the closing line is the last fresh snapshot before the match starts. In December I went back and measured the World Cup bets properly against historical Pinnacle closes (details in [RESULTS.md](RESULTS.md#2-closing-line-value-dec-2026-backfill)).
- **A huge "edge" is a bug until proven otherwise.** In my tournament backtests the model disagreed with the market by more than 80% on average. That is the model being wrong about the market, not me finding money. Anything over 20% EV is flagged as an artifact and staked at zero.

## How it works

1. **Pull prices** from Kalshi, Polymarket and The Odds API (Pinnacle) for whatever leagues are in season.
2. **Get a fair price** by removing the margin from Pinnacle's odds. If I can't anchor to Pinnacle, the signal is marked paper-only and stakes nothing.
3. **Compare** against the best ask on Kalshi or Polymarket plus fees. The gap is Pinnacle's probability minus the all-in price.
4. **Size** with tiered fractional Kelly, a 3% per-bet cap, and caps on correlated bets.
5. **Measure** with snapshots, closing line value, and a pre-set verdict rule that returns CONTINUE, STOP or INSUFFICIENT DATA.

The model layer (Dixon-Coles plus LightGBM for football, Glicko-2 plus logistic regression for MMA) feeds step 3 as a second opinion. Details are in [METHODOLOGY.md](METHODOLOGY.md).

## Repo contents

| Path | What's there |
|---|---|
| [METHODOLOGY.md](METHODOLOGY.md) | How the system works and the rules it runs on |
| [RESULTS.md](RESULTS.md) | Every result, with sample sizes and caveats |
| [CHANGELOG.md](CHANGELOG.md) | What changed and when |
| [assets/](assets/) | Raw logs, MMA metrics, and the MMA chart |
| [sample-code/](sample-code/) | Runnable excerpts: de-vig and Kelly sizing, the market-implied score grid, Glicko-2 |
| [scripts/build_charts.py](scripts/build_charts.py) | Rebuilds the MMA chart from `assets/metrics/mma_backtest.json` |

The full engine is private. `sample-code/` runs on its own (`pip install numpy scipy && python demo.py`).

## Stack

Python (pandas, NumPy, SciPy, scikit-learn, LightGBM), FastAPI, pytest. The dashboard started in Streamlit and is being rebuilt in Next.js. Data from Kalshi, Polymarket, The Odds API and UFC Stats. The system never places orders. It only produces signals.

## Status

- Premier League and MMA watchers are collecting snapshots and paper signals.
- The football model needs a real edge over the closing line before it matters, so the working strategy is line-shopping against Pinnacle.
- Nothing graduates to real stakes until there are at least 150 settled signals with a closing line and the 95% confidence interval on mean closing line value is above zero.
- Next: a live in-game update bot for matches I can't watch, built without a paid AI API.
