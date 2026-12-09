
WITH source AS (

    SELECT *
    FROM {{ source('supply_chain_raw', 'raw_suppliers') }}

),

cleaned AS (

    SELECT
        TRIM(supplier_id) AS supplier_id,
        TRIM(supplier_name) AS supplier_name,
        TRIM(country) AS country,
        ROUND(supplier_rating, 2) AS supplier_rating,
        CAST(payment_terms_days AS INTEGER) AS payment_terms_days,
        CAST(is_active AS BOOLEAN) AS is_active

    FROM source

)

SELECT *
FROM cleaned
