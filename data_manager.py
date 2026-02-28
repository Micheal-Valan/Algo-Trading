import pandas as pd
import pandas_ta as ta
from logger import get_logger
from config import (TIMEFRAME, CANDLE_COUNT,
                    RSI_PERIOD, EMA_FAST, EMA_SLOW,
                    ATR_PERIOD, BB_PERIOD, BB_STD)

logger = get_logger(__name__)


class DataManager:
    def __init__(self):
        self.cache = {}

    def add_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators using pandas_ta."""
        if df.empty:
            return df

        df = df.copy()

        # RSI
        df['rsi'] = ta.rsi(df['close'], length=RSI_PERIOD)

        # EMA
        df['ema_fast'] = ta.ema(df['close'], length=EMA_FAST)
        df['ema_slow'] = ta.ema(df['close'], length=EMA_SLOW)

        # ATR
        df['atr'] = ta.atr(df['high'], df['low'], df['close'], length=ATR_PERIOD)

        # Bollinger Bands
        bb = ta.bbands(df['close'], length=BB_PERIOD, std=BB_STD)
        df['bb_upper'] = bb[f'BBU_{BB_PERIOD}_{BB_STD}']
        df['bb_mid']   = bb[f'BBM_{BB_PERIOD}_{BB_STD}']
        df['bb_lower'] = bb[f'BBL_{BB_PERIOD}_{BB_STD}']

        # MACD
        macd = ta.macd(df['close'])
        df['macd']        = macd['MACD_12_26_9']
        df['macd_signal'] = macd['MACDs_12_26_9']
        df['macd_hist']   = macd['MACDh_12_26_9']

        # Stochastic
        stoch = ta.stoch(df['high'], df['low'], df['close'])
        df['stoch_k'] = stoch['STOCHk_14_3_3']
        df['stoch_d'] = stoch['STOCHd_14_3_3']

        df.dropna(inplace=True)
        return df

    def get_features(self, connector, symbol: str) -> pd.DataFrame:
        """Fetch rates and compute features for a symbol."""
        df = connector.get_rates(symbol, TIMEFRAME, CANDLE_COUNT)
        if df.empty:
            logger.warning(f"Empty data for {symbol}")
            return df
        df = self.add_features(df)
        self.cache[symbol] = df
        logger.debug(f"Features ready for {symbol}: {len(df)} rows")
        return df
