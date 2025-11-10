# Copy the files into the minio instance using minio/mc image
FROM minio/mc:latest
WORKDIR /
COPY ./raw /data
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh