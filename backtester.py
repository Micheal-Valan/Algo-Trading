import pandas as pd
import numpy as np
from data_manager import DataManager
from strategy_engine import StrategyEngine
from logger import get_logger

logger = get_logger(__name__)


class Backtester:
    def __init__(self, initial_balance: float = 10000.0,
                 risk_pct: float = 0.01, sl_atr_mult: float = 2.0,
                 tp_atr_mult: float = 3.0):
        self.initial_balance = initial_balance
        self.risk_pct        = risk_pct
        self.sl_atr_mult     = sl_atr_mult
        self.tp_atr_mult     = tp_atr_mult
        self.data_mgr        = DataManager()
        self.strategy        = StrategyEngine()

    def run(self, df: pd.DataFrame) -> dict:
        """
        Run backtest on preloaded DataFrame with features already added.
        Returns summary stats dict.
        """
        balance   = self.initial_balance
        trades    = []
        equity_curve = [balance]

        for i in range(50, len(df)):
            window = df.iloc[:i]
            signal = self.strategy.generate_signal(window)
            if signal == 0:
                continue

            row     = df.iloc[i]
            atr     = row['atr']
            price   = row['close']
            sl_dist = self.sl_atr_mult * atr
            tp_dist = self.tp_atr_mult * atr

            if signal == 1:   # BUY
                sl = price - sl_dist
                tp = price + tp_dist
            else:              # SELL
                sl = price + sl_dist
                tp = price - tp_dist

            # Simulate trade outcome using next candles
            outcome = self._simulate_trade(df, i, signal, sl, tp)
            risk_amount = balance * self.risk_pct
            pnl = risk_amount * outcome  # simplified: win=+R, loss=-R

            balance += pnl
            equity_curve.append(balance)
            trades.append({
                'index':   i,
                'signal':  signal,
                'price':   price,
                'sl':      sl,
                'tp':      tp,
                'outcome': outcome,
                'pnl':     pnl,
                'balance': balance
            })

        return self._summary(trades, equity_curve)

    def _simulate_trade(self, df, entry_idx, signal, sl, tp,
                        max_bars: int = 50) -> float:
        """
        Check if SL or TP is hit within max_bars.
        Returns +1 for win, -1 for loss, 0 for timeout.
        """
        for j in range(entry_idx + 1, min(entry_idx + max_bars, len(df))):
            high  = df.iloc[j]['high']
            low   = df.iloc[j]['low']
            if signal == 1:
                if low  <= sl: return -1.0
                if high >= tp: return  1.0
            else:
                if high >= sl: return -1.0
                if low  <= tp: return  1.0
        return 0.0  # timed out

    def _summary(self, trades: list, equity_curve: list) -> dict:
        if not trades:
            return {"error": "No trades executed"}

        df_trades = pd.DataFrame(trades)
        wins      = df_trades[df_trades['outcome'] == 1.0]
        losses    = df_trades[df_trades['outcome'] == -1.0]
        win_rate  = len(wins) / len(df_trades) * 100

        equity    = pd.Series(equity_curve)
        drawdown  = (equity.cummax() - equity) / equity.cummax()
        max_dd    = drawdown.max() * 100

        total_return = (equity_curve[-1] - self.initial_balance) / self.initial_balance * 100

        summary = {
            "total_trades":   len(df_trades),
            "wins":           len(wins),
            "losses":         len(losses),
            "win_rate":       f"{win_rate:.1f}%",
            "total_return":   f"{total_return:.2f}%",
            "max_drawdown":   f"{max_dd:.2f}%",
            "final_balance":  f"{equity_curve[-1]:.2f}",
        }

        logger.info("=== Backtest Results ===")
        for k, v in summary.items():
            logger.info(f"  {k}: {v}")

        return summary
