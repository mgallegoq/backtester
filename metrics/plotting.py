import numpy as np
import matplotlib.pyplot as plt


def plot_equity_curve(equity_curve):
    equity = np.array(equity_curve)

    plt.figure()
    plt.plot(equity)
    plt.title("Equity Curve")
    plt.xlabel("Time")
    plt.ylabel("Portfolio Value")
    plt.grid()
    plt.show()


def plot_drawdown(equity_curve):
    equity = np.array(equity_curve)

    peak = np.maximum.accumulate(equity)
    drawdown = (equity - peak) / peak

    plt.figure()
    plt.plot(drawdown)
    plt.title("Drawdown")
    plt.xlabel("Time")
    plt.ylabel("Drawdown")
    plt.grid()
    plt.show()

def plot_trades(dates, prices_df, signals_history):
    """
    dates          : list of datetime values (one per bar)
    prices_df      : pd.DataFrame with shape (bars, tickers)
    signals_history: list of dicts, e.g. [{'AAPL': 1, 'TSLA': -1}, ...]
    """
    import numpy as np
    import matplotlib.pyplot as plt

    tickers = prices_df.columns.tolist()
    n = len(tickers)
    fig, axes = plt.subplots(n, 1, figsize=(14, 5 * n), sharex=True)
    if n == 1:
        axes = [axes]  # keep iterable for single-ticker case

    dates = np.array(dates)

    for ax, ticker in zip(axes, tickers):
        prices = prices_df[ticker].values

        # Extract per-ticker signal arrays from the list of dicts
        ticker_signals = np.array([bar.get(ticker, 0) for bar in signals_history])

        buy_idx  = np.where(ticker_signals == 1)[0]
        sell_idx = np.where(ticker_signals == -1)[0]

        ax.plot(dates, prices, label="Price", linewidth=1.2)

        if len(buy_idx):
            ax.scatter(dates[buy_idx],  prices[buy_idx],
                       marker="^", color="green", zorder=5, label="Buy")
        if len(sell_idx):
            ax.scatter(dates[sell_idx], prices[sell_idx],
                       marker="v", color="red",   zorder=5, label="Sell")

        ax.set_title(ticker)
        ax.set_ylabel("Price")
        ax.legend()
        ax.grid(True)

    axes[-1].set_xlabel("Date")
    fig.suptitle("Price with Buy/Sell Signals", fontsize=14, y=1.01)
    plt.tight_layout()
    plt.show()