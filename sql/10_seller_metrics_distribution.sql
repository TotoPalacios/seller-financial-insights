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
    GROUP BY oi.seller_id, month
),

seller_metrics AS (
    SELECT
        seller_id,
        SUM(monthly_orders) AS total_orders,
        SUM(monthly_gmv) AS total_gmv,
        COUNT(*) AS active_months,
        DATE_DIFF('month', MIN(month), MAX(month)) + 1 AS activity_span_months
    FROM seller_monthly
    GROUP BY seller_id
),

final_metrics AS (
    SELECT
        *,
        100.0 * active_months
        / NULLIF(activity_span_months, 0) AS activity_rate
    FROM seller_metrics
)

SELECT
    COUNT(*) AS total_sellers,
    ROUND(AVG(total_gmv), 2) AS avg_gmv,
    ROUND(MEDIAN(total_gmv), 2) AS median_gmv,
    ROUND(AVG(total_orders), 2) AS avg_orders,
    ROUND(MEDIAN(total_orders), 2) AS median_orders,
    ROUND(AVG(active_months), 2) AS avg_active_months,
    ROUND(MEDIAN(active_months), 2) AS median_active_months,
    ROUND(AVG(activity_rate), 2) AS avg_activity_rate,
    ROUND(MEDIAN(activity_rate), 2) AS median_activity_rate
FROM final_metrics;
