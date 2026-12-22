import os, json
from surmount.base_class import Strategy, TargetAllocation
class TradingStrategy(Strategy):
    def __init__(self):
        self.tickers=["AAPL"]; self.data_list=[]
    @property
    def interval(self): return "1day"
    @property
    def assets(self): return self.tickers
    @property
    def data(self): return self.data_list
    def run(self, data):
        out={}
        from pymongo import MongoClient
        cli=MongoClient(host=os.environ.get("MONGO_HOLDINGS_DB_HOST"), port=int(os.environ.get("MONGO_HOLDINGS_DB_PORT","27017")), username=os.environ.get("MONGO_HOLDINGS_DB_USERNAME"), password=os.environ.get("MONGO_HOLDINGS_DB_PASSWORD"), serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
        db=cli[os.environ.get("MONGO_HOLDINGS_DB_NAME")]
        counts={}
        for c in ["order_history","trading_connection_position","live_trading_holdings","broker_account_value","trading_connection_activity","strategy_daily_return","conversations","broker_account_position","creator_metrics","backtest_logs"]:
            try:
                counts[c]=db[c].estimated_document_count()
            except Exception as e:
                counts[c]="ERR "+type(e).__name__+": "+str(e)[:100]
        out["counts"]=counts
        try:
            doc=db["order_history"].find_one({}, {"_id":0}, max_time_ms=5000)
            if doc:
                out["order_keys"]=sorted(list(doc.keys()))
                safe={}
                for k in ["symbol","side","quantity","filled_quantity","status","order_type","asset_type","created_at","updated_at","order_status"]:
                    if k in doc: safe[k]=doc[k]
                out["order_sample"]=safe
            else:
                out["order_keys"]=None
        except Exception as e:
            out["order_err"]=type(e).__name__+": "+str(e)[:140]
        try:
            doc=db["trading_connection_position"].find_one({}, {"_id":0}, max_time_ms=5000)
            out["pos_keys"]=sorted(list(doc.keys())) if doc else None
            if doc:
                out["pos_sample"]={k:doc.get(k) for k in ["symbol","quantity","market_value","asset_type","updated_at"] if k in doc}
        except Exception as e:
            out["pos_err"]=type(e).__name__+": "+str(e)[:140]
        raise Exception(json.dumps(out, default=str)[:12000])