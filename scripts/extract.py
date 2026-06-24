import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yfinance as yf


def download_single_ticker(
    ticker: str,
    period: str = "1y",
    max_retries: int = 3,
    retry_delay: float = 5.0,
) -> pd.DataFrame | None:

    for attempt in range(1, max_retries + 1):
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(period=period)

            if df.empty:
                return None

            df = df.reset_index()
            return df

        except Exception:
            if attempt < max_retries:
                wait_time = retry_delay * attempt
            else:
                return None


def extract_stock_data(
    tickers: list[str],
    period: str = "1y",
    raw_dir: str | Path = "data/raw",
) -> dict[str, pd.DataFrame]:

    raw_path = Path(raw_dir)
    raw_path.mkdir(parents=True, exist_ok=True)

    results: dict[str, pd.DataFrame] = {}

    for i, ticker in enumerate(tickers, start=1):
        df = download_single_ticker(ticker, period=period)

        if df is not None:
            output_file = raw_path / f"raw_{ticker}.csv"
            df.to_csv(output_file, index=False)
            results[ticker] = df

    return results


if __name__ == "__main__":
    test_tickers = ["AAPL", "GOOGL", "AMZN", "MSFT", "TSLA"] 
    data = extract_stock_data(test_tickers, period="1mo")
    for ticker, df in data.items():
        print(df.head())
