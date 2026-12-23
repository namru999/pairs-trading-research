import numpy as np
from scipy.stats import norm, skew, kurtosis

def sharpe_ci(pnl, z=1.96):
    """Annual Sharpe with a 95% confidence interval (Lo 2002, assumes independent days)."""
    sr = pnl.mean() / pnl.std() * np.sqrt(252)
    se = np.sqrt((1 + sr**2 / 2) / (len(pnl) / 252))
    return round(sr, 2), round(sr - z * se, 2), round(sr + z * se, 2)

def deflated_sharpe(pnl, trial_sharpes_annual):
    """Bailey & Lopez de Prado (2014). Probability that the true Sharpe > 0 after N trials."""
    sr = pnl.mean() / pnl.std()                                  # daily Sharpe
    T, N = len(pnl), len(trial_sharpes_annual)
    var_sr = np.var(np.asarray(trial_sharpes_annual) / np.sqrt(252), ddof=1)
    g = 0.5772156649                                             # Euler-Mascheroni constant
    sr0 = np.sqrt(var_sr) * ((1 - g) * norm.ppf(1 - 1 / N) + g * norm.ppf(1 - 1 / (N * np.e)))
    denom = np.sqrt(1 - skew(pnl) * sr + (kurtosis(pnl, fisher=False) - 1) / 4 * sr**2)
    return round(norm.cdf((sr - sr0) * np.sqrt(T - 1) / denom), 3)