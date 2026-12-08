from pathlib import Path
import duckdb

# agarro la ruta del proyecto para no depender de desde donde ejecuto el script
PROJECT_DIR = Path(__file__).resolve().parent
db_path = PROJECT_DIR / "olist.duckdb"
base = PROJECT_DIR / "data" / "raw"

# me conecto a duckdb y dejo la base lista para trabajar
con = duckdb.connect(str(db_path))

# cargo los csv como vistas, asi puedo consultarlos directamente desde sql
con.execute(f"""
CREATE OR REPLACE VIEW orders AS
SELECT * FROM read_csv_auto('{(base / "olist_orders_dataset.csv").as_posix()}');

CREATE OR REPLACE VIEW order_items AS
SELECT * FROM read_csv_auto('{(base / "olist_order_items_dataset.csv").as_posix()}');

CREATE OR REPLACE VIEW order_payments AS
SELECT * FROM read_csv_auto('{(base / "olist_order_payments_dataset.csv").as_posix()}');

CREATE OR REPLACE VIEW sellers AS
SELECT * FROM read_csv_auto('{(base / "olist_sellers_dataset.csv").as_posix()}');
""")

# chequeo que las vistas se hayan creado correctamente
print(con.execute("SHOW TABLES").df())


# primero reviso el volumen general de pedidos y clientes registrados
query = """
SELECT
    COUNT(*) AS total_orders,
    COUNT(DISTINCT order_id) AS unique_orders,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM orders;
"""

# ejecuto la consulta y guardo el resultado en un dataframe
result = con.execute(query).df()


# reviso como se distribuyen los pedidos segun su estado
# esto me permite separar las operaciones completadas de las que no
query = """
SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;
"""

result = con.execute(query).df()


# calculo el gmv por vendedor tomando solamente pedidos entregados
# tambien miro la cantidad de pedidos y articulos para tener contexto
query = """
SELECT
    oi.seller_id,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(*) AS total_items,
    ROUND(SUM(oi.price), 2) AS total_gmv,
    ROUND(AVG(oi.price), 2) AS avg_item_value

FROM order_items oi

JOIN orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY oi.seller_id

ORDER BY total_gmv DESC;
"""

result = con.execute(query).df()

# miro los principales vendedores y algunas estadisticas generales
print("\nGMV POR VENDEDOR")
print(result.head(10))

print("\nRESUMEN GENERAL")
print(result.describe())


# ordeno los vendedores por gmv para medir que tan concentradas estan las ventas
# la idea es ver cuantos vendedores explican la mayor parte del volumen
query = """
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
"""

result = con.execute(query).df()

# comparo la participacion del 20% de vendedores con el gmv total
# tambien identifico cuantos hacen falta para llegar al 80%
print("\nANALISIS PARETO")

print(result.head(10).to_string(index=False))

top_20 = result.head(
    int(len(result) * 0.20)
)

top_20_share = (
    top_20["gmv"].sum() / result["gmv"].sum()
) * 100

# busco el primer vendedor con el que se alcanza o supera el 80% acumulado
sellers_80 = result[
    result["cumulative_gmv_percentage"] >= 80
].iloc[0]


# analizo como evoluciona el volumen comercial mes a mes
# incluyo pedidos, vendedores activos y valor promedio por pedido
query = """
SELECT
    DATE_TRUNC(
        'month',
        CAST(o.order_purchase_timestamp AS TIMESTAMP)
    ) AS month,

    COUNT(DISTINCT oi.order_id) AS total_orders,

    COUNT(DISTINCT oi.seller_id) AS active_sellers,

    ROUND(SUM(oi.price), 2) AS monthly_gmv,

    ROUND(
        SUM(oi.price) / COUNT(DISTINCT oi.order_id),
        2
    ) AS avg_order_value

FROM order_items oi

JOIN orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY month

ORDER BY month;
"""

result = con.execute(query).df()

# miro la evolucion completa para detectar tendencias y cambios de actividad
print("\nEVOLUCION MENSUAL")
print(result.to_string(index=False))


# paso de una mirada general de la plataforma a una mirada individual por vendedor
# quiero medir cuanto venden y con que frecuencia mantienen actividad
query = """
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
"""

result = con.execute(query).df()

# reviso los vendedores con mayor gmv y su comportamiento a lo largo del tiempo
print("\nRECURRENCIA DE VENDEDORES")
print(result.head(20).to_string(index=False))


# divido a los vendedores en cuatro grupos segun su nivel de gmv
# despues comparo el volumen de ventas y la recurrencia de cada grupo
query = """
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
ORDER BY gmv_quartile
"""

result = con.execute(query).df()

# comparo los grupos para ver si un mayor nivel de ventas
# tambien esta asociado a una actividad mas recurrente
print("\nSELLER SEGMENTATION")
print(result.to_string(index=False))

# reviso que medios de pago concentran mayor volumen de transacciones
query = """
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
"""

result = con.execute(query).df()

print("\nPAYMENT ANALYSIS")
print(result.to_string(index=False))


# reviso como se distribuyen las metricas entre los vendedores
# quiero comparar los promedios con las medianas para detectar diferencias
query = """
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
"""

result = con.execute(query).df()

print("\nSELLER METRICS DISTRIBUTION")
print(result.to_string(index=False))


# calculo algunos percentiles para entender mejor la distribucion del gmv
# y la cantidad de pedidos entre vendedores
query = """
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
"""

result = con.execute(query).df()

print("\nSELLER PERCENTILES")
print(result.to_string(index=False))

# exporto las metricas principales de cada vendedor

seller_performance_query = """
SELECT
    oi.seller_id,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(*) AS total_items,
    ROUND(SUM(oi.price), 2) AS total_gmv,
    ROUND(AVG(oi.price), 2) AS avg_item_value

FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY oi.seller_id
ORDER BY total_gmv DESC
"""

seller_performance = con.execute(seller_performance_query).df()

output_path = PROJECT_DIR / "data" / "processed" / "seller_performance.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)

seller_performance.to_csv(output_path, index=False)

print(f"\nArchivo exportado: {output_path}")

# exporto la evolucion mensual de la actividad comercial

monthly_performance_query = """
SELECT
    DATE_TRUNC(
        'month',
        CAST(o.order_purchase_timestamp AS TIMESTAMP)
    ) AS month,

    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(DISTINCT oi.seller_id) AS active_sellers,
    ROUND(SUM(oi.price), 2) AS monthly_gmv,

    ROUND(
        SUM(oi.price) / COUNT(DISTINCT oi.order_id),
        2
    ) AS avg_order_value

FROM order_items oi

JOIN orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY month
ORDER BY month
"""

monthly_performance = con.execute(monthly_performance_query).df()

output_path = PROJECT_DIR / "data" / "processed" / "monthly_performance.csv"
monthly_performance.to_csv(output_path, index=False)

print(f"\nArchivo exportado: {output_path}")

# exporto el ranking de vendedores y la concentracion del gmv

seller_pareto_query = """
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

        ROW_NUMBER() OVER (
            ORDER BY gmv DESC, seller_id
        ) AS seller_rank,

        COUNT(*) OVER () AS total_sellers,
        SUM(gmv) OVER () AS total_gmv,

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
ORDER BY seller_rank
"""

seller_pareto = con.execute(seller_pareto_query).df()

output_path = PROJECT_DIR / "data" / "processed" / "seller_pareto.csv"
seller_pareto.to_csv(output_path, index=False)

print(f"\nArchivo exportado: {output_path}")


# exporto las metricas de actividad y recurrencia por vendedor

seller_recurrence_query = """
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
        ROUND(SUM(monthly_gmv), 2) AS total_gmv,
        COUNT(*) AS active_months,
        ROUND(AVG(monthly_gmv), 2) AS avg_monthly_gmv,
        MIN(month) AS first_active_month,
        MAX(month) AS last_active_month,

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
    ROUND(
        active_months * 100.0 / activity_span_months,
        2
    ) AS activity_rate

FROM seller_metrics
ORDER BY total_gmv DESC
"""

seller_recurrence = con.execute(seller_recurrence_query).df()

output_path = PROJECT_DIR / "data" / "processed" / "seller_recurrence.csv"
seller_recurrence.to_csv(output_path, index=False)

print(f"\nArchivo exportado: {output_path}")


# exporto las metricas individuales y el segmento de cada vendedor

seller_segmentation_query = """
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
ORDER BY gmv_quartile, total_gmv DESC
"""

seller_segmentation = con.execute(seller_segmentation_query).df()

output_path = PROJECT_DIR / "data" / "processed" / "seller_segmentation.csv"
seller_segmentation.to_csv(output_path, index=False)

print(f"\nArchivo exportado: {output_path}")


# exporto el analisis de medios de pago

payment_analysis_query = """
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
ORDER BY total_payment_value DESC
"""

payment_analysis = con.execute(payment_analysis_query).df()

output_path = PROJECT_DIR / "data" / "processed" / "payment_analysis.csv"
payment_analysis.to_csv(output_path, index=False)

print(f"\nArchivo exportado: {output_path}")

