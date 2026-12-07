-- DQ-10: a line sold at a price other than the list price. Possible (discount), but reported.
{{ config(severity='warn') }}

select l.order_id, l.line_number, l.unit_price, p.unit_price as list_price
from {{ ref('fct_order_lines') }} as l
inner join {{ ref('dim_products') }} as p on p.product_key = l.product_key
where l.unit_price <> p.unit_price
