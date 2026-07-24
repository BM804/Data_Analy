-- =====================================================================
-- create_database.sql
-- Sales Performance Dashboard — Database & Table Setup
--
-- Written in standard ANSI SQL / MySQL-compatible syntax.
-- Works with MySQL, PostgreSQL (see notes), and SQLite (see notes).
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Create database (MySQL / PostgreSQL syntax — comment out for SQLite,
--    since SQLite databases are just files and don't use CREATE DATABASE)
-- ---------------------------------------------------------------------
CREATE DATABASE IF NOT EXISTS superstore_sales;
USE superstore_sales;

-- ---------------------------------------------------------------------
-- 2. Drop table if it already exists (safe re-run)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS sales;

-- ---------------------------------------------------------------------
-- 3. Create the main sales fact table
--    Mirrors dataset/superstore_cleaned.csv one-to-one.
-- ---------------------------------------------------------------------
CREATE TABLE sales (
    row_id             INTEGER PRIMARY KEY AUTO_INCREMENT,   -- SQLite: use INTEGER PRIMARY KEY AUTOINCREMENT
    order_id           VARCHAR(20)     NOT NULL,
    order_date         DATE            NOT NULL,
    ship_date          DATE            NOT NULL,
    ship_mode          VARCHAR(30),
    customer_id        VARCHAR(20)     NOT NULL,
    customer_name      VARCHAR(100),
    segment            VARCHAR(30),
    country             VARCHAR(60),
    city               VARCHAR(60),
    state              VARCHAR(60),
    postal_code        VARCHAR(10),
    region              VARCHAR(20),
    product_id         VARCHAR(30),
    category           VARCHAR(30),
    sub_category       VARCHAR(30),
    product_name       VARCHAR(150),
    sales              DECIMAL(12, 2)  NOT NULL,
    quantity           INT             NOT NULL,
    discount           DECIMAL(5, 2)   DEFAULT 0,
    profit             DECIMAL(12, 2),
    profit_margin      DECIMAL(6, 4),
    order_year         INT,
    order_month        INT,
    order_year_month   VARCHAR(7)
);

-- ---------------------------------------------------------------------
-- 4. Helpful indexes for the queries the dashboard will run repeatedly
-- ---------------------------------------------------------------------
CREATE INDEX idx_sales_order_date   ON sales (order_date);
CREATE INDEX idx_sales_region       ON sales (region);
CREATE INDEX idx_sales_category     ON sales (category);
CREATE INDEX idx_sales_customer     ON sales (customer_id);
CREATE INDEX idx_sales_product      ON sales (product_id);

-- ---------------------------------------------------------------------
-- 5. Load the cleaned CSV into the table
--
--    MySQL:
--      LOAD DATA LOCAL INFILE 'dataset/superstore_cleaned.csv'
--      INTO TABLE sales
--      FIELDS TERMINATED BY ',' ENCLOSED BY '"'
--      LINES TERMINATED BY '\n'
--      IGNORE 1 ROWS
--      (order_id, order_date, ship_date, ship_mode, customer_id, customer_name,
--       segment, country, city, state, postal_code, region, product_id,
--       category, sub_category, product_name, sales, quantity, discount,
--       profit, profit_margin, order_year, order_month, order_year_month);
--
--    PostgreSQL:
--      \copy sales(order_id, order_date, ship_date, ship_mode, customer_id,
--        customer_name, segment, country, city, state, postal_code, region,
--        product_id, category, sub_category, product_name, sales, quantity,
--        discount, profit, profit_margin, order_year, order_month, order_year_month)
--      FROM 'dataset/superstore_cleaned.csv' WITH (FORMAT csv, HEADER true);
--
--    SQLite (via CLI):
--      .mode csv
--      .import --skip 1 dataset/superstore_cleaned.csv sales
--
--    Or use python/load_to_sqlite.py included in this repo, which builds
--    dataset/superstore.db automatically from the cleaned CSV using pandas.
-- ---------------------------------------------------------------------
