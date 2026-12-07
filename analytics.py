import csv
import os
from datetime import datetime
from decimal import Decimal

from database import FOLDER, TRANSACTION_HEADER, get_all_transactions


def get_expense_totals(column):
    totals = {}
    for row in get_all_transactions():
        if row[1] == "EXPENSE":
            label = row[column]
            if column == 3:
                label = label[:7]
            totals[label] = totals.get(label, Decimal("0")) + Decimal(row[2])
    return totals


def show_expense_pie_chart():
    totals = get_expense_totals(5)
    if not totals:
        print("Add an expense before viewing the pie chart.")
        return

    import matplotlib.pyplot as plt

    labels = []
    amounts = []
    for category in sorted(totals):
        labels.append(f"{category} (₹{totals[category]:,.2f})")
        amounts.append(float(totals[category]))

    plt.figure()
    plt.pie(amounts, labels=labels, autopct="%1.1f%%")
    plt.title("Expenses by Category")
    plt.tight_layout()
    plt.show()


def show_monthly_trend_chart():
    totals = get_expense_totals(3)
    if not totals:
        print("Add an expense before viewing the monthly chart.")
        return

    import matplotlib.pyplot as plt

    months = sorted(totals)
    amounts = []
    for month in months:
        amounts.append(float(totals[month]))

    plt.figure()
    plt.bar(months, amounts)
    plt.title("Monthly Spending Trend")
    plt.xlabel("Month")
    plt.ylabel("Expenses (₹)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()


def export_transactions_csv():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"export_{timestamp}"
    filename = base_name + ".csv"
    path = os.path.join(FOLDER, filename)
    number = 2
    while os.path.exists(path):
        filename = f"{base_name}_{number}.csv"
        path = os.path.join(FOLDER, filename)
        number += 1

    rows = get_all_transactions()
    with open(path, "x", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(TRANSACTION_HEADER)
        writer.writerows(rows)
    print(f"Saved {filename} in the project folder.")