
from pathlib import Path
import numpy as np
import pandas as pd

# ============================================================
# NEXORA SUPPLY - SUPPLY CHAIN INTELLIGENCE
# Synthetic data generator
# ============================================================

rng = np.random.default_rng(42)

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = pd.Timestamp("2024-01-01")
END_DATE = pd.Timestamp("2026-12-04")

# ------------------------------------------------------------
# 1. SUPPLIERS
# ------------------------------------------------------------

supplier_ids = [f"SUP-{i:03d}" for i in range(1, 31)]

countries = [
    "France", "Allemagne", "Espagne", "Italie",
    "Belgique", "Pays-Bas", "Portugal", "Pologne"
]

suppliers = pd.DataFrame({
    "supplier_id": supplier_ids,
    "supplier_name": [f"Supplier {i:02d}" for i in range(1, 31)],
    "country": rng.choice(countries, 30),
    "supplier_rating": rng.uniform(2.5, 5.0, 30).round(2),
    "payment_terms_days": rng.choice([30, 45, 60, 90], 30),
    "is_active": rng.choice([True, False], 30, p=[0.9, 0.1])
})

# ------------------------------------------------------------
# 2. PRODUCT CATALOG
# ------------------------------------------------------------

product_ids = [f"PRD-{i:04d}" for i in range(1, 201)]

categories = {
    "Électronique": ["Accessoires", "Informatique", "Audio"],
    "Maison": ["Cuisine", "Décoration", "Entretien"],
    "Sport": ["Fitness", "Outdoor", "Accessoires"],
    "Beauté": ["Soin", "Hygiène", "Cosmétique"],
    "Bureau": ["Papeterie", "Mobilier", "Accessoires"]
}

category_names = list(categories.keys())
product_categories = rng.choice(category_names, 200)

products = pd.DataFrame({
    "product_id": product_ids,
    "product_name": [f"Product {i:03d}" for i in range(1, 201)],
    "category": product_categories,
    "subcategory": [
        rng.choice(categories[category])
        for category in product_categories
    ],
    "unit_cost": rng.uniform(5, 250, 200).round(2),
    "selling_price": rng.uniform(15, 450, 200).round(2),
    "weight_kg": rng.uniform(0.1, 25, 200).round(2),
    "supplier_id": rng.choice(supplier_ids, 200),
    "reorder_level": rng.integers(10, 100, 200),
    "lead_time_days": rng.integers(2, 31, 200),
    "is_active": rng.choice([True, False], 200, p=[0.95, 0.05])
})

# Ensure selling price is always higher than unit cost
products["selling_price"] = (
    products["unit_cost"] * rng.uniform(1.2, 2.5, 200)
).round(2)

# ------------------------------------------------------------
# 3. CUSTOMER ORDERS
# ------------------------------------------------------------

n_orders = 20_000
order_ids = [f"ORD-{i:06d}" for i in range(1, n_orders + 1)]

order_dates = pd.to_datetime(
    rng.integers(
        START_DATE.value // 10**9,
        END_DATE.value // 10**9,
        n_orders
    ),
    unit="s"
).normalize()

selected_products = rng.integers(0, 200, n_orders)
quantities = rng.integers(1, 11, n_orders)

orders = pd.DataFrame({
    "order_id": order_ids,
    "customer_id": [
        f"CUS-{i:05d}" for i in rng.integers(1, 1501, n_orders)
    ],
    "order_date": order_dates,
    "product_id": products.iloc[selected_products]["product_id"].to_numpy(),
    "warehouse_id": rng.choice(
        ["WH-001", "WH-002", "WH-003", "WH-004", "WH-005"],
        n_orders
    ),
    "quantity": quantities,
    "unit_price": products.iloc[selected_products]["selling_price"].to_numpy()
})

orders["order_value"] = (
    orders["quantity"] * orders["unit_price"]
).round(2)

# ------------------------------------------------------------
# 4. DELIVERY TRACKING
# ------------------------------------------------------------

delivery_statuses = [
    "Delivered", "In Transit", "Delayed", "Processing", "Cancelled"
]

delivery_probabilities = [0.75, 0.10, 0.07, 0.05, 0.03]

delivery_status = rng.choice(
    delivery_statuses,
    n_orders,
    p=delivery_probabilities
)

shipping_days = rng.integers(1, 13, n_orders)

deliveries = pd.DataFrame({
    "delivery_id": [f"DEL-{i:06d}" for i in range(1, n_orders + 1)],
    "order_id": order_ids,
    "carrier": rng.choice(
        ["DHL", "DPD", "Chronopost", "UPS", "Colissimo"],
        n_orders
    ),
    "shipping_date": order_dates + pd.to_timedelta(
        rng.integers(1, 4, n_orders), unit="D"
    ),
    "delivery_date": pd.NaT,
    "delivery_status": delivery_status,
    "shipping_cost": rng.uniform(3, 35, n_orders).round(2),
    "delivery_delay_days": 0
})

delivered_mask = delivery_status == "Delivered"
delayed_mask = delivery_status == "Delayed"

deliveries.loc[delivered_mask, "delivery_date"] = (
    deliveries.loc[delivered_mask, "shipping_date"]
    + pd.to_timedelta(shipping_days[delivered_mask], unit="D")
)

deliveries.loc[delayed_mask, "delivery_date"] = (
    deliveries.loc[delayed_mask, "shipping_date"]
    + pd.to_timedelta(shipping_days[delayed_mask] + 5, unit="D")
)

deliveries.loc[delayed_mask, "delivery_delay_days"] = rng.integers(
    1, 8, delayed_mask.sum()
)

# ------------------------------------------------------------
# 5. WAREHOUSE STOCK
# ------------------------------------------------------------

warehouses = ["WH-001", "WH-002", "WH-003", "WH-004", "WH-005"]

warehouse_locations = {
    "WH-001": "Paris",
    "WH-002": "Lyon",
    "WH-003": "Marseille",
    "WH-004": "Lille",
    "WH-005": "Bordeaux"
}

stock = pd.MultiIndex.from_product(
    [product_ids, warehouses],
    names=["product_id", "warehouse_id"]
).to_frame(index=False)

stock["warehouse_location"] = stock["warehouse_id"].map(
    warehouse_locations
)

stock["stock_quantity"] = rng.integers(0, 500, len(stock))
stock["reserved_quantity"] = rng.integers(0, 80, len(stock))

stock["reserved_quantity"] = np.minimum(
    stock["reserved_quantity"],
    stock["stock_quantity"]
)

stock["available_quantity"] = (
    stock["stock_quantity"] - stock["reserved_quantity"]
)

stock["last_restock_date"] = pd.to_datetime(
    rng.integers(
        START_DATE.value // 10**9,
        END_DATE.value // 10**9,
        len(stock)
    ),
    unit="s"
).normalize()

# ------------------------------------------------------------
# 6. PROCUREMENT RECORDS
# ------------------------------------------------------------

n_procurement = 5_000

procurement_product_indices = rng.integers(0, 200, n_procurement)
procurement_quantities = rng.integers(20, 501, n_procurement)

procurement = pd.DataFrame({
    "procurement_id": [
        f"PO-{i:06d}" for i in range(1, n_procurement + 1)
    ],
    "supplier_id": rng.choice(supplier_ids, n_procurement),
    "product_id": products.iloc[
        procurement_product_indices
    ]["product_id"].to_numpy(),
    "warehouse_id": rng.choice(warehouses, n_procurement),
    "procurement_date": pd.to_datetime(
        rng.integers(
            START_DATE.value // 10**9,
            END_DATE.value // 10**9,
            n_procurement
        ),
        unit="s"
    ).normalize(),
    "quantity_ordered": procurement_quantities,
    "unit_cost": products.iloc[
        procurement_product_indices
    ]["unit_cost"].to_numpy(),
    "procurement_status": rng.choice(
        ["Received", "Pending", "Partially Received", "Cancelled"],
        n_procurement,
        p=[0.70, 0.15, 0.10, 0.05]
    )
})

procurement["total_cost"] = (
    procurement["quantity_ordered"] * procurement["unit_cost"]
).round(2)

# ------------------------------------------------------------
# 7. EXPORT CSV FILES
# ------------------------------------------------------------

datasets = {
    "customer_orders.csv": orders,
    "product_catalog.csv": products,
    "supplier_registry.csv": suppliers,
    "warehouse_stock.csv": stock,
    "delivery_tracking.csv": deliveries,
    "procurement_records.csv": procurement
}

for filename, dataframe in datasets.items():
    dataframe.to_csv(
        RAW_DIR / filename,
        index=False,
        encoding="utf-8"
    )
    print(f"Created: {filename} | {len(dataframe):,} rows")

print("\nAll datasets generated successfully!")
print(f"CSV directory: {RAW_DIR}")
