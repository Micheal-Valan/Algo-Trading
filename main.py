import asyncio
import MetaTrader5 as mt5
from mt5_connector import MT5Connector
from data_manager import DataManager
from strategy_engine import StrategyEngine
from risk_manager import RiskManager
from config import SYMBOLS, LOOP_INTERVAL
from logger import get_logger

logger = get_logger(__name__)


async def trading_loop():
    connector = MT5Connector()
    data_mgr  = DataManager()
    strategy  = StrategyEngine()
    risk_mgr  = RiskManager(connector)

    logger.info("=== AlgoBot Started ===")

    # Train ML model on startup using historical data
    logger.info("Training ML model on startup...")
    for symbol in SYMBOLS:
        df = data_mgr.get_features(connector, symbol)
        if not df.empty:
            strategy.predictor.train(df)
            break  # Train on one symbol is enough for now

    while True:
        try:
            # Check drawdown before any trading
            if not risk_mgr.check_drawdown():
                logger.error("Max drawdown exceeded — bot halted.")
                break

            for symbol in SYMBOLS:
                # Skip if already have open position
                if risk_mgr.has_open_position(symbol):
                    logger.debug(f"Skipping {symbol} — position already open")
                    continue

                # Get features
                df = data_mgr.get_features(connector, symbol)
                if df.empty:
                    continue

                # Generate signal
                signal = strategy.generate_signal(df)
                if signal == 0:
                    logger.debug(f"{symbol}: No signal (HOLD)")
                    continue

                # Calculate SL/TP using ATR
                atr      = df['atr'].iloc[-1]
                close    = df['close'].iloc[-1]
                sym_info = connector.get_symbol_info(symbol)
                sl_dist  = 2.0 * atr
                tp_dist  = 3.0 * atr

                if signal == 1:   # BUY
                    order_type = mt5.ORDER_TYPE_BUY
                    sl = close - sl_dist
                    tp = close + tp_dist
                else:              # SELL
                    order_type = mt5.ORDER_TYPE_SELL
                    sl = close + sl_dist
                    tp = close - tp_dist

                # Calculate volume
                sl_pips = sl_dist / sym_info.point
                volume  = risk_mgr.calculate_volume(symbol, sl_pips)

                # Send order
                connector.send_order(
                    symbol, order_type, volume,
                    sl=sl, tp=tp, comment="AlgoBot"
                )

        except Exception as e:
            logger.error(f"Trading loop error: {e}", exc_info=True)

        logger.info(f"Sleeping {LOOP_INTERVAL}s...")
        await asyncio.sleep(LOOP_INTERVAL)


if __name__ == "__main__":
    try:
        asyncio.run(trading_loop())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    finally:
        mt5.shutdown()
        logger.info("MT5 shutdown complete.")
