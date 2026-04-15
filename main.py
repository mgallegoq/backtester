from backtester.data.loader import load_data
from backtester.data.handler import DataHandler
from backtester.strategy.moving_average_crossover import MovingAverageCrossover
from backtester.strategy.ma_rsi import MA_RSI
from backtester.strategy.rsi import RSI
from backtester.strategy.vol_ma_rsi import VolatilityRegimeStrategy
from backtester.portfolio.portfolio import Portfolio
from backtester.metrics.performance import (
    compute_returns,
    total_return,
    sharpe_ratio,
    max_drawdown,
)
from backtester.metrics.plotting import plot_equity_curve, plot_drawdown
from backtester.metrics.plotting import plot_trades
import pandas as pd


def run_backtest(df, start_date="2020-01-01", end_date="2026-01-01"):
    # Load data
    if df is None or df.empty:
        print("Failed to load data")
        return None

    # Initialize components
    handler = DataHandler(df)
    strategy = MovingAverageCrossover(handler, 100, 10)
    # strategy = RSI(handler, period = 20, lower_threshold=30, upper_threshold=80)
    strategy = MA_RSI(
        handler, ma_long=50, ma_short=10, rsi_period=10, rsi_lower=40, rsi_upper=80
    )
    strategy = VolatilityRegimeStrategy(
        handler,
        ma_short=20,
        ma_long=50,
        rsi_period=14,
        rsi_lower=40,
        rsi_upper=80,
        vol_window=20,
        vol_lookback=50,
    )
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
        prices = handler.get_latest_prices()  # always a pd.Series {ticker: float}
        if prices is None:
            continue

        signal = strategy.generate_signal()
        portfolio.update(signal, prices)
        value = portfolio.compute_value(prices)
        portfolio.record(prices)
        equity_curve.append(value)
        signals.append(signal)
        dates.append(handler.get_current_time())
        # print(handler.get_current_time(), value, signal)
    # =====================
    # Performance summary
    # =====================

    final_value = portfolio.history[-1]
    initial_value = portfolio.history[0]

    print("\n===== RESULTS =====")
    print(f"Initial value: {initial_value:.2f}")
    print(f"Final value:   {final_value:.2f}")
    print(f"Return:        {(final_value / initial_value - 1) * 100:.2f}%")

    # Buy & Hold comparison
    total_buy_hold_return = []
    for ticker in df.columns:
        initial_price = df[ticker].iloc[0]
        final_price = df[ticker].iloc[-1]
        buy_hold_return = (final_price / initial_price - 1) * 100
        total_buy_hold_return.append(buy_hold_return)
        print(f"Buy & Hold {ticker}: {buy_hold_return:.2f}%")

    print(
        f"Buy & Hold:    {sum(total_buy_hold_return) / len(total_buy_hold_return):.2f}%"
    )
    returns = compute_returns(portfolio.history)

    print("\n===== METRICS =====")
    print(f"Total Return: {total_return(portfolio.history)*100:.2f}%")
    print(f"Sharpe Ratio: {sharpe_ratio(returns):.4f}")
    print(f"Max Drawdown: {max_drawdown(portfolio.history)*100:.2f}%")
    # plot_trades(dates, handler.df.iloc[:len(dates)], signals)
    # plot_equity_curve(portfolio.history)
    # plot_drawdown(portfolio.history)
    return portfolio


if __name__ == "__main__":
    tickers = [
        "AAPL",
        "MSFT",
        "GOOGL",
        "AMZN",
        "TSLA",
        "NVDA",
        "JPM",
        "V",
        "JNJ"
    ]
    start_date = "2020-01-01"
    end_date = "2026-01-01"
    try:
        df = pd.read_parquet("data_backtest/sp500_sample.parquet")
    except FileNotFoundError:
        df = load_data(tickers, start_date, end_date)
        df.to_parquet("data_backtest/sp500_sample.parquet")
    run_backtest(df, start_date, end_date)
