import talib
import pandas as pd

class DataManager:
    def __init__(self):
        self.cache = {}

    def add_features(self, df):
        df['rsi'] = talib.RSI(df['close'])
        df['ema_fast'] = talib.EMA(df['close'], 12)
        df['ema_slow'] = talib.EMA(df['close'], 26)
        df['atr'] = talib.ATR(df['high'], df['low'], df['close'])
        df['bb_upper'], df['bb_lower'], _ = talib.BBANDS(df['close'])
        return df.dropna()

    def get_features(self, connector, symbol):
        df = connector.get_rates(symbol, mt5.TIMEFRAME_M15, 500)
        return self.add_features(df)
