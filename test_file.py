
import yfinance as yf
import pandas as pd



class Portfolio:
    def __init__(self, initial_cash=10000):
        self.cash = initial_cash
        self.positions = {}  # asset -> shares
        self.history = []

    def update(self, signals, prices):
        for asset, signal in signals.items():
            price = prices[asset]
            if price is None or price <= 0:
                continue

            # initialize if not present
            if asset not in self.positions:
                self.positions[asset] = 0

            # BUY
            if signal == 1 and self.positions[asset] == 0:
                allocation = self.cash / len(signals)
                shares = allocation / price

                self.positions[asset] += shares
                self.cash -= shares * price

            # SELL
            elif signal == -1 and self.positions[asset] > 0:
                self.cash += self.positions[asset] * price
                self.positions[asset] = 0
        
    def compute_value(self, prices):
        value = self.cash
        # Ensure prices is a Series
        if not hasattr(prices, "__getitem__"):
            return value
        for asset, shares in self.positions.items():
            if asset in prices and prices[asset] > 0:
                value += shares * prices[asset]

        return value
    
    def record(self, prices):
        """Compute and store portfolio value for this bar."""
        total_value = self.compute_value(prices)   # prices is a Series, as expected
        self.history.append(total_value)

class Strategy:
    def __init__(self, handler):
        self.handler = handler

    def generate_signal(self):
        '''
        1  -> Buy
        -1 -> Sell
        0  -> Hold
        '''
        raise NotImplementedError
    
class MovingAverageCrossover(Strategy):
    def __init__(self, handler, long_ma_span=50, short_ma_span=20):
        super().__init__(handler)
        self.long_ma_span = long_ma_span
        self.short_ma_span = short_ma_span
        self.prev_state = None  # replaces flag

    def moving_average(self, window):
        if self.handler.idx < window:
            return None
        
        end = self.handler.idx
        start = end - window
        data = self.handler.df.iloc[start:end]["Close"]
        return data.mean()

    def generate_signal(self):
        if self.handler.idx < self.long_ma_span:
            return {col: 0 for col in self.handler.df.columns}

        signals = {}

        for asset in self.handler.df.columns:
            prices = self.handler.df[asset]

            short_ma = prices.iloc[self.handler.idx - self.short_ma_span:self.handler.idx].mean()
            long_ma = prices.iloc[self.handler.idx - self.long_ma_span:self.handler.idx].mean()

            signals[asset] = 1 if short_ma > long_ma else -1

        return signals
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
def run_backtest(ticker="AAPL", start_date="2020-01-01", end_date="2026-01-01"):
    # Load data
    df = load_data(ticker, start_date, end_date)
    if df is None or df.empty:
        print("Failed to load data")
        return None

    # Initialize components
    handler = DataHandler(df)
    strategy = MovingAverageCrossover(handler, 20, 5)
    portfolio = Portfolio(initial_cash=10000)

    print("Starting backtest...\n")

    # Main loop
    dates = []
    prices = []
    signals = []
    # Before loop
    equity_curve = []
    while handler.has_next():
        handler.get_next_bar()
        prices = handler.get_latest_prices()   # always a pd.Series {ticker: float}
        if prices is None:
            continue

        signal = strategy.generate_signal()
        portfolio.update(signal, prices)
        value = portfolio.compute_value(prices)
        portfolio.record(prices) 
        equity_curve.append(value)
        # print(handler.get_current_time(), value)
    # =====================
    # Performance summary
    # =====================

    final_value = portfolio.history[-1]
    initial_value = portfolio.history[0]

    print("\n===== RESULTS =====")
    print(f"Initial value: {initial_value:.2f}")
    print(f"Final value:   {final_value:.2f}")
    print(f"Return:        {(final_value / initial_value - 1) * 100:.2f}%")
    return portfolio


if __name__ == "__main__":
    run_backtest(['AAPL', 'TSLA'])