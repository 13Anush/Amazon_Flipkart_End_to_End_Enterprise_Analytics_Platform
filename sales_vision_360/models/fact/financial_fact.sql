{{
    config(
        materialized='table', 
        alias='SALES_FACT'   
    )
}}

WITH TB AS (
SELECT 
    ORDER_SKEY,
    CUSTOMER_SKEY,
    PRODUCT_SKEY,
    SHIPPING_FULFILLMENT_SKEY,
    MARKETING_ENGAGEMENT_SKEY,
    QUANTITY,
    UNIT_PRICE,
    DISCOUNT_PERCENTAGE,
    COUPON_PRICE,
    REVENUE,
    COST,
    PROFIT_MARGIN,
    LOYALTY_POINTS_EARNED
FROM {{ref("sales_transactions_transform")}})

SELECT * FROM TB