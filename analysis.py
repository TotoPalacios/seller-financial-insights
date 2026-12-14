from pathlib import Path
import duckdb

# agarro la ruta del proyecto para no depender de desde donde ejecuto el script
PROJECT_DIR = Path(__file__).resolve().parent
SQL_DIR = PROJECT_DIR / "sql"
db_path = PROJECT_DIR / "olist.duckdb"
base = PROJECT_DIR / "data" / "raw"


def load_sql(filename: str) -> str:
    return (SQL_DIR / filename).read_text(encoding="utf-8")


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
result = con.execute(load_sql("01_orders_overview.sql")).df()

# reviso como se distribuyen los pedidos segun su estado
# esto me permite separar las operaciones completadas de las que no
result = con.execute(load_sql("02_order_status_distribution.sql")).df()

# calculo el gmv por vendedor tomando solamente pedidos entregados
# tambien miro la cantidad de pedidos y articulos para tener contexto
result = con.execute(load_sql("03_seller_performance.sql")).df()

# miro los principales vendedores y algunas estadisticas generales
print("\nGMV POR VENDEDOR")
print(result.head(10))

print("\nRESUMEN GENERAL")
print(result.describe())

# ordeno los vendedores por gmv para medir que tan concentradas estan las ventas
# la idea es ver cuantos vendedores explican la mayor parte del volumen
result = con.execute(load_sql("04_seller_pareto.sql")).df()

# comparo la participacion del 20% de vendedores con el gmv total
# tambien identifico cuantos hacen falta para llegar al 80%
print("\nANALISIS PARETO")
print(result.head(10).to_string(index=False))

top_20 = result.head(int(len(result) * 0.20))
top_20_share = (top_20["gmv"].sum() / result["gmv"].sum()) * 100

# busco el primer vendedor con el que se alcanza o supera el 80% acumulado
sellers_80 = result[result["cumulative_gmv_percentage"] >= 80].iloc[0]

# analizo como evoluciona el volumen comercial mes a mes
# incluyo pedidos, vendedores activos y valor promedio por pedido
result = con.execute(load_sql("05_monthly_performance.sql")).df()

# miro la evolucion completa para detectar tendencias y cambios de actividad
print("\nEVOLUCION MENSUAL")
print(result.to_string(index=False))

# paso de una mirada general de la plataforma a una mirada individual por vendedor
# quiero medir cuanto venden y con que frecuencia mantienen actividad
result = con.execute(load_sql("06_seller_recurrence.sql")).df()

# reviso los vendedores con mayor gmv y su comportamiento a lo largo del tiempo
print("\nRECURRENCIA DE VENDEDORES")
print(result.head(20).to_string(index=False))

# divido a los vendedores en cuatro grupos segun su nivel de gmv
# despues comparo el volumen de ventas y la recurrencia de cada grupo
result = con.execute(load_sql("07_seller_segmentation_summary.sql")).df()

# comparo los grupos para ver si un mayor nivel de ventas
# tambien esta asociado a una actividad mas recurrente
print("\nSELLER SEGMENTATION")
print(result.to_string(index=False))

# reviso que medios de pago concentran mayor volumen de transacciones
result = con.execute(load_sql("09_payment_analysis.sql")).df()

print("\nPAYMENT ANALYSIS")
print(result.to_string(index=False))

# reviso como se distribuyen las metricas entre los vendedores
# quiero comparar los promedios con las medianas para detectar diferencias
result = con.execute(load_sql("10_seller_metrics_distribution.sql")).df()

print("\nSELLER METRICS DISTRIBUTION")
print(result.to_string(index=False))

# calculo algunos percentiles para entender mejor la distribucion del gmv
# y la cantidad de pedidos entre vendedores
result = con.execute(load_sql("11_seller_percentiles.sql")).df()

print("\nSELLER PERCENTILES")
print(result.to_string(index=False))

# exporto las metricas principales de cada vendedor
output_dir = PROJECT_DIR / "data" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

exports = [
    ("03_seller_performance.sql", "seller_performance.csv"),
    ("05_monthly_performance.sql", "monthly_performance.csv"),
    ("04_seller_pareto.sql", "seller_pareto.csv"),
    ("06_seller_recurrence.sql", "seller_recurrence.csv"),
    ("08_seller_segmentation.sql", "seller_segmentation.csv"),
    ("09_payment_analysis.sql", "payment_analysis.csv"),
]

for sql_file, csv_name in exports:
    df = con.execute(load_sql(sql_file)).df()
    output_path = output_dir / csv_name
    df.to_csv(output_path, index=False)
    print(f"\nArchivo exportado: {output_path}")
