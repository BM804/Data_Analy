# 📊 Sales Performance Dashboard

An end-to-end sales analytics project: raw retail order data is cleaned in
Python/Excel, loaded into a SQL database, queried for business insights, and
visualized in an interactive Power BI dashboard.

![Dashboard Overview](dashboard_images/dashboard_overview.png)

---

## 🧾 About the dataset

This project uses a **Superstore-style retail sales dataset** — the same
shape and columns as the popular [Kaggle "Sample Superstore" dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)
(Order/Ship dates, Customer, Region, Category, Sub-Category, Sales, Profit,
Discount, Quantity, etc.).

> **Using the real Kaggle file instead?** Download it and drop it in as
> `dataset/superstore_raw.csv` with matching column names — everything
> downstream (`clean_data.py`, the SQL scripts, the dashboard) will work
> unchanged. This repo also ships a generator (`python/generate_raw_data.py`)
> that produces a realistic **synthetic** version of the dataset (3,200+
> orders, 2021–2024, with intentionally messy data — missing values,
> duplicates, inconsistent casing) so the project is fully runnable and
> reproducible without needing a Kaggle account.

---

## 🗂️ Project Structure

```
Sales-Performance-Dashboard/
│
├── dataset/
│   ├── superstore_raw.csv          # Raw data (messy, as exported)
│   ├── superstore_cleaned.csv      # Cleaned data (used by SQL + Power BI)
│   └── superstore_cleaned.xlsx     # Cleaned data, Excel deliverable
│
├── sql/
│   ├── create_database.sql         # Schema + indexes (MySQL/Postgres/SQLite)
│   ├── analysis_queries.sql        # 14 business-question queries
│   └── superstore.db               # Ready-to-query SQLite database
│
├── python/
│   ├── generate_raw_data.py        # Builds the synthetic raw dataset
│   ├── clean_data.py               # Cleaning pipeline (missing values, dupes, types)
│   ├── load_to_sqlite.py           # Loads cleaned CSV into SQLite
│   └── generate_dashboard_preview.py  # Builds dashboard_images/ previews
│
├── powerbi/
│   ├── SalesDashboard.pbix         # Power BI dashboard (build via guide below)
│   ├── PowerBI_Build_Guide.md      # Step-by-step DAX + layout instructions
│   └── README.md
│
├── dashboard_images/
│   ├── dashboard_overview.png      # Full dashboard layout
│   ├── monthly_sales_trend.png
│   ├── region_wise_sales.png
│   ├── category_performance.png
│   ├── top_products.png
│   └── top_customers.png
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🧹 Step 1 — Data Cleaning

`python/clean_data.py` handles the standard messiness found in raw retail
exports:

| Issue | Handling |
|---|---|
| Missing `Ship Mode` | Filled with the most frequent mode |
| Missing `Customer Name` | Filled with `"Unknown Customer"` (order kept — still counts toward sales) |
| Missing `City` | Filled from the most common city for that `State` |
| Missing `Postal Code` | Filled with the median postal code for that `State` |
| Missing `Discount` | Assumed `0` (no discount applied) |
| Missing `Sales` | Row dropped — this is the core measure and can't be safely imputed |
| Missing `Profit` | Estimated from the category's average profit margin |
| `Quantity <= 0` | Corrected to `1` (data-entry error) |
| Exact duplicate rows | Dropped |
| Inconsistent text casing/whitespace (e.g. `"  LOS ANGELES "`) | Trimmed and normalized to title case |
| Date strings | Parsed to proper `Date` types |

It also engineers a few analysis-ready columns: `Profit Margin`,
`Order Year`, `Order Month`, `Order Year-Month`.

Run it:
```bash
pip install -r requirements.txt
python python/generate_raw_data.py   # only needed if you don't have a raw CSV already
python python/clean_data.py
```

The same cleaning logic is documented in Excel-friendly terms in
`dataset/superstore_cleaned.xlsx` (filters + frozen header row enabled) for
anyone who wants to audit it manually in Excel.

---

## 🗄️ Step 2 — SQL Database

`sql/create_database.sql` defines the `sales` table (with indexes on
`order_date`, `region`, `category`, `customer_id`, `product_id`) and works
against MySQL, PostgreSQL, or SQLite with the noted syntax variants.

For a zero-setup way to query the data right away, run:
```bash
python python/load_to_sqlite.py
```
This builds `sql/superstore.db`, a ready-to-query SQLite database loaded
from `dataset/superstore_cleaned.csv`.

```bash
sqlite3 sql/superstore.db
sqlite> .read sql/analysis_queries.sql
```

### `sql/analysis_queries.sql` covers:
1. Total Sales / Total Profit / Profit Margin KPIs
2. Top 10 products by sales
3. Top 10 products by profit
4. Top 10 customers by sales
5. Monthly sales trend
6. Year-over-year sales growth
7. Region-wise sales & profit
8. State-level drill-down
9. Category & sub-category performance
10. Category performance by customer segment
11. Sales by ship mode (+ avg days to ship)
12. Discount band impact on profit
13. Loss-making products
14. Customer segment summary

All 14 queries have been executed and validated against `sql/superstore.db`.

---

## 📈 Step 3 — Power BI Dashboard

`powerbi/PowerBI_Build_Guide.md` is a full walkthrough — DAX measures, page
layout, slicers, and formatting — for building `SalesDashboard.pbix` from
either the CSV or the SQLite database. It targets the following views:

- **KPI cards:** Total Sales · Total Profit · Total Orders · Profit Margin %
- **Monthly Sales Trend** (line chart)
- **Region-wise Sales** (bar chart)
- **Category Performance** (Sales vs. Profit, clustered column)
- **Top Products** (Top-N bar chart)
- **Top Customers** (Top-N bar chart)
- **Sales by Segment** (donut chart)
- Slicers for Region, Category, Segment, and Date range

`dashboard_images/` contains PNG previews of every chart generated straight
from the cleaned dataset, so you can sanity-check your Power BI numbers
against them as you build.

> Power BI Desktop is a Windows GUI application and can't be scripted to
> produce a `.pbix` binary outside of it — the build guide gets you to an
> identical result in a few minutes.

---

## 🔍 Key Insights (from this dataset)

- **Total Sales:** ~$9.10M · **Total Profit:** ~$161K across 3,168 orders and 400 customers (2021–2024)
- **Technology** is the top revenue category (~$5.4M) but **Office Supplies**
  delivers a comparable profit dollar-for-dollar despite far lower sales —
  a strong margin performer per dollar of revenue
- **South** is the top-selling region (~$2.50M), narrowly ahead of East, Central, and West
- **Desktop Copier**, **Label Printer**, and **Multifunction Printer** are the top three products by sales
- Deep discounting (40%+ bands) visibly compresses profit — see query #12 in `analysis_queries.sql`

*(Figures above come from the bundled synthetic dataset; re-run the pipeline
against the real Kaggle file to get production numbers.)*

---

## 🚀 Quick Start

```bash
git clone <this-repo>
cd Sales-Performance-Dashboard
pip install -r requirements.txt

# 1. Generate + clean the data
python python/generate_raw_data.py
python python/clean_data.py

# 2. Build the SQL database
python python/load_to_sqlite.py

# 3. Regenerate dashboard preview images (optional)
python python/generate_dashboard_preview.py

# 4. Build the Power BI dashboard
#    Open Power BI Desktop → follow powerbi/PowerBI_Build_Guide.md
```

## 🛠️ Tech Stack

- **Python** (pandas, numpy, openpyxl, matplotlib) — data generation, cleaning, QA charts
- **SQL** (MySQL/PostgreSQL/SQLite-compatible) — schema design, indexing, analysis queries
- **Excel** — cleaned data deliverable with filters/formatting
- **Power BI** — interactive dashboard with DAX measures and drill-through

## 📄 License

This project uses synthetic/sample data for demonstration purposes. If you
substitute the real Kaggle Superstore dataset, refer to its license terms
on Kaggle.
