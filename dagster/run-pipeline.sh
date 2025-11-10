#!/usr/bin/env bash
set -euo pipefail

# optional: JOB_NAME env, defaults below
JOB_NAME="${JOB_NAME:-s3_to_dbt_to_s3_job}"
LOCATION_NAME="${LOCATION_NAME:-dagster_dbt_code_location}"
HOST="${DAGSTER_GRPC_HOST:-dagster-dbt}"
PORT="${DAGSTER_GRPC_PORT:-4000}"

echo "Launching the job ${JOB_NAME} via gRPC ${HOST}:${PORT}/${LOCATION_NAME}"
dagster job launch \
  --grpc-host "${HOST}" \
  --grpc-port "${PORT}" \
  -j "${JOB_NAME}"
