from backtester.data.loader import load_data
import pandas as pd
class DataHandler:
    def __init__(self, df):
        self.df = df.copy()
        self.idx = 0

    def has_next(self):
        return self.idx < len(self.df)

    def get_next_bar(self):
        if not self.has_next():
            raise StopIteration
        
        bar = self.df.iloc[self.idx]
        self.idx += 1
        return bar

    def get_current_time(self):
        if self.idx == 0:
            return None
        return self.df.index[self.idx - 1]
    
    def get_latest_prices(self) -> pd.Series | None:
        """Returns latest bar as a Series {ticker: price}."""
        if self.idx == 0:
            return None
        row = self.df.iloc[self.idx - 1]
        # Guard: if somehow a scalar slipped in, raise early with a clear message
        if not isinstance(row, pd.Series):
            raise TypeError(f"Expected pd.Series from iloc, got {type(row)}. Check DataFrame shape.")
        return row