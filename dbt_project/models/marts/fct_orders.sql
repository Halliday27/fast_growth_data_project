select
    order_id,
    order_date,
    customer_id,
    product_id,
    quantity,
    unit_price,
    line_total
from {{ ref('int_order_items_enriched') }}
