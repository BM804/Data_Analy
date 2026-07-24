"""
load_to_sqlite.py
------------------
Loads dataset/superstore_cleaned.csv into a SQLite database
(sql/superstore.db) so the project is runnable end-to-end without
needing MySQL/PostgreSQL installed. Column names are converted to
snake_case to match sql/create_database.sql and sql/analysis_queries.sql.
"""

import sqlite3
import pandas as pd

CSV_PATH = "/home/claude/Sales-Performance-Dashboard/dataset/superstore_cleaned.csv"
DB_PATH = "/home/claude/Sales-Performance-Dashboard/sql/superstore.db"

df = pd.read_csv(CSV_PATH)

rename_map = {
    "Order ID": "order_id",
    "Order Date": "order_date",
    "Ship Date": "ship_date",
    "Ship Mode": "ship_mode",
    "Customer ID": "customer_id",
    "Customer Name": "customer_name",
    "Segment": "segment",
    "Country": "country",
    "City": "city",
    "State": "state",
    "Postal Code": "postal_code",
    "Region": "region",
    "Product ID": "product_id",
    "Category": "category",
    "Sub-Category": "sub_category",
    "Product Name": "product_name",
    "Sales": "sales",
    "Quantity": "quantity",
    "Discount": "discount",
    "Profit": "profit",
    "Profit Margin": "profit_margin",
    "Order Year": "order_year",
    "Order Month": "order_month",
    "Order Year-Month": "order_year_month",
}
df = df.rename(columns=rename_map)
df.insert(0, "row_id", range(1, len(df) + 1))

conn = sqlite3.connect(DB_PATH)
df.to_sql("sales", conn, if_exists="replace", index=False)

# Recreate the same indexes as create_database.sql
cur = conn.cursor()
cur.execute("CREATE INDEX IF NOT EXISTS idx_sales_order_date ON sales (order_date)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_sales_region ON sales (region)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_sales_category ON sales (category)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales (customer_id)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_sales_product ON sales (product_id)")
conn.commit()

count = cur.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
print(f"Loaded {count} rows into {DB_PATH}")
conn.close()
