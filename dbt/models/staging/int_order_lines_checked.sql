{{ config(materialized='table') }}

with checked as (
    select
        r._batch_id,
        r._row_number,
        to_jsonb(r) as record,
        trim(r.order_id) as order_id,
        case when {{ is_positive_integer('r.line_number') }} then trim(r.line_number)::integer end
            as line_number,
        trim(r.product_id) as product_id,
        case when {{ is_positive_integer('r.quantity') }} then trim(r.quantity)::integer end
            as quantity,
        case when {{ is_amount('r.unit_price') }} then trim(r.unit_price)::numeric(12, 2) end
            as unit_price,
        case
            when o.order_id is null then 'unknown order'
            when not {{ is_positive_integer('r.line_number') }} then 'invalid line_number'
            when p.product_id is null then 'unknown product'
            when not {{ is_positive_integer('r.quantity') }} then 'invalid quantity'
            when not {{ is_amount('r.unit_price') }} then 'invalid unit_price'
        end as reject_reason
    from {{ source('raw', 'order_lines') }} as r
    left join {{ ref('stg_orders') }} as o on o.order_id = trim(r.order_id)
    left join {{ ref('stg_products') }} as p on p.product_id = trim(r.product_id)
)

{{ classify('checked', 'order_id, line_number') }}
