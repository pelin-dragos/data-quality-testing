-- DQ-12: no order is dated after the day its file was loaded.
select o.order_id, o.order_date, b.loaded_at
from {{ ref('int_orders_checked') }} as o
inner join {{ source('raw', 'load_batches') }} as b on b.batch_id = o._batch_id
where o.row_status = 'accepted' and o.order_date > b.loaded_at::date
