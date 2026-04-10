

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
        total_value = self.compute_value(prices)
        self.history.append(total_value)