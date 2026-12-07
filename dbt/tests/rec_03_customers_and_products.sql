-- REC-03: dimensions hold the same rows and values as staging.
select 'customers' as table_name, problem, customer_id as key
from (
    {{ same_rows(
        "select customer_id, full_name, email, country, created_at from " ~ ref('stg_customers'),
        "select customer_id, full_name, email, country, created_at from " ~ ref('dim_customers')
    ) }}
) as customers
union all
select 'products', problem, product_id
from (
    {{ same_rows(
        "select product_id, name, category, unit_price from " ~ ref('stg_products'),
        "select product_id, name, category, unit_price from " ~ ref('dim_products')
    ) }}
) as products
