import time
from core.production_system import ProductionTradingSystem

from signal_engine import SignalEngine
from risk_engine import RiskEngine
from execution_engine import ExecutionEngine
from state_manager import StateManager
from monitoring.live_monitor import LiveMonitor


class FakeClient:
    def new_order(self, **kwargs):
        print("[FAKE ORDER]", kwargs)
        return {"status": "filled", "mock": True}


client = FakeClient()

system = ProductionTradingSystem(
    signal_engine=SignalEngine(),
    risk_engine=RiskEngine(),
    execution_engine=ExecutionEngine(client),
    state_manager=StateManager(client),
    monitor=LiveMonitor()
)

print("\n=== DRY RUN STARTED ===\n")

price = 50000

for i in range(50):

    system.on_tick(price)

    price += 1

    time.sleep(0.1)