#!/bin/bash

# Run the Docker Compose file
# docker compose --env-file credentials.env up -d

# Alternatively, rebuild the containers
docker compose --env-file credentials.env up -d --build