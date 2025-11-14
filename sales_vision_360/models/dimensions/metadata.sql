{{
    config(
        materialized='table', 
        alias='METADATA'   
    )
}}

SELECT 
    SCRAPE_TIMESTAMP,
    PRODUCT_URL
FROM {{ref("sales_transactions_transform")}}