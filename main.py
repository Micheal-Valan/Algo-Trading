import asyncio
import time

from app import mt5_connector as CON

mt5 = CON.mt5_client()

# async def trading_loop():
    


#     while True:
#         if not risk_mgr.check_drawdown():
#             logger.error("Max drawdown hit - halting")
#             break

#         for symbol in SYMBOLS:
#             features = data_mgr.get_features(connector, symbol)
#             signal = strategy.generate_signal(features)
#             if signal != 0:
#                 atr = features['atr'].iloc[-1]
#                 sl_pips = 2 * atr / mt5.symbol_info(symbol).point
#                 volume = risk_mgr.calculate_volume(symbol, sl_pips)
#                 order_type = mt5.ORDER_TYPE_BUY if signal > 0 else mt5.ORDER_TYPE_SELL
#                 result = connector.send_order(symbol, order_type, volume,
#                                               sl=features['close'].iloc[-1] - sl_pips * mt5.symbol_info(symbol).point)
#                 logger.info(f"Order sent: {symbol} {result}")

#         await asyncio.sleep(60)  # Check every minute


# if __name__ == "__main__":
#     asyncio.run(trading_loop())
#     mt5.shutdown()
