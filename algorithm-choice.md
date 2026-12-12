# Algorithm Choice and Justification

## Monthly budget check

Scan the transaction history once. Add a row's amount only when its type is `EXPENSE` and its date belongs to the current year and month. Compare that total against the saved budget using `Decimal`.

| Current-month spending | Result |
| --- | --- |
| Above 100% | Budget Exceeded |
| Exactly 100% | Budget Reached |
| At least 80% and below 100% | Early Warning |
| Below 80% | No alert |

The checks run in that order because a total at or above 100% also satisfies the 80% condition. A linear scan takes O(n) time for n records. Recalculating from the CSV reflects edits and deletions immediately. A cached total would speed up repeated reads but would also have to be updated whenever records change. For a small local tracker, a scan keeps the logic simpler.

## Savings goal updates

Find the goal by comparing names without regard to capitalisation. Add the contribution to its saved amount and write the revised goal records. Progress equals the saved amount divided by the target, multiplied by 100. A linear search is suitable for a small list of goals. An index would speed up lookups but add code to keep it in sync as goals are created or reset.

## Expense charts

Scan the expense records and accumulate totals in a dictionary. Use the expense category as the key for the breakdown, or the year and month for the trend. One grouping function serves both charts. Sorting the displayed group labels gives a consistent order and keeps months chronological. A separate scan for each category or month would repeat work.

See [program-design.md](program-design.md) for the transaction flow and budget pseudocode.
