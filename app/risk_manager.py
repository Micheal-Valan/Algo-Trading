class RiskManager:
    def __init__(self):
        self.account = mt5.account_info()

    def calculate_volume(self, symbol, sl_pips, risk_pct=0.01):
        balance = self.account.balance
        risk_amount = balance * risk_pct
        pip_value = mt5.symbol_info(symbol).trade_tick_value
        return round(risk_amount / (sl_pips * pip_value), 2)

    def check_drawdown(self):
        equity = self.account.equity
        return (self.account.balance - equity) / self.account.balance < 0.05
