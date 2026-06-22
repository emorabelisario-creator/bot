import os
from binance.um_futures import UMFutures
from execution_engine import ExecutionEngine
from live_trading_core import LiveTradingCore

# =========================
# CLIENT
# =========================

client = UMFutures(
    key=os.getenv("BINANCE_KEY"),
    secret=os.getenv("BINANCE_SECRET"),
    base_url="https://testnet.binancefuture.com"
)

# =========================
# CORE SYSTEM
# =========================

engine = ExecutionEngine(client)
core = LiveTradingCore(client, engine)

# =========================
# START
# =========================

print("\n===== LIVE SYSTEM STARTED =====\n")

try:
    core.start()

except KeyboardInterrupt:
    print("\nSYSTEM STOPPED BY USER")

except Exception as e:
    print("\nSYSTEM ERROR:", e)