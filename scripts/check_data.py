
import pandas as pd
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / "data" / "raw"

files = {
    "orders": "customer_orders.csv",
    "products": "product_catalog.csv",
    "suppliers": "supplier_registry.csv",
    "stock": "warehouse_stock.csv",
    "deliveries": "delivery_tracking.csv",
    "procurement": "procurement_records.csv"
}

data = {}

print("===== DATA QUALITY CHECK =====")

for key, filename in files.items():
    df = pd.read_csv(folder / filename)
    data[key] = df

    print(f"\n{filename}")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Missing values:", df.isna().sum().sum())
    print("Duplicate rows:", df.duplicated().sum())

orders = data["orders"]
products = data["products"]
suppliers = data["suppliers"]
stock = data["stock"]
deliveries = data["deliveries"]
procurement = data["procurement"]

print("\n===== RELATIONSHIP CHECKS =====")

checks = {
    "Orders -> Products": orders["product_id"].isin(products["product_id"]).all(),
    "Orders -> Warehouses": orders["warehouse_id"].isin(stock["warehouse_id"]).all(),
    "Deliveries -> Orders": deliveries["order_id"].isin(orders["order_id"]).all(),
    "Procurement -> Products": procurement["product_id"].isin(products["product_id"]).all(),
    "Procurement -> Suppliers": procurement["supplier_id"].isin(suppliers["supplier_id"]).all(),
    "Stock -> Products": stock["product_id"].isin(products["product_id"]).all()
}

for name, result in checks.items():
    print(name, ":", "OK" if result else "ERROR")

print("\n===== FINANCIAL CHECK =====")

amounts_ok = (
    orders["order_value"].round(2)
    == (orders["quantity"] * orders["unit_price"]).round(2)
).all()

print("Order amounts:", "OK" if amounts_ok else "ERROR")

print("\n===== CHECK COMPLETED =====")
