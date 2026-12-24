# Optional Spark and Jupyter services

Run these commands from the docker-compose directory with the same .env as the [base services](README.md). Build the shared image before the first start. The master, workers and Jupyter all use this image.

```bash
docker compose --profile spark build spark
docker compose --profile spark up -d
```

After saving notebooks and stopping all kernels, remove only the optional containers with `docker compose --profile spark rm -sf jupyter spark-worker-1 spark-worker-2 spark`. This keeps the named volume and host files.

## Spark labs

The [lab notebooks](../SparkLabs/) live outside the Docker build directory. Open them in VS Code using the Docker Jupyter kernel described below. For browser use, upload a copy through Jupyter. Run one lab at a time. Editing a notebook needs no image rebuild.

## Jupyter Notebook and the Spark cluster

### D28 and D30 in the browser or VS Code

Open [Day 16 RDD](../chubb/day16-Spark-RDD/) or [Day 16 DataFrames](../chubb/day16-Spark-DF/) in VS Code using the Docker kernel. Browser Jupyter shows `./notebooks`. Upload a copy for browser use. D300 and D301 are reading material.

1. In VS Code, install the Microsoft Jupyter extension and open a local course notebook.
2. Choose **Select Kernel → Select Another Kernel → Existing Jupyter Server**. Enter `http://127.0.0.1:8888/` using your configured NOTEBOOK_PORT. Enter NOTEBOOK_PASSWORD when prompted and choose the server's Python 3 kernel.
3. Run D280 first. Confirm the master is `spark://spark:7077` and the squared even numbers sum to 220. Check the application at http://localhost:4041 before the last cell. The driver runs inside Jupyter. No Windows PySpark installation or exposed port 7077 is needed.
4. Run the stop cell before opening another Spark session. If a cell fails, shut down its kernel to free the workers. After a container restart, reconnect and start from the first cell.

### Course inputs

Jupyter, the Spark master and both workers use the same `dataeng-spark:3.5.9` image and share `../chubb/dataset` at `/dataset`. Keep it writable by container user 185. These local training files are ignored by Git. Prepare them once on each machine. The Docker sessions use shared files and an in-memory SQL catalog. HDFS and an external Hive metastore are separate course environments.

| Notebook | Files under dataset |
| --- | --- |
| D281 | Generates its own input |
| D282 | Save [Elastic's Apache log](https://raw.githubusercontent.com/elastic/examples/refs/heads/master/Common%20Data%20Formats/apache_logs/apache_logs) as `apache_logs` without an extension |
| D283 | Place Iranian access log samples or parts in `weblogs/*.log`. Use a small sample first. The starter parser leaves the analysis questions for practice |
| D304, D306, D307 | Extract [MovieLens latest small](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip) and put the CSV files at `movielens/movies.csv` and `movielens/ratings.csv` |

RDD outputs and SQL warehouses use separate run directories. D304 overwrites its two exercise outputs under `movielens/output`. D307 writes a new `d307_app_...` table in MYSQL_DATABASE on the Compose MySQL service and checks the row count. Remove old exercise outputs and tables when no longer needed.

### Cluster demo

From this directory, run `docker compose --profile spark up -d --build` in PowerShell, CMD or Ubuntu. This starts SeaweedFS, the master, two workers and the notebook server. All four Spark services use the same dataeng-spark:3.5.9 image. Run `docker compose --profile spark ps` to see their status.

Open [ClusterDemo](http://localhost:8888/notebooks/ClusterDemo.ipynb) and enter **team1234**. Jupyter asks only for a password. Change NOTEBOOK_PASSWORD in .env for a private setup. Keep the server on localhost. A notebook can run arbitrary code and access configured storage credentials.

The host folder `./notebooks` maps to `/notebooks` in Jupyter. Save work there to keep it across container rebuilds. Select the Python 3 kernel. Run the demo cells in order to see how the eight partitions are distributed. The storage cell creates the demo namespace in the local lake catalog. Stop Spark in the last cell to release both cores for the next application.

| Service | Default URL |
| --- | --- |
| Notebook directory | http://localhost:8888/tree |
| Spark master | http://localhost:8080 |
| Worker 1 | http://localhost:8081 |
| Worker 2 | http://localhost:8082 |
| Active notebook application | http://localhost:4041 |
| Active CLI application | http://localhost:4040 |

Use the worker URLs above if the master links point to internal Docker addresses. Spark connects internally to spark://spark:7077. For a new notebook, start with

```python
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("Class exercise").getOrCreate()
spark.range(10).show()
```

### Memory and CPU settings

Edit these values in .env and run `docker compose --profile spark up -d jupyter` after saving your notebooks and stopping active jobs.

```dotenv
SPARK_WORKER_MEMORY=768m
SPARK_WORKER_CORES=1
SPARK_EXECUTOR_MEMORY=512m
SPARK_DRIVER_MEMORY=768m
SPARK_DAEMON_MEMORY=256m
```

Each worker advertises the configured memory and cores. Keep executor memory within the worker allocation. The daemon heap is separate. Docker also needs memory for Python, JVM overhead and storage services. These settings do not cap total container memory. The defaults support one active Spark application at a time.

## Spark 3.5.9 and SeaweedFS

Run these PowerShell commands from docker-compose. If .env is missing, copy dot.env to .env first. Keep real cloud credentials out of dot.env and source control. Docker users with inspection access can read container environment variables.

```powershell
docker compose --profile spark up -d --build
docker compose --profile spark exec spark pyspark
```

The spark service runs the standalone master and hosts CLI drivers. Both workers run executors. Visit http://localhost:4040 during a job or shell session. Exit the shell before running [smoke.ipynb](../SparkLabs/smoke.ipynb). This notebook writes, reads and removes temporary Delta 3.3.2 and Iceberg 1.10.0 tables on SeaweedFS. Allow a few seconds for the bucket to initialize on first startup.

Open http://localhost:23646 for SeaweedFS administration. The default login is team / team1234. Use the same pair as the access key and secret for path-style S3 clients at http://localhost:8333. These defaults are for local practice. Change SEAWEED_USER and SEAWEED_PASSWORD together for both services. The lakehouse bucket is reserved for local storage. Change SEAWEED_BUCKET if an AWS bucket has that name.

```python
spark.range(10).write.format("delta").mode("overwrite").save("s3a://lakehouse/delta/demo")
spark.sql("CREATE TABLE IF NOT EXISTS lake.default.demo USING iceberg AS SELECT 1 AS id")
spark.table("lake.default.demo").show()
```

The lake catalog uses a Hadoop warehouse on SeaweedFS. Use a single writer for these exercises because object store renames are not atomic.

### Optional cloud access

Set variables in the same PowerShell window before starting Spark. Replace placeholders with your credentials. For AWS use the bucket region and include AWS_SESSION_TOKEN only for temporary credentials.

```powershell
$env:AWS_REGION = 'ap-south-1'
$env:AWS_ACCESS_KEY_ID = '<access key ID>'
$env:AWS_SECRET_ACCESS_KEY = '<secret key>'
# $env:AWS_SESSION_TOKEN = '<session token>'
```

For ADLS Gen2, add these two values to the local `.env` file on Windows or Ubuntu. Leave both empty to skip Azure. Changing credentials requires recreating Spark without rebuilding the image.

```dotenv
ADLS_ACCOUNT=mystorageaccount
ADLS_ACCOUNT_KEY=<storage account key>
```

Apply changes after finishing any active jobs.

```powershell
docker compose --profile spark up -d jupyter
docker compose --profile spark exec spark pyspark
```

Use existing paths for each configured provider.

```python
spark.read.parquet("s3a://your-aws-bucket/data/").show(5)
spark.read.parquet("abfss://container@mystorageaccount.dfs.core.windows.net/data/").show(5)
```

### ADLS Gen2 lab

Set ADLS_ACCOUNT and ADLS_ACCOUNT_KEY in .env. The optional ADLS_CONTAINER defaults to spark-lab. Use a training account with hierarchical namespace enabled. Run these commands from the docker-compose directory in PowerShell, CMD or Ubuntu.

```sh
docker compose --profile spark up -d --build
```

Run [adls.ipynb](../SparkLabs/adls.ipynb). The notebook creates the container if missing, writes three orders to CSV, JSON and Parquet under samples/orders_<id>, then loads Parquet into an Iceberg table under iceberg/demo. Each run checks the values and leaves a new sample and table in Azure. Normal Spark startup does not create containers. After changing only .env, run `docker compose --profile spark up -d jupyter` to apply the changes.

Open `docker compose --profile spark exec spark pyspark` and use the table name printed by the job.

```python
spark.sql("SHOW TABLES IN adls.demo").show(truncate=False)
# Replace the example suffix with your run ID.
name = "orders_0123456789"
spark.table(f"adls.demo.{name}").show()
root = spark.conf.get("spark.sql.catalog.adls.warehouse").rsplit("/", 1)[0]
folder = f"{root}/samples/{name}"
spark.read.csv(f"{folder}/csv", header=True, inferSchema=True).show()
spark.read.json(f"{folder}/json").show()
spark.read.parquet(f"{folder}/parquet").show()
```

Use adls for Azure Iceberg tables and lake for SeaweedFS. Keep the storage key private. Anyone with access to the Spark container can retrieve it.


### Intel and AMD Linux VMs

For one student running the cluster demo, start with 4 vCPUs and 8 GiB of VM RAM. This is a sizing recommendation. The measurements below were taken on ARM64, with 8 Docker CPUs and 7.54 GiB available to Docker. MySQL and MongoDB were stopped.

| Container | Idle MiB | Open PySpark session MiB |
| --- | ---: | ---: |
| Master | 316 | 322 |
| Worker 1 | 246 | 591 |
| Worker 2 | 242 | 723 |
| Jupyter and driver | 158 | 855 |
| SeaweedFS | 210 | 210 |
| Total | 1,172 | 2,701 |

The session distributed eight partitions across both workers and read a small Azure Iceberg table. These are sampled values, not peak memory limits. Allow extra room for the guest OS, Docker, larger datasets, concurrent kernels and any databases.

Both apache/spark:3.5.9 and chrislusf/seaweedfs:4.44 publish linux/amd64 and linux/arm64 images. Copy the project files to the VM, configure a private .env and build there. The locally built ARM64 Spark image is architecture-specific. Run these commands from the docker-compose directory on the VM.

```sh
docker compose --profile spark build spark
docker compose --profile spark up -d jupyter
docker image inspect dataeng-spark:3.5.9 --format '{{.Os}}/{{.Architecture}}'
docker compose --profile spark stats
```

Expect linux/amd64 on Intel or AMD. Run ClusterDemo while watching stats. The web ports bind to the VM loopback address. Use a browser inside the VM or forward the ports over SSH, for example `ssh -L 8888:127.0.0.1:8888 -L 8080:127.0.0.1:8080 user@vm` from the host.

### Spark database checks

Start the databases and cluster, then run the checks one at a time with other Spark sessions stopped.

```sh
docker compose --profile spark up -d --build mysql mongodb jupyter
```

Run [mysql_jdbc.ipynb](../SparkLabs/mysql_jdbc.ipynb) and [mongodb.ipynb](../SparkLabs/mongodb.ipynb). Each check creates a uniquely named table or collection, writes four rows through Spark, compares the values read back and drops the test object. MySQL uses Connector/J 8.4.0 and the application account. MongoDB uses Spark Connector 10.5.0 and Java driver 5.1.2 with the Compose admin account. Keep these training credentials private. The MongoDB check also loads the SQL Server driver offline.

#### Optional Azure SQL connection

The image includes Microsoft JDBC Driver 12.10.1 for Java 11. For SQL authentication, set SQLSERVER_JDBC_URL, SQLSERVER_USER and SQLSERVER_PASSWORD in the private .env file. Keep credentials separate from the URL. For example, replace the server and database in this template.

```dotenv
SQLSERVER_JDBC_URL=jdbc:sqlserver://yourserver.database.windows.net:1433;databaseName=yourdb;encrypt=true;trustServerCertificate=false
```

After saving notebooks, apply the settings with `docker compose --profile spark up -d jupyter`. The following optional notebook cell checks connectivity without changing the database.

```python
import os
spark.read.jdbc(
    os.environ["SQLSERVER_JDBC_URL"],
    "(SELECT 1 AS connected) AS connection_check",
    properties={
        "driver": "com.microsoft.sqlserver.jdbc.SQLServerDriver",
        "user": os.environ["SQLSERVER_USER"],
        "password": os.environ["SQLSERVER_PASSWORD"],
    },
).show()
```
