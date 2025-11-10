# Task definition

Build a small, Dockerized data pipeline that:

1. Reads a file locally
2. Applies a series of transformations
3. Writes the transformed outputs to local files and loads them into Databricks.

Task requirements
- Plan for 4-6 hours. 
- Prioritize the parts you’re most confident in
- Be ready to explain your trade-offs and thought process.

Tool usage
- Any resources: documentation, libraries, tools (including AI coding tools) and third-party code.
- If something about the data or task is unclear, make reasonable assumptions and state them in your submission and during the demo.
- If credentials or data specifics are missing, simulate or mock what’s needed (e.g., use a public S3 object or a local S3 emulator) and clearly document your assumptions.


Workflow
1. Ingest: 
   1. Connect to an S3 bucket
   2. Download at least one file.
2. Transform: Using DBT. Run multiple transformation steps
   1. cleaning, 
   2. parsing, 
   3. filtering
   4. joining, 
   5. aggregating, 
   6. schema changes
3. Output: 
   1. Write one or more local files (e.g., CSV/JSON/Parquet) that reflect your transformed results. 
   2. If you are interviewing for the platform engineering role, also write the output to a Databricks table.
4. Orchestration & Runtime
   1. Using Dagster
   2. The pipeline must run locally in Docker (e.g., via a Dockerfile and a simple run command).

Deliverables
1. Runnable project that executes the pipeline locally in Docker.
2. Code for transformations and orchestration/workflow logic.
3. Local output files produced by the pipeline.
4. Slides (a few is fine) with:
   1. Your approach and key insights, and
   2. A screenshot of the tool/pipeline running locally.
5. AI prompts (.md) if you used AI coding tools.
6. A short README with prerequisites, build/run commands, and where outputs will appear.
7. Notes on design decisions, trade-offs, and what you’d improve next.

Tool setup
- Dagster: Docker container available
- DBT: Docker container available
- Databricks: Cloud solution, connection required

