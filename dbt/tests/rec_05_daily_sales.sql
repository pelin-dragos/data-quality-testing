-- REC-05: daily sales equal what the facts add up to, day by day.
-- Written differently from the model on purpose: a shared mistake would hide itself.
{% set from_facts %}
    select
        order_date,
        count(distinct order_id) as orders,
        coalesce(sum(quantity), 0)::bigint as units,
        sum(total_amount) filter (where line_rank = 1) as revenue
    from (
        select
            o.order_id,
            o.order_date,
            o.total_amount,
            l.quantity,
            row_number() over (partition by o.order_id order by l.line_number) as line_rank
        from {{ ref('fct_orders') }} as o
        left join {{ ref('fct_order_lines') }} as l on l.order_id = o.order_id
        where o.status <> 'cancelled'
    ) as sold
    group by order_date
{% endset %}
{% set reported %}
    select order_date, orders, units::bigint, revenue from {{ ref('daily_sales') }}
{% endset %}

select problem, order_date from ({{ same_rows(from_facts, reported) }}) as days
