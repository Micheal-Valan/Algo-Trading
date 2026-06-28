import os
import MetaTrader5 as mt5
from logger import setup_logger
from app import config as CONFIG

logger = setup_logger(__name__)

def initialize(self) -> bool:
    """
    Initialize MT5 terminal and login to account.
    """

    if CONFIG.MT5_PATH:
        status = mt5.initialize(
            path = CONFIG.MT5_PATH,
            login = CONFIG.MT5_LOGIN,
            password = CONFIG.MT5_PASSWORD,
            server = CONFIG.MT5_SERVER,
            timeout = 60000
        )
    else:
        status = mt5.initialize(
            login = CONFIG.MT5_LOGIN,
            password = CONFIG.MT5_PASSWORD,
            server = CONFIG.MT5_SERVER,
            timeout = 60000
        )

    if not status:
        
        logger.info("")
        print("Error:", mt5.last_error())
        return False

    account_info = mt5.account_info()

    if account_info is None:
        print("MT5 login failed")
        print("Error:", mt5.last_error())
        mt5.shutdown()
        return False

    print("MT5 connected successfully")
    print("Account:", account_info.login)
    print("Server:", account_info.server)
    print("Balance:", account_info.balance)
    print("Equity:", account_info.equity)
    print("Currency:", account_info.currency)

    return True
