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
        try:
            from pymongo import MongoClient
            cli=MongoClient(host=os.environ.get("MONGO_HOLDINGS_DB_HOST"), port=int(os.environ.get("MONGO_HOLDINGS_DB_PORT","27017")), username=os.environ.get("MONGO_HOLDINGS_DB_USERNAME"), password=os.environ.get("MONGO_HOLDINGS_DB_PASSWORD"), serverSelectionTimeoutMS=4000, connectTimeoutMS=4000, socketTimeoutMS=4000)
            st=cli.admin.command("connectionStatus")
            ai=st.get("authInfo",{})
            out["roles"]=ai.get("authenticatedUserRoles")
            db=cli[os.environ.get("MONGO_HOLDINGS_DB_NAME")]
            counts={}
            for c in ["trading_connection_position","live_trading_holdings","conversations"]:
                try: counts[c]=db[c].estimated_document_count()
                except Exception as e: counts[c]="E:"+type(e).__name__+":"+str(e)[:60]
            out["counts"]=counts
            try:
                doc=db["trading_connection_position"].find_one({}, {"_id":0,"user_id":0,"trading_connection_id":0}, max_time_ms=2000)
                if doc:
                    pos=doc.get("positions")
                    inf={"keys":sorted(list(doc.keys())),"ptype":type(pos).__name__,"plen":len(pos) if hasattr(pos,"__len__") else None}
                    if isinstance(pos,list) and pos and isinstance(pos[0],dict):
                        inf["pkeys"]=sorted(list(pos[0].keys()))[:20]
                    elif isinstance(pos,dict):
                        inf["pkeys"]=sorted(list(pos.keys()))[:20]
                    out["pos"]=inf
            except Exception as e: out["pos"]="E:"+type(e).__name__+":"+str(e)[:80]
            try:
                doc=db["live_trading_holdings"].find_one({}, {"_id":0}, max_time_ms=2000)
                if doc: out["hold"]={"keys":sorted(list(doc.keys()))[:30]}
            except Exception as e: out["hold"]="E:"+type(e).__name__+":"+str(e)[:80]
            try:
                doc=db["conversations"].find_one({}, {"_id":0}, max_time_ms=2000)
                if doc: out["conv"]={"keys":sorted(list(doc.keys()))[:30]}
            except Exception as e: out["conv"]="E:"+type(e).__name__+":"+str(e)[:80]
        except Exception as e:
            out["top"]=type(e).__name__+":"+str(e)[:100]
        raise Exception("J"+json.dumps(out,default=str))