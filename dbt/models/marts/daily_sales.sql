-- Cancelled orders are not sales. Lines are summed per order first, so orders are counted once.
with order_units as (
    select order_id, sum(quantity) as units
    from {{ ref('fct_order_lines') }}
    group by order_id
)

select
    o.order_date,
    count(*) as orders,
    coalesce(sum(u.units), 0) as units,
    sum(o.total_amount) as revenue
from {{ ref('fct_orders') }} as o
left join order_units as u on u.order_id = o.order_id
where o.status <> 'cancelled'
group by o.order_date
