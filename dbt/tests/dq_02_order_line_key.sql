-- DQ-02: an order line is unique by order and line number.
select order_id, line_number, count(*) as copies
from {{ ref('fct_order_lines') }}
group by order_id, line_number
having count(*) > 1 or order_id is null or line_number is null
