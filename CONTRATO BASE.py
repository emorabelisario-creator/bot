class BaseSignalEngine:
    def generate(self, price):
        pass

class BaseRiskEngine:
    def risk_decision(self, side, balance):
        pass

class BaseExecutionEngine:
    def execute(self, symbol, side, qty):
        pass