
WITH stock AS (

    SELECT *
    FROM {{ ref('stg_stock') }}

),

products AS (

    SELECT *
    FROM {{ ref('stg_products') }}

),

inventory AS (

    SELECT
        s.product_id,
        p.product_name,
        p.category,
        s.warehouse_id,
        s.warehouse_location,
        s.stock_quantity,
        s.reserved_quantity,
        s.available_quantity,
        p.reorder_level,
        s.last_restock_date,

        CASE
            WHEN s.available_quantity = 0 THEN 'Out of Stock'
            WHEN s.available_quantity <= p.reorder_level THEN 'Low Stock'
            ELSE 'Healthy Stock'
        END AS stock_status,

        CASE
            WHEN s.available_quantity <= p.reorder_level THEN 1
            ELSE 0
        END AS reorder_alert

    FROM stock s

    LEFT JOIN products p
        ON s.product_id = p.product_id

)

SELECT *
FROM inventory
