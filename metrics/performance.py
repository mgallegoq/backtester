import numpy as np

def compute_returns(equity_curve):
    equity = np.array(equity_curve)
    returns = (equity[1:] - equity[:-1]) / equity[:-1]
    return returns

def total_return(equity_curve):
    return equity_curve[-1] / equity_curve[0] - 1

def sharpe_ratio(returns, risk_free_rate=0.05, periods_per_year=252):
    rf_per_period = risk_free_rate / periods_per_year

    excess_returns = returns - rf_per_period

    mean_excess = np.mean(excess_returns)
    std_excess = np.std(excess_returns)

    if std_excess == 0:
        return 0.0

    sharpe = np.sqrt(periods_per_year) * mean_excess / std_excess
    return sharpe

def max_drawdown(equity_curve):
    equity = np.array(equity_curve)

    peak = np.maximum.accumulate(equity)
    drawdown = (equity - peak) / peak

    return np.min(drawdown)