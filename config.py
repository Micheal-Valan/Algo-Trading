import os
import MetaTrader5 as mt5
from dotenv import load_dotenv

load_dotenv()

# MT5 Credentials
MT5_LOGIN    = int(os.getenv('MT5_LOGIN', 0))
MT5_PASSWORD = os.getenv('MT5_PASSWORD', '')
MT5_SERVER   = os.getenv('MT5_SERVER', '')

# Trading Settings
SYMBOLS          = ['EURUSD', 'GBPUSD', 'USDJPY']
TIMEFRAME        = mt5.TIMEFRAME_M15
CANDLE_COUNT     = 500

# Risk Settings
RISK_PER_TRADE   = 0.01   # 1% per trade
MAX_DRAWDOWN     = 0.05   # 5% max drawdown

# Indicator Settings
RSI_PERIOD       = 14
EMA_FAST         = 12
EMA_SLOW         = 26
ATR_PERIOD       = 14
BB_PERIOD        = 20
BB_STD           = 2.0

# Bot Settings
LOOP_INTERVAL    = 60     # seconds between each check
MAGIC_NUMBER     = 234000
