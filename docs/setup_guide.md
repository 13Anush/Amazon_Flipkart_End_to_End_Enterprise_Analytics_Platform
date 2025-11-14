# Setup and Configuration Guide

## Introduction

This document provides step-by-step instructions for setting up and configuring the ABS project. It covers all necessary prerequisites, environment setup, Snowflake and dbt configurations, initial data ingestion, and verification steps to ensure a smooth operation of the Sales Vision 360 dashboard and associated data pipelines.

## Table of Contents

1.  Prerequisites
    1.1 Software
    1.2 Services
2.  Environment Setup
    2.1 Clone the Repository
    2.2 Set up Python Virtual Environment
    2.3 Install Python Dependencies
3.  Snowflake Configuration
    3.1 Create .env File
    3.2 Snowflake Connection Details
4.  dbt Configuration
    4.1 Create profiles.yml
    4.2 dbt Project Structure
5.  Initial Data Ingestion
    5.1 Scrape Product Data
    5.2 Upload Data to Snowflake
6.  Verification
    6.1 Verify Snowflake Connection
    6.2 Verify dbt Setup
7.  Glossary of Terms
8.  References

## 1. Prerequisites

Before proceeding with the setup, ensure you have the following software and services in place.

### 1.1 Software

*   **Git**: Version control system for cloning the repository.
    *   [Download Git](https://git-scm.com/downloads)
*   **Python 3.11.x**: Programming language required for running project scripts and dbt.
    *   [Download Python](https://www.python.org/downloads/)
*   **Google Chrome Browser**: Required for the `sales_pipeline_scrapper.py` script which uses Playwright.
    *   [Download Chrome](https://www.google.com/chrome/)
*   **dbt (data build tool)**: Specifically `dbt-snowflake` adapter for data transformation. This will be installed as part of Python dependencies.

### 1.2 Services

*   **Snowflake Account**: A Snowflake data warehouse account with appropriate permissions to create databases, schemas, tables, and warehouses.
    *   Ensure you have the necessary user credentials (username, password, account identifier) and a default warehouse, database, and schema configured for your dbt profile. The project expects a warehouse named `SALES_VISION_360`, a database named `MYDATABASE`, and a schema named `ABSSALESVISION360`. You might need a role like `SALES_360` with sufficient privileges.

## 2. Environment Setup

This section guides you through setting up your local development environment.

### 2.1 Clone the Repository

First, clone the project repository to your local machine using Git.

```bash
git clone <repository_url>
cd ABS
```

Replace `<repository_url>` with the actual URL of your Git repository.

### 2.2 Set up Python Virtual Environment

It is highly recommended to use a Python virtual environment to manage project-specific dependencies.

1.  **Create a virtual environment**:
    ```bash
    python -m venv venv
    ```
2.  **Activate the virtual environment**:
    *   **On Windows**:
        ```bash
        .\venv\Scripts\activate
        ```
    *   **On macOS/Linux**:
        ```bash
        source venv/bin/activate
        ```
    (Your command prompt should now show `(venv)` indicating the virtual environment is active.)

### 2.3 Install Python Dependencies

The project relies on several Python libraries. These can be installed using `pip`.
A `requirements.txt` file is not explicitly provided in the repository, but based on the Python scripts, the following dependencies are required:

*   `pandas`
*   `snowflake-connector-python`
*   `python-dotenv`
*   `playwright`
*   `numpy`
*   `python-dateutil`
*   `scikit-learn`
*   `matplotlib`
*   `seaborn`
*   `joblib`
*   `streamlit`
*   `plotly`
*   `scipy`
*   `dbt-snowflake` (for dbt integration)

Install them using pip:

```bash
pip install pandas snowflake-connector-python python-dotenv playwright numpy python-dateutil scikit-learn matplotlib seaborn joblib streamlit plotly scipy dbt-snowflake
```

After installing Playwright, you also need to install the necessary browser binaries:

```bash
playwright install
```

## 3. Snowflake Configuration

To connect to your Snowflake account, you need to provide your credentials securely.

### 3.1 Create .env File

Create a file named `.env` in the root directory of your project (e.g., `C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS\.env`). This file will store your Snowflake credentials as environment variables. The `.gitignore` file already includes `.env`, ensuring your credentials are not committed to version control.

Add the following lines to your `.env` file, replacing the placeholder values with your actual Snowflake credentials:

```
SNOWFLAKE_USER='your_snowflake_username'
SNOWFLAKE_PASSWORD='your_snowflake_password'
SNOWFLAKE_ACCOUNT='your_snowflake_account_identifier'
```

### 3.2 Snowflake Connection Details

The Python scripts (`csv_download.py`, `snowflake_connector.py`, `snowflake_credits_checker.py`) are configured to connect to Snowflake using the following details:

*   **Warehouse**: `SALES_VISION_360`
*   **Database**: `MYDATABASE`
*   **Schema**: `ABSSALESVISION360`
*   **Role**: `SALES_360` (as seen in dbt logs)

Ensure these exist in your Snowflake account and your `SNOWFLAKE_USER` has the necessary permissions (e.g., USAGE on the warehouse, database, and schema; CREATE TABLE on the schema).

## 4. dbt Configuration

dbt requires a `profiles.yml` file to connect to your data warehouse.

### 4.1 Create profiles.yml

Create a `profiles.yml` file in your dbt user directory (typically `C:\Users\<YourUser>\.dbt\profiles.yml` on Windows or `~/.dbt/profiles.yml` on macOS/Linux).

Add the following configuration to your `profiles.yml` file, ensuring the `profile` name matches the one specified in `sales_vision_360/dbt_project.yml` (which is `sales_vision_360`):

```yaml
sales_vision_360:
  target: dev
  outputs:
    dev:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_USER') }}"
      password: "{{ env_var('SNOWFLAKE_PASSWORD') }}"
      role: SALES_360
      warehouse: SALES_VISION_360
      database: MYDATABASE
      schema: ABSSALESVISION360
      threads: 1
      client_session_keep_alive: False
```

**Explanation:**
*   `type: snowflake`: Specifies the adapter for Snowflake.
*   `account`, `user`, `password`: These retrieve values from the `.env` file using `env_var()`.
*   `role`, `warehouse`, `database`, `schema`: These are hardcoded as per project requirements. Ensure your Snowflake user has access to these.
*   `threads`: Number of concurrent connections dbt can open.
*   `client_session_keep_alive`: Set to `False` unless persistent connections are required.

### 4.2 dbt Project Structure

The `sales_vision_360` directory contains the dbt project. Its `dbt_project.yml` file defines the project name and profile:

```yaml
name: 'sales_vision_360'
version: '1.0.0'
profile: 'sales_vision_360'
```

This ensures that when you run dbt commands from within the `sales_vision_360` directory, it will use the `sales_vision_360` profile defined in your `profiles.yml`.

## 5. Initial Data Ingestion

This project uses scraped product data and synthetic sales transactions. Follow these steps to generate and ingest the initial dataset into Snowflake.

### 5.1 Scrape Product Data

The `sales_pipeline_scrapper.py` script scrapes product data from e-commerce sites and generates synthetic sales transactions.

1.  Navigate to the project root directory:
    ```bash
    cd C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS
    ```
2.  Run the scraper script:
    ```bash
    python sales_pipeline_scrapper.py
    ```
    This script will:
    *   Create a `data` directory if it doesn't exist.
    *   Scrape product information and save it to `data/sales_raw.txt`.
    *   Convert the raw data to `data/products_catalog.csv`.
    *   Generate synthetic sales transactions and save them to `data/sales_transactions.csv`.

### 5.2 Upload Data to Snowflake

The `snowflake_connector.py` script reads the generated `sales_transactions.csv` and uploads it to your Snowflake database.

1.  Ensure you are in the project root directory:
    ```bash
    cd C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS
    ```
2.  Run the Snowflake connector script:
    ```bash
    python snowflake_connector.py
    ```
    This script will:
    *   Connect to your Snowflake account using credentials from `.env`.
    *   Read `data/sales_transactions.csv`.
    *   Create a table named `SALES_TRANSACTIONS` in `MYDATABASE.ABSSALESVISION360` if it doesn't exist.
    *   Upload the data from the CSV file into the `SALES_TRANSACTIONS` table.

## 6. Verification

Confirm that your Snowflake connection and dbt setup are working correctly.

### 6.1 Verify Snowflake Connection

Use the `snowflake_credits_checker.py` script to ensure basic connectivity to Snowflake and list available resources.

1.  Ensure you are in the project root directory:
    ```bash
    cd C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS
    ```
2.  Run the checker script:
    ```bash
    python snowflake_credits_checker.py
    ```
    This script will connect to Snowflake and list warehouses and databases accessible by your user. This helps confirm your `.env` credentials are correct.

### 6.2 Verify dbt Setup

Use the `dbt debug` command to test the connection to Snowflake using your dbt profile.

1.  Navigate to the dbt project directory:
    ```bash
    cd C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS\sales_vision_360
    ```
2.  Run the dbt debug command:
    ```bash
    dbt debug
    ```
    A successful output will show `[OK found and valid]` for `profiles.yml file` and `dbt_project.yml file`, and `[OK connection ok]` for `Connection test`.

    If `dbt debug` passes, you can then try running your dbt models:
    ```bash
    dbt run
    ```
    This command will execute the data transformation models defined in your dbt project, creating the dimension and fact tables in your Snowflake schema.

## 7. Glossary of Terms

*   **dbt (data build tool)**: A command-line tool that enables data analysts and engineers to transform data in their warehouse by writing SQL `select` statements.
*   **.env file**: A hidden file used to store environment-specific variables, such as API keys or database credentials, keeping them out of version control.
*   **Virtual Environment**: An isolated Python environment that allows you to manage dependencies for different projects separately.
*   **Snowflake**: A cloud-based data warehousing platform.
*   **Playwright**: A Python library to automate web browsers for web scraping and testing.
*   **Data Ingestion**: The process of importing data from various sources into a database or data warehouse.
*   **Profile (dbt)**: A configuration in dbt that specifies how to connect to a data warehouse.
*   **Model (dbt)**: A SQL `select` statement in dbt that transforms raw data into a more usable format.

## 8. References

*   `.gitignore`: Defines files and directories to be ignored by Git.
*   `csv_download.py`: Python script for downloading data from Snowflake to CSV.
*   `sales_pipeline_scrapper.py`: Python script for web scraping and synthetic data generation.
*   `snowflake_connector.py`: Python script for uploading data to Snowflake.
*   `snowflake_credits_checker.py`: Python script to verify Snowflake connectivity.
*   `sales_vision_360/dbt_project.yml`: dbt project configuration file.
*   `sales_vision_360/models/source/sources.yml`: dbt source definition for `sales_transactions`.
*   `sales_vision_360/logs/dbt.log`: dbt execution logs, useful for troubleshooting.