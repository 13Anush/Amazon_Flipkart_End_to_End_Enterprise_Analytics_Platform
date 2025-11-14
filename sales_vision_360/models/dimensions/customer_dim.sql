{{
    config(
        materialized='table', 
        alias='CUSTOMER_DIM'   
    )
}}

SELECT 
    CUSTOMER_SKEY,
    CUSTOMER_ID,
    REGION,
    IS_LOYALTY_MEMBER,
    IS_FIRST_TIME_BUYER
FROM 
    {{ref("sales_transactions_transform")}}
