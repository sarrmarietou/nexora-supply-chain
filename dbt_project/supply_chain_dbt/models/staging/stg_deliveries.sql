
WITH source AS (

    SELECT *
    FROM {{ source('supply_chain_raw', 'raw_deliveries') }}

),

cleaned AS (

    SELECT
        TRIM(delivery_id) AS delivery_id,
        TRIM(order_id) AS order_id,
        TRIM(carrier) AS carrier,
        CAST(shipping_date AS DATE) AS shipping_date,
        CAST(delivery_date AS DATE) AS delivery_date,
        TRIM(delivery_status) AS delivery_status,
        ROUND(shipping_cost, 2) AS shipping_cost,
        CAST(delivery_delay_days AS INTEGER) AS delivery_delay_days

    FROM source

)

SELECT *
FROM cleaned
