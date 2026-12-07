select o.order_id, c.customer_key, o.order_date, o.status, o.total_amount
from {{ ref('stg_orders') }} as o
inner join {{ ref('dim_customers') }} as c on c.customer_id = o.customer_id
