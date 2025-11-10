#!/bin/bash
# Make sure to exit immediately if any command fails
set -e 

echo "================================================"
echo " Running dbt Unit Tests & Data Quality Checks"
echo "================================================"

# Use env variable for the project directory
export DBT_PROJECT_DIR=${DBT_PROJECT_DIR:=/opt/dagster/dbt_project}

echo "Project directory: ${DBT_PROJECT_DIR}"
cd ${DBT_PROJECT_DIR}

# Use definitions.py to download the raw data from S3
python unit-tests-init.py

echo "Step 1: Installing dependencies and building the project..."
dbt deps --project-dir ${DBT_PROJECT_DIR}
dbt build --project-dir ${DBT_PROJECT_DIR}

echo ""
echo "Step 2: Running dbt unit tests..."
dbt test --select test_type:unit --project-dir ${DBT_PROJECT_DIR}

echo ""
echo "Step 3: Running dbt data quality tests..."
dbt test --select test_type:generic,test_type:singular --project-dir ${DBT_PROJECT_DIR}

echo ""
echo "================================================"
echo " All tests passed! Proceeding with deployment..."
echo "================================================"

# Success exit
exit 0 