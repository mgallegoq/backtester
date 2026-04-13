

class Portfolio:
    def __init__(self, initial_cash=10000, commission=0.001):
        self.cash = initial_cash
        self.positions = {}  # asset -> shares
        self.history = []
        self.commission = commission

    def update(self, signals, prices):
        n_buys = sum(1 for s in signals.values() if s == 1)

        for asset, signal in signals.items():
            price = prices[asset]

            if price is None or price <= 0:
                continue

            if asset not in self.positions:
                self.positions[asset] = 0

            # BUY
            if signal == 1 and self.positions[asset] == 0 and n_buys > 0:
                allocation = self.cash / n_buys

                cost = allocation
                commission_fee = cost * self.commission
                effective_cash = cost - commission_fee

                shares = effective_cash / price
                
                self.positions[asset] += shares
                self.cash -= cost

            # SELL
            elif signal == -1 and self.positions[asset] > 0:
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
    
    def record(self, prices):
        """Compute and store portfolio value for this bar."""
        total_value = self.compute_value(prices)
        self.history.append(total_value)