# Pairs Trading on NSE:

Tests whether cointegrated stock pairs in Indian large caps can be traded profitably,
with every choice made on past data only.

## Result
Pairs selected on 2015–2019 data **did not produce a significant edge after costs** in 2020–2026
(portfolio Sharpe −0.50). Before costs, the signal was positive (Sharpe 0.75) but not statistically
significant. The in-sample Sharpe of 1.34 had a deflated Sharpe ratio of 0.81, below the 0.95 threshold,
so it was correctly flagged as untrustworthy before the out-of-sample test.

## Method
1. **Data:** 10 NSE stocks (5 banks, 5 IT), daily adjusted closes 2015–2026, in log prices.
2. **Pair selection (2015–2019 only):** Engle-Granger cointegration test on 20 pairs within each sector,
   filtered on p < 0.05 and half-life of 5–60 days. Selected HCLTECH/TECHM, TCS/INFY, TCS/HCLTECH.
   About 1 of 20 would pass by chance; none survive a Bonferroni correction.
3. **Baseline:** fixed hedge ratio, enter at |z| > 2, exit at 0.
4. **Kalman filter:** hedge ratio updated daily; z = forecast error / its expected size.
5. **Tuning:** grid over delta and ve on 2015–2019 only, with 10 bps costs. Chosen before testing:
   delta=1e-6, ve=1e-4.
6. **Testing:** 2020–2026 run once. Sharpe confidence intervals and deflated Sharpe ratio.

## Results

| Test | Period | Sharpe | 95% CI | Max drawdown |
|---|---|---|---|---|
| Baseline, fixed β (no costs) | 2020–2026 | −0.37 | | −40.7% |
| Kalman, tuned (in-sample, 10 bps) | 2017–2019 | 1.34 | [−0.24, 2.92] | |
| Kalman, tuned (out of sample, 10 bps) | 2020–2026 | −0.50 | [−1.30, 0.30] | −31.5% |
| Same, before costs | 2020–2026 | 0.75 | [−0.10, 1.61] | −9.0% |

## What I learned
- **Regime change:** relationships that held in 2015–2019 broke after 2020. A fixed hedge ratio went stale,
  and one position stayed open for 7 years.
- **Adaptation trade-off:** a slow filter gives a stale hedge; a fast filter absorbs the spread, leaving nothing to trade.
- **Turnover:** about 65 trades per pair per year turned a gross Sharpe of 0.75 into −0.50 at 10 bps.
- **Diversification:** the 3-pair portfolio had a higher Sharpe and a much smaller drawdown than any single pair.
- **Selection bias:** the best of 12 in-sample settings looked strong. The deflated Sharpe ratio flagged it, and
  the out-of-sample test confirmed it.

## Limitations
- Short positions in the Indian cash market can't be held overnight; a real version would use stock futures.
- Small universe (10 stocks), daily data, flat 10 bps cost model, equal weights.

## Structure
- `src/data.py` – download and cache prices
- `src/pairs.py` – cointegration scan, half-life, Kalman filter
- `src/backtest.py` – signals, backtests, costs
- `src/metrics.py` – Sharpe confidence interval, deflated Sharpe ratio
- `notebooks/` – analysis
- `notes/` – research log and glossary