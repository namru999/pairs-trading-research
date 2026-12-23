import numpy as np
import pandas as pd

def zscore_positions(z, entry=2.0, exit=0.0):
    """+1 = long spread, -1 = short spread, 0 = flat."""
    pos, cur = np.zeros(len(z)), 0
    for i, zi in enumerate(z.values):
        if cur == 0:
            if zi > entry:    cur = -1
            elif zi < -entry: cur = 1
        elif cur == 1 and zi >= -exit:  cur = 0
        elif cur == -1 and zi <= exit:  cur = 0
        pos[i] = cur
    return pd.Series(pos, index=z.index)

def backtest_pair(logpx, a, b, beta, alpha, mu, sd, start, entry=2.0, exit=0.0):
    lp = logpx.loc[start:]
    spread = lp[a] - beta * lp[b] - alpha
    z = (spread - mu) / sd
    pos = zscore_positions(z, entry, exit)
    spread_ret = lp[a].diff() - beta * lp[b].diff()
    pnl = pos.shift(1) * spread_ret / (1 + abs(beta))   # shift(1): trade next day
    return pd.DataFrame({"z": z, "pos": pos, "pnl": pnl.fillna(0)})

def stats(pnl):
    eq = pnl.cumsum()
    return {
        "sharpe": round(pnl.mean() / pnl.std() * np.sqrt(252), 2) if pnl.std() > 0 else 0.0,
        "total_return": round(eq.iloc[-1], 3),
        "max_drawdown": round((eq - eq.cummax()).min(), 3),
    }


def backtest_kalman(logpx, a, b, start, entry=1.0, exit=0.0, cost_bps=0.0, **kf):
    from src.pairs import kalman_hedge
    k = kalman_hedge(logpx[a], logpx[b], **kf)
    z = k["e"] / k["sqrtQ"]
    pos = zscore_positions(z, entry, exit)
    beta = k["beta"].shift(1)
    ret = logpx[a].diff() - beta * logpx[b].diff()
    held = pos.shift(1)
    cost = held.diff().abs() * cost_bps / 1e4          # pay cost each time the position changes
    pnl = (held * ret / (1 + beta.abs()) - cost).fillna(0)
    return pd.DataFrame({"z": z, "pos": pos, "beta": k["beta"], "pnl": pnl}).loc[start:]