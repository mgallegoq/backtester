import numpy as np

class Portfolio:
    def __init__(self, initial_cash=10000, commission=0.001, stop_loss=0.05):
        self.cash = initial_cash
        self.positions = {}  # asset -> shares
        self.history = []
        self.price_history = {}  # store price history for volatility-based weighting
        self.commission = commission
        self.entry_prices = {}  # asset -> entry price for drawdown calculation
        self.stop_loss = stop_loss  # 10% stop loss

    def update(self, signals, prices):
        # update price history FIRST
        for asset, price in prices.items():
            self.price_history.setdefault(asset, []).append(price)

        weights = self.compute_weights(signals, prices)

        for asset, signal in signals.items():
            price = prices[asset]

            if price is None or price <= 0:
                continue

            if asset not in self.positions:
                self.positions[asset] = 0

            # BUY
            if signal == 1 and self.positions[asset] == 0:
                portfolio_value = self.compute_value(prices)
                allocation = min(weights.get(asset, 0) * portfolio_value, self.cash)

                if allocation <= 0:
                    continue

                commission_fee = allocation * self.commission
                effective_cash = allocation - commission_fee

                shares = effective_cash / price

                self.positions[asset] += shares
                self.cash -= allocation
                self.entry_prices[asset] = price  # store entry price for drawdow
            # SELL
            elif signal == -1 and self.positions[asset] > 0:
                shares = self.positions[asset]
                proceeds = shares * price
                commission_fee = proceeds * self.commission

                self.cash += (proceeds - commission_fee)
                self.positions[asset] = 0
            # STOPP LOSS
            entry_price = self.entry_prices.get(asset)
            if entry_price is None:
                continue

            if entry_price and price < entry_price*(1 - self.stop_loss):
                shares = self.positions[asset]
                proceeds = shares * price
                commission_fee = proceeds * self.commission

                self.cash += (proceeds - commission_fee)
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

    def compute_weights(self, signals, prices):
        vols = {}

        for asset in signals:
            series = self.price_history.get(asset, [])

            if len(series) < 21:
                vols[asset] = None
            else:
                log_returns = np.diff(np.log(series[-21:]))
                vols[asset] = np.std(log_returns)

        inv_vols = {
            asset: 1.0 / vol
            for asset, vol in vols.items()
            if vol is not None and vol > 0 and signals[asset] == 1
        }

        total = sum(inv_vols.values())

        if total == 0:
            return {asset: 0 for asset in signals}

        weights = {}
        for asset in signals:
            if asset in inv_vols:
                weights[asset] = inv_vols[asset] / total
            else:
                weights[asset] = 0

        return weights
    
    def record(self, prices):
        """Compute and store portfolio value for this bar."""
        total_value = self.compute_value(prices)
        self.history.append(total_value)
        for asset, price in prices.items():
            self.price_history.setdefault(asset, []).append(price)