
WITH source AS (

    SELECT *
    FROM {{ source('supply_chain_raw', 'raw_products') }}

),

cleaned AS (

    SELECT
        TRIM(product_id) AS product_id,
        TRIM(product_name) AS product_name,
        TRIM(category) AS category,
        TRIM(subcategory) AS subcategory,
        ROUND(unit_cost, 2) AS unit_cost,
        ROUND(selling_price, 2) AS selling_price,
        ROUND(weight_kg, 2) AS weight_kg,
        TRIM(supplier_id) AS supplier_id,
        CAST(reorder_level AS INTEGER) AS reorder_level,
        CAST(lead_time_days AS INTEGER) AS lead_time_days,
        CAST(is_active AS BOOLEAN) AS is_active

    FROM source

)

SELECT *
FROM cleaned
