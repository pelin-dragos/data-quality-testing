{# Rows present on one side only. `except all` keeps duplicates, so a doubled row is found too. #}
{% macro same_rows(expected, actual) %}
    (select 'missing in target' as problem, e.* from (({{ expected }}) except all ({{ actual }})) as e)
    union all
    (select 'unexpected in target' as problem, a.* from (({{ actual }}) except all ({{ expected }})) as a)
{% endmacro %}
