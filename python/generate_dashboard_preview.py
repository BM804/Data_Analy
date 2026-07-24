"""
generate_dashboard_preview.py
------------------------------
Generates PNG preview images for dashboard_images/, standing in for
Power BI screenshots (Power BI Desktop, a Windows GUI app, can't run in
this environment). Layout and KPIs mirror what SalesDashboard.pbix
should contain per powerbi/PowerBI_Build_Guide.md.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

plt.rcParams["font.family"] = "DejaVu Sans"

df = pd.read_csv("/home/claude/Sales-Performance-Dashboard/dataset/superstore_cleaned.csv")
df["Order Date"] = pd.to_datetime(df["Order Date"])

NAVY = "#1F3B57"
BLUE = "#2F6FBA"
TEAL = "#2FA5A0"
GOLD = "#E0A526"
GREY = "#6E7A86"
BG = "#F4F6F8"

OUT_DIR = "/home/claude/Sales-Performance-Dashboard/dashboard_images"

# =====================================================================
# 1. Full dashboard mock-up (single composite image)
# =====================================================================
fig = plt.figure(figsize=(16, 9), facecolor=BG)
fig.suptitle("Superstore Sales Performance Dashboard", fontsize=20, fontweight="bold",
             color=NAVY, x=0.02, ha="left", y=0.98)

gs = fig.add_gridspec(4, 4, hspace=0.7, wspace=0.4, top=0.90, bottom=0.06, left=0.05, right=0.97)

# --- KPI cards ---
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_orders = df["Order ID"].nunique()
margin = total_profit / total_sales * 100

kpis = [
    ("Total Sales", f"${total_sales:,.0f}", BLUE),
    ("Total Profit", f"${total_profit:,.0f}", TEAL),
    ("Total Orders", f"{total_orders:,}", GOLD),
    ("Profit Margin", f"{margin:.1f}%", NAVY),
]
for i, (label, value, color) in enumerate(kpis):
    ax = fig.add_subplot(gs[0, i])
    ax.set_facecolor("white")
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, facecolor="white",
                                edgecolor=color, linewidth=2))
    ax.text(0.5, 0.62, value, ha="center", va="center", fontsize=19, fontweight="bold", color=color)
    ax.text(0.5, 0.22, label, ha="center", va="center", fontsize=11, color=GREY)

# --- Monthly Sales Trend ---
ax1 = fig.add_subplot(gs[1, :2])
monthly = df.groupby(df["Order Date"].dt.to_period("M"))["Sales"].sum()
monthly.index = monthly.index.astype(str)
ax1.plot(monthly.index, monthly.values, color=BLUE, linewidth=2)
ax1.fill_between(range(len(monthly)), monthly.values, color=BLUE, alpha=0.1)
ax1.set_title("Monthly Sales Trend", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax1.set_xticks(range(0, len(monthly), max(1, len(monthly)//6)))
ax1.set_xticklabels(monthly.index[::max(1, len(monthly)//6)], rotation=0, fontsize=8)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax1.spines[["top", "right"]].set_visible(False)
ax1.grid(axis="y", alpha=0.25)

# --- Region-wise Sales ---
ax2 = fig.add_subplot(gs[1, 2:])
region_sales = df.groupby("Region")["Sales"].sum().sort_values(ascending=True)
ax2.barh(region_sales.index, region_sales.values, color=TEAL)
ax2.set_title("Region-wise Sales", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax2.spines[["top", "right"]].set_visible(False)
ax2.grid(axis="x", alpha=0.25)

# --- Category Performance ---
ax3 = fig.add_subplot(gs[2, :2])
cat = df.groupby("Category")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False)
x = range(len(cat))
ax3.bar([p - 0.2 for p in x], cat["Sales"], width=0.4, label="Sales", color=BLUE)
ax3.bar([p + 0.2 for p in x], cat["Profit"], width=0.4, label="Profit", color=GOLD)
ax3.set_xticks(list(x)); ax3.set_xticklabels(cat.index, fontsize=9)
ax3.set_title("Category Performance", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax3.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax3.legend(fontsize=8, frameon=False)
ax3.spines[["top", "right"]].set_visible(False)
ax3.grid(axis="y", alpha=0.25)

# --- Top 5 Products ---
ax4 = fig.add_subplot(gs[2, 2:])
top_products = df.groupby("Product Name")["Sales"].sum().sort_values(ascending=True).tail(5)
ax4.barh(top_products.index, top_products.values, color=NAVY)
ax4.set_title("Top 5 Products by Sales", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax4.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax4.tick_params(axis="y", labelsize=8)
ax4.spines[["top", "right"]].set_visible(False)
ax4.grid(axis="x", alpha=0.25)

# --- Top 5 Customers ---
ax5 = fig.add_subplot(gs[3, :2])
top_customers = df.groupby("Customer Name")["Sales"].sum().sort_values(ascending=True).tail(5)
ax5.barh(top_customers.index, top_customers.values, color=TEAL)
ax5.set_title("Top 5 Customers by Sales", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax5.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax5.tick_params(axis="y", labelsize=8)
ax5.spines[["top", "right"]].set_visible(False)
ax5.grid(axis="x", alpha=0.25)

# --- Segment Split (donut) ---
ax6 = fig.add_subplot(gs[3, 2:])
seg = df.groupby("Segment")["Sales"].sum()
colors = [BLUE, TEAL, GOLD]
wedges, texts, autotexts = ax6.pie(seg.values, labels=seg.index, autopct="%1.0f%%",
                                     colors=colors, startangle=90,
                                     wedgeprops=dict(width=0.4), textprops={"fontsize": 8})
ax6.set_title("Sales by Segment", fontsize=12, fontweight="bold", color=NAVY, loc="left")

plt.savefig(f"{OUT_DIR}/dashboard_overview.png", dpi=150, facecolor=BG, bbox_inches="tight")
plt.close()
print("Saved dashboard_overview.png")

# =====================================================================
# 2. Individual chart exports (useful as standalone README images too)
# =====================================================================

def save_simple(fig, name):
    fig.savefig(f"{OUT_DIR}/{name}.png", dpi=150, facecolor="white", bbox_inches="tight")
    plt.close(fig)

# Monthly trend standalone
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(monthly.index, monthly.values, color=BLUE, linewidth=2, marker="o", markersize=3)
ax.fill_between(range(len(monthly)), monthly.values, color=BLUE, alpha=0.1)
ax.set_title("Monthly Sales Trend", fontsize=14, fontweight="bold", color=NAVY)
ax.set_xticks(range(0, len(monthly), max(1, len(monthly)//8)))
ax.set_xticklabels(monthly.index[::max(1, len(monthly)//8)], rotation=45, ha="right", fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.25)
save_simple(fig, "monthly_sales_trend")

# Region sales standalone
fig, ax = plt.subplots(figsize=(8, 4.5))
region_sales_desc = region_sales.sort_values(ascending=False)
ax.bar(region_sales_desc.index, region_sales_desc.values, color=TEAL)
ax.set_title("Region-wise Sales", fontsize=14, fontweight="bold", color=NAVY)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.25)
save_simple(fig, "region_wise_sales")

# Category performance standalone
fig, ax = plt.subplots(figsize=(8, 4.5))
x = range(len(cat))
ax.bar([p - 0.2 for p in x], cat["Sales"], width=0.4, label="Sales", color=BLUE)
ax.bar([p + 0.2 for p in x], cat["Profit"], width=0.4, label="Profit", color=GOLD)
ax.set_xticks(list(x)); ax.set_xticklabels(cat.index)
ax.set_title("Category Performance", fontsize=14, fontweight="bold", color=NAVY)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.25)
save_simple(fig, "category_performance")

# Top products standalone
fig, ax = plt.subplots(figsize=(8, 4.5))
top10 = df.groupby("Product Name")["Sales"].sum().sort_values(ascending=True).tail(10)
ax.barh(top10.index, top10.values, color=NAVY)
ax.set_title("Top 10 Products by Sales", fontsize=14, fontweight="bold", color=NAVY)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="x", alpha=0.25)
save_simple(fig, "top_products")

# Top customers standalone
fig, ax = plt.subplots(figsize=(8, 4.5))
top10c = df.groupby("Customer Name")["Sales"].sum().sort_values(ascending=True).tail(10)
ax.barh(top10c.index, top10c.values, color=TEAL)
ax.set_title("Top 10 Customers by Sales", fontsize=14, fontweight="bold", color=NAVY)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="x", alpha=0.25)
save_simple(fig, "top_customers")

print("Saved all standalone chart images to", OUT_DIR)
