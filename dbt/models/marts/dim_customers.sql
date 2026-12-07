select md5(customer_id) as customer_key, customer_id, full_name, email, country, created_at
from {{ ref('stg_customers') }}
