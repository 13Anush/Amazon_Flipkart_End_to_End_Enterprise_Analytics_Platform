{{
    config(
        materialized='table', 
        alias='MARKETING_ENGAGEMENT_DIM'   
    )
}}

SELECT 
    MARKETING_ENGAGEMENT_SKEY,
    PROMOTION_CHANNEL,
    SESSION_DURATION_SECONDS,
    COUPON_PRICE,
    DISCOUNT_PERCENTAGE
FROM {{ref("sales_transactions_transform")}}