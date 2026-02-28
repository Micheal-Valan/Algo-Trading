from ml_model import Predictor  # Optional ML


class StrategyEngine:
    def __init__(self):
        self.predictor = Predictor()  # RL model

    def generate_signal(self, features_df):
        rsi = features_df['rsi'].iloc[-1]
        ema_signal = 1 if features_df['ema_fast'].iloc[-1] > features_df['ema_slow'].iloc[-1] else -1
        bb_signal = 1 if features_df['close'].iloc[-1] < features_df['bb_lower'].iloc[-1] else -1 if \
        features_df['close'].iloc[-1] > features_df['bb_upper'].iloc[-1] else 0
        ml_signal = self.predictor.predict(features_df)  # e.g., 1 buy, -1 sell, 0 hold

        signal = (ema_signal + bb_signal + ml_signal) / 3  # Ensemble
        return 1 if signal > 0.5 else -1 if signal < -0.5 else 0
