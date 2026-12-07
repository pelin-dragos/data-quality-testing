-- DQ-05: an order total equals the sum of its lines.
-- Orders without any line are left to DQ-06, so that one defect is not reported twice.
with line_sums as (
    select order_id, sum(line_amount) as lines_amount
    from {{ ref('fct_order_lines') }}
    group by order_id
)

select o.order_id, o.total_amount, s.lines_amount
from {{ ref('fct_orders') }} as o
inner join line_sums as s on s.order_id = o.order_id
where o.total_amount <> s.lines_amount
