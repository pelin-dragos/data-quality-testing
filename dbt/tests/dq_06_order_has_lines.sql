-- DQ-06: every order has at least one line.
select o.order_id
from {{ ref('fct_orders') }} as o
where not exists (
    select 1
    from {{ ref('fct_order_lines') }} as l
    where l.order_id = o.order_id
)
