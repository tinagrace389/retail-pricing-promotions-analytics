-- Star schema: Retail Pricing & Promotions Analytics (synthetic data)
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS dim_promotion;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS raw_order_items;

CREATE TABLE raw_order_items (
    order_id TEXT, order_date TEXT, customer_id TEXT, product_id TEXT,
    promotion_id TEXT, quantity INTEGER, list_price REAL,
    discount_pct REAL, unit_cost REAL, channel TEXT, region TEXT
);

CREATE TABLE dim_date (
    date_key TEXT PRIMARY KEY, year INTEGER, month INTEGER,
    month_label TEXT, week_start TEXT, is_weekend INTEGER
);
CREATE TABLE dim_product (
    product_id TEXT PRIMARY KEY, product_name TEXT, category TEXT,
    subcategory TEXT, base_price REAL, unit_cost REAL
);
CREATE TABLE dim_customer (
    customer_id TEXT PRIMARY KEY, segment TEXT, region TEXT, signup_date TEXT
);
CREATE TABLE dim_promotion (
    promotion_id TEXT PRIMARY KEY, promotion_name TEXT, promotion_type TEXT,
    start_date TEXT, end_date TEXT, planned_discount_pct REAL
);
CREATE TABLE fact_order_items (
    order_id TEXT, date_key TEXT, customer_id TEXT, product_id TEXT,
    promotion_id TEXT, channel TEXT, region TEXT, quantity INTEGER,
    list_price REAL, discount_pct REAL, net_price REAL, unit_cost REAL,
    gross_revenue REAL, net_revenue REAL, discount_amount REAL,
    total_cost REAL, gross_margin REAL, is_promoted INTEGER,
    PRIMARY KEY (order_id, product_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id)
);
