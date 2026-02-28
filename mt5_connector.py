import MetaTrader5 as mt5
import pandas as pd
from logger import get_logger
from config import MT5_LOGIN, MT5_PASSWORD, MT5_SERVER, MAGIC_NUMBER

logger = get_logger(__name__)


class MT5Connector:
    def __init__(self):
        if not mt5.initialize():
            raise ConnectionError(f"MT5 initialize failed: {mt5.last_error()}")
        if not mt5.login(MT5_LOGIN, password=MT5_PASSWORD, server=MT5_SERVER):
            mt5.shutdown()
            raise ConnectionError(f"MT5 login failed: {mt5.last_error()}")
        logger.info(f"MT5 connected | Account: {MT5_LOGIN} | Server: {MT5_SERVER}")

    def get_rates(self, symbol: str, timeframe, count: int = 500) -> pd.DataFrame:
        """Fetch OHLCV candle data."""
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
        if rates is None or len(rates) == 0:
            logger.warning(f"No rates for {symbol}")
            return pd.DataFrame()
        df = pd.DataFrame(rates)[['time', 'open', 'high', 'low', 'close', 'tick_volume']]
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        return df

    def get_tick(self, symbol: str):
        """Get latest tick."""
        return mt5.symbol_info_tick(symbol)

    def get_account_info(self):
        """Get current account info."""
        return mt5.account_info()

    def get_symbol_info(self, symbol: str):
        """Get symbol info."""
        return mt5.symbol_info(symbol)

    def send_order(self, symbol: str, order_type, volume: float,
                   sl: float = None, tp: float = None, comment: str = "AlgoBot") -> dict:
        """Send a market order."""
        tick = self.get_tick(symbol)
        if tick is None:
            logger.error(f"Cannot get tick for {symbol}")
            return None

        price = tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid

        request = {
            "action":       mt5.TRADE_ACTION_DEAL,
            "symbol":       symbol,
            "volume":       float(volume),
            "type":         order_type,
            "price":        price,
            "deviation":    20,
            "magic":        MAGIC_NUMBER,
            "comment":      comment,
            "type_time":    mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        if sl:
            request["sl"] = round(sl, mt5.symbol_info(symbol).digits)
        if tp:
            request["tp"] = round(tp, mt5.symbol_info(symbol).digits)

        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            logger.error(f"Order failed [{symbol}]: retcode={result.retcode}, comment={result.comment}")
        else:
            logger.info(f"Order placed [{symbol}] type={'BUY' if order_type==mt5.ORDER_TYPE_BUY else 'SELL'} "
                        f"vol={volume} price={price} sl={sl}")
        return result

    def close_position(self, position) -> bool:
        """Close a specific open position."""
        symbol = position.symbol
        volume = position.volume
        if position.type == mt5.ORDER_TYPE_BUY:
            order_type = mt5.ORDER_TYPE_SELL
            price = self.get_tick(symbol).bid
        else:
            order_type = mt5.ORDER_TYPE_BUY
            price = self.get_tick(symbol).ask

        request = {
            "action":       mt5.TRADE_ACTION_DEAL,
            "symbol":       symbol,
            "volume":       volume,
            "type":         order_type,
            "position":     position.ticket,
            "price":        price,
            "deviation":    20,
            "magic":        MAGIC_NUMBER,
            "comment":      "Close",
            "type_time":    mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        result = mt5.order_send(request)
        if result.retcode == mt5.TRADE_RETCODE_DONE:
            logger.info(f"Position closed: {symbol} ticket={position.ticket}")
            return True
        else:
            logger.error(f"Close failed: {result.comment}")
            return False

    def get_open_positions(self, symbol: str = None):
        """Get all open positions, optionally filtered by symbol."""
        return mt5.positions_get(symbol=symbol) or []

    def shutdown(self):
        mt5.shutdown()
        logger.info("MT5 disconnected.")
