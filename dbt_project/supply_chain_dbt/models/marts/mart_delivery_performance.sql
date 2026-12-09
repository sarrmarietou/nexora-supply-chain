
WITH deliveries AS (

    SELECT *
    FROM {{ ref('stg_deliveries') }}

),

delivery_analysis AS (

    SELECT
        carrier,

        COUNT(*) AS total_deliveries,

        COUNT(CASE
            WHEN delivery_status = 'Delivered' THEN 1
        END) AS delivered_count,

        COUNT(CASE
            WHEN delivery_status = 'Delayed' THEN 1
        END) AS delayed_count,

        COUNT(CASE
            WHEN delivery_status = 'In Transit' THEN 1
        END) AS in_transit_count,

        COUNT(CASE
            WHEN delivery_status = 'Cancelled' THEN 1
        END) AS cancelled_count,

        ROUND(AVG(
            CASE
                WHEN delivery_status = 'Delivered'
                THEN DATE_DIFF('day', shipping_date, delivery_date)
            END
        ), 2) AS average_delivery_days,

        ROUND(AVG(delivery_delay_days), 2) AS average_delay_days,

        ROUND(SUM(shipping_cost), 2) AS total_shipping_cost

    FROM deliveries

    GROUP BY carrier

)

SELECT *
FROM delivery_analysis
