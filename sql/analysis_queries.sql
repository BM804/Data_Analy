-- =====================================================================
-- analysis_queries.sql
-- Sales Performance Dashboard — Analysis Queries
--
-- These queries answer the questions the Power BI dashboard visualizes.
-- Tested against the `sales` table created in create_database.sql.
-- Syntax is ANSI-standard / MySQL-compatible; minor tweaks noted for
-- PostgreSQL / SQLite where relevant.
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. TOTAL SALES & TOTAL PROFIT (headline KPIs)
-- ---------------------------------------------------------------------
SELECT
    ROUND(SUM(sales), 2)   AS total_sales,
    ROUND(SUM(profit), 2)  AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS overall_profit_margin_pct,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers
FROM sales;


-- ---------------------------------------------------------------------
-- 2. TOP 10 PRODUCTS BY SALES
-- ---------------------------------------------------------------------
SELECT
    product_name,
    category,
    sub_category,
    ROUND(SUM(sales), 2)    AS total_sales,
    ROUND(SUM(profit), 2)   AS total_profit,
    SUM(quantity)            AS units_sold
FROM sales
GROUP BY product_name, category, sub_category
ORDER BY total_sales DESC
LIMIT 10;


-- ---------------------------------------------------------------------
-- 3. TOP 10 PRODUCTS BY PROFIT (often a different list than #2 — worth
--    comparing on the dashboard to spot high-revenue/low-margin items)
-- ---------------------------------------------------------------------
SELECT
    product_name,
    category,
    ROUND(SUM(sales), 2)   AS total_sales,
    ROUND(SUM(profit), 2)  AS total_profit
FROM sales
GROUP BY product_name, category
ORDER BY total_profit DESC
LIMIT 10;


-- ---------------------------------------------------------------------
-- 4. TOP 10 CUSTOMERS BY SALES
-- ---------------------------------------------------------------------
SELECT
    customer_id,
    customer_name,
    segment,
    ROUND(SUM(sales), 2)     AS total_sales,
    ROUND(SUM(profit), 2)    AS total_profit,
    COUNT(DISTINCT order_id) AS order_count
FROM sales
GROUP BY customer_id, customer_name, segment
ORDER BY total_sales DESC
LIMIT 10;


-- ---------------------------------------------------------------------
-- 5. MONTHLY SALES TREND
-- ---------------------------------------------------------------------
SELECT
    order_year_month,
    ROUND(SUM(sales), 2)  AS monthly_sales,
    ROUND(SUM(profit), 2) AS monthly_profit,
    COUNT(DISTINCT order_id) AS order_count
FROM sales
GROUP BY order_year_month
ORDER BY order_year_month;


-- ---------------------------------------------------------------------
-- 6. YEAR-OVER-YEAR SALES GROWTH
-- ---------------------------------------------------------------------
SELECT
    order_year,
    ROUND(SUM(sales), 2) AS yearly_sales,
    ROUND(SUM(profit), 2) AS yearly_profit
FROM sales
GROUP BY order_year
ORDER BY order_year;


-- ---------------------------------------------------------------------
-- 7. REGION-WISE SALES & PROFIT
-- ---------------------------------------------------------------------
SELECT
    region,
    ROUND(SUM(sales), 2)   AS total_sales,
    ROUND(SUM(profit), 2)  AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS profit_margin_pct,
    COUNT(DISTINCT order_id) AS order_count
FROM sales
GROUP BY region
ORDER BY total_sales DESC;


-- ---------------------------------------------------------------------
-- 8. STATE-LEVEL SALES (drill-down beneath region)
-- ---------------------------------------------------------------------
SELECT
    region,
    state,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit
FROM sales
GROUP BY region, state
ORDER BY total_sales DESC
LIMIT 15;


-- ---------------------------------------------------------------------
-- 9. CATEGORY & SUB-CATEGORY PERFORMANCE
-- ---------------------------------------------------------------------
SELECT
    category,
    sub_category,
    ROUND(SUM(sales), 2)   AS total_sales,
    ROUND(SUM(profit), 2)  AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS profit_margin_pct,
    SUM(quantity)            AS units_sold
FROM sales
GROUP BY category, sub_category
ORDER BY total_sales DESC;


-- ---------------------------------------------------------------------
-- 10. CATEGORY PERFORMANCE BY SEGMENT (cross-tab for deeper insight)
-- ---------------------------------------------------------------------
SELECT
    category,
    segment,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit
FROM sales
GROUP BY category, segment
ORDER BY category, total_sales DESC;


-- ---------------------------------------------------------------------
-- 11. SALES BY SHIP MODE (operational insight)
-- ---------------------------------------------------------------------
SELECT
    ship_mode,
    COUNT(DISTINCT order_id)                       AS order_count,
    ROUND(AVG(JULIANDAY(ship_date) - JULIANDAY(order_date)), 2) AS avg_days_to_ship, -- SQLite syntax
    -- MySQL equivalent:  ROUND(AVG(DATEDIFF(ship_date, order_date)), 2) AS avg_days_to_ship,
    ROUND(SUM(sales), 2)                            AS total_sales
FROM sales
GROUP BY ship_mode
ORDER BY total_sales DESC;


-- ---------------------------------------------------------------------
-- 12. DISCOUNT IMPACT ON PROFIT (are heavy discounts eroding margin?)
-- ---------------------------------------------------------------------
SELECT
    CASE
        WHEN discount = 0 THEN 'No Discount'
        WHEN discount <= 0.2 THEN 'Low (0-20%)'
        WHEN discount <= 0.4 THEN 'Medium (21-40%)'
        ELSE 'High (40%+)'
    END AS discount_band,
    COUNT(*)                AS order_lines,
    ROUND(SUM(sales), 2)    AS total_sales,
    ROUND(SUM(profit), 2)   AS total_profit,
    ROUND(AVG(profit), 2)   AS avg_profit_per_line
FROM sales
GROUP BY discount_band
ORDER BY total_sales DESC;


-- ---------------------------------------------------------------------
-- 13. TOP LOSS-MAKING PRODUCTS (negative profit — candidates to review)
-- ---------------------------------------------------------------------
SELECT
    product_name,
    category,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit
FROM sales
GROUP BY product_name, category
HAVING SUM(profit) < 0
ORDER BY total_profit ASC
LIMIT 10;


-- ---------------------------------------------------------------------
-- 14. CUSTOMER SEGMENT SUMMARY
-- ---------------------------------------------------------------------
SELECT
    segment,
    COUNT(DISTINCT customer_id) AS customer_count,
    ROUND(SUM(sales), 2)        AS total_sales,
    ROUND(SUM(sales) / COUNT(DISTINCT customer_id), 2) AS avg_sales_per_customer
FROM sales
GROUP BY segment
ORDER BY total_sales DESC;
