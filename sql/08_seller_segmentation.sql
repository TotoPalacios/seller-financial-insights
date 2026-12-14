WITH seller_metrics AS (
    SELECT
        oi.seller_id,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        SUM(oi.price) AS total_gmv
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id
),

monthly_activity AS (
    SELECT
        oi.seller_id,
        DATE_TRUNC(
            'month',
            CAST(o.order_purchase_timestamp AS TIMESTAMP)
        ) AS month
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id, month
),

activity AS (
    SELECT
        seller_id,
        COUNT(*) AS active_months,
        DATE_DIFF(
            'month',
            MIN(month),
            MAX(month)
        ) + 1 AS activity_span_months
    FROM monthly_activity
    GROUP BY seller_id
),

combined AS (
    SELECT
        sm.seller_id,
        sm.total_orders,
        ROUND(sm.total_gmv, 2) AS total_gmv,
        a.active_months,
        a.activity_span_months,
        ROUND(
            100.0 * a.active_months
            / NULLIF(a.activity_span_months, 0),
            2
        ) AS activity_rate
    FROM seller_metrics sm
    JOIN activity a
        ON sm.seller_id = a.seller_id
),

segmented AS (
    SELECT
        *,
        NTILE(4) OVER (ORDER BY total_gmv) AS gmv_quartile
    FROM combined
)

SELECT *
FROM segmented
ORDER BY gmv_quartile, total_gmv DESC;
