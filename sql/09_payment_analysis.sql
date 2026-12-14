SELECT
    op.payment_type,
    COUNT(*) AS total_payment_records,
    COUNT(DISTINCT op.order_id) AS total_orders,
    ROUND(SUM(op.payment_value), 2) AS total_payment_value,
    ROUND(AVG(op.payment_value), 2) AS avg_payment_value,
    ROUND(
        100.0 * SUM(op.payment_value)
        / SUM(SUM(op.payment_value)) OVER (),
        2
    ) AS payment_value_percentage
FROM order_payments op
JOIN orders o
    ON op.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY op.payment_type
ORDER BY total_payment_value DESC;
