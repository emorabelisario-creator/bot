import time

from binance.um_futures import UMFutures

from core.production_system import ProductionTradingSystem
from core.signal_engine import SignalEngine

from risk.risk_engine import RiskEngine
from execution.execution_engine import ExecutionEngine
from core.state_manager import StateManager

from monitoring.live_monitor import LiveMonitor


# =========================
# CLIENT
# =========================

client = UMFutures(
    key="API_KEY",
    secret="API_SECRET",
    base_url="https://testnet.binancefuture.com"
)

# =========================
# SYSTEM INIT
# =========================

system = ProductionTradingSystem(
    signal_engine=SignalEngine(),
    risk_engine=RiskEngine(),
    execution_engine=ExecutionEngine(client),
    state_manager=StateManager(client),
    monitor=LiveMonitor()
)

print("\n===== PRODUCTION SYSTEM STARTED =====\n")

# =========================
# TEST LOOP
# =========================

price = 50000

while True:

    system.on_tick(price)

    price += 1

    time.sleep(1)