"""
analysis.py
-----------
Loads the retail sales dataset, computes KPIs and business insights,
and produces dashboard-quality charts saved to /images.

Run:  python scripts/analysis.py
Outputs: images/*.png  +  printed insight summary
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# --- Styling --------------------------------------------------------------
PRIMARY   = "#2C7BE5"
TEAL      = "#00A3A3"
AMBER     = "#F6A609"
SLATE     = "#2E3A46"
LIGHT     = "#F4F6FA"
CAT_COLORS = ["#2C7BE5", "#00A3A3", "#F6A609", "#E5556E", "#7B61FF"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": "#D5DCE6",
    "axes.labelcolor": SLATE,
    "axes.titlecolor": SLATE,
    "text.color": SLATE,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

def inr(x, pos=None):
    """Format large numbers compactly (K / M)."""
    if abs(x) >= 1_000_000:
        return f"{x/1_000_000:.1f}M"
    if abs(x) >= 1_000:
        return f"{x/1_000:.0f}K"
    return f"{x:.0f}"

# --- Load -----------------------------------------------------------------
df = pd.read_csv("data/retail_sales_data.csv", parse_dates=["order_date"])
df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
df["year"] = df["order_date"].dt.year

# --- KPIs -----------------------------------------------------------------
total_sales   = df["sales"].sum()
total_profit  = df["profit"].sum()
total_orders  = len(df)
aov           = df["sales"].mean()
margin        = total_profit / total_sales * 100

sales_2023 = df.loc[df.year == 2023, "sales"].sum()
sales_2024 = df.loc[df.year == 2024, "sales"].sum()
yoy_growth = (sales_2024 - sales_2023) / sales_2023 * 100

# --- Aggregations ---------------------------------------------------------
monthly      = df.groupby("month")["sales"].sum()
by_region    = df.groupby("region")["sales"].sum().sort_values(ascending=False)
by_category  = df.groupby("product_category")["sales"].sum().sort_values(ascending=False)
by_segment   = df.groupby("customer_segment")["sales"].sum().sort_values(ascending=False)
top_products = df.groupby("product_name")["sales"].sum().sort_values(ascending=False).head(10)

cat_margin = (df.groupby("product_category")
                .apply(lambda g: g["profit"].sum() / g["sales"].sum() * 100, include_groups=False)
                .sort_values(ascending=False))

# Discount-band analysis
df["disc_band"] = pd.cut(df["discount"], bins=[-0.01, 0.10, 0.20, 0.30, 1.0],
                         labels=["0-10%", "10-20%", "20-30%", "30%+"])
disc_profit = df.groupby("disc_band", observed=True)["profit"].mean()

neg = df[df["profit"] < 0]
pct_neg = len(neg) / len(df) * 100
avg_disc_neg = neg["discount"].mean() * 100

top_region = by_region.index[0]
top_region_share = by_region.iloc[0] / total_sales * 100
top_category = by_category.index[0]
best_margin_cat = cat_margin.index[0]
worst_margin_cat = cat_margin.index[-1]

# Customer concentration
cust_sales = df.groupby("customer_id")["sales"].sum().sort_values(ascending=False)
top10pct_n = max(1, int(len(cust_sales) * 0.10))
top10pct_share = cust_sales.head(top10pct_n).sum() / total_sales * 100

# ==========================================================================
#  INDIVIDUAL CHARTS
# ==========================================================================
def style_axis(ax):
    ax.grid(axis="y", color="#EDF1F7", linewidth=1)
    ax.set_axisbelow(True)

# 1) Monthly revenue trend ------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(monthly.index, monthly.values, color=PRIMARY, linewidth=2.5, marker="o",
        markersize=4, markerfacecolor="white", markeredgecolor=PRIMARY)
ax.fill_between(monthly.index, monthly.values, color=PRIMARY, alpha=0.08)
ax.yaxis.set_major_formatter(FuncFormatter(inr))
ax.set_title("Monthly Revenue Trend (2023–2024)", fontsize=14, fontweight="bold", loc="left", pad=12)
ax.set_ylabel("Revenue")
style_axis(ax)
plt.tight_layout()
plt.savefig("images/monthly_revenue_trend.png", dpi=130, bbox_inches="tight")
plt.close()

# 2) Revenue by region ----------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(by_region.index, by_region.values, color=PRIMARY, width=0.6)
ax.bar_label(bars, labels=[inr(v) for v in by_region.values], padding=4, color=SLATE, fontsize=10)
ax.yaxis.set_major_formatter(FuncFormatter(inr))
ax.set_title("Revenue by Region", fontsize=14, fontweight="bold", loc="left", pad=12)
ax.set_ylabel("Revenue")
style_axis(ax)
plt.tight_layout()
plt.savefig("images/revenue_by_region.png", dpi=130, bbox_inches="tight")
plt.close()

# 3) Revenue by category --------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.barh(by_category.index[::-1], by_category.values[::-1], color=TEAL, height=0.6)
ax.bar_label(bars, labels=[inr(v) for v in by_category.values[::-1]], padding=4, fontsize=10)
ax.xaxis.set_major_formatter(FuncFormatter(inr))
ax.set_title("Revenue by Product Category", fontsize=14, fontweight="bold", loc="left", pad=12)
ax.set_xlabel("Revenue")
ax.grid(axis="x", color="#EDF1F7"); ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig("images/revenue_by_category.png", dpi=130, bbox_inches="tight")
plt.close()

# 4) Top 10 products ------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.barh(top_products.index[::-1], top_products.values[::-1], color=PRIMARY, height=0.7)
ax.bar_label(bars, labels=[inr(v) for v in top_products.values[::-1]], padding=4, fontsize=9)
ax.xaxis.set_major_formatter(FuncFormatter(inr))
ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight="bold", loc="left", pad=12)
ax.set_xlabel("Revenue")
ax.grid(axis="x", color="#EDF1F7"); ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig("images/top_products.png", dpi=130, bbox_inches="tight")
plt.close()

# 5) Profit margin by category -------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.5))
colors = [TEAL if v == cat_margin.max() else (AMBER if v == cat_margin.min() else PRIMARY)
          for v in cat_margin.values]
bars = ax.bar(cat_margin.index, cat_margin.values, color=colors, width=0.6)
ax.bar_label(bars, labels=[f"{v:.0f}%" for v in cat_margin.values], padding=4, fontsize=10)
ax.set_title("Profit Margin by Category", fontsize=14, fontweight="bold", loc="left", pad=12)
ax.set_ylabel("Profit Margin (%)")
style_axis(ax)
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig("images/profit_margin_by_category.png", dpi=130, bbox_inches="tight")
plt.close()

# 6) Discount band vs avg profit -----------------------------------------
fig, ax = plt.subplots(figsize=(7, 4.5))
colors = [PRIMARY if v >= 0 else "#E5556E" for v in disc_profit.values]
bars = ax.bar(disc_profit.index.astype(str), disc_profit.values, color=colors, width=0.6)
ax.bar_label(bars, labels=[f"{v:.0f}" for v in disc_profit.values], padding=4, fontsize=10)
ax.axhline(0, color=SLATE, linewidth=1)
ax.set_title("Avg Profit per Order by Discount Band", fontsize=14, fontweight="bold", loc="left", pad=12)
ax.set_ylabel("Avg Profit per Order")
ax.set_xlabel("Discount Band")
style_axis(ax)
plt.tight_layout()
plt.savefig("images/discount_vs_profit.png", dpi=130, bbox_inches="tight")
plt.close()

# ==========================================================================
#  HERO DASHBOARD  (multi-panel)
# ==========================================================================
fig = plt.figure(figsize=(15, 10), facecolor="white")
gs = fig.add_gridspec(3, 3, height_ratios=[0.5, 1, 1], hspace=0.45, wspace=0.28,
                      left=0.05, right=0.97, top=0.90, bottom=0.06)

# Title
fig.text(0.05, 0.955, "Retail Sales Performance Dashboard", fontsize=24,
         fontweight="bold", color=SLATE)
fig.text(0.05, 0.925, "FY2023–2024  ·  Synthetic dataset  ·  10,000 orders across 4 regions",
         fontsize=12, color="#6B7785")

# KPI cards
kpis = [
    ("Total Revenue", inr(total_sales), PRIMARY),
    ("Total Profit",  inr(total_profit), TEAL),
    ("Total Orders",  f"{total_orders:,}", AMBER),
    ("Avg Order Value", f"{aov:,.0f}", "#7B61FF"),
    ("Profit Margin", f"{margin:.1f}%", "#E5556E"),
]
kpi_gs = gs[0, :].subgridspec(1, 5, wspace=0.18)
for i, (label, value, color) in enumerate(kpis):
    ax = fig.add_subplot(kpi_gs[0, i])
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes,
                               facecolor=LIGHT, edgecolor="none", zorder=0))
    ax.add_patch(plt.Rectangle((0, 0), 0.06, 1, transform=ax.transAxes,
                               facecolor=color, edgecolor="none", zorder=1))
    ax.text(0.16, 0.62, value, fontsize=20, fontweight="bold", color=SLATE, transform=ax.transAxes)
    ax.text(0.16, 0.28, label, fontsize=10.5, color="#6B7785", transform=ax.transAxes)

# Panel: monthly trend (spans 2 cols)
ax1 = fig.add_subplot(gs[1, :2])
ax1.plot(monthly.index, monthly.values, color=PRIMARY, linewidth=2.5, marker="o",
         markersize=4, markerfacecolor="white", markeredgecolor=PRIMARY)
ax1.fill_between(monthly.index, monthly.values, color=PRIMARY, alpha=0.08)
ax1.yaxis.set_major_formatter(FuncFormatter(inr))
ax1.set_title("Monthly Revenue Trend", fontsize=13, fontweight="bold", loc="left")
style_axis(ax1)

# Panel: revenue by region
ax2 = fig.add_subplot(gs[1, 2])
b = ax2.bar(by_region.index, by_region.values, color=PRIMARY, width=0.65)
ax2.yaxis.set_major_formatter(FuncFormatter(inr))
ax2.set_title("Revenue by Region", fontsize=13, fontweight="bold", loc="left")
ax2.tick_params(axis="x", labelsize=9)
style_axis(ax2)

# Panel: category
ax3 = fig.add_subplot(gs[2, 0])
ax3.barh(by_category.index[::-1], by_category.values[::-1], color=TEAL, height=0.65)
ax3.xaxis.set_major_formatter(FuncFormatter(inr))
ax3.set_title("Revenue by Category", fontsize=13, fontweight="bold", loc="left")
ax3.tick_params(axis="y", labelsize=9)
ax3.grid(axis="x", color="#EDF1F7"); ax3.set_axisbelow(True)

# Panel: segment donut
ax4 = fig.add_subplot(gs[2, 1])
wedges, _, autotxt = ax4.pie(by_segment.values, labels=None, colors=CAT_COLORS[:3],
                             autopct="%1.0f%%", startangle=90, pctdistance=0.78,
                             wedgeprops=dict(width=0.42, edgecolor="white"))
for t in autotxt:
    t.set_color("white"); t.set_fontsize(10); t.set_fontweight("bold")
ax4.set_title("Sales by Customer Segment", fontsize=13, fontweight="bold", loc="left")
ax4.legend(wedges, by_segment.index, loc="center", fontsize=8, frameon=False,
           bbox_to_anchor=(0.5, -0.08), ncol=1)

# Panel: top products
ax5 = fig.add_subplot(gs[2, 2])
tp5 = top_products.head(5)
ax5.barh(tp5.index[::-1], tp5.values[::-1], color=AMBER, height=0.6)
ax5.xaxis.set_major_formatter(FuncFormatter(inr))
ax5.set_title("Top 5 Products", fontsize=13, fontweight="bold", loc="left")
ax5.tick_params(axis="y", labelsize=8.5)
ax5.grid(axis="x", color="#EDF1F7"); ax5.set_axisbelow(True)

plt.savefig("images/dashboard.png", dpi=120, bbox_inches="tight", facecolor="white")
plt.close()

# ==========================================================================
#  PRINT INSIGHT SUMMARY  (used to write the README)
# ==========================================================================
print("="*60)
print("KEY METRICS")
print("="*60)
print(f"Total Revenue      : {total_sales:,.0f}")
print(f"Total Profit       : {total_profit:,.0f}")
print(f"Total Orders       : {total_orders:,}")
print(f"Avg Order Value    : {aov:,.0f}")
print(f"Profit Margin      : {margin:.1f}%")
print(f"YoY Growth (24/23) : {yoy_growth:+.1f}%  ({sales_2023:,.0f} -> {sales_2024:,.0f})")
print()
print(f"Top region         : {top_region} ({top_region_share:.1f}% of revenue)")
print(f"Top category       : {top_category}")
print(f"Best-margin cat    : {best_margin_cat} ({cat_margin.iloc[0]:.1f}%)")
print(f"Worst-margin cat   : {worst_margin_cat} ({cat_margin.iloc[-1]:.1f}%)")
print(f"Top product        : {top_products.index[0]} ({top_products.iloc[0]:,.0f})")
print()
print("Avg profit per order by discount band:")
for band, val in disc_profit.items():
    print(f"   {band:>7} : {val:7.1f}")
print(f"Orders with negative profit: {pct_neg:.1f}%  (avg discount {avg_disc_neg:.0f}%)")
print()
print(f"Top 10% of customers drive {top10pct_share:.1f}% of revenue")
print()
print("Sales by segment:")
for seg, val in by_segment.items():
    print(f"   {seg:>15} : {val:,.0f}  ({val/total_sales*100:.0f}%)")
print("\nCharts saved to images/")
