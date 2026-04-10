# backtester/data/loader.py

import yfinance as yf
import pandas as pd


def load_data(tickers, start_date, end_date):
    try:
        df = yf.download(tickers=tickers, start=start_date, end=end_date)
        # Multi-asset case
        if isinstance(df.columns, pd.MultiIndex):
            df = df["Close"]  # extract Close prices for all tickers
        # Single asset case → make it consistent
        else:
            df = df[["Close"]]
            df.columns = [tickers] if isinstance(tickers, str) else tickers

        return df

    except Exception as e:
        print(f"Error loading data: {e}")
        return None

