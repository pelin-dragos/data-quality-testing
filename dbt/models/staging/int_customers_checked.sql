{{ config(materialized='table') }}

with checked as (
    select
        _batch_id,
        _row_number,
        to_jsonb(r) as record,
        trim(customer_id) as customer_id,
        trim(full_name) as full_name,
        lower(trim(email)) as email,
        upper(trim(country)) as country,
        case when {{ is_date('created_at') }} then trim(created_at)::date end as created_at,
        case
            when {{ is_blank('customer_id') }} then 'missing customer_id'
            when {{ is_blank('full_name') }} then 'missing full_name'
            when coalesce(trim(email), '') !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then 'invalid email'
            when coalesce(upper(trim(country)), '') !~ '^[A-Z]{2}$' then 'invalid country'
            when not {{ is_date('created_at') }} then 'invalid created_at'
        end as reject_reason
    from {{ source('raw', 'customers') }} as r
)

{{ classify('checked', 'customer_id') }}
