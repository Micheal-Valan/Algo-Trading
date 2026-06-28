import MetaTrader5 as mt5
import logging
from app import config as CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def mt5_client() -> bool:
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

    account = mt5.account_info()
    logger.info("Account Login : %s, \n Account Server : %s, \n  Account Balance : %s, \n Account Equity : %s,",
                account.login, account.server, account.balance, account.equity
                )
    if not status or account is None:
        logger.info("MT5 login failed : %s", mt5.last_error())
        return False

    print("")
    logger.info("MT5 connected successfully")
    return True
