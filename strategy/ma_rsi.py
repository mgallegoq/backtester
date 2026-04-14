from backtester.strategy.base import Strategy

class MA_RSI(Strategy):
    def __init__(self, handler, ma_long=50, ma_short=20, rsi_period=14, rsi_lower=30, rsi_upper=70):
        super().__init__(handler)
        self.ma_short_span = ma_short
        self.ma_long_span = ma_long
        self.rsi_period = rsi_period
        self.rsi_lower = rsi_lower
        self.rsi_upper = rsi_upper

        # store previous RSI per asset for crossing detection
        self.prev_rsi = {}

    def compute_rsi(self, prices):
        if len(prices) < self.rsi_period + 1:
            return None

        window = prices.iloc[-(self.rsi_period + 1):]
        deltas = window.diff().dropna()

        gains = deltas.where(deltas > 0, 0.0)
        losses = -deltas.where(deltas < 0, 0.0)

        avg_gain = gains[-self.rsi_period:].mean()
        avg_loss = losses[-self.rsi_period:].mean()

        if avg_loss == 0:
            return 100.0
        if avg_gain == 0:
            return 0.0

        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def generate_signal(self):
        signals = {}

        # warmup check
        min_required = max(self.ma_long_span, self.rsi_period + 1)
        if self.handler.idx < min_required:
            return {asset: 0 for asset in self.handler.df.columns}

        for asset in self.handler.df.columns:
            prices = self.handler.df[asset].iloc[:self.handler.idx]

            # Moving averages
            short_ma = prices.iloc[-self.ma_short_span:].mean()
            long_ma = prices.iloc[-self.ma_long_span:].mean()

            # RSI
            rsi = self.compute_rsi(prices)

            if rsi is None:
                signals[asset] = 0
                continue

            prev_rsi = self.prev_rsi.get(asset)

            # Default: no signal
            signal = 0

            # Trend-following + RSI crossing logic
            if prev_rsi is not None:
                # BUY: uptrend + RSI crosses BELOW lower threshold
                if short_ma > long_ma and prev_rsi >= self.rsi_lower and rsi < self.rsi_lower:
                    signal = 1

                # SELL: downtrend + RSI crosses ABOVE upper threshold
                elif short_ma < long_ma and prev_rsi <= self.rsi_upper and rsi > self.rsi_upper:
                    signal = -1

            # update state
            self.prev_rsi[asset] = rsi

            signals[asset] = signal

        return signals