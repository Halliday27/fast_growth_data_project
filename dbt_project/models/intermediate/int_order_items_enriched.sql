select
    o.order_id,
    o.order_date,
    o.customer_id,
    c.first_name,
    c.last_name,
    o.product_id,
    p.product_name,
    p.category,
    o.quantity,
    o.unit_price,
    (o.quantity * o.unit_price)::numeric(14,2) as line_total
from {{ ref('stg_orders') }} o
left join {{ ref('stg_customers') }} c
    on o.customer_id = c.customer_id
left join {{ ref('stg_products') }} p
    on o.product_id = p.product_id
