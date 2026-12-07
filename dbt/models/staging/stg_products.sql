select product_id, name, category, unit_price
from {{ ref('int_products_checked') }}
where row_status = 'accepted'
