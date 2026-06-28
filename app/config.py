import os

from dotenv import load_dotenv

load_dotenv()

MT5_LOGIN = int(os.getenv('MT5_LOGIN'))
MT5_PASSWORD = os.getenv('MT5_PASSWORD')
MT5_SERVER = os.getenv('MT5_SERVER')
MT5_PATH = os.getenv('MT5_PATH')

SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY']  # Multi-pair
TIMEFRAME = mt5.TIMEFRAME_M15
RISK_PER_TRADE = 0.01  # 1% account
MAX_DRAWDOWN = 0.05
