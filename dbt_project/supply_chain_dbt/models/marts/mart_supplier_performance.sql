
WITH procurement AS (

    SELECT *
    FROM {{ ref('stg_procurement') }}

),

suppliers AS (

    SELECT *
    FROM {{ ref('stg_suppliers') }}

),

supplier_analysis AS (

    SELECT
        s.supplier_id,
        s.supplier_name,
        s.country,
        s.supplier_rating,
        s.payment_terms_days,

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

    FROM suppliers s

    LEFT JOIN procurement p
        ON s.supplier_id = p.supplier_id

    GROUP BY
        s.supplier_id,
        s.supplier_name,
        s.country,
        s.supplier_rating,
        s.payment_terms_days

)

SELECT *
FROM supplier_analysis
