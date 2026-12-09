import duckdb
from pathlib import Path

# Chemins du projet
ROOT = Path(__file__).resolve().parents[1]
DATA_FOLDER = ROOT / "data" / "raw"
DB_PATH = ROOT / "warehouse" / "supply_chain.duckdb"

# Connexion à DuckDB
con = duckdb.connect(str(DB_PATH))

# Fichiers à importer
files = {
    "raw_orders": "customer_orders.csv",
    "raw_products": "product_catalog.csv",
    "raw_suppliers": "supplier_registry.csv",
    "raw_stock": "warehouse_stock.csv",
    "raw_deliveries": "delivery_tracking.csv",
    "raw_procurement": "procurement_records.csv"
}

# Importation des CSV
for table_name, filename in files.items():
    csv_path = (DATA_FOLDER / filename).as_posix()

    con.execute(f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT *
        FROM read_csv_auto('{csv_path}')
    """)

    count = con.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name} : {count} lignes importées")

con.close()

print("\nBase DuckDB créée avec succès !")