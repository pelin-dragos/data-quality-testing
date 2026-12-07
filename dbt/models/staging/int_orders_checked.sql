{{ config(materialized='table') }}

with checked as (
    select
        r._batch_id,
        r._row_number,
        to_jsonb(r) as record,
        trim(r.order_id) as order_id,
        trim(r.customer_id) as customer_id,
        case when {{ is_date('r.order_date') }} then trim(r.order_date)::date end as order_date,
        lower(trim(r.status)) as status,
        case when {{ is_amount('r.total_amount') }} then trim(r.total_amount)::numeric(12, 2) end
            as total_amount,
        case
            when {{ is_blank('r.order_id') }} then 'missing order_id'
            when c.customer_id is null then 'unknown customer'
            when not {{ is_date('r.order_date') }} then 'invalid order_date'
            when coalesce(lower(trim(r.status)), '')
                not in ('placed', 'shipped', 'delivered', 'cancelled') then 'invalid status'
            when not {{ is_amount('r.total_amount') }} then 'invalid total_amount'
        end as reject_reason
    from {{ source('raw', 'orders') }} as r
    left join {{ ref('stg_customers') }} as c on c.customer_id = trim(r.customer_id)
)

{{ classify('checked', 'order_id') }}
