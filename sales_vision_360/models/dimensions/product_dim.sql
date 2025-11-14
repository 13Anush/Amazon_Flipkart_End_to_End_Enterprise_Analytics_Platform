{{
    config(
        materialized='table', 
        alias='PRODUCT_DIM'   
    )
}}

SELECT
    PRODUCT_SKEY,
    PRODUCT_NAME,
    PRODUCT_RATING,
    REVIEW_COUNT,
    PRODUCT_URL
FROM {{ref("sales_transactions_transform")}}