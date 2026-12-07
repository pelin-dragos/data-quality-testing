select
    l.order_id,
    l.line_number,
    p.product_key,
    l.quantity,
    l.unit_price,
    (l.quantity * l.unit_price)::numeric(14, 2) as line_amount
from {{ ref('stg_order_lines') }} as l
inner join {{ ref('dim_products') }} as p on p.product_id = l.product_id
