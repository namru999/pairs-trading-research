import yfinance as yf
import pandas as pd
from pathlib import Path

TICKERS = ["HDFCBANK.NS", "ICICIBANK.NS", "KOTAKBANK.NS", "AXISBANK.NS", "SBIN.NS",
           "TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS"]
CACHE = Path("data/prices.parquet")

def load_prices(start="2015-01-01", end="2026-12-01"):
    if CACHE.exists():
        return pd.read_parquet(CACHE)
    px = yf.download(TICKERS, start=start, end=end, auto_adjust=True)["Close"]
    px = px.dropna(how="all")
    CACHE.parent.mkdir(exist_ok=True)
    px.to_parquet(CACHE)
    return px