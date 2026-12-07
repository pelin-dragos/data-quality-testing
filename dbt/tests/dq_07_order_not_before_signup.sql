-- DQ-07: no order is dated before its customer signed up. The same day is allowed.
select o.order_id, o.order_date, c.customer_id, c.created_at
from {{ ref('fct_orders') }} as o
inner join {{ ref('dim_customers') }} as c on c.customer_key = o.customer_key
where o.order_date < c.created_at
