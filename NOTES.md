# Income statement notes

Decisions made where the request left room for interpretation:

- `company` and `currency` are included on `IncomeStatementResponse`. The statement header needs both, and both come from the ledger. The listed sections stay the calculated fields.
- A reporting period includes the start date and the end date. `start == end` is a one-day report. `start > end` is rejected.
- Only `status == "posted"` entries are included. `void` and `draft` entries are left out. Any other status is left out too.
- Each journal line is classified by its account number. Asset, liability, and equity lines are ignored, including cash, receivables, payables, and deferred revenue on the same entry.
- Revenue amounts are credit minus debit. Expense amounts are debit minus credit. Contra-revenue stays a revenue account, so returns and discounts are negative and reduce the revenue total. Nothing is passed through `abs`.
- Section membership comes from `subtype`: `operating_revenue` and `contra_revenue` in revenue, `cogs` in cost of goods sold, `operating_expense` in operating expenses, and `other_income` in other income. `is_active` is ignored.
- Every account in those subtypes is listed, including zeros, sorted by account number as text. These numbers are the same width, so that order matches numeric order.
- Memos are not read. The January rent entry stays entirely on January 1. No revenue is recognized beyond the posted recognition lines.
- An empty journal still produces a zero statement for the chart of accounts. An empty chart produces empty sections and zero totals.
- A posted line whose account number is missing raises `ValueError`. A revenue or expense account whose subtype is not one of the sections above also raises, so activity is not dropped quietly. Duplicate account numbers raise when the service is created.
- Amounts are calculated with `Decimal` and serialized as strings with two decimal places, including a leading minus for negatives. Thousands separators and parentheses are applied only in the browser.
- The page is JavaScript, so there was no TypeScript model to update. Components render `section.accounts`, `section.total`, and the three profit fields as returned.
