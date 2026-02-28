import MetaTrader5 as mt5
from logger import get_logger
from config import RISK_PER_TRADE, MAX_DRAWDOWN

logger = get_logger(__name__)

MIN_VOLUME = 0.01
MAX_VOLUME = 10.0


class RiskManager:
    def __init__(self, connector):
        self.connector = connector

    def _account(self):
        return self.connector.get_account_info()

    def calculate_volume(self, symbol: str, sl_pips: float,
                         risk_pct: float = RISK_PER_TRADE) -> float:
        """
        Calculate lot size based on account balance and stop-loss in pips.
        """
        account  = self._account()
        if account is None:
            return MIN_VOLUME

        balance      = account.balance
        risk_amount  = balance * risk_pct
        sym_info     = self.connector.get_symbol_info(symbol)

        if sym_info is None or sl_pips <= 0:
            return MIN_VOLUME

        pip_value = sym_info.trade_tick_value  # value per pip per lot
        volume    = risk_amount / (sl_pips * pip_value)
        volume    = round(max(MIN_VOLUME, min(volume, MAX_VOLUME)), 2)

        logger.debug(
            f"Volume calc [{symbol}]: balance={balance:.2f} "
            f"risk={risk_amount:.2f} sl_pips={sl_pips:.1f} vol={volume}"
        )
        return volume

    def check_drawdown(self) -> bool:
        """
        Returns True if trading is allowed (drawdown within limit).
        Returns False if max drawdown exceeded.
        """
        account = self._account()
        if account is None:
            return False

        balance = account.balance
        equity  = account.equity

        if balance == 0:
            return True

        drawdown = (balance - equity) / balance
        if drawdown >= MAX_DRAWDOWN:
            logger.warning(
                f"Max drawdown reached: {drawdown:.2%} >= {MAX_DRAWDOWN:.2%}. "
                f"Balance={balance:.2f} Equity={equity:.2f}"
            )
            return False

        return True

    def has_open_position(self, symbol: str) -> bool:
        """Check if bot already has an open trade for this symbol."""
        positions = self.connector.get_open_positions(symbol)
        return len(positions) > 0
