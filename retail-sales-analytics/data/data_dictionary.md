# Data Dictionary — `retail_sales_data.csv`

A fictional retail/e-commerce transaction dataset (10,000 orders, FY2023–2024).
Each row is a single order line.

| Column | Type | Description |
|--------|------|-------------|
| `order_id` | string | Unique order identifier (e.g. `ORD-00001`) |
| `order_date` | date | Date the order was placed (2023-01-01 to 2024-12-31) |
| `customer_id` | string | Unique customer identifier (e.g. `CUST-0001`) |
| `customer_segment` | string | Customer type: `Consumer`, `Corporate`, or `Small Business` |
| `region` | string | Sales region: `West`, `North`, `South`, or `East` |
| `city` | string | City within the region |
| `product_category` | string | `Electronics`, `Furniture`, `Clothing`, `Office Supplies`, `Groceries` |
| `product_name` | string | Specific product sold |
| `quantity` | integer | Units purchased in the order |
| `unit_price` | decimal | Price per unit before discount |
| `discount` | decimal | Discount applied (0.00–0.40, i.e. 0%–40%) |
| `sales` | decimal | Net revenue = `quantity × unit_price × (1 − discount)` |
| `profit` | decimal | Net profit = `sales − cost of goods sold` |
| `ship_mode` | string | `Standard`, `Express`, or `Same Day` |

> **Note:** This data is **synthetically generated** (see `scripts/generate_data.py`)
> with realistic patterns — seasonality, year-over-year growth, and category-level
> margins. It contains no real or personal information.
