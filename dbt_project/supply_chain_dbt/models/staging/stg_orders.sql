
WITH source AS (

    SELECT *
    FROM {{ source('supply_chain_raw', 'raw_orders') }}

),

cleaned AS (

    SELECT
        TRIM(order_id) AS order_id,
        TRIM(customer_id) AS customer_id,
        CAST(order_date AS DATE) AS order_date,
        TRIM(product_id) AS product_id,
        TRIM(warehouse_id) AS warehouse_id,
        CAST(quantity AS INTEGER) AS quantity,
        ROUND(unit_price, 2) AS unit_price,
        ROUND(order_value, 2) AS order_value

    FROM source

)

SELECT *
FROM cleaned
