# dagster-dbt/unit-tests-init.py
import os
import csv
from pathlib import Path

import boto3

# ---------- ENV ----------
# S3 credentials
S3_ENDPOINT = os.getenv("MINIO_HOST", "http://minio:9000")
S3_BUCKET = os.getenv("MINIO_DEFAULT_BUCKETS", "lendingclub")
S3_ACCESS_KEY = os.getenv("MINIO_ROOT_USER", "minioadmin")
S3_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")
S3_REGION = os.getenv("MINIO_REGION", "us-east-1")
S3_USE_SSL = os.getenv("MINIO_USE_SSL", "false").lower() == "true"

# project directories
PROJECT_DIR = Path(__file__).parent.resolve()
DBT_PROJECT_DIR = Path(os.getenv("DBT_PROJECT_DIR", PROJECT_DIR / "dbt"))
DBT_SEEDS_DIR = DBT_PROJECT_DIR / "seeds"

# raw data file names
RAW_KEYS = ["accounts.csv", "customers.csv"]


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

def _download_from_s3():
    """
    Standalone function to download the raw data from S3 (regular function, no Dagster)
    """
    # define the S3 client
    s3 = _s3()

    # create the seeds directory if it doesn't exist
    DBT_SEEDS_DIR.mkdir(parents=True, exist_ok=True)

    # download the raw data from S3
    for key in RAW_KEYS:
        dst = DBT_SEEDS_DIR / Path(key).name
        print(f"Downloading s3://{S3_BUCKET}/{key} -> {dst}")
        s3.download_file(S3_BUCKET, key, str(dst))

# IF scripts has been run directly, then run the standalone execution for file download
if __name__ == "__main__":
    import sys

    print("Downloading files from S3...")
    _download_from_s3()
    print("✅ Download complete!")
    sys.exit(0)
        
