# S3 emulator

The task description implies that the first step should be to download files from an S3 bucket, which requires either providing an S3 emulator or using a publicly available S3 bucket. To make the project self-contained and not require a specific internet connection, I would go with the S3 emulator, which can be dockerized. More specifically, I'll use the minio Docker container to run the S3 equivalent container locally for the current project.

Official website: https://hub.docker.com/r/minio/minio

## Docker compose

The first step is to define the Docker Compose file and to configure the services area with the necessary configuration to run minio, which includes setting the image container name as well as the environment variables and ports, and volumes.

The following part will allow MinIO to run locally in a docker instance. Accessing the instance via Browser by going to the URL http://localhost:9001/

In addition to volume confiration, docker compose will provide a health check every 2 seconds to ensure the service is accessiable before initialization script can run to copy files for further processing.

```yml
# Volumes defintion
volumes:
  # Volume for MinIO data
  minio_data:
    driver: local

services:
  # MinIO service
  minio:
    # MinIO image
    image: minio/minio
    container_name: minio
    environment:
      - MINIO_ROOT_USER
      - MINIO_ROOT_PASSWORD
      - MINIO_DEFAULT_BUCKETS
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data
    networks:
      - dagster_network
    command: server /data --console-address ":9001"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/ready"]
      interval: 2s
      timeout: 2s
      retries: 30
```

## S3 initialization

After creating the MinIO instance, we need an process that would initialize a bucket and copy the files into the correct desctination.

Due to limitaiton of Docker on Mac, we cannot point the volume to a local folder. Instead, we will use the `minio-init` container, with a custom `entrypoint.sh` script that would initialize the S3 bucket and copy the files.

The configuration in `docker-compose.yml` looks like following:

```yml
services:
  ...
  # Container to init S3 bucket to copy the data from the input folder
  minio-data-loader:
    build:
      context: ./data
    depends_on:
      minio:
        condition: service_healthy
    environment:
      - MINIO_ROOT_USER
      - MINIO_ROOT_PASSWORD
      - MINIO_DEFAULT_BUCKETS
      - MINIO_HOST
    networks:
      - dagster_network
    entrypoint: ["/bin/sh", "/entrypoint.sh"]
    restart: "no" # Run once and exit
```

## File access

The input and output files are available over the User Interface:
- http://localhost:9001/ - MinIO S3 emulator (User: `miniorootuser`, Pass: `miniorootpassword`)

![images/03-input-files-in-s3-emulator.png](../images/03-input-files-in-s3-emulator.png)

Output files are located in the folder `reports`

![images/03-output-file.png](../images/03-output-file.png)