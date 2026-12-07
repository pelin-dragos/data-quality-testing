{# Text checks that must pass before a cast, so that a bad value is rejected instead of crashing. #}
{% macro is_date(column) -%}
    (coalesce(trim({{ column }}), '') ~ '^\d{4}-\d{2}-\d{2}$'
        and pg_input_is_valid(trim({{ column }}), 'date'))
{%- endmacro %}

{% macro is_amount(column) -%}
    (coalesce(trim({{ column }}), '') ~ '^\d{1,10}(\.\d{1,2})?$')
{%- endmacro %}

{% macro is_positive_integer(column) -%}
    (coalesce(trim({{ column }}), '') ~ '^[1-9]\d{0,5}$')
{%- endmacro %}

{% macro is_blank(column) -%}
    (coalesce(trim({{ column }}), '') = '')
{%- endmacro %}
