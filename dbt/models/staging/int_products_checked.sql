{{ config(materialized='table') }}

with checked as (
    select
        _batch_id,
        _row_number,
        to_jsonb(r) as record,
        trim(product_id) as product_id,
        trim(name) as name,
        lower(trim(category)) as category,
        case when {{ is_amount('unit_price') }} then trim(unit_price)::numeric(12, 2) end
            as unit_price,
        case
            when {{ is_blank('product_id') }} then 'missing product_id'
            when {{ is_blank('name') }} then 'missing name'
            when {{ is_blank('category') }} then 'missing category'
            when not {{ is_amount('unit_price') }} then 'invalid unit_price'
        end as reject_reason
    from {{ source('raw', 'products') }} as r
)

{{ classify('checked', 'product_id') }}
