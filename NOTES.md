# Notes

Assumptions and implementation decisions:

- Date ranges are inclusive. A single-day report is valid.

- I included the company name and currency in the response so the frontend can render the statement header directly.

- All income statement accounts are displayed, including inactive accounts and accounts with no activity during the selected period. Accounts are sorted by account number.

- Journal entries are treated as the source of truth. For example, the January rent expense is reported in January rather than spread across three months.

- An empty ledger or a period with no activity returns a statement with zero totals.

- Duplicate account numbers, unknown account references, and unsupported income statement subtypes raise errors rather than risk silently producing incorrect totals.

- Monetary values are calculated using `Decimal` and returned as strings to preserve precision. Display formatting is handled by the frontend.

- All accounting calculations happen on the backend. The frontend is responsible only for requesting and displaying the statement.
