{{
    config(
        materialized='table', 
        alias='ORDER_DIM'   
    )
}}

SELECT 
    ORDER_SKEY,
    ORDER_ID,
    ORDER_DATE,
    SALES_CHANNEL,
    MARKETPLACE,
    PAYMENT_MODE,
    DEVICE_TYPE
FROM {{ref("sales_transactions_transform")}}