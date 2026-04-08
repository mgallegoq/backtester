from backtester.strategy.base import Strategy
from backtester.data.loader import load_data

class BuyHold(Strategy):
    def __init__(self, handler):
        super().__init__(handler)
        self.bought = False

    def generate_signal(self):
        if not self.bought:
            self.bought = True
            return 1
        return 0