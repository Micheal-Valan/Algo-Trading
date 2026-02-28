import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime
from config import MT5_LOGIN, MT5_PASSWORD, MT5_SERVER

class MT5Connector:
    def __init__(self):
        if not mt5.initialize():
            raise ConnectionError("MT5 init failed")
        if not mt5.login(MT5_LOGIN, password=MT5_PASSWORD, server=MT5_SERVER):
            mt5.shutdown()
            raise ConnectionError("MT5 login failed")

    def get_rates(self, symbol, timeframe, count=1000):
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
        return pd.DataFrame(rates)[['time', 'open', 'high', 'low', 'close', 'tick_volume']]

    def get_tick(self, symbol):
        return mt5.symbol_info_tick(symbol)

    def send_order(self, symbol, order_type, volume, sl=None, tp=None, comment="Bot"):
        tick = self.get_tick(symbol)
        price = tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "price": price,
            "sl": sl, "tp": tp,
            "deviation": 20,
            "magic": 234000, "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return mt5.order_send(request)

    def close_positions(self, symbol=None):
        positions = mt5.positions_get(symbol=symbol)
        for pos in positions:
            # Send opposite order to close
            pass  # Implement close logic
