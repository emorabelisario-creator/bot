import ccxt
import pandas as pd

exchange = ccxt.binance()

velas = exchange.fetch_ohlcv(
    'BTC/USDT',
    timeframe='4h',
    limit=100
)

df = pd.DataFrame(
    velas,
    columns=['timestamp','open','high','low','close','volume']
)

# Buscar swings simples
swing_highs = []
swing_lows = []

for i in range(2, len(df)-2):

    high = df['high'][i]

    if (
        high > df['high'][i-1]
        and high > df['high'][i-2]
        and high > df['high'][i+1]
        and high > df['high'][i+2]
    ):
        swing_highs.append((i, high))

    low = df['low'][i]

    if (
        low < df['low'][i-1]
        and low < df['low'][i-2]
        and low < df['low'][i+1]
        and low < df['low'][i+2]
    ):
        swing_lows.append((i, low))

print()

print("Últimos Swing Highs:")
for s in swing_highs[-5:]:
    print(s)

print()

print("Últimos Swing Lows:")
for s in swing_lows[-5:]:
    print(s)