from backtester.data.loader import load_data
from backtester.data.handler import DataHandler
from backtester.strategy.moving_average_crossover import MovingAverageCrossover
from backtester.strategy.ma_rsi import MA_RSI
from backtester.strategy.rsi import RSI
from backtester.portfolio.portfolio import Portfolio
from backtester.metrics.performance import compute_returns, total_return, sharpe_ratio, max_drawdown
from backtester.metrics.plotting import plot_equity_curve, plot_drawdown
from backtester.metrics.plotting import plot_trades

def run_backtest(ticker="AAPL", start_date="2020-01-01", end_date="2026-01-01"):
    # Load data
    df = load_data(ticker, start_date, end_date)
    if df is None or df.empty:
        print("Failed to load data")
        return None

    # Initialize components
    handler = DataHandler(df)
    strategy = MovingAverageCrossover(handler, 20, 5)
    strategy = RSI(handler, period = 20, lower_threshold=30, upper_threshold=80)
    strategy = MA_RSI(handler, ma_long=50, ma_short=10, rsi_period=10, rsi_lower=40, rsi_upper=80)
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
    for ticker in df.columns:
        initial_price = df[ticker].iloc[0]
        final_price = df[ticker].iloc[-1]
        buy_hold_return = (final_price / initial_price - 1) * 100
        print(f"Buy & Hold {ticker}: {buy_hold_return:.2f}%")

    print(f"Buy & Hold:    {buy_hold_return:.2f}%")
    returns = compute_returns(portfolio.history)

    print("\n===== METRICS =====")
    print(f"Total Return: {total_return(portfolio.history)*100:.2f}%")
    print(f"Sharpe Ratio: {sharpe_ratio(returns):.4f}")
    print(f"Max Drawdown: {max_drawdown(portfolio.history)*100:.2f}%")
    plot_trades(dates, handler.df.iloc[:len(dates)], signals)
    plot_equity_curve(portfolio.history)
    plot_drawdown(portfolio.history)
    return portfolio


if __name__ == "__main__":
    run_backtest(['AAPL', 'TSLA', 'MSFT'])