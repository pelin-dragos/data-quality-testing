# Data quality rules

Every rule has an id, a reason and an owner role. The test that implements it carries the id in its
name or in the table below.

**Severity:** `error` stops the pipeline (the data cannot be trusted). `warn` is reported only
(suspicious, but possible in a real shop).

**Owner roles:** *data engineer* (loading and transformation), *sales operations* (orders),
*catalogue manager* (products), *customer service* (customers).

A test passes when its query returns no rows.

| Id | Rule | Dimension | Severity | Owner | Reason | Test |
|---|---|---|---|---|---|---|
| DQ-01 | Every customer, product and order has one non-empty key | uniqueness, completeness | error | data engineer | Duplicated keys multiply rows in every join | `unique`, `not_null` |
| DQ-02 | An order line is unique by order and line number | uniqueness | error | data engineer | A repeated line counts revenue twice | `dq_02_order_line_key` |
| DQ-03 | Facts point to an existing order, customer and product | referential integrity | error | data engineer | Orphan rows vanish from reports that join | `relationships` |
| DQ-04 | An order status is one of the four known values | validity | error | sales operations | Reports filter by status | `accepted_values` |
| DQ-05 | An order total equals the sum of its lines | consistency | error | sales operations | The two figures feed different reports | `dq_05_order_total_matches_lines` |
| DQ-06 | Every order has at least one line | completeness | error | sales operations | An order without lines was probably cut in transfer | `dq_06_order_has_lines` |
| DQ-07 | No order is dated before its customer signed up | business rule | error | sales operations | It points to a wrong date or a wrong customer | `dq_07_order_not_before_signup` |
| DQ-08 | No row is rejected by staging | completeness | warn | data engineer | Each rejected row needs a look | `dq_08_rejected_rows` |
| DQ-09 | At most 1% of a table's raw rows are rejected | completeness | error | data engineer | Many rejects mean a broken delivery, not bad rows | `dq_09_rejected_share` |
| DQ-10 | A line is sold at the product's list price | consistency | warn | catalogue manager | Discounts and price changes happen, but should be visible | `dq_10_line_price_differs_from_list` |
| DQ-11 | Two customers do not share an e-mail address | uniqueness | warn | customer service | Probably one person registered twice | `dq_11_shared_email` |

## Not covered yet

- Source to target reconciliation and transformation regression: stage 4.
- Freshness (how old the newest delivery is): the source files carry no delivery time.
