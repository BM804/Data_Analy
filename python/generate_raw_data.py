"""
generate_raw_data.py
---------------------
Generates a realistic, Superstore-style sales dataset and deliberately
injects the kinds of messiness real Kaggle exports have (missing values,
duplicate rows, inconsistent text casing, stray whitespace) so the
cleaning step in clean_data.py has real work to do.

This stands in for the raw Kaggle "Sample Superstore" CSV. If you have
downloaded the actual Kaggle dataset, drop it into dataset/superstore_raw.csv
and skip this script.
"""

import numpy as np
import pandas as pd
from datetime import timedelta
import random

rng = np.random.default_rng(42)
random.seed(42)

N_ORDERS = 3200

regions = {
    "West": ["California", "Washington", "Oregon", "Nevada", "Arizona"],
    "East": ["New York", "Pennsylvania", "New Jersey", "Massachusetts", "Virginia"],
    "Central": ["Texas", "Illinois", "Michigan", "Ohio", "Wisconsin"],
    "South": ["Florida", "Georgia", "North Carolina", "Tennessee", "Alabama"],
}

cities_by_state = {
    "California": ["Los Angeles", "San Francisco", "San Diego", "Sacramento"],
    "Washington": ["Seattle", "Spokane", "Tacoma"],
    "Oregon": ["Portland", "Eugene"],
    "Nevada": ["Las Vegas", "Reno"],
    "Arizona": ["Phoenix", "Tucson"],
    "New York": ["New York City", "Buffalo", "Albany"],
    "Pennsylvania": ["Philadelphia", "Pittsburgh"],
    "New Jersey": ["Newark", "Jersey City"],
    "Massachusetts": ["Boston", "Worcester"],
    "Virginia": ["Richmond", "Norfolk"],
    "Texas": ["Houston", "Dallas", "Austin", "San Antonio"],
    "Illinois": ["Chicago", "Springfield"],
    "Michigan": ["Detroit", "Ann Arbor"],
    "Ohio": ["Columbus", "Cleveland"],
    "Wisconsin": ["Milwaukee", "Madison"],
    "Florida": ["Miami", "Orlando", "Tampa"],
    "Georgia": ["Atlanta", "Savannah"],
    "North Carolina": ["Charlotte", "Raleigh"],
    "Tennessee": ["Nashville", "Memphis"],
    "Alabama": ["Birmingham", "Montgomery"],
}

categories = {
    "Furniture": ["Chairs", "Tables", "Bookcases", "Furnishings"],
    "Office Supplies": ["Binders", "Paper", "Storage", "Art", "Labels", "Envelopes"],
    "Technology": ["Phones", "Accessories", "Machines", "Copiers"],
}

product_names = {
    "Chairs": ["Executive Leather Chair", "Mesh Task Chair", "Stackable Chair"],
    "Tables": ["Round Conference Table", "Adjustable Height Desk", "Glass Side Table"],
    "Bookcases": ["Oak 5-Shelf Bookcase", "Metal Bookcase"],
    "Furnishings": ["Desk Lamp", "Wall Clock", "Storage Bin"],
    "Binders": ["3-Ring Binder", "View Binder", "Heavy-Duty Binder"],
    "Paper": ["Copy Paper Ream", "Sticky Notes Pack", "Legal Pad"],
    "Storage": ["File Cabinet", "Storage Box", "Rolling Cart"],
    "Art": ["Marker Set", "Sketch Pad", "Colored Pencils"],
    "Labels": ["Address Labels", "Shipping Labels"],
    "Envelopes": ["Security Envelopes", "Catalog Envelopes"],
    "Phones": ["Wireless Headset", "Office Phone", "Smartphone Dock"],
    "Accessories": ["USB Hub", "Wireless Mouse", "Keyboard"],
    "Machines": ["Label Printer", "Laminator"],
    "Copiers": ["Desktop Copier", "Multifunction Printer"],
}

segments = ["Consumer", "Corporate", "Home Office"]
ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]

first_names = ["James", "Maria", "Robert", "Linda", "Michael", "Priya", "Wei", "Fatima",
               "David", "Emma", "Carlos", "Sara", "John", "Aisha", "Tom", "Nina"]
last_names = ["Smith", "Johnson", "Lee", "Garcia", "Brown", "Patel", "Chen", "Khan",
              "Wilson", "Davis", "Martinez", "Clark", "Lewis", "Walker", "Hall", "Young"]

rows = []
order_id_counter = 1000

start_date = pd.Timestamp("2021-01-01")
end_date = pd.Timestamp("2024-12-31")
date_range_days = (end_date - start_date).days

customers = []
for i in range(400):
    name = f"{random.choice(first_names)} {random.choice(last_names)}"
    customers.append((f"CUST-{1000+i}", name, random.choice(segments)))

for i in range(N_ORDERS):
    order_id = f"ORD-{order_id_counter}"
    order_id_counter += 1

    order_date = start_date + timedelta(days=int(rng.integers(0, date_range_days)))
    ship_delay = int(rng.integers(1, 8))
    ship_date = order_date + timedelta(days=ship_delay)

    region = random.choice(list(regions.keys()))
    state = random.choice(regions[region])
    city = random.choice(cities_by_state[state])

    category = random.choice(list(categories.keys()))
    sub_category = random.choice(categories[category])
    product_name = random.choice(product_names[sub_category])

    cust_id, cust_name, segment = random.choice(customers)

    quantity = int(rng.integers(1, 14))
    base_price = {
        "Furniture": rng.uniform(50, 900),
        "Office Supplies": rng.uniform(2, 120),
        "Technology": rng.uniform(30, 1500),
    }[category]
    discount = random.choice([0, 0, 0, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5])
    sales = round(base_price * quantity * (1 - discount * 0.3), 2)

    margin_factor = {
        "Furniture": rng.uniform(-0.05, 0.25),
        "Office Supplies": rng.uniform(0.05, 0.35),
        "Technology": rng.uniform(-0.1, 0.30),
    }[category]
    profit = round(sales * margin_factor - (sales * discount * 0.5), 2)

    # occasionally randomize casing / whitespace to mimic messy real-world exports
    city_display = city.upper() if rng.random() < 0.05 else (f"  {city} " if rng.random() < 0.05 else city)
    ship_mode = random.choice(ship_modes)

    rows.append({
        "Order ID": order_id,
        "Order Date": order_date.strftime("%m/%d/%Y"),
        "Ship Date": ship_date.strftime("%m/%d/%Y"),
        "Ship Mode": ship_mode,
        "Customer ID": cust_id,
        "Customer Name": cust_name,
        "Segment": segment,
        "Country": "United States",
        "City": city_display,
        "State": state,
        "Postal Code": int(rng.integers(10000, 99999)),
        "Region": region,
        "Product ID": f"{category[:3].upper()}-{sub_category[:3].upper()}-{rng.integers(1000,9999)}",
        "Category": category,
        "Sub-Category": sub_category,
        "Product Name": product_name,
        "Sales": sales,
        "Quantity": quantity,
        "Discount": discount,
        "Profit": profit,
    })

df = pd.DataFrame(rows)

# ---- Inject realistic messiness ----

# 1. Missing values in several columns
for col, frac in [("Customer Name", 0.02), ("Postal Code", 0.03), ("Ship Mode", 0.015),
                   ("Sales", 0.01), ("Profit", 0.015), ("Discount", 0.02), ("City", 0.01)]:
    idx = df.sample(frac=frac, random_state=hash(col) % 2**32).index
    df.loc[idx, col] = np.nan

# 2. Duplicate rows (common in raw exports)
dupes = df.sample(frac=0.01, random_state=7)
df = pd.concat([df, dupes], ignore_index=True)

# 3. Shuffle rows so it doesn't look synthetically ordered
df = df.sample(frac=1.0, random_state=99).reset_index(drop=True)

# 4. A few negative/zero quantity edge cases (data entry errors)
err_idx = df.sample(frac=0.005, random_state=3).index
df.loc[err_idx, "Quantity"] = 0

out_path = "/home/claude/Sales-Performance-Dashboard/dataset/superstore_raw.csv"
df.to_csv(out_path, index=False)
print(f"Wrote {len(df)} rows to {out_path}")
print(df.isna().sum())
