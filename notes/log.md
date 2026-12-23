(1st observation) -> All three pairs lose money as a portfolio (Sharpe −0.37). Only TCS/INFY roughly breaks even, and it made just 3 trades in 7 years. That's the conclusion of the baseline: a hedge ratio and mean fixed on 2015–2019 go stale, and once a relationship drifts, the strategy either sits in a losing trade or stops trading. 

(2nd experimentation) -> a hedge ratio that updates every day (Kalman filter)

The idea: instead of one β for all time, treat β and α as quantities that slowly drift. Each day the Kalman filter:

Predicts today's log(A) using yesterday's β and α.
Measures the error e = actual − predicted. This error is our spread, and it's calculated before seeing today's update, so there's no lookahead.
Updates β and α a little, in the direction that reduces the error.