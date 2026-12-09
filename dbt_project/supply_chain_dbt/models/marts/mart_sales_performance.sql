
WITH orders AS (

    SELECT *
    FROM {{ ref('stg_orders') }}

),

sales AS (

    SELECT
        DATE_TRUNC('month', order_date)::DATE AS sales_month,
        product_id,
        warehouse_id,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(quantity) AS total_quantity_sold,
        ROUND(SUM(order_value), 2) AS total_revenue,
        ROUND(SUM(quantity * unit_price), 2) AS calculated_revenue,
        ROUND(AVG(order_value), 2) AS average_order_value

    FROM orders

    GROUP BY
        sales_month,
        product_id,
        warehouse_id

)

SELECT *
FROM sales
