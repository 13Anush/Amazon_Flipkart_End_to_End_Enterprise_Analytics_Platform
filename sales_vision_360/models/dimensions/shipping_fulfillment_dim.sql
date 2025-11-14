{{
    config(
        materialized='table', 
        alias='SHIPPING_FULFILLMENT_DIM'   
    )
}}

SELECT
    SHIPPING_FULFILLMENT_SKEY,
    SHIPPING_DATE,
    SHIPPING_DAYS,
    IS_RETURNED,
    RETURN_REASON
FROM {{ref("sales_transactions_transform")}}