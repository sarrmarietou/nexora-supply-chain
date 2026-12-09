
WITH source AS (

    SELECT *
    FROM {{ source('supply_chain_raw', 'raw_procurement') }}

),

cleaned AS (

    SELECT
        TRIM(procurement_id) AS procurement_id,
        TRIM(supplier_id) AS supplier_id,
        TRIM(product_id) AS product_id,
        TRIM(warehouse_id) AS warehouse_id,
        CAST(procurement_date AS DATE) AS procurement_date,
        CAST(quantity_ordered AS INTEGER) AS quantity_ordered,
        ROUND(unit_cost, 2) AS unit_cost,
        TRIM(procurement_status) AS procurement_status,
        ROUND(total_cost, 2) AS total_cost

    FROM source

)

SELECT *
FROM cleaned
