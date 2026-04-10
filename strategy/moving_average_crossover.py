from backtester.strategy.base import Strategy

import jax.numpy as jnp

class MovingAverageCrossover(Strategy):
    def __init__(self, handler, long_ma_span=50, short_ma_span=20):
        super().__init__(handler)
        self.long_ma_span = long_ma_span
        self.short_ma_span = short_ma_span
        self.prev_state = None  # replaces flag

    def moving_average(self, window):
        if self.handler.idx < window:
            return None
        
        end = self.handler.idx
        start = end - window
        data = self.handler.df.iloc[start:end]["Close"]
        return data.mean()

    def generate_signal(self):
        if self.handler.idx < self.long_ma_span:
            return {col: 0 for col in self.handler.df.columns}

        signals = {}
        self.prev_state = self.prev_state or {col: 0 for col in self.handler.df.columns}
        for asset in self.handler.df.columns:
            prices = self.handler.df[asset]

            short_ma = prices.iloc[self.handler.idx - self.short_ma_span:self.handler.idx].mean()
            long_ma = prices.iloc[self.handler.idx - self.long_ma_span:self.handler.idx].mean()

            current_state = 1 if short_ma > long_ma else -1

            if current_state == self.prev_state[asset]:
                signals[asset] = 0
            else:
                signals[asset] = current_state
            self.prev_state[asset] = current_state

        return signals