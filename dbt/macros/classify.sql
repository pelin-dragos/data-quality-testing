{#
    Give every raw row exactly one status, so that no row disappears without an explanation.

    rejected    the row is invalid (reject_reason set by the caller), or the same file holds a
                later row with the same key
    superseded  a newer file delivered a valid row with the same key
    accepted    the current version of the key

    `checked` is a CTE with the typed columns, _batch_id, _row_number, record and reject_reason.
#}
{% macro classify(checked, key_columns) %}
    {% set window %}partition by {{ key_columns }}, (reject_reason is null){% endset %}
    , ranked as (
        select
            *,
            row_number() over ({{ window }} order by _batch_id desc, _row_number desc) as position,
            max(_batch_id) over ({{ window }}) as newest_batch
        from {{ checked }}
    )

    select
        ranked.*,
        case
            when reject_reason is not null then 'rejected'
            when position = 1 then 'accepted'
            when _batch_id = newest_batch then 'rejected'
            else 'superseded'
        end as row_status,
        coalesce(
            reject_reason,
            case when position > 1 and _batch_id = newest_batch then 'duplicate key in file' end
        ) as final_reason
    from ranked
{% endmacro %}
