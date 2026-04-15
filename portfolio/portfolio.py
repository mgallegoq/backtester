import numpy as np

class Portfolio:
    def __init__(self, initial_cash=10000, commission=0.001, stop_loss=0.05):
        self.cash = initial_cash
        self.positions = {}  # asset -> shares (can be negative)
        self.history = []
        self.price_history = {}
        self.commission = commission
        self.entry_prices = {}
        self.stop_loss = stop_loss

    def update(self, signals, prices):
        # --- update price history ---
        for asset, price in prices.items():
            self.price_history.setdefault(asset, []).append(price)

        weights = self.compute_weights(signals)

        for asset, signal in signals.items():
            price = prices[asset]
            if price is None or price <= 0:
                continue

            if asset not in self.positions:
                self.positions[asset] = 0

            position = self.positions[asset]

            # =========================
            # 🟢 OPEN LONG
            # =========================
            if signal == 1 and position == 0:
                portfolio_value = self.compute_value(prices)
                allocation = min(weights.get(asset, 0) * portfolio_value, self.cash)

                if allocation <= 0:
                    continue

                commission_fee = allocation * self.commission
                effective_cash = allocation - commission_fee
                shares = effective_cash / price

                self.positions[asset] += shares
                self.cash -= allocation
                self.entry_prices[asset] = price

            # =========================
            # 🔴 CLOSE LONG
            # =========================
            elif signal == -1 and position > 0:
                shares = position
                proceeds = shares * price
                commission_fee = proceeds * self.commission

                self.cash += (proceeds - commission_fee)
                self.positions[asset] = 0
                self.entry_prices.pop(asset, None)

            # =========================
            # 🔴 OPEN SHORT
            # =========================
            elif signal == -1 and position == 0:
                portfolio_value = self.compute_value(prices)
                allocation = weights.get(asset, 0) * portfolio_value

                if allocation <= 0:
                    continue

                shares = allocation / price

                # SELL borrowed shares → receive cash
                proceeds = shares * price
                commission_fee = proceeds * self.commission

                self.positions[asset] -= shares  # negative position
                self.cash += (proceeds - commission_fee)
                self.entry_prices[asset] = price

            # =========================
            # 🟢 CLOSE SHORT
            # =========================
            elif signal == 1 and position < 0:
                shares = abs(position)
                cost = shares * price
                commission_fee = cost * self.commission

                self.cash -= (cost + commission_fee)
                self.positions[asset] = 0
                self.entry_prices.pop(asset, None)

            # =========================
            # ⚠️ STOP LOSS
            # =========================
            entry_price = self.entry_prices.get(asset)
            if entry_price is None:
                continue

            # LONG stop loss
            if self.positions[asset] > 0:
                if price < entry_price * (1 - self.stop_loss):
                    shares = self.positions[asset]
                    proceeds = shares * price
                    commission_fee = proceeds * self.commission

                    self.cash += (proceeds - commission_fee)
                    self.positions[asset] = 0
                    self.entry_prices.pop(asset, None)

            # SHORT stop loss
            elif self.positions[asset] < 0:
                if price > entry_price * (1 + self.stop_loss):
                    shares = abs(self.positions[asset])
                    cost = shares * price
                    commission_fee = cost * self.commission

                    self.cash -= (cost + commission_fee)
                    self.positions[asset] = 0
                    self.entry_prices.pop(asset, None)

    # =========================
    # 💰 PORTFOLIO VALUE
    # =========================
    def compute_value(self, prices):
        value = self.cash

        if not hasattr(prices, "__getitem__"):
            return value

        for asset, shares in self.positions.items():
            if asset in prices and prices[asset] > 0:
                value += shares * prices[asset]

        return value

    # =========================
    # ⚖️ VOLATILITY WEIGHTS
    # =========================
    def compute_weights(self, signals):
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
            if vol is not None and vol > 0
        }

        total = sum(inv_vols.values())

        if total == 0:
            return {asset: 0 for asset in signals}

        weights = {
            asset: inv_vols.get(asset, 0) / total
            for asset in signals
        }

        return weights

    # =========================
    # 📊 RECORD HISTORY
    # =========================
    def record(self, prices):
        total_value = self.compute_value(prices)
        self.history.append(total_value)