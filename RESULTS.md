# Results

These are the numbers I stand behind as of December 2026. Raw files are in [assets/](assets/), and `python scripts/build_charts.py` rebuilds the MMA chart.

The short version: the sample sizes are small, the football model has not beaten the market, and the MMA model beats a ratings-only baseline but has not met market odds yet.

## 1. WC2026 knockout bets (real money)

In December 2026 I reconciled every row of my trade log against Kalshi's `/historical/fills` endpoint by ticker, date and side. The reconciled record is **26 positions across 15 matches, 12W-14L, about $60 staked and about +$4**.

The weakest market type was BTTS No, at 1W-5L.

My original July log ([assets/trade-logs/wc2026_trades.csv](assets/trade-logs/wc2026_trades.csv)) is still here as the record I kept at the time, but it doesn't match the fills exactly (it reads 13W-13L), so I don't quote any numbers from it.

**How to read it**

- 26 bets is far too few to say anything about skill. A roughly break-even record is what luck looks like.
- My first CLV logger used the entry price as the closing price, so it always read zero. Section 2 is the proper measurement, done afterwards.

## 2. Closing line value (Dec 2026 backfill)

For each bet I pulled the last Pinnacle snapshot before kickoff from The Odds API's historical endpoints, removed the margin proportionally, and compared it with the volume-weighted price I actually got on Kalshi. Every API response is cached, so rerunning it costs nothing. The script has unit tests on the de-vig math and on the sign convention for CLV.

I left out 7 of the 26 bets: 4 were placed in-play (comparing an in-play fill with a pre-match close showed a fake +20pp), 2 were spreads where the line direction was ambiguous, and 1 was a first-half line mismatch.

| Benchmark | n | Mean CLV | Median | Beat the close | 95% bootstrap CI |
|---|---|---|---|---|---|
| Pinnacle close (de-vigged) | 19 | +0.18pp (stake-weighted +0.30pp) | -0.15pp | 8 of 19 | -0.65 to +1.06pp |
| Kalshi's own close | 22 | -0.20pp | -0.50pp | 7 of 22 | -0.98 to +0.68pp |

**How to read it.** There's no measurable edge before fees. Even the top of the interval, about 1pp, is below Kalshi's fees of roughly 1.5pp. My logged prices also ran 1 to 2 cents above my real fills, which fits with fees. So the World Cup result was roughly break-even for the reason you'd expect: I wasn't beating the price.

## 3. Football model: tournament backtests

Each tournament is scored leak-free: the model is trained only on matches before the tournament's first match, then predicts every match in it. I backtested WC2018, WC2022, Euro 2024 and Copa América 2024.

| | Pooled 1X2 log-loss |
|---|---|
| Guessing 1/3 each | about 1.099 |
| Model before recalibration | 1.145 |
| Model after tournament-specific recalibration | **1.020** |

**How to read it**

- Before recalibration the model was worse than guessing. Recalibrating per tournament took it to better than guessing, which is a low bar.
- Draw calibration on the backtest: 27% predicted vs 23% observed.
- These tournaments are small and unusual (neutral venues, knockout pressure), so each one is noisy.
- Beating "guessing" doesn't mean beating the market. The market comparison is in the next section.

The per-match files in [assets/backtests/](assets/backtests/) are the raw model output before recalibration. Their `clv` and `simulated_roi` columns compare my probability to a de-vigged odds snapshot from the morning of the match. They aren't closing line value, and I don't use them for any claim.

## 4. Premier League model vs Pinnacle

On an 81-match EPL holdout, the Pinnacle closing line scored **1.0065** 1X2 log-loss and my model scored **1.0301**. When I searched blend weights between the model and the market, the best 1X2 weight sat on the market close, so the market is the better forecast.

On over/under 2.5 the model was 0.0101 log-loss better than the market-implied grid, but the t-statistic is 0.80 and that isn't significant. I'll re-check at 300+ matches and act only if the t-statistic clears 2.

## 5. MMA win model

Source: [assets/metrics/mma_backtest.json](assets/metrics/mma_backtest.json). Walk-forward from Jan 2012 to Nov 2026: 5,497 fights, refit every 90 days (61 refits), each fight predicted using only earlier fights. The model is trained on 8,988 UFC fights.

| Model | Log-loss | Brier | Accuracy |
|---|---|---|---|
| Coin flip | 0.693 | 0.250 | 50% |
| Glicko-2 ratings only | 0.689 | 0.247 | 55.5% |
| Full model, isotonic-calibrated | 0.659 | 0.233 | 61.4% |
| Full model, raw | 0.657 | 0.232 | 61.4% |

![MMA walk-forward log-loss by year](assets/charts/mma_walkforward_by_year.png)

- The full model beats ratings-only by **0.029 log-loss per fight** (standard error 0.0035, 5,497 fights). That is about 8 standard errors, so it is not noise.
- It beats the ratings-only baseline in 14 of 15 years. The exception is 2014, a near tie (0.6713 vs 0.6704).
- Isotonic calibration did not help. On the 4,473 fights where it applied it was slightly worse than raw (+0.0025, standard error 0.0012).
- The method-of-victory model (KO/TKO, submission, decision) scores 0.978 log-loss vs 1.019 for just using base rates, an improvement of 0.041 per fight (standard error 0.0044, 5,525 fights).

**What this doesn't show.** It beats a rating-only baseline and a coin flip. It has not been compared to market odds, so I can't say it beats the closing line. That needs a historical UFC odds file, which I haven't loaded yet.

## 6. Live paper trading

As of Nov 12, 2026, the Premier League and MMA watchers had logged 26 paper signals (23 EPL, 3 MMA). All are open, and every stake is $0 by design. The verdict rule returns INSUFFICIENT DATA for both: 0 of 30 EPL fixtures and 0 of 40 MMA fights have settled with enough qualifying data. The graduation gate needs 150 settled signals.

I have no live results to report yet, and I'd rather say that than show a number the sample can't support.

## 7. What would change my mind

- **Football:** the model beating the market close on a holdout of 300+ matches, or the gap study showing Kalshi and Polymarket regularly cheaper than Pinnacle after fees for long enough to fill an order.
- **MMA:** beating a historical closing-odds benchmark on log-loss.
- **Stop rule:** the verdict returning STOP, meaning the gap share stays under 10% over the minimum sample. In that case I stop.
