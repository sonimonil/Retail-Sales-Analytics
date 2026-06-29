-- ============================================================================
--  Retail Sales Analytics — SQL Business Analysis
--  Dataset: retail_sales_data.csv  (load into a `sales` table)
--  Dialect: standard SQL (tested logic; minor syntax may vary by engine —
--           notes added where PostgreSQL / MySQL differ)
-- ============================================================================


-- ----------------------------------------------------------------------------
-- 0. Table definition (load the CSV into this table)
-- ----------------------------------------------------------------------------
CREATE TABLE sales (
    order_id         VARCHAR(20),
    order_date       DATE,
    customer_id      VARCHAR(20),
    customer_segment VARCHAR(20),
    region           VARCHAR(20),
    city             VARCHAR(30),
    product_category VARCHAR(30),
    product_name     VARCHAR(50),
    quantity         INT,
    unit_price       DECIMAL(10,2),
    discount         DECIMAL(4,2),
    sales            DECIMAL(12,2),
    profit           DECIMAL(12,2),
    ship_mode        VARCHAR(20)
);


-- ----------------------------------------------------------------------------
-- 1. Headline KPIs
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                AS total_orders,
    ROUND(SUM(sales), 0)                    AS total_revenue,
    ROUND(SUM(profit), 0)                   AS total_profit,
    ROUND(AVG(sales), 0)                    AS avg_order_value,
    ROUND(SUM(profit) / SUM(sales) * 100, 1) AS profit_margin_pct
FROM sales;


-- ----------------------------------------------------------------------------
-- 2. Monthly revenue with month-over-month growth (window function: LAG)
-- ----------------------------------------------------------------------------
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', order_date) AS month,   -- MySQL: DATE_FORMAT(order_date,'%Y-%m-01')
        SUM(sales) AS revenue
    FROM sales
    GROUP BY DATE_TRUNC('month', order_date)
)
SELECT
    month,
    ROUND(revenue, 0) AS revenue,
    ROUND(revenue - LAG(revenue) OVER (ORDER BY month), 0) AS mom_change,
    ROUND( (revenue - LAG(revenue) OVER (ORDER BY month))
           / LAG(revenue) OVER (ORDER BY month) * 100, 1)  AS mom_growth_pct
FROM monthly
ORDER BY month;


-- ----------------------------------------------------------------------------
-- 3. Revenue by region with share of total (window function)
-- ----------------------------------------------------------------------------
SELECT
    region,
    ROUND(SUM(sales), 0) AS revenue,
    ROUND(SUM(sales) * 100.0 / SUM(SUM(sales)) OVER (), 1) AS pct_of_total
FROM sales
GROUP BY region
ORDER BY revenue DESC;


-- ----------------------------------------------------------------------------
-- 4. Top 10 products by revenue (ranking window function)
-- ----------------------------------------------------------------------------
WITH product_rev AS (
    SELECT
        product_name,
        product_category,
        SUM(sales)  AS revenue,
        SUM(profit) AS profit
    FROM sales
    GROUP BY product_name, product_category
)
SELECT
    RANK() OVER (ORDER BY revenue DESC) AS rank,
    product_name,
    product_category,
    ROUND(revenue, 0) AS revenue,
    ROUND(profit, 0)  AS profit
FROM product_rev
ORDER BY revenue DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- 5. Category profitability (where is the margin, not just the revenue?)
-- ----------------------------------------------------------------------------
SELECT
    product_category,
    ROUND(SUM(sales), 0)                     AS revenue,
    ROUND(SUM(profit), 0)                    AS profit,
    ROUND(SUM(profit) / SUM(sales) * 100, 1) AS margin_pct
FROM sales
GROUP BY product_category
ORDER BY margin_pct DESC;


-- ----------------------------------------------------------------------------
-- 6. Discount impact on profitability (CASE-based banding)
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN discount <= 0.10 THEN '0-10%'
        WHEN discount <= 0.20 THEN '10-20%'
        WHEN discount <= 0.30 THEN '20-30%'
        ELSE '30%+'
    END AS discount_band,
    COUNT(*)                AS orders,
    ROUND(AVG(profit), 1)   AS avg_profit_per_order,
    ROUND(AVG(discount)*100, 0) AS avg_discount_pct
FROM sales
GROUP BY 1
ORDER BY 1;


-- ----------------------------------------------------------------------------
-- 7. Customer concentration — cumulative % of revenue (running total)
--    Answers: what share of revenue comes from the top customers?
-- ----------------------------------------------------------------------------
WITH cust AS (
    SELECT customer_id, SUM(sales) AS revenue
    FROM sales
    GROUP BY customer_id
),
ranked AS (
    SELECT
        customer_id,
        revenue,
        SUM(revenue) OVER (ORDER BY revenue DESC
                           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_revenue,
        SUM(revenue) OVER () AS total_revenue
    FROM cust
)
SELECT
    customer_id,
    ROUND(revenue, 0) AS revenue,
    ROUND(running_revenue * 100.0 / total_revenue, 1) AS cumulative_pct
FROM ranked
ORDER BY revenue DESC
LIMIT 20;


-- ----------------------------------------------------------------------------
-- 8. Top 10 customers by lifetime value
-- ----------------------------------------------------------------------------
SELECT
    customer_id,
    customer_segment,
    COUNT(*)            AS orders,
    ROUND(SUM(sales), 0) AS lifetime_value
FROM sales
GROUP BY customer_id, customer_segment
ORDER BY lifetime_value DESC
LIMIT 10;
