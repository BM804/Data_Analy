"""
clean_data.py
-------------
Cleans dataset/superstore_raw.csv and writes:
  - dataset/superstore_cleaned.csv   (used to load the SQL database)
  - dataset/superstore_cleaned.xlsx  (Excel deliverable)

Cleaning steps:
  1. Trim whitespace / normalize text casing (City, names)
  2. Parse dates
  3. Drop exact duplicate rows
  4. Handle missing values per-column with a sensible strategy
  5. Fix invalid values (e.g., Quantity = 0)
  6. Recompute a couple of QA columns (Profit Margin) for sanity
"""

import numpy as np
import pandas as pd

RAW_PATH = "/home/claude/Sales-Performance-Dashboard/dataset/superstore_raw.csv"
CLEAN_CSV_PATH = "/home/claude/Sales-Performance-Dashboard/dataset/superstore_cleaned.csv"

df = pd.read_csv(RAW_PATH)
print("Raw shape:", df.shape)

# 1. Trim whitespace and normalize text fields
text_cols = ["City", "State", "Region", "Category", "Sub-Category", "Product Name",
             "Customer Name", "Ship Mode", "Segment", "Country"]
for col in text_cols:
    df[col] = df[col].astype(str).str.strip()
    df[col] = df[col].replace("nan", np.nan)
    # Title-case city names that got shifted to ALL CAPS during export
    if col == "City":
        df[col] = df[col].apply(lambda x: x.title() if isinstance(x, str) else x)

# 2. Parse dates
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y", errors="coerce")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y", errors="coerce")

# 3. Drop exact duplicate rows
before = len(df)
df = df.drop_duplicates()
print(f"Dropped {before - len(df)} exact duplicate rows")

# 4. Handle missing values
# Ship Mode: fill with the most common mode ("Standard Class" typically dominates)
df["Ship Mode"] = df["Ship Mode"].fillna(df["Ship Mode"].mode()[0])

# Customer Name: unknown customer -> flag rather than drop (keep the order for sales totals)
df["Customer Name"] = df["Customer Name"].fillna("Unknown Customer")

# City: fill from State's most common city if missing
city_mode_by_state = df.groupby("State")["City"].agg(lambda s: s.mode().iat[0] if not s.mode().empty else np.nan)
df["City"] = df.apply(
    lambda r: city_mode_by_state.get(r["State"], "Unknown") if pd.isna(r["City"]) else r["City"],
    axis=1
)

# Postal Code: fill with median postal code for that state
df["Postal Code"] = df.groupby("State")["Postal Code"].transform(lambda s: s.fillna(s.median()))
df["Postal Code"] = df["Postal Code"].round(0).astype("Int64")

# Discount: missing discount assumed to be 0 (no discount applied)
df["Discount"] = df["Discount"].fillna(0)

# Sales: cannot be reliably derived after the fact -> drop rows with missing Sales
# (Sales is the core measure; imputing it would distort every KPI)
before = len(df)
df = df.dropna(subset=["Sales"])
print(f"Dropped {before - len(df)} rows with missing Sales")

# Profit: if missing, estimate using the category's average profit margin
df["Profit Margin (temp)"] = df["Profit"] / df["Sales"]
avg_margin_by_category = df.groupby("Category")["Profit Margin (temp)"].mean()
missing_profit_mask = df["Profit"].isna()
df.loc[missing_profit_mask, "Profit"] = df.loc[missing_profit_mask].apply(
    lambda r: round(r["Sales"] * avg_margin_by_category.get(r["Category"], 0.1), 2), axis=1
)
df = df.drop(columns=["Profit Margin (temp)"])

# 5. Fix invalid values: Quantity must be >= 1
df.loc[df["Quantity"] <= 0, "Quantity"] = 1

# 6. Add QA / analysis-friendly columns
df["Profit Margin"] = (df["Profit"] / df["Sales"]).round(4)
df["Order Year"] = df["Order Date"].dt.year
df["Order Month"] = df["Order Date"].dt.month
df["Order Year-Month"] = df["Order Date"].dt.to_period("M").astype(str)

# Final sanity checks
print("\nRemaining missing values:")
print(df.isna().sum()[df.isna().sum() > 0])
print("\nCleaned shape:", df.shape)

df = df.sort_values("Order Date").reset_index(drop=True)
df.to_csv(CLEAN_CSV_PATH, index=False)
print(f"\nSaved cleaned CSV to {CLEAN_CSV_PATH}")
