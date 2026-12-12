# Problem Statement

When income, expenses and savings are tracked separately, it is hard to tell how much money is available to spend, whether this month's expenses are within budget, and how close a savings goal is to its target.

Financial Tracker brings these records together in a local Python application. Users can record transactions, review and correct their history, set a monthly budget, track savings goals, and view spending by category or month.

## Scope and assumptions

- One user enters transactions manually in rupees. Records are stored in local CSV and text files.
- The available balance is recorded income minus expenses and savings contributions. It reflects the records entered in the app.
- Only expenses dated in the current month count toward the monthly budget. Savings contributions reduce the available balance and increase progress toward a linked goal.
- The app runs offline and does not connect to banks or move money.
