from binance.um_futures import UMFutures

API_KEY = "TU_API_KEY"
API_SECRET = "TU_SECRET"

client = UMFutures(
    key=API_KEY,
    secret=API_SECRET,
    base_url="https://testnet.binancefuture.com"
)

positions = client.get_position_risk()

print("\n=== OPEN POSITIONS ===")

found = False

for p in positions:

    qty = float(p["positionAmt"])

    if qty != 0:

        found = True

        print(
            p["symbol"],
            qty,
            p["entryPrice"],
            p["unRealizedProfit"]
        )

if not found:
    print("NO OPEN POSITIONS")