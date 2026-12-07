-- DQ-09: more than 1% rejected rows in a table means the delivery itself is broken.
with delivered as (
{% for table in ['customers', 'products', 'orders', 'order_lines'] %}
    select '{{ table }}' as table_name, count(*) as raw_rows
    from {{ source('raw', table) }}
    {% if not loop.last %}union all{% endif %}
{% endfor %}
),

refused as (
    select table_name, count(*) as rejected_rows
    from {{ ref('rejects') }}
    group by table_name
)

select d.table_name, r.rejected_rows, d.raw_rows
from delivered as d
inner join refused as r on r.table_name = d.table_name
where r.rejected_rows > 0.01 * d.raw_rows
