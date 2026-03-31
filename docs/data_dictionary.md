# Data Dictionary

## Raw tables (PostgreSQL `raw` schema)

### `raw.customers`
- `customer_id` (int): customer identifier.
- `first_name` (text)
- `last_name` (text)
- `email` (text)
- `signup_date` (date)

### `raw.products`
- `product_id` (int): product identifier.
- `product_name` (text)
- `category` (text)
- `price` (numeric)

### `raw.orders`
- `order_id` (int): order identifier.
- `order_date` (date)
- `customer_id` (int)
- `product_id` (int)
- `quantity` (int)
- `unit_price` (numeric)

## Mart tables

### `marts.dim_customers`
Customer dimension.

### `marts.dim_products`
Product dimension.

### `marts.fct_orders`
Order line facts with `line_total`.

### `marts.mart_daily_sales`
Daily aggregate metrics: order count, units sold, gross sales.
