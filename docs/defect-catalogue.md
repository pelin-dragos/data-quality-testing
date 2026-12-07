# Planted defects

Each defect is planted on its own, and the run must raise **exactly** the rules listed: no fewer,
and no others. Clean data must raise none. Proof: `tests/integration/test_defects.py`.

Limits of this proof: the same people wrote the defects and the rules, and the rules existed first.
It shows what these defect types do, not that other defects would be caught.
DQ-12 and DQ-13 were added after the first run showed D15 undetected and D09 only warned about.

## Data defects (in the delivered files)

| Id | Defect | Rules that react |
|---|---|---|
| D01 | A customer is delivered twice | DQ-08 |
| D02 | An order line is delivered twice | DQ-08 |
| D03 | An order total is off by 0.01 | DQ-05 |
| D04 | An order arrives without lines | DQ-06 |
| D05 | One line of an order is lost | DQ-05 |
| D06 | An order predates the signup | DQ-07 |
| D07 | Two customers share an e-mail | DQ-11 |
| D08 | A line is not at list price | DQ-10 |
| D09 | An order names an unknown customer | DQ-08, DQ-13 |
| D10 | An order has an unknown status | DQ-08, DQ-13 |
| D11 | One price in twenty uses a decimal comma | DQ-05, DQ-06, DQ-08, DQ-09 |
| D12 | A wrong quantity, with the total changed to match | **not detected** |
| D13 | The last 25 orders are never delivered | **not detected** |
| D14 | A wrong but valid country code | **not detected** |
| D15 | An order is dated in the year 2099 | DQ-12 |

DQ-08, DQ-10 and DQ-11 are warnings: a defect that raises only those is reported and the run goes on.
D10 also raises DQ-13 because the lines of the refused order have no order to belong to.

## Code defects (in a copy of a transformation)

| Id | Defect | Rules that react |
|---|---|---|
| C01 | Daily sales include cancelled orders | REC-05 |
| C02 | The line amount ignores the quantity | DQ-05, REC-04 |
| C03 | Order facts drop cancelled orders | REC-04, relationships_fct_order_lines |
| C04 | A customer country is dropped from the dimension | REC-03, REC-04, relationships_fct_order_lines |
| C05 | Staging reports shipped orders as delivered | **not detected** |
| C06 | Staging stops lower-casing e-mail addresses | **not detected** |

`relationships_fct_order_lines` is the DQ-03 check that every line points to an existing order.

## Why some defects are not detected

| Id | Reason | What would detect it |
|---|---|---|
| D12 | The data is consistent with itself | A second source to compare with, for example payments |
| D13 | What was never delivered leaves no trace in the delivery | Control totals sent by the source, or a volume check |
| D14 | The value is valid | A second source |
| C05 | Reconciliation starts at staging, which already holds the wrong value | The golden dataset test (it has a shipped order) |
| C06 | Same: the error is made before the first comparison of values | The golden dataset test (it has a mixed-case e-mail) |
