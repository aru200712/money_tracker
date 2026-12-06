from datetime import date
from decimal import Decimal

from database import get_all_transactions, get_budget


def get_totals(rows):
    total_income = Decimal("0")
    total_expense = Decimal("0")
    total_savings = Decimal("0")

    for row in rows:
        amount = Decimal(row[2])
        if row[1] == "INCOME":
            total_income += amount
        elif row[1] == "EXPENSE":
            total_expense += amount
        elif row[1] == "SAVINGS":
            total_savings += amount

    return total_income, total_expense, total_savings


def check_budget_warning():
    budget_limit = get_budget()
    if budget_limit <= 0:
        return

    current_month = date.today().strftime("%Y-%m")
    total_expense = Decimal("0")
    for row in get_all_transactions():
        if row[1] == "EXPENSE" and row[3][:7] == current_month:
            total_expense += Decimal(row[2])

    if total_expense > budget_limit:
        overspent = total_expense - budget_limit
        print(f"Budget Exceeded! You are ₹{overspent:,.2f} over budget.")
    elif total_expense == budget_limit:
        print(f"Budget Reached! You have spent your full ₹{budget_limit:,.2f} budget.")
    elif total_expense >= budget_limit * Decimal("0.80"):
        print(f"Early Warning! Spending is ₹{total_expense:,.2f} of ₹{budget_limit:,.2f}.")


def check_cashflow_overflow():
    income, expense, savings = get_totals(get_all_transactions())
    deficit = expense + savings - income
    if deficit > 0:
        print(f"Cash Flow Deficit! Expenses and savings exceed income by ₹{deficit:,.2f}.")