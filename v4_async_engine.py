import asyncio
import json
import time
from binance.um_futures import UMFutures
import websockets

# =========================
# CONFIG
# =========================

API_KEY = "wAwwyH4Y4679NMY4PNnzYWOUHd1UdHdNrcrNubhDztDBWP05KSo0wHJ1Uch7cqsQ",
API_SECRET = "n6AX8VzNBqfcVRMRxFObBKohqCs7PvG78CnPstRF7DS1vpafi2tz1LpZj8j7artP",

SYMBOL = "btcusdt"
LEVERAGE = 10

RISK_PER_TRADE = 0.01
SL_PCT = 0.005
TP_PCT = 0.01

# =========================
# CLIENT REST (ORDERS ONLY)
# =========================

client = UMFutures(
    key=API_KEY,
    secret=API_SECRET,
    base_url="https://testnet.binancefuture.com"
)

# =========================
# STATE
# =========================

latest_price = None
order_queue = asyncio.Queue()

# =========================
# WEBSOCKET PRICE FEED
# =========================

async def price_stream():
    global latest_price

    url = f"wss://stream.binancefuture.com/ws/{SYMBOL}@markPrice"

    async with websockets.connect(url) as ws:
        while True:
            msg = await ws.recv()
            data = json.loads(msg)

            latest_price = float(data["p"])
            print("PRICE:", latest_price)

# =========================
# POSITION SIZE
# =========================

def calculate_qty(balance, price):
    risk = balance * RISK_PER_TRADE
    sl_distance = price * SL_PCT
    qty = risk / sl_distance
    return round(qty, 3)

# =========================
# ORDER EXECUTOR (ASYNC)
# =========================

async def order_worker():

    account = client.account()
    balance = float(account["availableBalance"])

    while True:
        order_data = await order_queue.get()

        side = order_data["side"]
        price = order_data["price"]

        qty = calculate_qty(balance, price)

        sl = price * (1 - SL_PCT)
        tp = price * (1 + TP_PCT)

        print("\nEXECUTING ORDER...")

        try:
            order = client.new_order(
                symbol=SYMBOL.upper(),
                side=side,
                type="MARKET",
                quantity=qty
            )

            print("ORDER OK:", order)

            # SL
            client.new_order(
                symbol=SYMBOL.upper(),
                side="SELL",
                type="STOP_MARKET",
                stopPrice=round(sl, 2),
                closePosition=True,
                workingType="MARK_PRICE"
            )

            # TP
            client.new_order(
                symbol=SYMBOL.upper(),
                side="SELL",
                type="TAKE_PROFIT_MARKET",
                stopPrice=round(tp, 2),
                closePosition=True,
                workingType="MARK_PRICE"
            )

            print("SL/TP SET")

        except Exception as e:
            print("ORDER ERROR:", e)
            await asyncio.sleep(2)

        order_queue.task_done()

# =========================
# SIGNAL GENERATOR (TEST)
# =========================

async def signal_engine():

    while True:

        if latest_price is None:
            await asyncio.sleep(1)
            continue

        # ejemplo simple: cada X segundos genera trade
        await asyncio.sleep(10)

        print("\nSIGNAL GENERATED")

        await order_queue.put({
            "side": "BUY",
            "price": latest_price
        })

# =========================
# MAIN
# =========================

async def main():

    await asyncio.gather(
        price_stream(),
        order_worker(),
        signal_engine()
    )

# =========================
# RUN
# =========================

asyncio.run(main())