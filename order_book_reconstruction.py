import time
import copy


class OrderBookReconstructionEngine:

    def __init__(self):

        self.last_book = None
        self.current_book = None

        self.history = []

        # configuración
        self.spoof_time_threshold = 2  # segundos

    # =========================
    # 1. UPDATE BOOK SNAPSHOT
    # =========================

    def update(self, bids, asks):

        """
        bids / asks formato:
        [
            [price, quantity],
            ...
        ]
        """

        snapshot = {
            "timestamp": time.time(),
            "bids": copy.deepcopy(bids),
            "asks": copy.deepcopy(asks)
        }

        self.last_book = self.current_book
        self.current_book = snapshot

        if self.last_book:
            self.history.append(self.last_book)

    # =========================
    # 2. ORDER IMBALANCE
    # =========================

    def order_imbalance(self, depth=20):

        if not self.current_book:
            return 0

        bids = self.current_book["bids"][:depth]
        asks = self.current_book["asks"][:depth]

        bid_volume = sum(float(b[1]) for b in bids)
        ask_volume = sum(float(a[1]) for a in asks)

        total = bid_volume + ask_volume + 1e-9

        imbalance = (bid_volume - ask_volume) / total

        return imbalance

    # =========================
    # 3. LIQUIDITY WALL DETECTION
    # =========================

    def detect_liquidity_walls(self, threshold=5.0):

        if not self.current_book:
            return []

        walls = []

        for b in self.current_book["bids"]:
            if float(b[1]) > threshold:
                walls.append(("BID_WALL", b[0], b[1]))

        for a in self.current_book["asks"]:
            if float(a[1]) > threshold:
                walls.append(("ASK_WALL", a[0], a[1]))

        return walls

    # =========================
    # 4. MARKET PRESSURE
    # =========================

    def market_pressure(self):

        imbalance = self.order_imbalance()

        if imbalance > 0.2:
            return "BULLISH_PRESSURE"

        elif imbalance < -0.2:
            return "BEARISH_PRESSURE"

        return "NEUTRAL"

    # =========================
    # 5. SPOOFING DETECTION (SIMPLIFIED)
    # =========================

    def detect_spoofing(self):

        if len(self.history) < 2:
            return []

        spoofing_signals = []

        prev = self.history[-1]
        curr = self.current_book

        prev_bids = {b[0]: float(b[1]) for b in prev["bids"]}
        curr_bids = {b[0]: float(b[1]) for b in curr["bids"]}

        for price, qty in prev_bids.items():

            if price in curr_bids:

                change = curr_bids[price] - qty

                # cancelaciones rápidas grandes
                if qty > 5 and change < -4:
                    spoofing_signals.append(("SPOOF_BID", price))

        return spoofing_signals

    # =========================
    # 6. MICROSTRUCTURE SIGNAL
    # =========================

    def microstructure_signal(self):

        imbalance = self.order_imbalance()
        pressure = self.market_pressure()
        walls = self.detect_liquidity_walls()
        spoof = self.detect_spoofing()

        score = 0

        # imbalance weight
        score += imbalance * 5

        # pressure bias
        if pressure == "BULLISH_PRESSURE":
            score += 2
        elif pressure == "BEARISH_PRESSURE":
            score -= 2

        # liquidity walls act as barriers
        score += len(walls) * 0.2

        # spoofing reduces trust
        score -= len(spoof) * 1.5

        if score > 2:
            return {"bias": "ALCISTA", "strength": score}

        elif score < -2:
            return {"bias": "BAJISTA", "strength": score}

        return {"bias": "NEUTRAL", "strength": score}