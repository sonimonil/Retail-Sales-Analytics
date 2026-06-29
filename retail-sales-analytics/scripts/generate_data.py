"""
generate_data.py
-----------------
Generates a realistic synthetic retail sales dataset for the
Retail Sales Analytics project.

The data is fictional but modeled with real-world patterns:
  - Festive-season demand spikes (Oct-Dec) and a March uplift
  - Year-over-year growth (2024 > 2023)
  - Category-level margin differences
  - Discount levels that can turn high-cost categories unprofitable

Run:  python scripts/generate_data.py
Output: data/retail_sales_data.csv
"""

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)  # fixed seed -> reproducible dataset
N_ORDERS = 10_000

# --- Reference data -------------------------------------------------------
REGION_CITIES = {
    "West":  ["Mumbai", "Pune", "Ahmedabad"],
    "North": ["Delhi", "Jaipur", "Lucknow"],
    "South": ["Bangalore", "Chennai", "Hyderabad"],
    "East":  ["Kolkata", "Bhubaneswar", "Patna"],
}
# Region demand weights (West & North are larger markets here)
REGION_WEIGHTS = {"West": 0.32, "North": 0.28, "South": 0.25, "East": 0.15}

# category -> (price_low, price_high, cost_ratio)  cost_ratio = COGS as % of price
CATEGORIES = {
    "Electronics":     (200, 2000, 0.70),
    "Furniture":       (100, 1500, 0.65),
    "Clothing":        (20,   300, 0.45),
    "Office Supplies": (5,    100, 0.55),
    "Groceries":       (2,     50, 0.80),
}
CATEGORY_WEIGHTS = {
    "Electronics": 0.18, "Furniture": 0.15, "Clothing": 0.27,
    "Office Supplies": 0.22, "Groceries": 0.18,
}
PRODUCTS = {
    "Electronics":     ["Wireless Headphones", "Smartphone", "Laptop", "Smartwatch", "Bluetooth Speaker"],
    "Furniture":       ["Office Chair", "Standing Desk", "Bookshelf", "Sofa", "Dining Table"],
    "Clothing":        ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Formal Shirt"],
    "Office Supplies": ["Notebook", "Pen Set", "Stapler", "Printer Paper", "Desk Organizer"],
    "Groceries":       ["Coffee Beans", "Olive Oil", "Tea Pack", "Snack Box", "Spice Set"],
}
SEGMENTS = ["Consumer", "Corporate", "Small Business"]
SEGMENT_WEIGHTS = [0.60, 0.25, 0.15]
SHIP_MODES = ["Standard", "Express", "Same Day"]
SHIP_WEIGHTS = [0.60, 0.30, 0.10]

# Monthly seasonality multiplier (index 1..12). Festive Q4 + March spike.
MONTH_SEASONALITY = {
    1: 0.85, 2: 0.80, 3: 1.15, 4: 0.95, 5: 0.90, 6: 0.95,
    7: 1.00, 8: 1.05, 9: 1.05, 10: 1.30, 11: 1.35, 12: 1.25,
}

# --- Build a customer pool (each customer has a fixed segment & region) ---
N_CUSTOMERS = 800
cust_ids = [f"CUST-{i:04d}" for i in range(1, N_CUSTOMERS + 1)]
cust_segment = RNG.choice(SEGMENTS, size=N_CUSTOMERS, p=SEGMENT_WEIGHTS)
cust_region = RNG.choice(list(REGION_WEIGHTS), size=N_CUSTOMERS,
                         p=list(REGION_WEIGHTS.values()))
customer_lookup = {
    cid: (seg, reg) for cid, seg, reg in zip(cust_ids, cust_segment, cust_region)
}

# --- Generate a weighted set of order dates (seasonality + YoY growth) ----
all_days = pd.date_range("2023-01-01", "2024-12-31", freq="D")
day_weights = []
for d in all_days:
    w = MONTH_SEASONALITY[d.month]
    if d.year == 2024:
        w *= 1.18  # ~18% YoY growth
    day_weights.append(w)
day_weights = np.array(day_weights)
day_weights /= day_weights.sum()
order_dates = RNG.choice(all_days, size=N_ORDERS, p=day_weights)

# --- Generate each order --------------------------------------------------
rows = []
chosen_customers = RNG.choice(cust_ids, size=N_ORDERS)
chosen_categories = RNG.choice(list(CATEGORY_WEIGHTS), size=N_ORDERS,
                               p=list(CATEGORY_WEIGHTS.values()))

for i in range(N_ORDERS):
    cust = chosen_customers[i]
    segment, region = customer_lookup[cust]
    city = RNG.choice(REGION_CITIES[region])
    category = chosen_categories[i]
    product = RNG.choice(PRODUCTS[category])

    p_low, p_high, cost_ratio = CATEGORIES[category]
    unit_price = round(float(RNG.uniform(p_low, p_high)), 2)

    # Lower-value items sell in higher quantities
    if unit_price < 50:
        quantity = int(RNG.integers(1, 11))
    elif unit_price < 300:
        quantity = int(RNG.integers(1, 6))
    else:
        quantity = int(RNG.integers(1, 4))

    # Discounts: corporate/small business get deeper discounts on average
    base_disc = {"Consumer": 0.05, "Corporate": 0.12, "Small Business": 0.10}[segment]
    discount = float(np.clip(RNG.normal(base_disc, 0.07), 0, 0.40))
    discount = round(discount, 2)

    gross = unit_price * quantity
    sales = round(gross * (1 - discount), 2)
    cost = unit_price * cost_ratio * quantity
    profit = round(sales - cost, 2)

    rows.append({
        "order_id": f"ORD-{i+1:05d}",
        "order_date": pd.Timestamp(order_dates[i]).date(),
        "customer_id": cust,
        "customer_segment": segment,
        "region": region,
        "city": city,
        "product_category": category,
        "product_name": product,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "sales": sales,
        "profit": profit,
        "ship_mode": RNG.choice(SHIP_MODES, p=SHIP_WEIGHTS),
    })

df = pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)
df.to_csv("data/retail_sales_data.csv", index=False)

print(f"Generated {len(df):,} orders -> data/retail_sales_data.csv")
print(df.head(5).to_string(index=False))
print("\nQuick totals:")
print(f"  Total Sales : {df['sales'].sum():,.0f}")
print(f"  Total Profit: {df['profit'].sum():,.0f}")
print(f"  Date range  : {df['order_date'].min()} -> {df['order_date'].max()}")
