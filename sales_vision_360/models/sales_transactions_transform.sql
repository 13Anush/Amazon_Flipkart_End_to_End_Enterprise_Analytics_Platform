{{
    config(
        materialized='table', 
        alias='SALES_TRANS'   
    )
}}

WITH TB AS (  
    SELECT  
        -- Keep as VARCHAR  
        "order_id" AS ORDER_ID,
          
        -- Convert datetime columns from VARCHAR to DATE  
        TRY_TO_DATE("order_datetime") AS ORDER_DATE,  
        TRY_TO_DATE("shipping_datetime") AS SHIPPING_DATE,
          
        -- Keep as VARCHAR  
        "customer_id" AS CUSTOMER_ID,  
        "customer_segment" AS CUSTOMER_SEGMENT,  
        "region" AS REGION,
          
        -- Renamed fields (VARCHAR)  
        "payment_mode" AS PAYMENT_MODE,  
        "sales_channel" SALES_CHANNEL,
          
        -- Replace NULL with blank space in product_title  
        COALESCE("product_title", ' ') AS PRODUCT_NAME,
          
        "source_marketplace" AS MARKETPLACE,
          
        -- Numeric fields  
        "quantity" AS QUANTITY,  
        "unit_price" UNIT_PRICE,  
        "discount_pct" AS DISCOUNT_PERCENTAGE,  
        "coupon_value" AS COUPON_PRICE,  
        "revenue" AS REVENUE,  
        "cost" AS COST,  
        "profit_margin" AS PROFIT_MARGIN,
          
        -- Transform rating: extract number and convert to FLOAT  
        CASE   
            WHEN "rating_on_product_page" IS NULL THEN 0  
            ELSE TRY_TO_NUMBER(REGEXP_SUBSTR("rating_on_product_page", '^[0-9.]+'), 10, 2)  
        END AS PRODUCT_RATING,
          
        -- Transform num_reviews: remove text and convert to NUMBER  
        CASE   
            WHEN "num_reviews" IS NULL THEN 0  
            ELSE TRY_TO_NUMBER(REPLACE(REPLACE(REGEXP_SUBSTR("num_reviews", '[0-9,]+'), ',', ''), ' ', ''))  
        END AS REVIEW_COUNT,
          
        -- Boolean fields  
        "is_returned" AS IS_RETURNED,  
        "is_first_time_buyer" AS IS_FIRST_TIME_BUYER,
          
        -- Renamed VARCHAR fields  
        "promo_channel" AS PROMOTION_CHANNEL,  
        "device" AS DEVICE_TYPE,
          
        -- Numeric field  
        "session_seconds" AS SESSION_DURATION_SECONDS,
          
        -- Renamed boolean and numeric fields  
        "loyalty_member" AS IS_LOYALTY_MEMBER,  
        "loyalty_points_earned" AS LOYALTY_POINTS_EARNED,  
        "shipping_days" AS SHIPPING_DAYS,
          
        -- VARCHAR field  
        COALESCE("return_reason", ' ') AS RETURN_REASON,
          
        -- Renamed VARCHAR fields  
        "_scrape_ts" AS SCRAPE_TIMESTAMP,  
        "url" AS PRODUCT_URL,

        -- SKEYS 
        MD5(ORDER_ID) AS ORDER_SKEY,
        MD5(CUSTOMER_ID) AS CUSTOMER_SKEY,
        MD5(CONCAT(PRODUCT_NAME, '_', PRODUCT_RATING)) AS PRODUCT_SKEY,
        MD5(CONCAT(SHIPPING_DATE, '_', RETURN_REASON)) AS SHIPPING_FULFILLMENT_SKEY,
        MD5(CONCAT(PROMOTION_CHANNEL, '_', COUPON_PRICE)) AS MARKETING_ENGAGEMENT_SKEY
          
    FROM {{source('sales','sales_transactions')}}
)  
SELECT * FROM TB