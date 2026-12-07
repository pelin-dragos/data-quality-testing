{{ config(materialized='table') }}

{% for entity in ['customers', 'products', 'orders', 'order_lines'] %}
select
    '{{ entity }}' as table_name,
    _batch_id as batch_id,
    _row_number as row_number,
    final_reason as reason,
    record
from {{ ref('int_' ~ entity ~ '_checked') }}
where row_status = 'rejected'
{% if not loop.last %}union all{% endif %}
{% endfor %}
