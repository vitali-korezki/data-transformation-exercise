FROM python:3.10-slim

# Checkout and install dagster libraries needed to run the gRPC server
# exposing your repository to dagster-webserver and dagster-daemon, and to load the DagsterInstance

RUN pip install \
    dagster \
    dagster-postgres \
    dagster-docker \
    dagster-dbt \
    dbt-core \
    dbt-postgres \
    boto3 \
    pandas \
    psycopg2-binary \
    sqlalchemy

# Copy DBT project
ENV DBT_PROJECT_DIR=/opt/dagster/dbt_project
WORKDIR $DBT_PROJECT_DIR

# Copy Dagster definitions
COPY definitions.py $DBT_PROJECT_DIR
COPY unit-tests-init.py $DBT_PROJECT_DIR

COPY dbt $DBT_PROJECT_DIR

# Copy test runner script
COPY unit-tests.sh $DBT_PROJECT_DIR/unit-tests.sh
RUN chmod +x $DBT_PROJECT_DIR/unit-tests.sh

# Set DBT profiles directory and parse the project to generate manifest
ENV DBT_PROFILES_DIR=$DBT_PROJECT_DIR
WORKDIR $DBT_PROJECT_DIR
RUN dbt deps --profiles-dir $DBT_PROJECT_DIR --project-dir $DBT_PROJECT_DIR || true
# RUN dbt parse --profiles-dir $DBT_PROJECT_DIR --project-dir $DBT_PROJECT_DIR

# Run dagster gRPC server on port 4000
EXPOSE 4000

CMD ["dagster", "api", "grpc", "-h", "0.0.0.0", "-p", "4000", "-f", "definitions.py"]