import time
import copy


class FullMicrostructureEngine:

    def __init__(self):

        # order book state (L2 reconstruction)
        self.book = {
            "bids": {},
            "asks": {}
        }

        self.last_book = None

        # trade tape
        self.trades = []

        # micro stats
        self.ofi_history = []

    # =========================
    # 1. ORDER BOOK UPDATE (L2 DIFF SIMULATION)
    # =========================

    def update_order_book(self, side, price, size):

        """
        side: 'bid' or 'ask'
        """

        book_side = self.book["bids"] if side == "bid" else self.book["asks"]

        if size == 0:

            if price in book_side:
                del book_side[price]

        else:
            book_side[price] = size

    # =========================
    # 2. SNAPSHOT COPY
    # =========================

    def snapshot(self):

        self.last_book = {
            "bids": copy.deepcopy(self.book["bids"]),
            "asks": copy.deepcopy(self.book["asks"]),
            "timestamp": time.time()
        }

    # =========================
    # 3. TRADE PRINTS (TAPE)
    # =========================

    def add_trade(self, price, size, side):

        self.trades.append({
            "price": price,
            "size": size,
            "side": side,
            "timestamp": time.time()
        })

        if len(self.trades) > 1000:
            self.trades = self.trades[-1000:]

    # =========================
    # 4. ORDER FLOW IMBALANCE (OFI)
    # =========================

    def compute_ofi(self):

        if not self.last_book:
            return 0

        bids = self.book["bids"]
        asks = self.book["asks"]

        prev_bids = self.last_book["bids"]
        prev_asks = self.last_book["asks"]

        bid_delta = 0
        ask_delta = 0

        # bid pressure
        for p, s in bids.items():
            prev = prev_bids.get(p, 0)
            bid_delta += s - prev

        # ask pressure
        for p, s in asks.items():
            prev = prev_asks.get(p, 0)
            ask_delta += s - prev

        total = abs(bid_delta) + abs(ask_delta) + 1e-9

        ofi = (bid_delta - ask_delta) / total

        self.ofi_history.append(ofi)

        return ofi

    # =========================
    # 5. TRADE FLOW ANALYSIS
    # =========================

    def trade_flow(self):

        buy_volume = sum(t["size"] for t in self.trades if t["side"] == "BUY")
        sell_volume = sum(t["size"] for t in self.trades if t["side"] == "SELL")

        total = buy_volume + sell_volume + 1e-9

        return (buy_volume - sell_volume) / total

    # =========================
    # 6. LIQUIDITY ABSORPTION DETECTION
    # =========================

    def detect_absorption(self):

        if len(self.trades) < 10:
            return False

        recent = self.trades[-10:]

        buy_trades = sum(t["size"] for t in recent if t["side"] == "BUY")
        sell_trades = sum(t["size"] for t in recent if t["side"] == "SELL")

        # si hay mucho volumen pero precio no se mueve (simulado)
        imbalance = abs(buy_trades - sell_trades)

        if imbalance < 1.0:
            return True

        return False

    # =========================
    # 7. MICROSTRUCTURE REGIME
    # =========================

    def regime(self):

        ofi = self.compute_ofi()
        flow = self.trade_flow()
        absorption = self.detect_absorption()

        score = 0

        # order book pressure
        score += ofi * 3

        # trade flow
        score += flow * 2

        # absorption weakens trend
        if absorption:
            score *= 0.5

        if score > 0.5:
            return {
                "regime": "TREND_UP",
                "score": score,
                "ofi": ofi,
                "flow": flow
            }

        elif score < -0.5:
            return {
                "regime": "TREND_DOWN",
                "score": score,
                "ofi": ofi,
                "flow": flow
            }

        else:
            return {
                "regime": "RANGE",
                "score": score,
                "ofi": ofi,
                "flow": flow
            }