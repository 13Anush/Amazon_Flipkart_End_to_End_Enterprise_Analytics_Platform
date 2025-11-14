# Data Ingestion and Preparation Guide

## Table of Contents
1.  [Introduction](#1-introduction)
2.  [Sales Pipeline Scrapper (`sales_pipeline_scrapper.py`)](#2-sales-pipeline-scrapper-sales_pipeline_scrapperpy)
    *   [Purpose](#purpose)
    *   [Functionality](#functionality)
    *   [Configuration](#configuration)
    *   [Usage](#usage)
    *   [Example](#example)
3.  [Snowflake Connector (`snowflake_connector.py`)](#3-snowflake-connector-snowflake_connectorpy)
    *   [Purpose](#purpose-1)
    *   [Functionality](#functionality-1)
    *   [Configuration](#configuration-1)
    *   [Usage](#usage-1)
    *   [Example](#example-1)
4.  [Snowflake Credits Checker (`snowflake_credits_checker.py`)](#4-snowflake-credits-checker-snowflake_credits_checkerpy)
    *   [Purpose](#purpose-2)
    *   [Functionality](#functionality-2)
    *   [Usage](#usage-2)
    *   [Example](#example-2)
5.  [CSV Downloader (`csv_download.py`)](#5-csv-downloader-csv_downloadpy)
    *   [Purpose](#purpose-3)
    *   [Functionality](#functionality-3)
    *   [Configuration](#configuration-2)
    *   [Usage](#usage-3)
    *   [Example](#example-3)
6.  [Troubleshooting](#6-troubleshooting)
7.  [Glossary of Terms](#7-glossary-of-terms)

---

## 1. Introduction
This document provides a comprehensive guide to the data ingestion and preparation processes within the project. It details the usage of several Python scripts designed to manage data flow, from web scraping and synthetic data generation to uploading data into Snowflake and downloading it back to local storage. This guide aims to ensure that users can efficiently and accurately prepare and manage the datasets required for downstream analytics and machine learning models.

## 2. Sales Pipeline Scrapper (`sales_pipeline_scrapper.py`)

The `sales_pipeline_scrapper.py` script is responsible for acquiring product data through web scraping and generating a synthetic sales transaction dataset. This synthetic data simulates real-world sales activity, providing a rich dataset for analysis and model training without relying solely on actual, potentially sensitive, sales records.

### Purpose
The primary purpose of this script is twofold:
1.  **Web Scraping**: To collect product information from e-commerce platforms like Amazon and Flipkart.
2.  **Synthetic Data Generation**: To create a simulated sales transaction dataset based on the scraped product information, enriching it with various sales-related features.

### Functionality
The script performs the following key functions:
*   **Product Scraping**: It navigates specified e-commerce websites (Amazon, Flipkart) using Playwright to extract product details such as title, price, rating, review count, and availability.
*   **Raw Data Storage**: Scraped data is initially saved in a raw `.txt` file in JSON format, with each line representing a product.
*   **CSV Conversion**: The raw `.txt` data is then converted into a structured `.csv` file, creating a product catalog.
*   **Transaction Generation**: Using the product catalog, the script generates a synthetic `sales_transactions.csv` file. This file includes detailed transaction records, such as `order_id`, `customer_id`, `revenue`, `profit_margin`, `discount_pct`, `payment_mode`, `sales_channel`, and various time-based features. It simulates `N` transactions (defaulting to 20,000, but configurable) with realistic distributions for quantities, discounts, and customer behavior.

### Configuration
The script utilizes several configuration parameters defined at the beginning of the file. These can be modified to control the scraping and data generation process:

*   **`RAW_TXT`**: Path to store the raw scraped data.
    *   Default: `"data/sales_raw.txt"`
*   **`PRODUCT_CSV`**: Path to store the cleaned product catalog in CSV format.
    *   Default: `"data/products_catalog.csv"`
*   **`SALES_CSV`**: Path to store the generated synthetic sales transactions in CSV format.
    *   Default: `"data/sales_transactions.csv"`
*   **`USER_AGENTS`**: A list of user-agent strings used for web scraping to mimic different browsers and prevent detection.
*   **`keywords`**: A list of search terms (e.g., "smartphone", "laptop") used to find products on e-commerce sites.
*   **`pages`**: The number of search result pages to scrape for each keyword.
*   **`per_page_links`**: The maximum number of product links to extract from each search result page.
*   **`n_transactions`**: The total number of synthetic sales transactions to generate.

### Usage
To run the `sales_pipeline_scrapper.py` script:

1.  **Ensure Dependencies**: Make sure you have `playwright`, `pandas`, `numpy`, and `dateutil` installed. Playwright requires browser binaries, which can be installed via `playwright install`.
2.  **Review Configuration**: Open `sales_pipeline_scrapper.py` and adjust `keywords`, `pages`, `per_page_links`, and `n_transactions` as needed for your data requirements.
3.  **Execute the Script**: Run the script from your terminal:
    ```bash
    python sales_pipeline_scrapper.py
    ```

The script will print its progress to the console, indicating when it starts scraping for each keyword, the number of products found, and when it saves the CSV files.

### Example
A typical execution might look like this:
```
# python sales_pipeline_scrapper.py
🔍 Starting scrape for amazon | Keyword: smartphone
→ Loading search page: https://www.amazon.in/s?k=smartphone&page=1
Found 15 products on page 1
...
🔍 Starting scrape for flipkart | Keyword: laptop
→ Loading search page: https://www.flipkart.com/search?q=laptop&page=1
Found 15 products on page 1
...
✅ Saved cleaned product catalog → data/products_catalog.csv (150, 10)
✅ Saved synthetic transactions → data/sales_transactions.csv (54321, 24)

✅ Pipeline complete! Files generated:
 - Raw scraped data: data/sales_raw.txt
 - Product catalog: data/products_catalog.csv
 - Transactions dataset: data/sales_transactions.csv
```

## 3. Snowflake Connector (`snowflake_connector.py`)

The `snowflake_connector.py` script facilitates the upload of local CSV data into a Snowflake data warehouse. It is designed to be straightforward, handling the connection to Snowflake and automatically creating the target table if it does not already exist.

### Purpose
The purpose of this script is to ingest prepared local CSV files, specifically the `sales_transactions.csv` generated by the `sales_pipeline_scrapper.py`, into a Snowflake table.

### Functionality
*   **Snowflake Connection**: Establishes a connection to Snowflake using credentials and connection details provided via environment variables.
*   **CSV Reading**: Reads the specified local CSV file into a Pandas DataFrame.
*   **Data Upload**: Utilizes the `write_pandas` function from the `snowflake.connector.pandas_tools` module to efficiently upload the DataFrame to a Snowflake table.
*   **Auto Table Creation**: If the target table in Snowflake does not exist, the `auto_create_table=True` option automatically creates it based on the DataFrame's schema.

### Configuration
This script relies on environment variables for secure Snowflake authentication and connection details. These variables should be defined in a `.env` file in the project's root directory.

*   **`.env` file**:
    ```
    SNOWFLAKE_USER=your_snowflake_username
    SNOWFLAKE_PASSWORD=your_snowflake_password
    SNOWFLAKE_ACCOUNT=your_snowflake_account_identifier
    ```
*   **Script-specific configuration**:
    *   `warehouse`: The Snowflake warehouse to use (e.g., `'SALES_VISION_360'`).
    *   `database`: The Snowflake database to connect to (e.g., `'MYDATABASE'`).
    *   `schema`: The Snowflake schema within the database (e.g., `'ABSSALESVISION360'`).
    *   `csv_path`: The local path to the CSV file to be uploaded (e.g., `'C:\Users\...\ABS\data\sales_transactions.csv'`).
    *   `table_name`: The name of the target table in Snowflake (e.g., `'SALES_TRANSACTIONS'`).

### Usage
1.  **Set up `.env`**: Create a `.env` file in the root of your project directory (`C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS\`) and populate it with your Snowflake credentials as shown above.
2.  **Verify CSV Path**: Ensure the `csv_path` variable in `snowflake_connector.py` points to the correct location of your `sales_transactions.csv` file.
3.  **Execute the Script**: Run the script from your terminal:
    ```bash
    python snowflake_connector.py
    ```

### Example
```
# python snowflake_connector.py
Reading CSV from: C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS\data\sales_transactions.csv
Loaded 54321 rows from CSV
Writing data to Snowflake...
Success: True, Chunks: 1, Rows: 54321
Connection closed successfully
```

## 4. Snowflake Credits Checker (`snowflake_credits_checker.py`)

The `snowflake_credits_checker.py` script is a utility to verify your Snowflake connection and list available resources. This is particularly useful for initial setup, troubleshooting connection issues, or confirming the correct names for warehouses and databases before running other Snowflake-dependent scripts.

### Purpose
This script helps users:
*   Confirm successful authentication to their Snowflake account.
*   List all accessible warehouses.
*   List all accessible databases.
This information is crucial for correctly configuring other scripts that interact with Snowflake.

### Functionality
*   **Connection without specific context**: Establishes a basic connection to Snowflake using only user credentials and account identifier, without specifying a default warehouse or database. This allows it to query available resources.
*   **List Warehouses**: Executes `SHOW WAREHOUSES` to list all warehouses the connected user has access to.
*   **List Databases**: Executes `SHOW DATABASES` to list all databases the connected user has access to.

### Usage
1.  **Set up `.env`**: Ensure your `.env` file (in the project root) contains `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, and `SNOWFLAKE_ACCOUNT`.
2.  **Execute the Script**: Run the script from your terminal:
    ```bash
    python snowflake_credits_checker.py
    ```
3.  **Review Output**: Examine the output to identify the correct names for your desired warehouse and database, which can then be used to configure other scripts.

### Example
```
# python snowflake_credits_checker.py
============================================================
CHECKING AVAILABLE SNOWFLAKE RESOURCES
============================================================

✓ Available WAREHOUSES:
  - SALES_VISION_360
  - COMPUTE_WH

✓ Available DATABASES:
  - SNOWFLAKE
  - MYDATABASE

============================================================
Copy the correct names from above and update your script!
============================================================
```

## 5. CSV Downloader (`csv_download.py`)

The `csv_download.py` script is designed to extract data from a specified Snowflake table and save it as a local CSV file. This enables users to retrieve processed or raw data from Snowflake for further local analysis, backup, or integration with other tools.

### Purpose
The main purpose of this script is to download data from a Snowflake table to a local CSV file.

### Functionality
*   **Snowflake Connection**: Connects to Snowflake using environment variables for credentials and specified warehouse/database/schema.
*   **Query Execution**: Executes a SQL `SELECT` query to retrieve data from a specified table.
*   **Data Retrieval**: Fetches the query results directly into a Pandas DataFrame.
*   **CSV Export**: Saves the DataFrame content to a local CSV file at a user-defined path, automatically creating directories if they don't exist.

### Configuration
Similar to `snowflake_connector.py`, this script requires Snowflake credentials in a `.env` file. Additionally, it has specific configurations for the output file and the SQL query.

*   **`.env` file**:
    ```
    SNOWFLAKE_USER=your_snowflake_username
    SNOWFLAKE_PASSWORD=your_snowflake_password
    SNOWFLAKE_ACCOUNT=your_snowflake_account_identifier
    ```
*   **Script-specific configuration**:
    *   `output_path`: The full local path where the CSV file will be saved (e.g., `'C:\Users\...\ABS\modeling\SALES_TRANS.csv'`).
    *   `warehouse`: The Snowflake warehouse to use (e.g., `'SALES_VISION_360'`).
    *   `database`: The Snowflake database to connect to (e.g., `'MYDATABASE'`).
    *   `schema`: The Snowflake schema within the database (e.g., `'ABSSALESVISION360'`).
    *   `query`: The SQL `SELECT` statement to fetch data from Snowflake (e.g., `"SELECT * FROM MYDATABASE.ABSSALESVISION360.SALES_TRANS"`).

### Usage
1.  **Set up `.env`**: Ensure your `.env` file (in the project root) contains `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, and `SNOWFLAKE_ACCOUNT`.
2.  **Configure `output_path` and `query`**: Modify these variables in `csv_download.py` to specify where the CSV should be saved and which data to retrieve.
3.  **Execute the Script**: Run the script from your terminal:
    ```bash
    python csv_download.py
    ```

### Example
```
# python csv_download.py
Connected to Snowflake successfully!
Executing query...
Fetching data...
Writing 5000 rows to CSV...
✓ CSV file downloaded successfully to: C:\Users\6135532\OneDrive - Thomson Reuters Incorporated\Documents\GitHub\ABS\modeling\SALES_TRANS.csv
  - Total rows: 5000
  - Total columns: 24
Connection closed.
```

## 6. Troubleshooting

This section addresses common issues that may arise during data ingestion and preparation.

**1. Snowflake Connection Errors**
*   **Error Message**: `Snowflake query error: ...` or `Snowflake connection error: ...`
*   **Possible Causes**:
    *   Incorrect credentials (`SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_ACCOUNT`) in `.env`.
    *   Incorrect `warehouse`, `database`, or `schema` names in the Python script.
    *   Network issues or firewall restrictions preventing connection to Snowflake.
    *   Insufficient privileges for the specified user to access the warehouse, database, or schema.
*   **Solution**:
    1.  **Verify `.env`**: Double-check all credentials in your `.env` file.
    2.  **Use `snowflake_credits_checker.py`**: Run this script to confirm connectivity and list available Snowflake resources. This helps verify account details and resource names.
    3.  **Check Privileges**: Ensure your Snowflake user has the necessary `USAGE` and `SELECT` (for downloading) or `INSERT` (for uploading) privileges on the relevant database, schema, and tables. The dbt logs indicate `Insufficient privileges to operate on schema 'ABSSALESVISION360'`, which means the Snowflake user `Bhaumik16` needs `USAGE` privilege on the schema and `CREATE TABLE` or `INSERT` on tables within it.
    4.  **Network**: Consult your network administrator if firewall rules are suspected.

**2. File Not Found Errors (`csv_download.py`, `snowflake_connector.py`)**
*   **Error Message**: `Error: File not found at <path>`
*   **Possible Causes**:
    *   The `csv_path` or `output_path` variable in the script is incorrect or misspelled.
    *   The file does not exist at the specified location.
    *   Relative paths are used, and the script is executed from a different directory than expected.
*   **Solution**:
    1.  **Absolute Paths**: Use absolute paths for `csv_path` and `output_path` to avoid ambiguity.
    2.  **Verify Path**: Manually navigate to the specified path in your file explorer to confirm the file's existence and exact spelling.

**3. Web Scraping Issues (`sales_pipeline_scrapper.py`)**
*   **Error Message**: Script hangs, returns empty data, or encounters unexpected errors during scraping.
*   **Possible Causes**:
    *   Website layout changes: E-commerce sites frequently update their HTML structure, breaking selectors used by the scraper.
    *   IP blocking/CAPTCHA: Websites may detect scraping activity and block your IP address or require CAPTCHA verification.
    *   Rate limiting: Sending too many requests too quickly can lead to temporary blocks.
    *   Network issues.
*   **Solution**:
    1.  **Inspect Website**: Manually visit the target website (Amazon/Flipkart) and inspect the HTML structure using browser developer tools. Update CSS selectors in `extract_amazon` or `extract_flipkart` functions if the layout has changed.
    2.  **Increase Delays**: Increase the `time.sleep()` intervals between page requests (`random.uniform(X, Y)`) to reduce the rate of requests.
    3.  **Use Proxies/VPN**: If IP blocking is suspected, consider using a proxy service or VPN (though this project setup does not include proxy integration).
    4.  **Reduce Scope**: Decrease `pages` or `per_page_links` to reduce the scraping load.

**4. Data Type Mismatch During Upload (`snowflake_connector.py`)**
*   **Error Message**: Snowflake returns an error about incompatible data types during `write_pandas`.
*   **Possible Causes**:
    *   Data in the CSV column has a different format than what Snowflake expects for the inferred or existing table column.
    *   Mixed data types within a single column in the CSV.
*   **Solution**:
    1.  **Review CSV**: Open the CSV and inspect the problematic column for inconsistent data types (e.g., text in a numeric column).
    2.  **Pre-process DataFrame**: Before calling `write_pandas`, explicitly cast columns in your Pandas DataFrame to the desired data types using `df['column'].astype(type)`.

## 7. Glossary of Terms

*   **Snowflake**: A cloud-based data warehousing platform.
*   **Pandas DataFrame**: A two-dimensional, size-mutable, tabular data structure with labeled axes (rows and columns) in Python.
*   **Web Scraping**: The process of extracting data from websites using automated tools.
*   **Synthetic Data**: Artificially generated data that mimics the statistical properties of real data but does not contain any identifiable information from the original dataset.
*   **Environment Variables**: Variables that store configuration information (like API keys or database credentials) outside of the main codebase, enhancing security and portability.
*   **CSV (Comma Separated Values)**: A plain text file format for storing tabular data, where each line is a data record and each record consists of one or more fields, separated by commas.
*   **SQL (Structured Query Language)**: A domain-specific language used in programming and designed for managing data held in a relational database management system.
*   **Warehouse (Snowflake)**: A compute cluster in Snowflake that provides the necessary resources (CPU, memory, temporary storage) to perform queries.
*   **Database (Snowflake)**: A logical container for schema objects (tables, views, etc.) in Snowflake.
*   **Schema (Snowflake)**: A logical grouping of database objects, such as tables, views, and other database entities.

