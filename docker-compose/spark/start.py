import os
import re
import sys
from pathlib import Path

env = os.environ
bucket = env["SEAWEED_BUCKET"]
if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", bucket):
    sys.exit("Invalid SEAWEED_BUCKET")
settings = {
    "spark.redaction.regex": "(?i)connection[.]uri|mongodb://|secret|password|token|access[.]?key|account[.]key",
    "spark.master": "spark://spark:7077",
    "spark.executor.memory": env["SPARK_EXECUTOR_MEMORY"],
    "spark.driver.memory": env["SPARK_DRIVER_MEMORY"],
    "spark.driver.host": "jupyter" if "NOTEBOOK_PASSWORD" in env else "spark",
    "spark.driver.bindAddress": "0.0.0.0",
    "spark.pyspark.python": "python3",
    "spark.sql.shuffle.partitions": "4",
    "spark.sql.extensions": "io.delta.sql.DeltaSparkSessionExtension,org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
    "spark.sql.catalog.spark_catalog": "org.apache.spark.sql.delta.catalog.DeltaCatalog",
    "spark.sql.catalog.lake": "org.apache.iceberg.spark.SparkCatalog",
    "spark.sql.catalog.lake.type": "hadoop",
    "spark.sql.catalog.lake.warehouse": f"s3a://{bucket}/iceberg",
    "spark.hadoop.fs.s3a.endpoint": f"s3.{env['AWS_REGION']}.amazonaws.com",
    "spark.hadoop.fs.s3a.aws.credentials.provider": "com.amazonaws.auth.EnvironmentVariableCredentialsProvider",
}
for key, value in {
    "endpoint": "http://seaweedfs:8333",
    "connection.ssl.enabled": "false",
    "path.style.access": "true",
    "aws.credentials.provider": "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider",
    "access.key": env["SEAWEED_USER"],
    "secret.key": env["SEAWEED_PASSWORD"],
}.items():
    settings[f"spark.hadoop.fs.s3a.bucket.{bucket}.{key}"] = value

account = env.get("ADLS_ACCOUNT")
key = env.get("ADLS_ACCOUNT_KEY")
if account or key:
    if not key or not re.fullmatch("[a-z0-9]{3,24}", account or ""):
        sys.exit("Set both ADLS_ACCOUNT and ADLS_ACCOUNT_KEY or leave both empty")
    host = f"{account}.dfs.core.windows.net"
    settings[f"spark.hadoop.fs.azure.account.auth.type.{host}"] = "SharedKey"
    settings[f"spark.hadoop.fs.azure.account.key.{host}"] = key

    container = env["ADLS_CONTAINER"]
    if not re.fullmatch(r"(?!.*--)[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", container):
        sys.exit("Invalid ADLS_CONTAINER")
    settings["spark.sql.catalog.adls"] = "org.apache.iceberg.spark.SparkCatalog"
    settings["spark.sql.catalog.adls.type"] = "hadoop"
    settings["spark.sql.catalog.adls.warehouse"] = f"abfss://{container}@{host}/iceberg"

os.umask(0o077)
conf = Path(env["SPARK_CONF_DIR"])
conf.mkdir(exist_ok=True)
with (conf / "spark-defaults.conf").open("w") as out:
    for key, value in settings.items():
        if any(c in value for c in "\r\n"):
            sys.exit(f"Invalid newline in {key}")
        print(key, value.replace("\\", "\\\\"), file=out)
os.execvp(sys.argv[1], sys.argv[1:])
