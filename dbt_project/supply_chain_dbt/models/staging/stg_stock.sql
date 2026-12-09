
WITH source AS (

    SELECT *
    FROM {{ source('supply_chain_raw', 'raw_stock') }}

),

cleaned AS (

    SELECT
        TRIM(product_id) AS product_id,
        TRIM(warehouse_id) AS warehouse_id,
        TRIM(warehouse_location) AS warehouse_location,
        CAST(stock_quantity AS INTEGER) AS stock_quantity,
        CAST(reserved_quantity AS INTEGER) AS reserved_quantity,
        CAST(available_quantity AS INTEGER) AS available_quantity,
        CAST(last_restock_date AS DATE) AS last_restock_date

    FROM source

)

SELECT *
FROM cleaned
