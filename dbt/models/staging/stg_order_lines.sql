select order_id, line_number, product_id, quantity, unit_price
from {{ ref('int_order_lines_checked') }}
where row_status = 'accepted'
