# LENDINGCLUB - TAKE-HOME PROJECT, DATA PLATFORM ENGINEERING

The exercise describes a pipeline that needs to be built to process two files: accounts and customers. Going through the steps of reading the local files, deploying a Dockerized application, going through the transformation steps, and writing the output into a file. The exercise does not specify whether the output file should contain all items or only those defined within the calculation rules. Hence, the assumption would be that since the annual interest rate calculation rules are based on the savings account balance, the checking account will be disregarded, and the output file will only contain savings accounts.


Furthermore, the exercise outlines a step to create unit tests. The exercise does not specify when and how those unit tests will be processed, as unit tests are typically part of the deployment pipeline in a production environment. The application will undergo unit tests first, and depending on their success, the pipeline deployment will proceed, be blocked, or stopped.


Further, the exercise requires reading the data from an S3 bucket. However, it does not specify the S3 environment. To make the project self-contained, the S3 emulator will be integrated into the Dockerized deployment, enabling the local application to download files.


Additionally, the output files will be written back to the S3 bucket, ensuring that once the pipeline is processed and the data transformation is complete, the output files will be written back to S3, making them available for download. This also allows us to avoid the limitation of the Docker deployment environment, as Docker does not allow direct access to host files or files on the host system, unless the folders are added as trusted folders within the Docker configuration.


To ensure that the project can run with as few manual steps as possible, the output file will be written directly to the S3 bucket, and the download of these files must be done through the S3 emulator.

More about the solution architecutre in [wiki/02-solution-architecture.md](./wiki/02-solution-architecture.md)

## Prerequisites

This project has been developed and tested on a Mac operating system. Most likely, the commands will work without adaptation on a Linux operating system as well. If you run the project on a Windows machine, please consider using the Linux subsystem or update the commands accordingly.

Before starting, please make sure the following requirements are met:
- Docker is installed and `docker compose` is supported
- Firewall does not block Docker deployment and allows your host system to build connections created by Docker

## Project structure

The file structure at the root level contains the following folders. 
- The folder named `dagster`, which includes the configuration for `dagster-webserver,` `dagster-daemon`, and `pipeline-runner`. 
- The folder `dagster-dbt` contains the files for dbtCore. It includes the models, transformation rules, and transformation logic, as well as the unit tests, and will be used to deploy the actual user code server, along with the unit tests container. 
- The folder `data` contains the Docker configuration to run the S3 emulator, as well as the raw input files, and an example output file generated after the successful pipeline execution. 
- The folder `wiki` includes all the supporting documentation for the chosen architecture, Docker configuration, and implementation details. 
- Furthermore, at the root level, you will find the `credentials.env` file, which contains all the necessary passwords and environment variables, as well as the `docker-compose.yml` file, the `docker-run.sh` and `docker-stop.sh` files, used to start and stop the dockerized application.

More about project structure in [wiki/03-project-structure.md](./wiki/03-project-structure.md)

## Run and build

The files `docker-run.sh` and `docker-stop.sh` are responsible for composing and shutting down of the environment.

To start the project, make sure to assign proper permissions to the `.sh` files

```bash
chmod +x docker-run.sh
chmod +x docker-stop.sh
```

During the startup process, docker will run unit tests first. If tests succesful, you should expect an output similar to the following:

![01-startup-process-unit-tests-success](images/01-startup-process-unit-tests-success.png)

More about startup process and workflow in [wiki/04-docker-configuration.md](./wiki/04-docker-configuration.md)

## App access

Once successfully started, you should be able to access:
- http://localhost:3000/ - Dagster UI, no credentials needed
- http://localhost:9001/ - MinIO S3 emulator (User: `miniorootuser`, Pass: `miniorootpassword`)

The transformation pipeline will execute on application start. 

On the Dagster UI (http://localhost:3000/) the job execution status should look like following

![images/05-dagster-successful-execution.png](images/05-dagster-successful-execution.png)


The output files can be found in MinIO S3 emulator (http://localhost:9001/) in the folder `reports`

![images/03-output-file.png](images/03-output-file.png)

Example output file: [data/output/account_summary_20251110_043751.csv](./data/output/account_summary_20251110_043751.csv)

The content of the transformed data should be:

```csv
customer_id,account_id,original_balance,interest_rate_applied,annual_interest_amount,new_balance
101,A001,10000.00,0.020,200.00,10200.00
103,A003,10000.00,0.020,200.00,10200.00
104,A004,0.00,0.010,0.00,0.00
105,A006,15000.00,0.015,225.00,15225.00
106,A007,5000.00,0.015,75.00,5075.00
```

Output data as a Markdown table:

| customer_id | account_id | original_balance | interest_rate_applied | annual_interest_amount | new_balance |
| ----------- | ---------- | ---------------: | --------------------: | ---------------------: | ----------: |
| 101         | A001       |        10,000.00 |                 0.020 |                 200.00 |   10,200.00 |
| 103         | A003       |        10,000.00 |                 0.020 |                 200.00 |   10,200.00 |
| 104         | A004       |             0.00 |                 0.010 |                   0.00 |        0.00 |
| 105         | A006       |        15,000.00 |                 0.015 |                 225.00 |   15,225.00 |
| 106         | A007       |         5,000.00 |                 0.015 |                  75.00 |    5,075.00 |
