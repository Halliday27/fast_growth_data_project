-- Initialize PostgreSQL schema for raw landing tables.
CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.customers (
    customer_id INTEGER,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    signup_date DATE
);

CREATE TABLE IF NOT EXISTS raw.products (
    product_id INTEGER,
    product_name TEXT,
    category TEXT,
    price NUMERIC(12,2)
);

CREATE TABLE IF NOT EXISTS raw.orders (
    order_id INTEGER,
    order_date DATE,
    customer_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price NUMERIC(12,2)
);
