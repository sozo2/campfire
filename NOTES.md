# Notes

## Q1 2026

Expected net income for January 1 through March 31, 2026: **-$44,480.14**.

## Decisions and assumptions

- Date ranges are inclusive. A single-day report is valid.
- I included the company name and currency in the response so the frontend can render the statement header directly.
- All income statement accounts are displayed, including inactive accounts and accounts with no activity during the selected period. Accounts are sorted by account number.
- An empty ledger or a period with no activity returns a statement with zero totals.
- Duplicate account numbers, unknown account references, and unsupported income statement subtypes raise errors rather than risk silently producing incorrect totals.
- Monetary values are calculated using `Decimal` and returned as strings to preserve precision. Display formatting is handled by the frontend.
- All accounting calculations happen on the backend. The frontend is responsible only for requesting and displaying the statement.

## Verification

I compared the application's Q1 results against a separate, AI-assisted calculation of the supplied ledger. Given the time constraints, verification was limited to the provided dataset.

## Use of AI

I used ChatGPT to familiarize myself with the accounting concepts and explore the response structure, and Cursor to assist with implementation.

## Next steps

With more time, I'd expand ledger validation, add coverage for malformed data and additional accounting edge cases, and make frontend improvements such as quick-view by quarter 
