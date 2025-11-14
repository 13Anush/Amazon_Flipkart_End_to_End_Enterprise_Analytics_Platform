# Sales Vision 360 dbt Project

This dbt project serves as the **core data transformation layer** for the **Sales Vision 360** analytics and machine learning ecosystem. Its primary function is to ingest raw sales transaction data from Snowflake, apply a series of cleaning, standardization, and enrichment transformations, and then structure it into a robust data model. This curated data powers downstream processes such as sales forecasting, customer segmentation, and churn prediction, enabling comprehensive insights into sales performance.

The project transforms raw `sales_transactions` data into a central `SALES_TRANS` table, from which several dimensional models (`CUSTOMER_DIM`, `MARKETING_ENGAGEMENT_DIM`, `METADATA`, `ORDER_DIM`, `PRODUCT_DIM`, `SHIPPING_FULFILLMENT_DIM`) and a `SALES_FACT` table are derived.

## Quick Start

To get started with this dbt project, ensure you have dbt installed and configured with your Snowflake profile.

1.  **Run all models**:
    ```bash
    dbt run
    ```
    This command will execute all transformations, creating or updating the `SALES_TRANS` table, dimension tables, and the `SALES_FACT` table in your Snowflake warehouse.

2.  **Run all tests**:
    ```bash
    dbt test
    ```
    This command will execute predefined data quality tests to ensure the integrity and consistency of the transformed data.

## Comprehensive Documentation

For detailed information on the data models, transformations, and advanced usage of this dbt project, please refer to the **[dbt Data Transformation Guide](/docs/dbt_guide.md)**. This guide provides in-depth explanations of each model, column definitions, transformation logic, and best practices for extending the data pipeline.