-- REC-02: every raw row appears exactly once in the staging classification, and every rejected
-- row is listed in `rejects`.
{% for table in ['customers', 'products', 'orders', 'order_lines'] %}
select '{{ table }}' as table_name, 'lost before staging' as problem, _batch_id, _row_number
from (
    select _batch_id, _row_number from {{ source('raw', table) }}
    except all
    select _batch_id, _row_number from {{ ref('int_' ~ table ~ '_checked') }}
) as lost
union all
select '{{ table }}', 'added in staging', _batch_id, _row_number
from (
    select _batch_id, _row_number from {{ ref('int_' ~ table ~ '_checked') }}
    except all
    select _batch_id, _row_number from {{ source('raw', table) }}
) as added
union all
select '{{ table }}', 'rejected but not listed', _batch_id, _row_number
from (
    select _batch_id, _row_number from {{ ref('int_' ~ table ~ '_checked') }}
    where row_status = 'rejected'
    except all
    select batch_id, row_number from {{ ref('rejects') }} where table_name = '{{ table }}'
) as unlisted
{% if not loop.last %}union all{% endif %}
{% endfor %}
