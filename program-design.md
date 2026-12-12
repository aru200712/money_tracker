# Financial Tracker Program Design

This document describes the implemented workflow. The flowchart and pseudocode were written after development to document how the app works.

## Add a transaction

```mermaid
flowchart TD
    Enter["Enter income, expense or savings"] --> Valid{"Are the required inputs valid?"}
    Valid -- No --> Retry["Show error and let user correct input"]
    Retry --> Enter
    Valid -- Yes --> Save["Save transaction to CSV"]
    Save --> Savings{"Is this a savings contribution?"}
    Savings -- Yes --> Goal["Update the linked savings goal"]
    Savings -- No --> Refresh["Refresh the overview"]
    Goal -- Success --> Refresh
    Goal -- Failure --> Undo["Attempt to remove the new transaction and show error"]
    Refresh --> Feedback["Show applicable budget or cash-flow alerts"]
```

The form checks the date, the positive amount and the required fields before saving. For income or expenses, the user enters a category. For savings, the user selects a goal.

## Monthly budget check

```text
READ the saved budget limit
IF the limit is zero or negative
    RETURN without a budget alert

GET the current year and month as YYYY-MM
SET monthly spending to 0

FOR EACH saved transaction
    IF its type is EXPENSE AND its date starts with the current YYYY-MM
        ADD its amount to monthly spending

IF monthly spending is greater than the limit
    SHOW Budget Exceeded and the amount over the limit
ELSE IF monthly spending equals the limit
    SHOW Budget Reached
ELSE IF monthly spending is at least 80% of the limit
    SHOW Early Warning
ELSE
    SHOW no budget alert
```

The checks go from the highest threshold to the lowest so only one message is shown. On a ₹1,000 budget, ₹600 produces no warning, ₹800 triggers **Early Warning**, and exactly ₹1,000 triggers **Budget Reached**.

The available balance is calculated separately from all recorded transactions as **income − expenses − savings contributions**.
