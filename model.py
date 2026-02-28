import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import pickle
from logger import get_logger

logger = get_logger(__name__)

MODEL_PATH  = "models/rf_model.pkl"
SCALER_PATH = "models/scaler.pkl"
FEATURES    = ['rsi', 'ema_fast', 'ema_slow', 'atr',
                'bb_upper', 'bb_lower', 'macd', 'macd_signal',
                'stoch_k', 'stoch_d']


class Predictor:
    def __init__(self):
        os.makedirs("models", exist_ok=True)
        self.model  = None
        self.scaler = StandardScaler()
        self._load_or_init()

    def _load_or_init(self):
        if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
            with open(MODEL_PATH, 'rb') as f:
                self.model = pickle.load(f)
            with open(SCALER_PATH, 'rb') as f:
                self.scaler = pickle.load(f)
            logger.info("ML model loaded from disk.")
        else:
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=5,
                random_state=42
            )
            logger.info("New ML model initialized (not trained yet).")

    def _prepare(self, df: pd.DataFrame) -> np.ndarray:
        """Extract and scale feature row."""
        row = df[FEATURES].iloc[-1:].values
        return self.scaler.transform(row)

    def train(self, df: pd.DataFrame):
        """Train the model on historical data with forward-return labels."""
        data = df[FEATURES].copy()
        data['future_return'] = df['close'].shift(-5) - df['close']
        data['label'] = np.where(data['future_return'] > 0.0005, 1,
                         np.where(data['future_return'] < -0.0005, -1, 0))
        data.dropna(inplace=True)

        X = data[FEATURES].values
        y = data['label'].values

        self.scaler.fit(X)
        X_scaled = self.scaler.transform(X)
        self.model.fit(X_scaled, y)

        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)
        with open(SCALER_PATH, 'wb') as f:
            pickle.dump(self.scaler, f)

        logger.info(f"Model trained on {len(X)} samples.")

    def predict(self, df: pd.DataFrame) -> int:
        """Predict signal: 1=buy, -1=sell, 0=hold."""
        if self.model is None or not hasattr(self.model, 'classes_'):
            logger.warning("Model not trained. Returning 0.")
            return 0
        try:
            X = self._prepare(df)
            return int(self.model.predict(X)[0])
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return 0
