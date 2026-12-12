# Financial Tracker

An offline Python app for recording income, expenses and savings contributions. It shows your available balance, checks your monthly budget, tracks savings goals and charts spending by category or month.

## Run locally

1. Clone the repository or download and extract it. Open a terminal in the project folder.
2. Install Python 3 and Matplotlib. The desktop interface also requires Tkinter. If the Tkinter check below fails, install Tk support for your Python distribution.

   ```bash
   python -m pip install matplotlib
   python -m tkinter
   ```

   Close the Tkinter test window once it opens. Use `python3` in place of `python` if that is how your system launches Python.

3. Run the desktop app or the terminal menu.

   ```bash
   python financial_tracker_ui.py
   python main.py
   ```

   Run one interface at a time. Both use the same local files. The app creates its transaction, budget and goal files as needed. Keep personal records out of the repository.

## Demo cases

Use a fresh project copy and today’s date for all entries. Set a ₹1,000 monthly budget and add ₹2,000 of income before running these cases in order.

| Case | Action | Expected output |
| --- | --- | --- |
| Normal expense | Add ₹600 for groceries | ₹1,400 available, 60% of budget used, no budget alert |
| Normal savings | Create a ₹1,000 Trip goal and contribute ₹250 | Goal 25% funded, ₹1,150 available, ₹600 monthly expenses |
| Exact budget limit | Add another ₹400 expense | **Budget Reached**, ₹1,000 monthly expenses and ₹750 available |

Available balance equals recorded income minus expenses and savings contributions. The monthly budget only counts expenses dated in the current month.

## Project files

| File | Purpose |
| --- | --- |
| `main.py` | Command-line menu |
| `financial_tracker_ui.py` | Tkinter desktop interface |
| `database.py` | Local file storage and transaction operations |
| `algorithms.py` | Totals, budget alerts and cash-flow checks |
| `savings_manager.py` and `tips.txt` | Savings goals and tips |
| `analytics.py` | Expense grouping, charts and CSV export |

## Documentation

- [Problem statement and scope](problem-statement.md)
- [Algorithm choice and justification](algorithm-choice.md)
- [Program design in Markdown](program-design.md)
- [Flowchart and pseudocode in Word](Financial_Tracker_Program_Design.docx)
- [AI usage](ai-usage.md)
