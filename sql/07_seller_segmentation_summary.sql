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
        DATE_TRUNC('month', CAST(o.order_purchase_timestamp AS TIMESTAMP)) AS month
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
        sm.*,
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
        -- NTILE divide los vendedores en cuatro grupos de tamaño similar
        -- tomando como criterio el gmv de menor a mayor
        NTILE(4) OVER (ORDER BY total_gmv) AS gmv_quartile
    FROM combined
)

SELECT
    gmv_quartile,
    COUNT(*) AS total_sellers,
    ROUND(AVG(total_gmv), 2) AS avg_gmv,
    ROUND(AVG(total_orders), 2) AS avg_orders,
    ROUND(AVG(active_months), 2) AS avg_active_months,
    ROUND(AVG(activity_rate), 2) AS avg_activity_rate
FROM segmented
GROUP BY gmv_quartile
ORDER BY gmv_quartile;
