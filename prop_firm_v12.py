import ccxt
import pandas as pd

print("\n================================")
print("ENTRY PRO V12 - PROP FIRM SIMULATOR")
print("================================\n")

# =========================
# 1. PROP FIRM RULES
# =========================

INITIAL_BALANCE = 10000

MAX_DAILY_LOSS = 500      # -5%
MAX_TOTAL_DRAWDOWN = 1000 # -10%
TARGET_PROFIT = 1000      # +10%

risk_per_trade = 0.01

balance = INITIAL_BALANCE
peak_balance = INITIAL_BALANCE

daily_loss = 0
trades = 0
wins = 0
losses = 0

# =========================
# 2. MARKET DATA (REAL)
# =========================

exchange = ccxt.binance()
symbol = "BTC/USDT"
timeframe = "15m"

data = exchange.fetch_ohlcv(symbol, timeframe, limit=300)

df = pd.DataFrame(data, columns=["time","open","high","low","close","volume"])

# =========================
# 3. SIMPLE STRATEGY (V11 BASE)
# =========================

df["ema_fast"] = df["close"].ewm(span=20).mean()
df["ema_slow"] = df["close"].ewm(span=50).mean()

df["trend"] = df["ema_fast"] > df["ema_slow"]

# =========================
# 4. SIMULATION LOOP
# =========================

for i in range(50, len(df)):

    row = df.iloc[i]

    # =========================
    # PROP FIRM RULE CHECK
    # =========================

    if daily_loss <= -MAX_DAILY_LOSS:
        print("FAILED: DAILY LOSS LIMIT HIT")
        break

    if balance <= INITIAL_BALANCE - MAX_TOTAL_DRAWDOWN:
        print("FAILED: MAX DRAWDOWN HIT")
        break

    if balance >= INITIAL_BALANCE + TARGET_PROFIT:
        print("PASSED: TARGET ACHIEVED")
        break

    # =========================
    # ENTRY LOGIC
    # =========================

    entry = None

    if row["ema_fast"] > row["ema_slow"]:
        entry = "BUY"
    elif row["ema_fast"] < row["ema_slow"]:
        entry = "SELL"

    if entry is None:
        continue

    trades += 1

    entry_price = row["close"]

    sl = entry_price * (0.997 if entry == "BUY" else 1.003)
    tp = entry_price * (1.006 if entry == "BUY" else 0.994)

    # risk money
    risk_amount = balance * risk_per_trade

    # simulate next candles
    future = df.iloc[i+1:i+6]

    win = False

    for _, f in future.iterrows():

        if entry == "BUY":
            if f["high"] >= tp:
                win = True
                break
            if f["low"] <= sl:
                break

        if entry == "SELL":
            if f["low"] <= tp:
                win = True
                break
            if f["high"] <= sl:
                break

    # =========================
    # UPDATE BALANCE
    # =========================

    if win:
        balance += risk_amount
        wins += 1
    else:
        balance -= risk_amount
        losses += 1
        daily_loss += risk_amount

    peak_balance = max(peak_balance, balance)

# =========================
# 5. RESULTS
# =========================

print("\n================================")
print("RESULTS")
print("================================")

print("Trades:", trades)
print("Wins:", wins)
print("Losses:", losses)

if trades > 0:
    print("Winrate:", round(wins/trades * 100, 2), "%")

print("Final Balance:", round(balance, 2))
print("Drawdown:", round(INITIAL_BALANCE - balance, 2))

# =========================
# 6. EVALUATION
# =========================

if balance >= INITIAL_BALANCE + TARGET_PROFIT:
    print("\nRESULT: PASSED PROP FIRM CHALLENGE ✅")

elif balance <= INITIAL_BALANCE - MAX_TOTAL_DRAWDOWN:
    print("\nRESULT: FAILED PROP FIRM ❌")

else:
    print("\nRESULT: STILL IN EVALUATION ⚖️")