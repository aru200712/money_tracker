import csv
import os
from decimal import Decimal

FOLDER = os.path.dirname(os.path.abspath(__file__))
TRANSACTIONS_FILE = os.path.join(FOLDER, "transactions.csv")
BUDGET_FILE = os.path.join(FOLDER, "budget.txt")
GOALS_FILE = os.path.join(FOLDER, "goals.csv")

TRANSACTION_HEADER = ["id", "type", "amount", "date", "description", "category"]
GOAL_HEADER = ["name", "target", "saved"]


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)
        rows = []
        for row in reader:
            if row:
                rows.append(row)
        return rows


def write_rows(path, header, rows):
    # Replace the original only after the new CSV has been written.
    temporary_path = path + ".tmp"
    with open(temporary_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
    os.replace(temporary_path, path)


def init_files():
    if not os.path.exists(TRANSACTIONS_FILE):
        clear_all_transactions()
    if not os.path.exists(BUDGET_FILE):
        set_budget(0)
    if not os.path.exists(GOALS_FILE):
        clear_goal_records()


def get_all_transactions():
    return read_rows(TRANSACTIONS_FILE)


def add_transaction(t_type, amount, date, description, category):
    next_id = 1
    for row in get_all_transactions():
        if int(row[0]) >= next_id:
            next_id = int(row[0]) + 1

    with open(TRANSACTIONS_FILE, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([next_id, t_type, f"{amount:.2f}", date, description, category])
    return next_id


def edit_transaction(target_id, new_amount, new_desc, new_cat):
    rows = get_all_transactions()
    for row in rows:
        if int(row[0]) == int(target_id):
            row[2] = f"{new_amount:.2f}"
            row[4] = new_desc
            row[5] = new_cat
            write_rows(TRANSACTIONS_FILE, TRANSACTION_HEADER, rows)
            return True
    return False


def delete_transaction(target_id):
    rows = get_all_transactions()
    for row in rows:
        if int(row[0]) == int(target_id):
            rows.remove(row)
            write_rows(TRANSACTIONS_FILE, TRANSACTION_HEADER, rows)
            return True
    return False


def clear_all_transactions():
    write_rows(TRANSACTIONS_FILE, TRANSACTION_HEADER, [])


def set_budget(amount):
    temporary_path = BUDGET_FILE + ".tmp"
    with open(temporary_path, "w", encoding="utf-8") as file:
        file.write(f"{amount:.2f}\n")
    os.replace(temporary_path, BUDGET_FILE)


def get_budget():
    with open(BUDGET_FILE, encoding="utf-8-sig") as file:
        return Decimal(file.read().strip() or "0")


def get_goal_records():
    return read_rows(GOALS_FILE)


def write_goal_records(rows):
    write_rows(GOALS_FILE, GOAL_HEADER, rows)


def clear_goal_records():
    write_goal_records([])