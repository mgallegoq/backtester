# backtester/main.py

from backtester.data.loader import load_data
from backtester.data.handler import DataHandler
from backtester.strategy.buy_hold import BuyHold

def run_backtest(ticker="AAPL", start_date="2024-01-01", end_date="2025-01-01"):
    # Load historical data
    df = load_data(ticker, start_date, end_date)
    if df is None:
        print("Failed to load data")
        return

    # Wrap data in the handler
    handler = DataHandler(df)

    # Initialize strategy
    strategy = BuyHold(handler)

    # Backtest loop
    while handler.has_next():
        handler.get_next_bar()
        signal = strategy.generate_signal()
        current_time = handler.get_current_time()
        close_price = handler.get_latest_bar_value("Close")
        print(current_time, close_price, signal)

if __name__ == "__main__":
    run_backtest()