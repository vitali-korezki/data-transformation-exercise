# Solution architecture

The goal is to create a project that is completely Dockerized, self-contained, and with as few manual steps as possible to minimize issues and dependencies. The main limitations here are that Docker might limit access to the host system, which would require some adjustments in the pipeline when loading on and starting the environment. 

Based on the description, we can see that the two requirements listed are referencing Dagster, dbt, and eventually Databricks. What is not mentioned is a system that would emulate an S3 bucket. For that step, we would use a MinIO Docker container to stay within the self-contained system. 

---

## S3 storage system

The MinIO Docker system can be started and run locally. However, during the initial setup, we need to copy the files into the system and create the default bucket from which those files can be downloaded. That would require a separate container entirely focused on covering the initial process. More specifically, connect to the MinIO S3 bucket, then create a new bucket and copy the two seed files, accounts, and customers into the default bucket.

More about S3 emulator deployment in [wiki/05-s3-emulator-configuration.md](./wiki/05-s3-emulator-configuration.md)

> **Prompt**
> *Based on the description above, create ASCII diagram to visualize the booting process, when S3 container is booted, another container waits for S3 to successfully load, to initialize the bucket and copy the files into the bucket*

In following is an ASCII diagram that visualizes the initialization process for the S3 bucket

```py
Boot / Init Sequence (happy path)

[Docker Up]
   |
   v
+--------+        healthcheck OK         +-------------------+
| MinIO  | ----------------------------> |   minio-init      |
| starts |                               | (entrypoint runs) |
+---+----+                               +---------+---------+
    |                                              |
    | exposes :9000/:9001                          | uses mc / SDK
    | writes /data (minio_data volume)             |
    |                                              v
    |                                     [1] wait-for MinIO
    |                                              |
    |                                     [2] copy the files
    |                                              |
    |                                     [3] exit 0 (container stops)
    |
    +--> Files should now be available on:
         s3://<bucket>/accounts/accounts.csv
         s3://<bucket>/customers/customers.csv
```

---

## Container architecture

To run Dagster and dbt, the project would require a data warehouse. For simplicity, we can use a PostgreSQL instance that can also be deployed within the same Docker environment. This data warehouse will enable us to load the datasets, run the models and transformations, and output the final results back into the S3 bucket. To follow the separation of concerns methodology, we would run the web server, daemon, and the pipeline runner on separate containers. 

The web server would allow us to manage the user interface for Dagster. The Daemon service would help us with environment configuration that is closer to a real-life scenario, scoped out of the web server. The pipeline runner would manage the execution of the pipeline, eliminating the need to access the user interface and run the pipeline from there. This way, we would have a self-contained environment that would allow us to execute the pipeline without any manual human intervention. 

To run the dbt environment, Dagster would initiate a user code container that hosts all the dbt files, including models, transformations, and the entire dbt project. The dbt project can be used to perform the necessary transformations.

> **Prompt**
> *Based on the description above, create ASCII diagram what would visualize the docker container configuration including the s3 and minio init container.*

```py
+------------------------------------------------------------------------------------+
|                                   Docker Network: dagster_network                  |
|                                                                                    |
|  +----------------------------------+       +----------------------------------+   |
|  |           MinIO (S3)             |       |      PostgreSQL (Data Warehouse) |   |
|  |----------------------------------|       |----------------------------------|   |
|  | Image: minio/minio               |       | Image: postgres:latest           |   |
|  | Ports: 9000 (API), 9001 (UI)     |       | Port: 5432                       |   |
|  | Volume: minio_data:/data         |       | Volume: postgres_data:/var/lib   |   |
|  | Healthcheck: /minio/health/ready |       | ENV: POSTGRES_DB, USER, PASSWORD |   |
|  +-----------------+----------------+       +-------------------+--------------+   |
|                    ^                                            ^                  |
|                    | depends_on + wait                          | connects via     |
|                    |                                            | psycopg/SQL      |
|  +-----------------+----------------+                           |                  |
|  |      minio-init (one-shot)       |                           |                  |
|  |----------------------------------|                           |                  |
|  | Image: minio-init (custom)       |                           |                  |
|  | Tasks:                           |                           |                  |
|  |  1. Wait for MinIO ready         |                           |                  |
|  |  2. Create default bucket        |                           |                  |
|  |  3. Upload seeds: accounts.csv,  |                           |                  |
|  |     customers.csv                |                           |                  |
|  +----------------------------------+                           |                  |
|                    |                                            |                  |
|                    |  S3 API (mc / boto3)                       |                  |
|                    v                                            |                  |
|  ------------------|--------------------------------------------|------------------|
|                    v                                               v               |
|  +-----------------+----------------+       +-------------------+----------------+ |
|  |         Dagster Web Server       |<----->|        Dagster Daemon              | |
|  |----------------------------------|       |------------------------------------| |
|  | Image: dagster/dagster           |       | Image: dagster/dagster-daemon      | |
|  | Port: 3000                       |       | Role: schedule, sensor, config mgmt| |
|  | Role: UI, metadata visualization |       | Depends_on: web, postgres, minio   | |
|  +-----------------+----------------+       +-------------------+----------------+ |
|                    |                                            ^                  |
|                    | gRPC                                       | gRPC             |
|                    v                                            |                  |
|  +-----------------+----------------+                           |                  |
|  |     Dagster User Code / dbt      |<--------------------------+                  |
|  |----------------------------------|                                              |
|  | Image: dagster-user-code (custom)|                                              |
|  | Contains: dbt_project/           |                                              |
|  | Models, seeds, transformations   |                                              |
|  | Runs dbt CLI via Dagster solids  |                                              |
|  | Outputs → PostgreSQL & MinIO(S3) |                                              |
|  +-----------------+----------------+                                              |
|                    ^                                                               |
|                    | triggered by Pipeline Runner                                  |
|                    |                                                               |
|  +-----------------+----------------+                                              |
|  |           Pipeline Runner        |                                              |
|  |----------------------------------|                                              |
|  | Image: pipeline-runner (custom)  |                                              |
|  | Role: trigger pipeline execution |                                              |
|  | Depends_on: user-code, daemon,   |                                              |
|  | postgres, minio                  |                                              |
|  +----------------------------------+                                              |
|                                                                                    |
+------------------------------------------------------------------------------------+
```

---

## Data pipeline architecture

Based on the provided information, we have two files with raw data, Accounts and Customers. 

Accounts would contain information about user accounts, such as Savings and Checking Accounts, with references to the Customer ID and the current balance. Customers would contain customer data. The data format is not normalized. By examining the raw data, we need to apply normalization and cleaning before we can utilize it for further transformation. 

The Customers table has parameters like:
- Customer ID
- Name
- Flag named HasLoan

Account data have following parameters: 
- Account ID
- Customer ID
- Balance
- Account Type

The generated report should follow the structure below

> **account_summary.csv**
> - Customer ID
> - Account ID
> - Original Balance
> - Interest Rate Applied
> - Annual Interest Amount for the Original Balance amount
> - New Balance

Data Cleaning that has to be applied to the raw data to fix the inconsistencies and errors:

- Normalize casing and trim whitespace
- Convert IDs to consistent types
- Handle missing or malformed values
- Ensure numeric fields are correctly typed
- Standardize boolean fields like HasLoan
- Filter out non-savings accounts for interest calculations

In addition the Annual Interest Rate calculation should follow the rules below:
- Balances < $10,000 → 1%
- $10,000–$20,000 → 1.5%
- $20,000 → 2%
- Bonus: +0.5% if the customer has a loan with our Bank

> **Prompt**
> *Based on the description above, create an ASCII diagram visualizing the transformation phases from raw data to the account_summary*

```py
        ┌───────────────────────────────────────────────────┐
        │                  MinIO (S3)                       │
        │   raw/accounts.csv        raw/customers.csv       │
        └───────────────┬───────────────────────┬───────────┘
                        │                       │
           (Extract via Dagster/dbt) (Extract via Dagster/dbt)
                        │                       │
    ┌───────────────────▼───────────────────────▼───────────────────┐
    │                  STAGING TABLES (PostgreSQL)                  │
    │  stg_accounts_raw                stg_customers_raw            │
    │  - raw text types               - raw text types              │
    └───────────────┬───────────────────────┬───────────────────────┘
                    │                       │
    ┌───────────────▼───────────────────────▼───────────────────────┐
    │                DATA CLEANING & NORMALIZATION                  │
    │  - Trim whitespace / normalize casing                         │
    │  - Cast IDs → consistent types (e.g., BIGINT/TEXT canonical)  │
    │  - Coerce numerics (Balance → DECIMAL), handle malformed      │
    │  - Standardize booleans (HasLoan → TRUE/FALSE)                │
    │  - Null/invalid handling, de-duplication                      │
    └───────────────┬───────────────────────┬───────────────────────┘
                    │                       │
    ┌───────────────▼───────────────────────▼───────────────────────┐
    │          CONFORMED STAGING (typed, clean, canonical)          │
    │     stg_accounts                         stg_customers        │
    │  (AccountID, CustomerID,              (CustomerID, Name,      │
    │   Balance, AccountType)                HasLoan BOOL)          │
    └───────────────┬───────────────────────────┬───────────────────┘
                    │                           │
                    │                           │
    ┌───────────────▼───────────────────────────┘────────────────────––––─┐
    │         SAVINGS-ONLY VIEW (business scope)                          │
    │     v_accounts_savings  ←  stg_accounts WHERE AccountType='Savings' |
    └───────────────┬───────────────────────────────────────────–––––─────┘
                    │
    ┌───────────────▼──────────────────────────────────────────–──────┐
    │         CUSTOMER-ACCOUNT JOIN (enrich with HasLoan)             │
    │  jn_accounts_customers AS                                       │
    │    SELECT a.AccountID, a.CustomerID, a.Balance, c.HasLoan       │
    │    FROM v_accounts_savings a                                    │
    │    JOIN stg_customers c USING (CustomerID)                      │
    └───────────────┬─────────────────────────────────────────–───────┘
                    │
    ┌───────────────▼─────────────────────────────────────────–───────┐
    │        INTEREST RATE ASSIGNMENT (deterministic)                 │
    │  BaseRate = CASE                                                │
    │     WHEN Balance < 10000            THEN 0.010                  │
    │     WHEN Balance > 10000 AND <20000 THEN 0.015                  │
    │     WHEN Balance >= 20000           THEN 0.020                  │
    │  Bonus   = CASE WHEN HasLoan THEN 0.005 ELSE 0.000 END          │
    │  Rate    = BaseRate + Bonus                                     │
    └───────────────┬────────────────────────────────────────────–────┘
                    │
    ┌───────────────▼─────────────────────────────────────────–───────┐
    │         COMPUTE FIELDS                                          │
    │  - Original Balance = Balance                                   │
    │  - Interest Rate Applied = Rate                                 │
    │  - Annual Interest Amount = Balance * Rate                      │
    │  - New Balance = Balance + Annual Interest Amount               │
    └───────────────┬──────────────────────────────────────────–──────┘
                    │
    ┌───────────────▼───────────────────────────────────────────–─────┐
    │          ACCOUNT SUMMARY EXPORT                                 │
    │  Projection/Order:                                              │
    │   CustomerID, AccountID,                                        │
    │   OriginalBalance, InterestRateApplied,                         │
    │   AnnualInterestAmount, NewBalance                              │
    │                                                                 │
    │  → Write to S3: s3://<bucket>/reports/account_summary.csv       │
    │  → (optional) Persist to DW table: mart_account_summary         │
    └─────────────────────────────────────────────────────────────────┘
```