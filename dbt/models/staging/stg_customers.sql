select
    trim(customer_id) as customer_id,
    trim(full_name) as full_name,
    lower(trim(email)) as email,
    upper(trim(country)) as country,
    cast(created_at as date) as created_at
from {{ source('raw', 'customers') }}
