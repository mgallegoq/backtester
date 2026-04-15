from backtester.strategy.base import Strategy
import numpy as np


class VolatilityRegimeStrategy(Strategy):
    def __init__(
        self,
        handler,
        ma_short=10,
        ma_long=50,
        rsi_period=14,
        rsi_lower=30,
        rsi_upper=70,
        vol_window=20,
        vol_lookback=50,
    ):
        super().__init__(handler)

        # Trend params
        self.ma_short = ma_short
        self.ma_long = ma_long

        # RSI params
        self.rsi_period = rsi_period
        self.rsi_lower = rsi_lower
        self.rsi_upper = rsi_upper

        # Volatility params
        self.vol_window = vol_window
        self.vol_lookback = vol_lookback

        # State for RSI crossings
        self.prev_rsi = {}

        # Regime persistence (avoid flip-flopping)
        self.prev_regime = {}

    # ---------- INDICATORS ----------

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

    def compute_volatility(self, prices):
        if len(prices) < self.vol_window + 1:
            return None

        window = prices.iloc[-(self.vol_window + 1):]
        returns = np.log(window / window.shift(1)).dropna()

        return returns.std()

    # ---------- MAIN LOGIC ----------

    def generate_signal(self):
        signals = {}

        min_required = max(
            self.ma_long,
            self.rsi_period + 1,
            self.vol_window + self.vol_lookback,
        )

        if self.handler.idx < min_required:
            return {asset: 0 for asset in self.handler.df.columns}

        for asset in self.handler.df.columns:
            prices = self.handler.df[asset].iloc[:self.handler.idx]

            # ---------- VOLATILITY REGIME ----------
            vol = self.compute_volatility(prices)

            # rolling volatility mean (regime baseline)
            vol_series = []
            for i in range(self.vol_lookback):
                sub_prices = prices.iloc[:-(i)] if i > 0 else prices
                v = self.compute_volatility(sub_prices)
                if v is not None:
                    vol_series.append(v)

            if len(vol_series) == 0:
                signals[asset] = 0
                continue

            avg_vol = np.mean(vol_series)

            # define regime
            if vol is None:
                signals[asset] = 0
                continue

            regime = "high_vol" if vol > avg_vol else "low_vol"

            # simple persistence (avoid fast flipping)
            prev_regime = self.prev_regime.get(asset)
            if prev_regime is not None and regime != prev_regime:
                # require confirmation: keep previous regime one extra step
                regime = prev_regime

            self.prev_regime[asset] = regime

            signal = 0

            # ---------- LOW VOL → TREND (MA) ----------
            if regime == "low_vol":
                short_ma = prices.iloc[-self.ma_short:].mean()
                long_ma = prices.iloc[-self.ma_long:].mean()

                if short_ma > long_ma:
                    signal = 1
                elif short_ma < long_ma:
                    signal = -1

            # ---------- HIGH VOL → MEAN REVERSION (RSI) ----------
            else:
                rsi = self.compute_rsi(prices)
                if rsi is None:
                    signals[asset] = 0
                    continue

                prev_rsi = self.prev_rsi.get(asset)

                if prev_rsi is not None:
                    # BUY: RSI crosses below lower threshold
                    if prev_rsi >= self.rsi_lower and rsi < self.rsi_lower:
                        signal = 1

                    # SELL: RSI crosses above upper threshold
                    elif prev_rsi <= self.rsi_upper and rsi > self.rsi_upper:
                        signal = -1

                self.prev_rsi[asset] = rsi

            signals[asset] = signal

        return signals