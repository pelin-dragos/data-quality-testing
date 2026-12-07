-- DQ-13: a row refused because its customer, order or product is not available. The sale it
-- belongs to is missing from the marts, so this blocks (DQ-08 alone would only warn).
select table_name, batch_id, row_number, reason
from {{ ref('rejects') }}
where reason in ('unknown customer', 'unknown order', 'unknown product')
