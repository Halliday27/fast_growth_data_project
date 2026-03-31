select
    order_date,
    count(distinct order_id) as orders_count,
    sum(quantity) as units_sold,
    sum(line_total)::numeric(14,2) as gross_sales
from {{ ref('fct_orders') }}
group by order_date
order by order_date
