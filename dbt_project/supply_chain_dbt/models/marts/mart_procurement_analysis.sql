
WITH procurement AS (

    SELECT *
    FROM {{ ref('stg_procurement') }}

),

products AS (

    SELECT *
    FROM {{ ref('stg_products') }}

),

suppliers AS (

    SELECT *
    FROM {{ ref('stg_suppliers') }}

),

procurement_analysis AS (

    SELECT
        DATE_TRUNC('month', p.procurement_date)::DATE AS procurement_month,

        p.product_id,
        pr.product_name,
        pr.category,

        p.supplier_id,
        s.supplier_name,

        p.warehouse_id,

        COUNT(p.procurement_id) AS total_purchase_orders,

        SUM(p.quantity_ordered) AS total_quantity_ordered,

        ROUND(SUM(p.total_cost), 2) AS total_procurement_cost,

        ROUND(AVG(p.unit_cost), 2) AS average_unit_cost,

        COUNT(CASE
            WHEN p.procurement_status = 'Completed' THEN 1
        END) AS completed_orders,

        COUNT(CASE
            WHEN p.procurement_status = 'Pending' THEN 1
        END) AS pending_orders

    FROM procurement p

    LEFT JOIN products pr
        ON p.product_id = pr.product_id

    LEFT JOIN suppliers s
        ON p.supplier_id = s.supplier_id

    GROUP BY
        procurement_month,
        p.product_id,
        pr.product_name,
        pr.category,
        p.supplier_id,
        s.supplier_name,
        p.warehouse_id

)

SELECT *
FROM procurement_analysis
