from binance.um_futures import UMFutures

from core.execution_brain import ExecutionBrain
from core.state_manager import StateManager
from core.signal_engine import SignalEngine

from execution.execution_engine import ExecutionEngine
from risk.risk_engine import RiskEngine

import websocket
import json


# =========================
# BINANCE CLIENT
# =========================

client = UMFutures(
    key="API_KEY",
    secret="API_SECRET",
    base_url="https://testnet.binancefuture.com"
)

# =========================
# CORE SYSTEM
# =========================

brain = ExecutionBrain(
    client,
    SignalEngine(),
    ExecutionEngine(client),
    StateManager(client),
    RiskEngine()
)

# =========================
# WEBSOCKET CALLBACK
# =========================

def on_message(ws, message):

    data = json.loads(message)
    price = float(data["p"])

    brain.on_tick(price)

# =========================
# BINANCE FUTURES STREAM (CORRECTO)
# =========================

ws = websocket.WebSocketApp(
    "wss://fstream.binance.com/ws/btcusdt@trade",
    on_message=on_message
)

print("\n===== EXECUTION BRAIN STARTED =====\n")

ws.run_forever()