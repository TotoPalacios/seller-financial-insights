WITH seller_monthly AS (
    SELECT
        oi.seller_id,
        DATE_TRUNC(
            'month',
            CAST(o.order_purchase_timestamp AS TIMESTAMP)
        ) AS month,
        COUNT(DISTINCT oi.order_id) AS monthly_orders,
        SUM(oi.price) AS monthly_gmv
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY
        oi.seller_id,
        month
),

seller_metrics AS (
    SELECT
        seller_id,
        SUM(monthly_orders) AS total_orders,
        ROUND(SUM(monthly_gmv), 2) AS total_gmv,
        -- cuento solamente los meses en los que el vendedor tuvo ventas
        COUNT(*) AS active_months,
        ROUND(AVG(monthly_gmv), 2) AS avg_monthly_gmv,
        MIN(month) AS first_active_month,
        MAX(month) AS last_active_month,
        -- calculo el periodo entre su primera y ultima actividad
        DATE_DIFF(
            'month',
            MIN(month),
            MAX(month)
        ) + 1 AS activity_span_months
    FROM seller_monthly
    GROUP BY seller_id
)

SELECT
    *,
    -- comparo los meses activos con el periodo total observado
    -- para tener una medida de recurrencia
    ROUND(
        active_months * 100.0 / activity_span_months,
        2
    ) AS activity_rate
FROM seller_metrics
ORDER BY total_gmv DESC;
