# Project structure

The project is structured so that in the root directory, we would have the folder `dagster-dbt` containing all the necessary Docker configuration, as well as `dagster-dbt/dbt` folder that would contain the models and files for the user code container. In the folder Degster, all the files around the web interface and the daemon will be located together. Within the folder `data` you would have the configuration for the MinIO init container that would provide the configuration for running the data on the initial load.

The file `credentials.env` will contain all environment variables to within Docker container configuraiton. The container definition can be found in `docker-compose.yml`.

The files `docker-run.sh` and `docker-stop.sh` are responsible for composing and shutting down of the environment.

To start the project, make sure to assign proper permissions to the `.sh` files

```bash
chmod +x docker-run.sh
chmod +x docker-stop.sh
```


> **Prompt**
> Given the description above, create ASCII diagram visualizing the folder structure.

```
project-root/
│
├── docker-compose.yml              # Main Docker orchestration file
├── credentials.env                 # Environment variables for all containers
│
├── docker-run.sh                   # Script to start up the full environment
├── docker-stop.sh                  # Script to gracefully stop and clean up
│
├── data/                           # Initialization data & config for MinIO
│   ├── Dockerfile                  # Defines the minio-init container
│   └── raw/                        # Raw data 
│   │   ├── accounts.csv            # Raw data seed file 1
│   │   ├── customers.csv           # Raw data seed file 2
│   └── output/                     # Output files
│
├── dagster/                        # Dagster web / daemon / runner setup
│   ├── Dockerfile                  # Base image for Dagster containers
│   ├── workspace.yaml              # Dagster workspace definition
│   ├── dagster.yaml                # Dagster configuration (schedules, etc.)
|   ├── ....
│
└── dagster-dbt/                   # Dagster user code + dbt (all-in-one)
    ├── Dockerfile                 # FROM python; installs dagster, dagster-dbt, dbt-postgres, etc.
    ├── requirements.txt           # dagster, dagster-dbt, dbt-postgres, boto3, psycopg, ...
    ├── definitions.py             # Dagster Definitions: loads dbt assets, resources, schedules
    │
    └── dbt/                       # the full dbt project lives here
        ├── dbt_project.yml
        ├── profiles.yml           # uses env vars from credentials.env
        ├── models/
        │   ├── staging/
        │   │   ├── stg_accounts.sql
        │   │   └── stg_customers.sql
        │   ├── intermediate/
        │   │   └── int_account_cleaned.sql
        │   └── marts/
        │       └── account_summary.sql
        ├── seeds/
        │   └── ...
        ├── macros/
        │   └── ...
        └── tests/
            └── ...
```

