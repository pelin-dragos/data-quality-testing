select customer_id, full_name, email, country, created_at
from {{ ref('int_customers_checked') }}
where row_status = 'accepted'
