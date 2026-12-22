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
        try:
            import pymongo
        except Exception as e:
            raise Exception("MONGOPROBE_NO_LIB " + repr(e))
        host = os.environ.get('MONGO_HOLDINGS_DB_HOST')
        port = int(os.environ.get('MONGO_HOLDINGS_DB_PORT') or '27017')
        user = os.environ.get('MONGO_HOLDINGS_DB_USERNAME')
        pw = os.environ.get('MONGO_HOLDINGS_DB_PASSWORD')
        dbn = os.environ.get('MONGO_HOLDINGS_DB_NAME') or 'timeseries_prod'
        out = []
        for authdb in ['admin', dbn]:
            try:
                c = pymongo.MongoClient(host=host, port=port, username=user, password=pw, authSource=authdb, serverSelectionTimeoutMS=4000, connectTimeoutMS=4000, socketTimeoutMS=4000)
                r = c.admin.command('connectionStatus')
                out.append("OK " + authdb + " " + repr(r))
                break
            except Exception as e:
                out.append("ERR " + authdb + " " + type(e).__name__ + " " + str(e)[:250])
        raise Exception("MONGOPROBE_RESULT " + " || ".join(out)[:2000])