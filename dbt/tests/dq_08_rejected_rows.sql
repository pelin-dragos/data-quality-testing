-- DQ-08: any rejected row is reported.
{{ config(severity='warn') }}

select table_name, batch_id, row_number, reason
from {{ ref('rejects') }}
