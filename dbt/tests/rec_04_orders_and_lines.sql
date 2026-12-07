-- REC-04: facts hold the same rows and values as staging, with each key pointing to the same
-- customer or product.
{% set staged_orders %}
    select order_id, customer_id, order_date, status, total_amount from {{ ref('stg_orders') }}
{% endset %}
{% set mart_orders %}
    select o.order_id, c.customer_id, o.order_date, o.status, o.total_amount
    from {{ ref('fct_orders') }} as o
    left join {{ ref('dim_customers') }} as c on c.customer_key = o.customer_key
{% endset %}
{% set staged_lines %}
    select order_id, line_number, product_id, quantity, unit_price,
        (quantity * unit_price)::numeric(14, 2) as line_amount
    from {{ ref('stg_order_lines') }}
{% endset %}
{% set mart_lines %}
    select l.order_id, l.line_number, p.product_id, l.quantity, l.unit_price, l.line_amount
    from {{ ref('fct_order_lines') }} as l
    left join {{ ref('dim_products') }} as p on p.product_key = l.product_key
{% endset %}

select 'orders' as table_name, problem, order_id
from ({{ same_rows(staged_orders, mart_orders) }}) as orders
union all
select 'order_lines', problem, order_id
from ({{ same_rows(staged_lines, mart_lines) }}) as order_lines
