# Docker configuration

This Docker application data pipeline contains following services:

* **MinIO** (S3 emulator) for file ingress,
* **dbtCore** (unit tests + transformations exposed via Dagster gRPC),
* **Dagster** (web UI, daemon, and gRPC user code),
* **PostgreSQL** (Dagster run/event storage),

Services, that will be executed once
- `minio-data-loader` - load data in to the S3 bucket
- `dbt_unit_tests` - running unit tests before application deployment
- `pipeline_runner` - triggers transformation pipeline

---

## Container dependency and startup sequence

**Container dependency graph**

Image: [04-container-dependency-graph.png](../images/04-container-dependency-graph.png)

```mermaid
flowchart TD
  MINIO[minio - S3 emulator] --> MDL[minio-data-loader]
  PG[(postgresql)]
  MDL --> DBTUT[dbt_unit_tests / one-shot]
  PG --> DBTUT

  DBTUT --> DGBT[dagster_dbt]
  PG --> DGBT

  DGBT --> DWEB[dagster_webserver]
  PG --> DWEB

  DGBT --> DDMN[dagster_daemon]
  PG --> DDMN

  MDL --> PR[pipeline_runner / one-shot]
  DBTUT --> PR
  DGBT --> PR
  DDMN --> PR
  DWEB --> PR
```


**Startup sequence (deployment & readiness)**

Image: [04-startup-sequence.png](../images/04-startup-sequence.png)

```mermaid
sequenceDiagram
    autonumber
    participant M as minio
    participant L as minio-data-loader
    participant P as postgresql
    participant T as dbt_unit_tests
    participant G as dagster_dbt
    participant W as dagster_webserver
    participant D as dagster_daemon
    participant R as pipeline_runner

    M-->>L: once healthy → start minio-data-loader
    Note right of M: Initializes S3 emulator\nand exposes ports 9000/9001
    L->>M: create bucket(s) and upload seed CSVs

    L-->>P: start PostgreSQL

    L-->>T: on success → start dbt_unit_tests

    T-->>G: on success → start dagster_dbt

    G-->>W: start dagster_webserver (port 3000)

    G-->>D: start dagster_daemon

    D-->>R: start pipeline_runner
    R->>G: trigger JOB_NAME via gRPC
    M-->>G: pull input CSVs from S3
    G->>M: write output CSV to S3
    G-->>R: pipeline completed
```

## Sequence stages

After the container deployment, the first container will run the unit tests to ensure the integrity of the application.

Docker output will look similar to the following:

![images/01-startup-process-unit-tests-before-deployment.png](../images/01-startup-process-unit-tests-before-deployment.png)

If tests fail for some reasons, the rest of the deployment will **stop** until the error is fixed. 

![images/01-startup-process-unit-tests-failed.png](../images/01-startup-process-unit-tests-failed.png)

In normal case, the unit test should run successful that will be indicated by the following status

![images/01-startup-process-unit-tests-success.png](../images/01-startup-process-unit-tests-success.png)