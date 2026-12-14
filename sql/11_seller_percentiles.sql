WITH seller_metrics AS (
    SELECT
        oi.seller_id,
        SUM(oi.price) AS total_gmv,
        COUNT(DISTINCT oi.order_id) AS total_orders
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id
)

SELECT
    ROUND(QUANTILE_CONT(total_gmv, 0.25), 2) AS gmv_p25,
    ROUND(QUANTILE_CONT(total_gmv, 0.50), 2) AS gmv_p50,
    ROUND(QUANTILE_CONT(total_gmv, 0.75), 2) AS gmv_p75,
    ROUND(QUANTILE_CONT(total_orders, 0.25), 2) AS orders_p25,
    ROUND(QUANTILE_CONT(total_orders, 0.50), 2) AS orders_p50,
    ROUND(QUANTILE_CONT(total_orders, 0.75), 2) AS orders_p75
FROM seller_metrics;
