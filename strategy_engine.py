from model import Predictor
from logger import get_logger

logger = get_logger(__name__)


class StrategyEngine:
    def __init__(self):
        self.predictor = Predictor()

    def generate_signal(self, df) -> int:
        """
        Combine rule-based signals with ML prediction.
        Returns: 1=BUY, -1=SELL, 0=HOLD
        """
        if df.empty or len(df) < 2:
            return 0

        latest = df.iloc[-1]

        # --- Rule 1: EMA crossover ---
        ema_signal = 1 if latest['ema_fast'] > latest['ema_slow'] else -1

        # --- Rule 2: RSI filter ---
        rsi = latest['rsi']
        if rsi > 70:
            rsi_signal = -1   # overbought → sell
        elif rsi < 30:
            rsi_signal = 1    # oversold → buy
        else:
            rsi_signal = 0

        # --- Rule 3: Bollinger Bands ---
        close = latest['close']
        if close < latest['bb_lower']:
            bb_signal = 1
        elif close > latest['bb_upper']:
            bb_signal = -1
        else:
            bb_signal = 0

        # --- Rule 4: MACD ---
        macd_signal = 1 if latest['macd'] > latest['macd_signal'] else -1

        # --- ML Prediction ---
        ml_signal = self.predictor.predict(df)

        # --- Ensemble Vote (weighted) ---
        score = (
            ema_signal   * 0.25 +
            rsi_signal   * 0.20 +
            bb_signal    * 0.15 +
            macd_signal  * 0.15 +
            ml_signal    * 0.25
        )

        if score > 0.3:
            signal = 1
        elif score < -0.3:
            signal = -1
        else:
            signal = 0

        logger.debug(
            f"Signal={signal} | EMA={ema_signal} RSI={rsi_signal} "
            f"BB={bb_signal} MACD={macd_signal} ML={ml_signal} score={score:.2f}"
        )
        return signal
