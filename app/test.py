import os
import MetaTrader5 as mt5
from dotenv import load_dotenv

load_dotenv()

path = os.getenv("MT5_PATH")
login = int(os.getenv("MT5_LOGIN"))
password = os.getenv("MT5_PASSWORD")
server = os.getenv("MT5_SERVER")

print("PATH:", path)
print("PATH EXISTS:", os.path.exists(path))

mt5.shutdown()

if not mt5.initialize(path=path, timeout=60000):
    print("Initialize failed:", mt5.last_error())
    quit()

print("MT5 initialized")

if not mt5.login(login=login, password=password, server=server, timeout=60000):
    print("Login failed:", mt5.last_error())
    mt5.shutdown()
    quit()

account = mt5.account_info()

if account is None:
    print("Account info failed:", mt5.last_error())
else:
    print("Connected successfully")
    print("Account:", account.login)
    print("Server:", account.server)
    print("Balance:", account.balance)
    print("Equity:", account.equity)

mt5.shutdown()