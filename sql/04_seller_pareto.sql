WITH seller_gmv AS (
    SELECT
        oi.seller_id,
        SUM(oi.price) AS gmv
    FROM order_items oi
    JOIN orders o
        ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id
),

ranked AS (
    SELECT
        seller_id,
        gmv,
        -- asigno un ranking a cada vendedor segun su gmv
        ROW_NUMBER() OVER (
            ORDER BY gmv DESC, seller_id
        ) AS seller_rank,
        COUNT(*) OVER () AS total_sellers,
        SUM(gmv) OVER () AS total_gmv,
        -- acumulo el gmv para calcular que porcentaje representan los vendedores
        -- a medida que avanzo en el ranking
        SUM(gmv) OVER (
            ORDER BY gmv DESC, seller_id
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_gmv
    FROM seller_gmv
)

SELECT
    seller_id,
    ROUND(gmv, 2) AS gmv,
    seller_rank,
    ROUND(
        100.0 * seller_rank / total_sellers, 2
    ) AS seller_percentage,
    ROUND(
        100.0 * cumulative_gmv / total_gmv, 2
    ) AS cumulative_gmv_percentage
FROM ranked
ORDER BY seller_rank;
