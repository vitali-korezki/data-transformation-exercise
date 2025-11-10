FROM python:3.10-slim

# Install Dagster and dependencies
RUN pip install \
    dagster \
    dagster-graphql \
    dagster-webserver \
    dagster-postgres \
    dagster-docker \
    psycopg2-binary

# Copy the entrypoint script (only required for pipeline runner)
WORKDIR /app
COPY run-pipeline.sh /app/run-pipeline.sh

# Make the script executable
RUN chmod +x /app/run-pipeline.sh

# Set $DAGSTER_HOME and copy dagster instance and workspace YAML there
ENV DAGSTER_HOME=/opt/dagster/dagster_home/
RUN mkdir -p $DAGSTER_HOME

# Copy config files (context is ./containers)
COPY dagster.yaml workspace.yaml $DAGSTER_HOME

WORKDIR $DAGSTER_HOME