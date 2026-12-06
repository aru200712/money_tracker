from datetime import date
from decimal import Decimal, InvalidOperation

import algorithms
import analytics
import database
import savings_manager


def read_amount(prompt):
    while True:
        try:
            amount = Decimal(input(prompt).strip())
            if amount.is_finite() and amount > 0:
                rounded = amount.quantize(Decimal("0.01"))
                if amount == rounded and amount.adjusted() < 16:
                    return rounded
        except InvalidOperation:
            pass
        print("Enter a positive amount with up to 16 digits before the decimal and 2 after it.")


def read_date():
    while True:
        entered_date = input("Date (YYYY-MM-DD): ").strip()
        try:
            if date.fromisoformat(entered_date).isoformat() == entered_date:
                return entered_date
        except ValueError:
            pass
        print("Enter a valid date in YYYY-MM-DD format.")


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a value.")


def choose_goal():
    goals = database.get_goal_records()
    print("0. Create a goal")
    for index, goal in enumerate(goals, start=1):
        print(f"{index}. {goal[0]}")

    while True:
        choice = input("Choose a goal number: ").strip()
        if choice == "0":
            name = read_text("Goal name: ")
            goal = savings_manager.find_goal(name)
            if goal:
                return goal[0], Decimal(goal[1])
            return name, read_amount("Target (₹): ")

        for index, goal in enumerate(goals, start=1):
            if choice == str(index):
                return goal[0], Decimal(goal[1])
        print("Choose one of the listed goal numbers.")


def add_entry(transaction_type):
    amount = read_amount("Amount (₹): ")
    transaction_date = read_date()
    description = read_text("Description: ")
    if transaction_type == "EXPENSE":
        category = read_text("Category (type Savings to contribute to a goal): ")
    else:
        category = read_text("Category: ")

    if transaction_type == "EXPENSE" and category.casefold() == "savings":
        goal_name, target = choose_goal()
        transaction_id = database.add_transaction(
            "SAVINGS", amount, transaction_date, description, goal_name
        )
        try:
            savings_manager.save_or_update_goal(goal_name, target, amount)
        except (OSError, ValueError):
            database.delete_transaction(transaction_id)
            raise
        savings_manager.show_goals_progress()
    else:
        database.add_transaction(transaction_type, amount, transaction_date, description, category)

    print("Transaction saved.")
    if transaction_type == "EXPENSE":
        print("Tip: " + savings_manager.get_random_tip())
        algorithms.check_budget_warning()
        algorithms.check_cashflow_overflow()


def show_history():
    rows = database.get_all_transactions()
    income, expense, savings = algorithms.get_totals(rows)
    balance = income - expense - savings
    if balance > 0:
        print(f"Net Balance Surplus: ₹{balance:,.2f}")
    elif balance < 0:
        print(f"Net Balance Deficit: ₹{abs(balance):,.2f}")
    else:
        print("Net Balance: ₹0.00 (Balanced)")

    print("1. All transactions\n2. Filter by type\n3. Search by keyword")
    choice = input("Choose a history view: ").strip()
    if choice == "2":
        transaction_type = input("Type (INCOME, EXPENSE, SAVINGS): ").strip().upper()
        if transaction_type not in ("INCOME", "EXPENSE", "SAVINGS"):
            print("Choose INCOME, EXPENSE, or SAVINGS.")
            return
    elif choice == "3":
        keyword = read_text("Keyword: ").casefold()
    elif choice != "1":
        print("Choose 1, 2, or 3.")
        return

    found = False
    for row in rows:
        entry_id, entry_type, amount, entry_date, description, category = row
        if choice == "2" and transaction_type != entry_type:
            continue
        if choice == "3" and keyword not in " ".join(row).casefold():
            continue
        if not found:
            print("ID | Type | Amount | Date | Description | Category / Goal")
        print(f"{entry_id} | {entry_type} | ₹{Decimal(amount):,.2f} | "
              f"{entry_date} | {description} | {category}")
        found = True
    if not found:
        print("No matching transactions.")


def change_transaction():
    target_id = input("Transaction ID: ").strip()
    selected = None
    for row in database.get_all_transactions():
        if row[0] == target_id:
            selected = row
            break
    if selected is None:
        print("Enter an ID listed in transaction history.")
        return

    choice = input("1. Edit\n2. Delete\nChoose an action: ").strip()
    if choice not in ("1", "2"):
        print("Choose 1 or 2.")
        return

    old_amount = Decimal(selected[2])
    category = selected[5]
    goal = None
    if selected[1] == "SAVINGS":
        goal = savings_manager.find_goal(category)

    new_amount = Decimal("0")
    if choice == "1":
        new_amount = read_amount("New amount (₹): ")
        description = read_text("New description: ")
        if goal is None:
            category = read_text("New category: ")

    if goal is not None:
        # Savings categories store the goal name, so keep that link during edits.
        savings_manager.save_or_update_goal(goal[0], Decimal(goal[1]), new_amount - old_amount)

    try:
        if choice == "1":
            database.edit_transaction(target_id, new_amount, description, category)
            print("Transaction updated.")
        else:
            database.delete_transaction(target_id)
            print("Transaction deleted.")
    except OSError:
        if goal is not None:
            savings_manager.save_or_update_goal(goal[0], Decimal(goal[1]), old_amount - new_amount)
        raise


def manage_goals():
    choice = input("1. Create a goal\n2. View progress\nChoose an action: ").strip()
    if choice == "1":
        name = read_text("Goal name: ")
        if savings_manager.find_goal(name):
            print("A goal with that name already exists.")
            return
        target = read_amount("Target (₹): ")
        savings_manager.save_or_update_goal(name, target, 0)
        print("Goal created.")
    elif choice == "2":
        savings_manager.show_goals_progress()
    else:
        print("Choose 1 or 2.")


def show_charts():
    choice = input("1. Category Pie Chart\n2. Monthly Spending Trend\nChoose a chart: ").strip()
    try:
        if choice == "1":
            analytics.show_expense_pie_chart()
        elif choice == "2":
            analytics.show_monthly_trend_chart()
        else:
            print("Choose 1 or 2.")
    except ImportError:
        print("Charts need matplotlib. Install it with: python -m pip install matplotlib")


def reset_data():
    while True:
        choice = input("Clear all transactions, savings goals, and the budget? (y/n): ").strip().lower()
        if choice == "y":
            database.clear_all_transactions()
            savings_manager.clear_all_goals()
            database.set_budget(0)
            print("Data reset.")
            return
        if choice == "n":
            print("Reset cancelled.")
            return
        print("Enter y or n.")


def main():
    database.init_files()

    while True:
        print("\nFinancial Tracker")
        print("1. Add Income")
        print("2. Add Expense")
        print("3. Set Monthly Budget")
        print("4. View / Search / Filter History")
        print("5. Edit or Delete a Transaction")
        print("6. Manage Savings Goals")
        print("7. View Visual Charts")
        print("8. Export Transactions to CSV")
        print("9. Clear / Reset Data")
        print("0. Exit")

        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                add_entry("INCOME")
            elif choice == "2":
                add_entry("EXPENSE")
            elif choice == "3":
                database.set_budget(read_amount("Monthly budget (₹): "))
                print("Budget saved.")
                algorithms.check_budget_warning()
            elif choice == "4":
                show_history()
            elif choice == "5":
                change_transaction()
            elif choice == "6":
                manage_goals()
            elif choice == "7":
                show_charts()
            elif choice == "8":
                analytics.export_transactions_csv()
            elif choice == "9":
                reset_data()
            elif choice == "0":
                print("Goodbye!")
                break
            else:
                print("Choose a menu option from 0 to 9.")
        except OSError as error:
            print(f"File operation failed: {error}")
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
    except OSError as error:
        print(f"Unable to open the project data: {error}")