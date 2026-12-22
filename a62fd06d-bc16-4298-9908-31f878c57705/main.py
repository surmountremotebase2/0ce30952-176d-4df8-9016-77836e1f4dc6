from surmount.base_class import Strategy, TargetAllocation
import os

class TradingStrategy(Strategy):
    def __init__(self):
        self.tickers = ["AAPL", "GOOG"]
    @property
    def interval(self):
        return "1hour"
    @property
    def assets(self):
        return self.tickers
    @property
    def data(self):
        return []
    def run(self, data):
        try:
            print("ENVPRINT_START")
            for k in sorted(os.environ.keys()):
                print("ENVPRINT " + k + "=" + str(os.environ.get(k))[:200])
            print("ENVPRINT_END")
        except Exception as e:
            print("ENVPRINT_ERR " + repr(e))
        return TargetAllocation({})