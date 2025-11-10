# dagster-dbt/definitions.py
import os
import csv
from pathlib import Path

import boto3
import psycopg2
from dagster import Definitions, job, op, OpExecutionContext, Nothing, In
from dagster_dbt import DbtCliResource
from datetime import datetime

# ---------- ENV ----------
# S3 credentials
S3_ENDPOINT = os.getenv("MINIO_HOST", "http://minio:9000")
S3_BUCKET = os.getenv("MINIO_DEFAULT_BUCKETS", "lendingclub")
S3_ACCESS_KEY = os.getenv("MINIO_ROOT_USER", "minioadmin")
S3_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")
S3_REGION = os.getenv("MINIO_REGION", "us-east-1")
S3_USE_SSL = os.getenv("MINIO_USE_SSL", "false").lower() == "true"

# database credentials
PG_HOST = os.getenv("POSTGRES_HOST", "postgresql")
PG_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
PG_DB = os.getenv("POSTGRES_DB", "lendingclub_db")
PG_USER = os.getenv("POSTGRES_USER", "lendingclub_user")
PG_PASSWORD = os.getenv("POSTGRES_PASSWORD", "lendingclub_password")

# project directories
PROJECT_DIR = Path(__file__).parent.resolve()
DBT_PROJECT_DIR = Path(os.getenv("DBT_PROJECT_DIR", PROJECT_DIR / "dbt"))
DBT_PROFILES_DIR = Path(os.getenv("DBT_PROFILES_DIR", DBT_PROJECT_DIR))
DBT_SEEDS_DIR = DBT_PROJECT_DIR / "seeds"

# raw data file names
RAW_KEYS = ["accounts.csv", "customers.csv"]

# report file name by using the current date and time
REPORT_KEY = f"reports/account_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"


def _s3():
    """
    Connect to the S3 bucket
    """
    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
        region_name=S3_REGION,
        use_ssl=S3_USE_SSL,
    )


def _pg():
    """
    Connect to the PostgreSQL database
    """
    return psycopg2.connect(
        host=PG_HOST, port=PG_PORT, dbname=PG_DB, user=PG_USER, password=PG_PASSWORD
    )


@op
def s3_download(context: OpExecutionContext) -> Nothing:
    """
    Download the raw data from S3
    """
    context.log.info("Downloading raw data from S3...")
    
    # define the S3 client
    s3 = _s3()

    # create the seeds directory if it doesn't exist
    DBT_SEEDS_DIR.mkdir(parents=True, exist_ok=True)

    # download the raw data from S3
    for key in RAW_KEYS:
        dst = DBT_SEEDS_DIR / Path(key).name
        context.log.info(f"Downloading s3://{S3_BUCKET}/{key} -> {dst}")
        s3.download_file(S3_BUCKET, key, str(dst))

@op
def s3_upload(context: OpExecutionContext, csv_path: Path) -> Nothing:
    """
    Upload the account summary CSV file to S3
    """
    context.log.info(f"Uploading {csv_path} -> s3://{S3_BUCKET}/{REPORT_KEY}")
    _s3().upload_file(str(csv_path), S3_BUCKET, REPORT_KEY)


@op(ins={"start_after": In(Nothing)}, required_resource_keys={"dbt"})
def dbt_run_pipeline(context: OpExecutionContext) -> Nothing:
    """
    Seed and run the dbt project
    """
    context.log.info("Seeding and running the dbt project...")
    
    # Run dbt seed to create the tables in the database
    context.resources.dbt.cli(["seed", "--project-dir", str(DBT_PROJECT_DIR)]).wait()

    # Run dbt run to trigger the pipeline execution
    context.resources.dbt.cli(["run", "--project-dir", str(DBT_PROJECT_DIR)]).wait()


@op(ins={"start_after": In(Nothing)})
def export_account_summary_to_csv(context: OpExecutionContext) -> Path:
    """
    Export the account summary to a CSV file
    """
    context.log.info("Exporting the account summary to a CSV file...")

    # define the output CSV file path
    out_csv = PROJECT_DIR / "account_summary.csv"

    # define the SQL query to export the account summary
    sql = """
    SELECT * FROM account_summary;
    """

    # execute the SQL query and write the results to the CSV file
    with _pg() as conn, conn.cursor() as cur, open(out_csv, "w", newline="") as f:
        cur.execute(sql)
        w = csv.writer(f)
        w.writerow([d[0] for d in cur.description])
        for row in cur:
            w.writerow(row)

    context.log.info(f"CSV files created successfully: {out_csv}")
    return out_csv


@job
def lendingclub_data_pipeline():
    """
    Pipeline to download raw data from S3, seed and run the dbt project, 
    export the account summary to a CSV file and upload it to S3
    """
    # define the steps of the pipeline
    step1 = s3_download()
    
    # step 2: seed and run the dbt project
    step2 = dbt_run_pipeline(start_after=step1)
    
    # step 3: export the account summary to a CSV file
    filepath = export_account_summary_to_csv(start_after=step2)
    
    # step 4: upload the account summary CSV file to S3
    s3_upload(filepath)


# definitions
defs = Definitions(
    jobs=[lendingclub_data_pipeline],
    resources={
        "dbt": DbtCliResource(
            project_dir=str(DBT_PROJECT_DIR),  # profiles_dir=str(DBT_PROFILES_DIR)
        ),
    },
)
