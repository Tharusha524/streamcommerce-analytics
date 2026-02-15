-- Create schemas
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS ml;

-- Raw transactions table (Updated with country column)
CREATE TABLE IF NOT EXISTS raw.transactions (
    transaction_id VARCHAR(50) PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    product_name VARCHAR(255),
    category VARCHAR(100),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(50),
    status VARCHAR(50),
    country VARCHAR(100), -- [FIXED] Added country column
    created_at TIMESTAMP NOT NULL,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Raw clickstream table
CREATE TABLE IF NOT EXISTS raw.clickstream (
    event_id VARCHAR(50) PRIMARY KEY,
    user_id VARCHAR(50),
    session_id VARCHAR(50),
    event_type VARCHAR(50),
    page_url VARCHAR(500),
    product_id VARCHAR(50),
    timestamp TIMESTAMP NOT NULL,
    device_type VARCHAR(50),
    browser VARCHAR(50)
);

-- Raw inventory table
CREATE TABLE IF NOT EXISTS raw.inventory (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(255),
    category VARCHAR(100),
    current_stock INTEGER,
    reorder_level INTEGER,
    unit_cost DECIMAL(10, 2),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Fraud alerts table (Updated schema)
CREATE TABLE IF NOT EXISTS raw.fraud_alerts (
    alert_id VARCHAR(50) PRIMARY KEY,
    transaction_id VARCHAR(50),
    user_id VARCHAR(50),
    severity VARCHAR(20),       -- LOW, MEDIUM, HIGH, CRITICAL
    risk_score DECIMAL(5, 2),    
    rule TEXT,                  
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dynamic Analytics Views (Replacing static tables for live data)

-- 1. Payment Analytics View
DROP TABLE IF EXISTS analytics.payment_analytics;
CREATE OR REPLACE VIEW analytics.payment_analytics AS
SELECT 
    payment_method,
    COUNT(*) as transaction_count,
    SUM(total_amount) as total_revenue,
    MAX(created_at) as updated_at
FROM raw.transactions
GROUP BY payment_method;

-- 2. Geographic Sales View
DROP TABLE IF EXISTS analytics.geographic_sales;
CREATE OR REPLACE VIEW analytics.geographic_sales AS
SELECT 
    COALESCE(country, 'Unknown') as country,
    SUM(total_amount) as total_revenue,
    COUNT(*) as transaction_count,
    MAX(created_at) as updated_at
FROM raw.transactions
GROUP BY country;

-- 3. Product Performance View
DROP TABLE IF EXISTS analytics.product_performance;
CREATE OR REPLACE VIEW analytics.product_performance AS
SELECT 
    product_id, 
    product_name, 
    MAX(created_at) as date, 
    COUNT(*) as total_sales, 
    SUM(total_amount) as revenue, 
    CAST(4.5 AS DECIMAL(3,2)) as avg_rating, 
    category, 
    SUM(quantity) as total_quantity, 
    CASE WHEN SUM(quantity) > 0 THEN CAST(SUM(total_amount) / SUM(quantity) AS DECIMAL(10,2)) ELSE 0 END as avg_price, 
    COUNT(*) as transaction_count 
FROM raw.transactions 
GROUP BY product_id, product_name, category;

-- 4. Customer Segments View
DROP TABLE IF EXISTS analytics.customer_segments;
CREATE OR REPLACE VIEW analytics.customer_segments AS
SELECT 
    user_id,
    CASE 
        WHEN sum(total_amount) > 80000 THEN 'Whale'
        WHEN sum(total_amount) > 50000 THEN 'VIP'
        ELSE 'Regular'
    END AS segment,
    count(*) AS total_purchases,
    sum(total_amount) AS total_spent,
    avg(total_amount) AS avg_order_value,
    max(created_at) AS last_purchase_date
FROM raw.transactions
GROUP BY user_id;

-- ML & Other Infrastructure Tables
CREATE TABLE IF NOT EXISTS ml.customer_features (
    user_id VARCHAR(50) PRIMARY KEY,
    recency_days INTEGER,
    frequency INTEGER,
    monetary DECIMAL(12, 2),
    avg_basket_size DECIMAL(10, 2),
    preferred_category VARCHAR(100),
    churn_probability DECIMAL(5, 4),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ml.demand_forecast (
    forecast_date DATE PRIMARY KEY,
    predicted_revenue DECIMAL(12, 2),
    upper_bound DECIMAL(12, 2),
    lower_bound DECIMAL(12, 2),
    confidence_score DECIMAL(5, 4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON raw.transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON raw.transactions(created_at);
CREATE INDEX IF NOT EXISTS idx_transactions_product_id ON raw.transactions(product_id);
CREATE INDEX IF NOT EXISTS idx_clickstream_user_id ON raw.clickstream(user_id);
CREATE INDEX IF NOT EXISTS idx_clickstream_timestamp ON raw.clickstream(timestamp);
CREATE INDEX IF NOT EXISTS idx_inventory_category ON raw.inventory(category);
