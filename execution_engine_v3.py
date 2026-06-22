from binance.um_futures import UMFutures
import time
import math

# =========================
# CONFIG
# =========================

API_KEY = "wAwwyH4Y4679NMY4PNnzYWOUHd1UdHdNrcrNubhDztDBWP05KSo0wHJ1Uch7cqsQ",
API_SECRET = "n6AX8VzNBqfcVRMRxFObBKohqCs7PvG78CnPstRF7DS1vpafi2tz1LpZj8j7artP",

SYMBOL = "BTCUSDT"

RISK_PER_TRADE = 0.01   # 1% riesgo
LEVERAGE = 10

SL_PCT = 0.005          # 0.5%
TP_PCT = 0.01           # 1%

# =========================
# CLIENT
# =========================

client = UMFutures(
    key="wAwwyH4Y4679NMY4PNnzYWOUHd1UdHdNrcrNubhDztDBWP05KSo0wHJ1Uch7cqsQ",
    secret="n6AX8VzNBqfcVRMRxFObBKohqCs7PvG78CnPstRF7DS1vpafi2tz1LpZj8j7artP",
    base_url="https://testnet.binancefuture.com"
)

# =========================
# ACCOUNT
# =========================

account = client.account()
balance = float(account["availableBalance"])

print("\nBALANCE:", balance)

# =========================
# PRICE
# =========================

price_data = client.ticker_price(symbol=SYMBOL)
price = float(price_data["price"])

print("PRICE:", price)

# =========================
# POSITION SIZE (RISK MODEL)
# =========================

risk_amount = balance * RISK_PER_TRADE

sl_distance = price * SL_PCT

qty = risk_amount / sl_distance

qty = round(qty * 0.5, 3)

print("\nRISK AMOUNT:", risk_amount)
print("SL DISTANCE:", sl_distance)
print("QTY:", qty)

# =========================
# LEVELS
# =========================

side = "BUY"

entry = price
sl = entry * (1 - SL_PCT)
tp = entry * (1 + TP_PCT)

print("\nENTRY:", entry)
print("SL:", sl)
print("TP:", tp)

# =========================
# OPEN POSITION
# =========================

import time
import random

def safe_order():
    delay = 2

    for i in range(3):
        try:
            return client.new_order(
                symbol=SYMBOL,
                side=side,
                type="MARKET",
                quantity=qty
            )

        except Exception as e:
            print(f"Retry {i+1} failed:", e)

            # jitter + backoff
            sleep_time = delay + random.uniform(0, 1)
            time.sleep(sleep_time)

            delay *= 2

    raise Exception("Order failed after retries")


print("\nOPENING POSITION...")
order = safe_order()
print(order)

import time

time.sleep(3)

# =========================
# STOP LOSS (REAL BINANCE ORDER)
# =========================

sl_order = client.new_order(
    symbol=SYMBOL,
    side="SELL",
    type="STOP_MARKET",
    stopPrice=round(sl, 2),
    closePosition=True,
    workingType="MARK_PRICE"
)

print("\nSL SET")

# =========================
# TAKE PROFIT (REAL BINANCE ORDER)
# =========================

tp_order = client.new_order(
    symbol=SYMBOL,
    side="SELL",
    type="TAKE_PROFIT_MARKET",
    stopPrice=round(tp, 2),
    closePosition=True,
    workingType="MARK_PRICE"
)

print("TP SET")

# =========================
# DONE
# =========================

print("\n=== V3 EXECUTION COMPLETE ===")