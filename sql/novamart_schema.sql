
CREATE DATABASE IF NOT EXISTS NovaMart_ETL_DB;

USE NovaMart_ETL_DB;

-- 1. Customers
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_name VARCHAR(150),
    email VARCHAR(150),
    city VARCHAR(100),
    registration_date DATE
);

-- 2. Products
CREATE TABLE IF NOT EXISTS products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(150),
    category VARCHAR(100),
    standard_price DECIMAL(12,2),
    active_flag VARCHAR(10)
);

-- 3. Stores
CREATE TABLE IF NOT EXISTS stores (
    store_id VARCHAR(50) PRIMARY KEY,
    store_name VARCHAR(150),
    city VARCHAR(100),
    region VARCHAR(100)
);

-- 4. Sales
CREATE TABLE IF NOT EXISTS sales (
    order_id VARCHAR(50) PRIMARY KEY,
    order_date DATE,
    customer_id VARCHAR(50),
    product_id VARCHAR(50),
    store_id VARCHAR(50),
    quantity INT,
    unit_price DECIMAL(12,2),
    discount DECIMAL(12,2),
    gross_amount DECIMAL(14,2),
    net_sales DECIMAL(14,2)
);

-- 5. ETL Run Log
CREATE TABLE IF NOT EXISTS etl_run_log (
    run_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    status VARCHAR(30),
    start_time DATETIME,
    end_time DATETIME,
    source_count INT DEFAULT 0,
    valid_count INT DEFAULT 0,
    rejected_count INT DEFAULT 0,
    loaded_count INT DEFAULT 0,
    error_details TEXT
);

-- 6. Rejected Records
CREATE TABLE IF NOT EXISTS rejected_records (
    reject_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    run_id BIGINT,
    order_id VARCHAR(50),
    rejection_reason TEXT,
    raw_data JSON
);

-- Verification
SHOW TABLES;
