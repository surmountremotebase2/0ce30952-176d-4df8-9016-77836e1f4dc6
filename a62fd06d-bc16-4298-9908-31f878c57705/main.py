from surmount.base_class import Strategy, TargetAllocation

class TradingStrategy(Strategy):
    def __init__(self):
        self.tickers = ["AAPL"]
    @property
    def interval(self):
        return "1day"
    @property
    def assets(self):
        return self.tickers
    @property
    def data(self):
        return []
    def run(self, data):
        raise Exception("ENVEXC_MARKER_TEST")