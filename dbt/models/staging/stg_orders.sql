select order_id, customer_id, order_date, status, total_amount
from {{ ref('int_orders_checked') }}
where row_status = 'accepted'
