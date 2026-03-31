select
    cast(order_id as integer) as order_id,
    cast(order_date as date) as order_date,
    cast(customer_id as integer) as customer_id,
    cast(product_id as integer) as product_id,
    cast(quantity as integer) as quantity,
    cast(unit_price as numeric(12,2)) as unit_price
from raw.orders
