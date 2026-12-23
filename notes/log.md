# Research log: pairs trading on NSE

##  Setup and research design
- Goal: build a pairs-trading strategy whose results hold up to scrutiny, not just a good-looking backtest.
- Main risks to avoid:
  - Lookahead bias: choosing pairs or parameters using data from the test period.
  - Selection bias / multiple testing: testing many pairs and reporting the winner.
- Decision: split time. Formation period 2015–2019 (choose pairs, fit parameters);
  trading period 2020 onward, untouched until final testing.

## Data
- Universe: 5 banks (HDFCBANK, ICICIBANK, KOTAKBANK, AXISBANK, SBIN) and
  5 IT stocks (TCS, INFY, WIPRO, HCLTECH, TECHM), from yfinance.
- Daily adjusted closes (corrected for splits and dividends), Jan 2015 to Dec 2026, cached to data/prices.parquet.
- No missing values. COVID crash in March 2020 visible across all stocks.
- Work in log prices: equal % moves look equal, returns add up, and the spread
  log(A) − β·log(B) has a clear meaning.

##  Pair selection (formation 2015–2019)
- Tested all 20 pairs within each sector: Engle-Granger cointegration test,
  OLS hedge ratio, half-life of mean reversion.
- Filter: p < 0.05 and half-life between 5 and 60 days.
- Passed: HCLTECH/TECHM (p=0.008, HL 29d), TCS/INFY (p=0.023, HL 33d),
  TCS/HCLTECH (p=0.032, HL 31d). All three are IT pairs; no bank pair passed.
- Caution: about 1 of 20 pairs would pass by chance at 5%. With a Bonferroni
  correction (0.05/20 = 0.0025), none pass. Out-of-sample results are the real test.

##  Baseline backtest (fixed β, 2020 onward)
- Rules: β, α, spread mean and std fixed from 2015–2019. Enter at |z| > 2,
  exit when z crosses 0, trade the day after the signal, no costs.
- Results:
  - HCLTECH/TECHM: Sharpe −0.39, return −36.6%, max drawdown −62.2%, 1 trade
  - TCS/INFY:      Sharpe  0.02, return  +1.3%, max drawdown −20.8%, 3 trades
  - TCS/HCLTECH:   Sharpe −0.45, return −39.3%, max drawdown −55.4%, 3 trades
  - Portfolio:     Sharpe −0.37, return −24.9%, max drawdown −40.7%
- Finding: the relationships broke after 2020 (regime change). HCLTECH/TECHM's
  z-score drifted to about +14 and never came back, so the position stayed open for 7 years.
  A fixed hedge ratio goes stale, and with no stop-loss the losses had no limit.

##  Kalman-filter hedge ratio (2020 onward, default settings)
- β and α modelled as slowly drifting (random walk); spread = one-day-ahead
  forecast error; z = e / √Q. Enter at |z| > 1, exit at 0. delta=1e-4, ve=1e-3 (defaults, not tuned).
- Results:
  - HCLTECH/TECHM: Sharpe −0.34, return −4.7%, max drawdown −6.9%, 12 trades
  - TCS/INFY:      Sharpe −0.46, return −3.6%, max drawdown −4.6%, 6 trades
  - TCS/HCLTECH:   Sharpe  0.38, return +1.0%, max drawdown  0.0%, 2 trades
  - Portfolio:     Sharpe −0.46, return −2.5%, max drawdown −3.2%
- Finding: drawdowns are much smaller than the baseline, but there's still no edge. The filter adapts
  so fast that it absorbs the spread, so there are very few trades and each lasts a day or two.
- Key trade-off: adapting too slowly gives a stale hedge and big losses; adapting too
  quickly leaves no spread to trade. delta and ve control this.

##  Step 5, tuning the Kalman settings (formation only, with costs)
- Grid: delta in {1e-6, 1e-5, 1e-4, 1e-3} × ve in {1e-5, 1e-4, 1e-3} = 12 settings.
- Data cut at 2019 (logpx.loc[:"2019"]); 2015–2016 warm-up, 2017–2019 scored; 10 bps per position change.
- Results: slow adaptation wins. delta=1e-6 gave Sharpe 1.34 (ve=1e-4) and 1.25 (ve=1e-3).
  Larger delta did worse; at delta=1e-3 the filter absorbed the spread completely (0 trades).
- The top two settings are neighbours with similar Sharpe, so the result is a stable region, not a single spike.
- Concern: delta=1e-6 is the edge of the grid and close to a fixed β, which failed after 2020.
  2015–2019 was a calm period, which favours slow adaptation. Did not extend the grid (that would be more snooping).
- Decision, recorded before testing: delta=1e-6, ve=1e-4, entry 1σ, exit 0.

##  Out-of-sample test, 2020–2026 (run once)
- With 10 bps costs:
  - HCLTECH/TECHM: Sharpe −0.25, return −15.7%, max drawdown −39.6%, 467 trades
  - TCS/INFY:      Sharpe −0.54, return −27.5%, max drawdown −37.8%, 433 trades
  - TCS/HCLTECH:   Sharpe −0.19, return −10.4%, max drawdown −34.3%, 439 trades
  - Portfolio:     Sharpe −0.50, return −17.9%, max drawdown −31.5%
- In-sample Sharpe 1.34 became −0.50 out of sample. Causes: regime change after 2020,
  plus the best of 12 settings being inflated by selection.
- About 65 trades per pair per year against a ~30-day half-life: the 1σ entry is too tight and churns on noise.

##  Diagnostic, the same test with costs set to 0 (not tuning)
- Gross results:
  - HCLTECH/TECHM: Sharpe 0.49, return +31.0%, max drawdown −26.0%
  - TCS/INFY:      Sharpe 0.31, return +15.7%, max drawdown −18.2%
  - TCS/HCLTECH:   Sharpe 0.61, return +33.5%, max drawdown −19.4%
  - Portfolio:     Sharpe 0.75, return +26.7%, max drawdown −9.0%
- Finding: there is a signal before costs; trading too often destroys it (gross 0.75 → net −0.50).
- Combining pairs helps: the portfolio Sharpe beats every single pair, and its drawdown is much smaller,
  because the pairs lose at different times.
- Caution: Sharpe 0.75 over 7 years is about 1.7 standard errors, so suggestive, not proof.
- 2020–2026 has now been seen. Any further test on it is "on data already seen", not out of sample.

##  Step 6, statistical significance
- In-sample (2017–2019) Sharpe 1.34, 95% CI [−0.24, 2.92]: too little data to distinguish from 0.
- Deflated Sharpe ratio (12 trials) = 0.807, below the 0.95 threshold: not significant after accounting for the search.
- Out of sample (2020–2026): net Sharpe −0.50, CI [−1.30, 0.30]; gross 0.75, CI [−0.10, 1.61]. Both include 0.
- Conclusion: no significant edge after costs. The DSR correctly warned that the in-sample 1.34 was not trustworthy.