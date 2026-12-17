"""AWS Lambda entry point: S3 upload of incoming/<batch>/recommendations.csv -> validate -> load into RDS.

Expects, in the same S3 prefix, sessions.csv and recommendations.csv. Writes a JSON status
object to processed/<batch>.json. DB credentials come from AWS Secrets Manager (DB_SECRET_ARN).
This function loads manually collected, double-coded CSVs; it does not collect from YouTube.
"""
from __future__ import annotations
import json
import os
import urllib.parse

from .loader import parse_csv_bytes, load_batch


def _connect():
    import boto3
    import pg8000.native  # noqa: F401  (pure-python driver, bundled by scripts/build_lambda.sh)
    import pg8000.dbapi
    secret = json.loads(boto3.client("secretsmanager").get_secret_value(SecretId=os.environ["DB_SECRET_ARN"])["SecretString"])
    return pg8000.dbapi.connect(user=secret["username"], password=secret["password"], host=os.environ["DB_HOST"],
                                port=int(os.environ.get("DB_PORT", "5432")), database=os.environ["DB_NAME"])


def handler(event, context=None, connect=_connect, s3=None):
    import boto3
    s3 = s3 or boto3.client("s3")
    results = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        if not key.endswith("recommendations.csv"):
            continue
        prefix = key[: -len("recommendations.csv")]
        sessions = parse_csv_bytes(s3.get_object(Bucket=bucket, Key=prefix + "sessions.csv")["Body"].read())
        recs = parse_csv_bytes(s3.get_object(Bucket=bucket, Key=key)["Body"].read())
        conn = connect()
        try:
            outcome = load_batch(conn, sessions, recs, placeholder="%s")
        finally:
            conn.close()
        batch = prefix.strip("/").split("/")[-1] or "batch"
        s3.put_object(Bucket=bucket, Key=f"processed/{batch}.json", Body=json.dumps(outcome).encode())
        results.append({"batch": batch, **{k: v for k, v in outcome.items() if k != "errors"}})
    return {"results": results}
