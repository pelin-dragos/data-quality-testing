-- DQ-11: two customers should not share an e-mail address (already lower-cased in staging).
{{ config(severity='warn') }}

select email, count(*) as customers
from {{ ref('dim_customers') }}
group by email
having count(*) > 1
