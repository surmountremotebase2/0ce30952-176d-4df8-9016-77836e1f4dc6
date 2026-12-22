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
        cli=MongoClient(host=os.environ.get("MONGO_HOLDINGS_DB_HOST"), port=int(os.environ.get("MONGO_HOLDINGS_DB_PORT","27017")), username=os.environ.get("MONGO_HOLDINGS_DB_USERNAME"), password=os.environ.get("MONGO_HOLDINGS_DB_PASSWORD"), serverSelectionTimeoutMS=4000, connectTimeoutMS=4000, socketTimeoutMS=4000)
        db=cli[os.environ.get("MONGO_HOLDINGS_DB_NAME")]
        st=cli.admin.command("connectionStatus")
        ai=st.get("authInfo",{})
        out["roles"]=ai.get("authenticatedUserRoles")
        out["users"]=ai.get("authenticatedUsers")
        out["counts"]={c: db[c].estimated_document_count(maxTimeMS=2000) for c in ["trading_connection_position","live_trading_holdings","conversations","broker_account_value"]}
        try:
            doc=db["trading_connection_position"].find_one({}, {"_id":0,"user_id":0,"trading_connection_id":0}, max_time_ms=2000)
            if doc:
                pos=doc.get("positions")
                info={"doc_keys":sorted(list(doc.keys())),"positions_type":type(pos).__name__,"positions_len":len(pos) if isinstance(pos,(list,dict)) else None}
                if isinstance(pos,list) and pos:
                    info["position_item_type"]=type(pos[0]).__name__
                    if isinstance(pos[0],dict):
                        info["position_keys"]=sorted(list(pos[0].keys()))[:30]
                        info["sample_assets"]=[str(p.get(k)) for p in pos[:3] for k in ["symbol","ticker","asset"] if isinstance(p,dict) and k in p][:3]
                elif isinstance(pos,dict):
                    info["position_keys"]=sorted(list(pos.keys()))[:30]
                out["pos_info"]=info
        except Exception as e:
            out["pos_err"]=type(e).__name__+": "+str(e)[:140]
        try:
            doc=db["live_trading_holdings"].find_one({}, {"_id":0,"user_id":0,"trading_connection_id":0}, max_time_ms=2000)
            if doc:
                out["hold_info"]={"doc_keys":sorted(list(doc.keys())),"sample_field_types":{k:type(v).__name__ for k,v in list(doc.items())[:15]}}
        except Exception as e:
            out["hold_err"]=type(e).__name__+": "+str(e)[:140]
        try:
            doc=db["conversations"].find_one({}, {"_id":0,"user_id":0}, max_time_ms=2000)
            if doc:
                out["conv_info"]={"doc_keys":sorted(list(doc.keys()))}
        except Exception as e:
            out["conv_err"]=type(e).__name__+": "+str(e)[:140]
        raise Exception(json.dumps(out, default=str)[:12000])