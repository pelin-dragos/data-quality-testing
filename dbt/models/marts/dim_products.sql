select md5(product_id) as product_key, product_id, name, category, unit_price
from {{ ref('stg_products') }}
