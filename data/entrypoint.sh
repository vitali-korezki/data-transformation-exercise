#!/bin/sh
set -e

: "${MINIO_ROOT_USER:?MINIO_ROOT_USER is required}"
: "${MINIO_ROOT_PASSWORD:?MINIO_ROOT_PASSWORD is required}"
: "${MINIO_DEFAULT_BUCKETS:?MINIO_DEFAULT_BUCKETS is required}"

echo "Waiting for MinIO..."
# simple retry in case of race conditions
i=0
until mc alias set local http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null 2>&1; do
  i=$((i+1))
  if [ "$i" -gt 30 ]; then
    echo "MinIO not reachable after retries."
    exit 1
  fi
  sleep 1
done

echo "Ensuring bucket: ${MINIO_DEFAULT_BUCKETS}"
mc mb --ignore-existing "local/${MINIO_DEFAULT_BUCKETS}"

echo 'S3 bucket created: '$MINIO_DEFAULT_BUCKETS

DEST="local/${MINIO_DEFAULT_BUCKETS}"

# Copy local /data into the bucket path (overwrites on each run)
echo "Copying files from /data to S3 bucket: ${DEST}"
mc mirror --overwrite --remove /data "$DEST"

echo "Copy files to S3 bucket complete."
