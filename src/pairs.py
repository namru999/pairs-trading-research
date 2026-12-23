import itertools
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint

BANKS = ["HDFCBANK.NS", "ICICIBANK.NS", "KOTAKBANK.NS", "AXISBANK.NS", "SBIN.NS"]
IT    = ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS"]

def hedge_ratio(a, b):
    """OLS: log(A) = alpha + beta * log(B). Returns beta, alpha."""
    res = sm.OLS(a, sm.add_constant(b)).fit()
    return res.params.iloc[1], res.params.iloc[0]

def half_life(spread):
    """Fit: change in spread = lam * yesterday's spread. Half-life = -ln(2) / lam."""
    df = pd.concat([spread.diff(), spread.shift(1)], axis=1).dropna()
    lam = sm.OLS(df.iloc[:, 0], sm.add_constant(df.iloc[:, 1])).fit().params.iloc[1]
    return -np.log(2) / lam

def scan_pairs(logpx, groups):
    rows = []
    for group in groups:
        for a, b in itertools.combinations(group, 2):
            beta, alpha = hedge_ratio(logpx[a], logpx[b])
            spread = logpx[a] - beta * logpx[b] - alpha
            rows.append({
                "a": a, "b": b,
                "beta": round(beta, 2),
                "pvalue": round(coint(logpx[a], logpx[b])[1], 3),
                "half_life": round(half_life(spread), 1),
            })
    return pd.DataFrame(rows).sort_values("pvalue")


def kalman_hedge(y, x, delta=1e-4, ve=1e-3):
    """State = [beta, alpha], each a random walk. Observation: y = beta*x + alpha + noise."""
    n = len(y)
    theta, P = np.zeros(2), np.zeros((2, 2))
    Vw = delta / (1 - delta) * np.eye(2)        # how much the state may drift per day
    out = np.zeros((n, 4))
    for t in range(n):
        F = np.array([x.iloc[t], 1.0])
        R = P + Vw                               # predict: uncertainty grows
        e = y.iloc[t] - F @ theta                # forecast error = spread (uses yesterday's state)
        Q = F @ R @ F + ve                       # expected variance of that error
        K = R @ F / Q                            # Kalman gain: how much to trust today's data
        theta = theta + K * e                    # update beta, alpha
        P = R - np.outer(K, F) @ R
        out[t] = [theta[0], theta[1], e, np.sqrt(Q)]
    return pd.DataFrame(out, index=y.index, columns=["beta", "alpha", "e", "sqrtQ"])