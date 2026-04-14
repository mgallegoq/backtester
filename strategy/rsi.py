from backtester.strategy.base import Strategy

class RSI(Strategy):
    def __init__(self, handler, period=14, lower_threshold=20, upper_threshold=70):
        super().__init__(handler)
        self.period = period
        self.lower_threshold = lower_threshold
        self.upper_threshold = upper_threshold
        self.prev_rsi = None
    
    def compute_rsi(self, prices):
        if len(prices) < self.period + 1:
            return None
        prices_window = prices.iloc[-(self.period + 1):]
        deltas = prices_window.diff().dropna()
        gains = deltas.where(deltas > 0, 0.0)
        losses = -deltas.where(deltas < 0, 0.0)
        avg_gain = gains.rolling(window=self.period).mean().iloc[-1]
        avg_loss = losses.rolling(window=self.period).mean().iloc[-1]
        if avg_loss == 0:
            return 100.0
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def generate_signal(self):
        if self.handler.idx < self.period + 1:
            return {col: 0 for col in self.handler.df.columns}

        signals = {}
        for asset in self.handler.df.columns:
            prices = self.handler.df[asset]
            rsi = self.compute_rsi(prices.iloc[:self.handler.idx])
            if rsi is None:
                signals[asset] = 0
            elif rsi > self.upper_threshold:
                signals[asset] = -1
            elif rsi < self.lower_threshold:
                signals[asset] = 1
            else:
                signals[asset] = 0

        return signals