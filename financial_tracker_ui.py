import io
import tkinter as tk
from contextlib import redirect_stdout
from datetime import date
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk

import algorithms
import analytics
import database
import savings_manager


NAV = "#112820"
INK = "#183229"
MUTED = "#52675e"
ACCENT = "#22664b"
BG = "#eef3ef"
WHITE = "#ffffff"
LINE = "#dce6df"
WARNING = "#a34323"


def money(amount):
    return f"₹{Decimal(amount):,.2f}"


def positive_amount(value):
    try:
        amount = Decimal(value.strip())
        if amount.is_finite() and amount > 0 and amount.adjusted() < 16:
            rounded = amount.quantize(Decimal("0.01"))
            if amount == rounded:
                return rounded
    except InvalidOperation:
        pass
    raise ValueError("Enter a positive amount with up to 16 digits before the decimal and 2 after it.")


def required(value, label):
    value = value.strip()
    if not value:
        raise ValueError(f"Enter {label.lower()}.")
    return value


def valid_date(value):
    value = value.strip()
    try:
        if date.fromisoformat(value).isoformat() == value:
            return value
    except ValueError:
        pass
    raise ValueError("Enter a valid date in YYYY-MM-DD format.")


def capture_output(action):
    output = io.StringIO()
    with redirect_stdout(output):
        action()
    return output.getvalue().strip()


class TrackerUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Financial Tracker")
        self.root.geometry("1160x760")
        self.root.minsize(930, 640)
        self.root.configure(bg=BG)
        self.page_name = "Overview"
        self.chart_kind = "Spending by category"
        self.nav_buttons = {}
        self.configure_styles()

        sidebar = tk.Frame(root, bg=NAV, width=185)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self.label(sidebar, "Financial\nTracker", 19, "bold", WHITE, NAV).pack(
            anchor="w", padx=20, pady=(28, 30)
        )
        pages = [
            ("Overview", self.overview),
            ("Transactions", self.transactions),
            ("Monthly budget", self.budget),
            ("Savings goals", self.goals),
            ("Charts", self.charts),
        ]
        for name, action in pages:
            button = tk.Button(
                sidebar, text=name, command=action, anchor="w", padx=13, pady=10,
                font=("Segoe UI", 11), relief="flat", bd=0, bg=NAV, fg=WHITE,
                activebackground=ACCENT, activeforeground=WHITE, cursor="hand2",
            )
            button.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[name] = button

        self.content = tk.Frame(root, bg=BG)
        self.content.pack(side="left", fill="both", expand=True, padx=24, pady=20)
        self.overview()

    def configure_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), foreground=INK)
        style.configure("TButton", padding=(12, 7), background=WHITE, bordercolor=LINE)
        style.map("TButton", background=[("active", "#e3eee7")])
        style.configure("Accent.TButton", background=ACCENT, foreground=WHITE,
                        bordercolor=ACCENT, padding=(12, 7))
        style.map("Accent.TButton", background=[("active", "#194d38")])
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=5)
        style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=LINE)

    def label(self, parent, text, size=10, weight="normal", color=INK, bg=WHITE):
        return tk.Label(parent, text=text, font=("Segoe UI", size, weight),
                        bg=bg, fg=color, anchor="w", justify="left")

    def button(self, parent, text, command, primary=False):
        style = "Accent.TButton" if primary else "TButton"
        return ttk.Button(parent, text=text, command=command, style=style)

    def panel(self, parent):
        return tk.Frame(parent, bg=WHITE, highlightbackground=LINE, highlightthickness=1)

    def page(self, name, subtitle):
        self.page_name = name
        self.root.unbind("<MouseWheel>")
        for widget in self.content.winfo_children():
            widget.destroy()
        for title, button in self.nav_buttons.items():
            button.configure(bg=ACCENT if title == name else NAV)
        self.label(self.content, name, 27, "bold", bg=BG).pack(anchor="w")
        self.label(self.content, subtitle, 11, color=MUTED, bg=BG).pack(
            anchor="w", pady=(2, 17)
        )

    def metric(self, parent, title, value, column, color=INK):
        parent.columnconfigure(column, weight=1, uniform="metrics")
        card = self.panel(parent)
        card.grid(row=0, column=column, sticky="nsew", padx=(0, 8))
        self.label(card, title, color=MUTED).pack(anchor="w", padx=13, pady=(12, 2))
        self.label(card, money(value), 16, "bold", color).pack(
            anchor="w", padx=13, pady=(0, 13)
        )

    def alerts(self):
        messages = [
            capture_output(algorithms.check_budget_warning),
            capture_output(algorithms.check_cashflow_overflow),
        ]
        return "\n".join(message for message in messages if message)

    def overview(self):
        self.page("Overview", date.today().strftime("%B %Y") + "  /  Lifetime balances")
        rows = database.get_all_transactions()
        income, expense, savings = algorithms.get_totals(rows)
        balance = income - expense - savings
        metrics = tk.Frame(self.content, bg=BG)
        metrics.pack(fill="x")
        self.metric(metrics, "Available balance", balance, 0, WARNING if balance < 0 else ACCENT)
        self.metric(metrics, "Income", income, 1)
        self.metric(metrics, "Expenses", expense, 2)
        self.metric(metrics, "Savings", savings, 3)

        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", pady=14)
        self.button(actions, "Add expense", lambda: self.entry_dialog("EXPENSE"), True).pack(side="left")
        self.button(actions, "Add income", lambda: self.entry_dialog("INCOME")).pack(side="left", padx=8)
        self.button(actions, "Add savings", lambda: self.entry_dialog("SAVINGS")).pack(side="left")

        alerts = self.alerts()
        if alerts:
            notice = self.label(self.content, alerts, color=WARNING, bg="#fff1e9")
            notice.configure(padx=12, pady=8, wraplength=650)
            notice.pack(fill="x", pady=(0, 10))

        self.label(self.content, "Recent transactions", 15, "bold", bg=BG).pack(
            anchor="w", pady=(3, 7)
        )
        feed, _ = self.scroll_area(self.content)
        for row in rows[::-1][:5]:
            self.transaction_card(feed, row)
        if not rows:
            self.label(self.content, "Add a transaction to see it here.", color=MUTED,
                       bg=BG).pack(anchor="w", pady=5)

    def scroll_area(self, parent):
        outer = tk.Frame(parent, bg=BG)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        body = tk.Frame(canvas, bg=BG)
        item = canvas.create_window(0, 0, window=body, anchor="nw")

        def resize(event):
            canvas.itemconfigure(item, width=event.width)

        def update_scroll(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def wheel(event):
            if str(event.widget).startswith(str(outer) + "."):
                canvas.yview_scroll(-int(event.delta / 120), "units")

        canvas.bind("<Configure>", resize)
        body.bind("<Configure>", update_scroll)
        self.root.bind("<MouseWheel>", wheel)
        return body, canvas

    def transaction_card(self, parent, row, show_actions=False):
        entry_id, kind, amount, entry_date, description, category = row
        card = self.panel(parent)
        card.pack(fill="x", pady=(0, 7))
        colors = {
            "INCOME": ("#e6f3e9", ACCENT, "+"),
            "EXPENSE": ("#f9eee3", "#8d4f24", "−"),
            "SAVINGS": ("#e9edf8", "#43568d", "−"),
        }
        badge_bg, badge_color, sign = colors[kind]
        badge = self.label(card, kind.title(), 9, "bold", badge_color, badge_bg)
        badge.configure(width=9, anchor="center", pady=6)
        badge.pack(side="left", padx=(10, 12), pady=8)
        if show_actions:
            controls = tk.Frame(card, bg=WHITE)
            controls.pack(side="right", padx=9)
            self.button(controls, "Edit", lambda: self.entry_dialog(kind, row)).pack(side="left")
            self.button(controls, "Delete", lambda: self.delete_from_feed(row)).pack(
                side="left", padx=(5, 0)
            )
        self.label(card, sign + money(amount), 12, "bold", badge_color).pack(
            side="right", padx=12
        )
        details = tk.Frame(card, bg=WHITE)
        details.pack(side="left", fill="x", expand=True, pady=7)
        note = description if len(description) <= 49 else description[:46] + "…"
        self.label(details, note, 11, "bold").pack(anchor="w")
        metadata = f"{category}  ·  {date.fromisoformat(entry_date):%d %b %Y}"
        if show_actions:
            metadata += f"  ·  #{entry_id}"
        self.label(details, metadata, 9, color=MUTED).pack(anchor="w")

    def delete_from_feed(self, row):
        if messagebox.askyesno("Delete transaction", f"Delete transaction #{row[0]}?",
                               parent=self.root):
            if self.attempt(self.change_existing, row):
                self.transactions()

    def transactions(self):
        self.page("Transactions", "Search, edit, and export your transaction history.")
        rows = database.get_all_transactions()[::-1]
        bar = tk.Frame(self.content, bg=BG)
        bar.pack(fill="x", pady=(0, 10))
        self.label(bar, "Search", bg=BG).pack(side="left")
        keyword = tk.StringVar()
        ttk.Entry(bar, textvariable=keyword, width=21).pack(side="left", padx=(7, 12))
        kind = tk.StringVar(value="All types")
        ttk.Combobox(bar, textvariable=kind, state="readonly", width=12,
                     values=("All types", "INCOME", "EXPENSE", "SAVINGS")).pack(side="left")
        self.button(bar, "Export CSV", self.export).pack(side="right")
        count = self.label(self.content, "", color=MUTED, bg=BG)
        count.pack(anchor="w", pady=(0, 8))
        feed, canvas = self.scroll_area(self.content)

        def filter_rows(*args):
            for widget in feed.winfo_children():
                widget.destroy()
            matches = 0
            search = keyword.get().strip().casefold()
            for row in rows:
                if kind.get() != "All types" and kind.get() != row[1]:
                    continue
                if search not in " ".join(row).casefold():
                    continue
                self.transaction_card(feed, row, show_actions=True)
                matches += 1
            count.configure(text=f"{matches} of {len(rows)} transactions")
            if not matches:
                self.label(feed, "No transactions match this view.", color=MUTED, bg=BG).pack(
                    anchor="w", pady=12
                )
            canvas.yview_moveto(0)

        keyword.trace_add("write", filter_rows)
        kind.trace_add("write", filter_rows)
        filter_rows()

    def dialog(self, title):
        window = tk.Toplevel(self.root, bg=WHITE)
        window.title(title)
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()
        window.bind("<Escape>", lambda event: window.destroy())
        body = tk.Frame(window, bg=WHITE, padx=22, pady=18)
        body.pack(fill="both", expand=True)
        self.label(body, title, 17, "bold").pack(anchor="w", pady=(0, 8))
        return window, body

    def field(self, body, title, value="", choices=None):
        self.label(body, title, weight="bold").pack(anchor="w", pady=(8, 3))
        variable = tk.StringVar(value=value)
        if choices is None:
            widget = ttk.Entry(body, textvariable=variable, width=38)
        else:
            widget = ttk.Combobox(body, textvariable=variable, values=choices,
                                  width=36, state="readonly")
        widget.pack(fill="x")
        return variable, widget

    def attempt(self, action, *args, parent=None):
        try:
            action(*args)
            return True
        except (OSError, ValueError, InvalidOperation) as error:
            messagebox.showerror("Unable to complete action", str(error), parent=parent or self.root)
            return False

    def dialog_buttons(self, body, window, save, text="Save"):
        buttons = tk.Frame(body, bg=WHITE)
        buttons.pack(fill="x", pady=(17, 0))
        self.button(buttons, text, save, True).pack(side="right")
        self.button(buttons, "Cancel", window.destroy).pack(side="right", padx=8)
        window.bind("<Return>", lambda event: save())

    def entry_dialog(self, kind, existing=None):
        linked = existing and kind == "SAVINGS" and savings_manager.find_goal(existing[5])
        goal_names = []
        if kind == "SAVINGS" and not existing:
            for goal in database.get_goal_records():
                goal_names.append(goal[0])
            if not goal_names:
                self.goal_dialog(on_saved=lambda: self.entry_dialog("SAVINGS"))
                return

        title = f"Edit {kind.lower()}" if existing else f"Add {kind.lower()}"
        window, body = self.dialog(title)
        amount, first = self.field(body, "Amount (₹)", existing[2] if existing else "")
        entry_date = None
        if not existing:
            entry_date, _ = self.field(body, "Date (YYYY-MM-DD)", date.today().isoformat())
        else:
            self.label(body, f"Date  {existing[3]}", color=MUTED).pack(anchor="w", pady=(6, 0))
        description, _ = self.field(body, "Description", existing[4] if existing else "")
        category = None
        if linked:
            self.label(body, f"Goal  {existing[5]}", color=MUTED).pack(anchor="w", pady=(8, 0))
        elif kind == "SAVINGS" and not existing:
            category, _ = self.field(body, "Savings goal", goal_names[0], goal_names)
        else:
            category, _ = self.field(body, "Category", existing[5] if existing else "")

        def save_entry():
            value = positive_amount(amount.get())
            note = required(description.get(), "a description")
            group = existing[5] if linked else required(category.get(), "a category")
            if existing:
                self.change_existing(existing, value, note, group)
            else:
                entry_kind = kind
                saved_date = valid_date(entry_date.get())
                if kind == "EXPENSE" and group.casefold() == "savings":
                    raise ValueError("Use Add savings on the Overview to contribute to a goal.")
                self.add_entry(entry_kind, value, saved_date, note, group)

        def save():
            if not self.attempt(save_entry, parent=window):
                return
            window.destroy()
            if existing:
                self.transactions()
            else:
                self.overview()
                if kind in ("EXPENSE", "SAVINGS"):
                    notice = "Tip: " + savings_manager.get_random_tip()
                    alerts = self.alerts()
                    if alerts:
                        notice += "\n\n" + alerts
                    messagebox.showinfo("Transaction saved", notice, parent=self.root)

        self.dialog_buttons(body, window, save)
        first.focus_set()

    def add_entry(self, kind, amount, entry_date, description, category):
        if kind != "SAVINGS":
            database.add_transaction(kind, amount, entry_date, description, category)
            return
        goal = savings_manager.find_goal(category)
        if not goal:
            raise ValueError("Select an existing savings goal.")
        entry_id = database.add_transaction(kind, amount, entry_date, description, goal[0])
        try:
            savings_manager.save_or_update_goal(goal[0], Decimal(goal[1]), amount)
        except (OSError, ValueError):
            database.delete_transaction(entry_id)
            raise

    def change_existing(self, row, amount=None, description=None, category=None):
        goal = None
        change = Decimal("0")
        if row[1] == "SAVINGS":
            goal = savings_manager.find_goal(row[5])
        if goal:
            change = (amount or Decimal("0")) - Decimal(row[2])
            savings_manager.save_or_update_goal(goal[0], Decimal(goal[1]), change)
        try:
            if amount is None:
                changed = database.delete_transaction(row[0])
            else:
                changed = database.edit_transaction(row[0], amount, description, category)
            if not changed:
                raise ValueError("The transaction could not be found.")
        except (OSError, ValueError):
            if goal:
                savings_manager.save_or_update_goal(goal[0], Decimal(goal[1]), -change)
            raise

    def budget(self):
        self.page("Monthly budget", date.today().strftime("%B %Y"))
        limit = database.get_budget()
        month = date.today().strftime("%Y-%m")
        spent = analytics.get_expense_totals(3).get(month, Decimal("0"))
        summary = tk.Frame(self.content, bg=BG)
        summary.pack(fill="x")
        self.metric(summary, "Spent this month", spent, 0)
        self.metric(summary, "Monthly limit", limit, 1)
        if limit:
            self.metric(summary, "Budget remaining", limit - spent, 2,
                        WARNING if spent > limit else ACCENT)

        card = self.panel(self.content)
        card.pack(fill="x", pady=15)
        inside = tk.Frame(card, bg=WHITE, padx=16, pady=14)
        inside.pack(fill="x")
        if limit:
            percent = spent / limit * 100
            self.label(inside, f"{percent:.1f}% of monthly budget used", 13, "bold").pack(anchor="w")
            ttk.Progressbar(inside, maximum=100, value=min(100, float(percent))).pack(
                fill="x", pady=9
            )
            alert = capture_output(algorithms.check_budget_warning)
            if alert:
                self.label(inside, alert, color=WARNING).pack(anchor="w")
        else:
            self.label(inside, "Set a monthly limit to track your spending.", color=MUTED).pack(anchor="w")
        self.button(inside, "Set monthly budget", self.budget_dialog, True).pack(anchor="w", pady=(12, 0))

    def budget_dialog(self):
        window, body = self.dialog("Set monthly budget")
        limit = database.get_budget()
        value, first = self.field(body, "Monthly limit (₹)", str(limit) if limit else "")

        def save_budget():
            database.set_budget(positive_amount(value.get()))

        def save():
            if self.attempt(save_budget, parent=window):
                window.destroy()
                self.budget()

        self.dialog_buttons(body, window, save)
        first.focus_set()

    def goals(self):
        self.page("Savings goals", "Track what you’ve saved toward each target.")
        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", pady=(0, 12))
        self.button(actions, "New goal", self.goal_dialog, True).pack(side="left")
        self.button(actions, "Add contribution", lambda: self.entry_dialog("SAVINGS")).pack(
            side="left", padx=8
        )
        goals = database.get_goal_records()
        if not goals:
            self.label(self.content, "Create your first goal to start tracking savings.",
                       bg=BG, color=MUTED).pack(anchor="w", pady=7)
            return

        grid, _ = self.scroll_area(self.content)
        grid.columnconfigure(0, weight=1, uniform="goals")
        grid.columnconfigure(1, weight=1, uniform="goals")
        for index, (name, target, saved) in enumerate(goals):
            target_amount = Decimal(target)
            saved_amount = Decimal(saved)
            percent = saved_amount / target_amount * 100
            card = self.panel(grid)
            card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=(0, 8), pady=(0, 8))
            inside = tk.Frame(card, bg=WHITE, padx=14, pady=13)
            inside.pack(fill="both", expand=True)
            self.label(inside, name, 14, "bold").pack(anchor="w")
            self.label(inside, f"{money(saved)} of {money(target)}", 11,
                       color=MUTED).pack(anchor="w", pady=(2, 9))
            ttk.Progressbar(inside, maximum=100, value=min(100, float(percent))).pack(fill="x")
            self.label(inside, f"{percent:.1f}% funded", 10, "bold", ACCENT).pack(
                anchor="w", pady=(7, 0)
            )

    def goal_dialog(self, on_saved=None):
        window, body = self.dialog("Create savings goal")
        name, first = self.field(body, "Goal name")
        target, _ = self.field(body, "Target amount (₹)")

        def save_goal():
            goal_name = required(name.get(), "a goal name")
            if savings_manager.find_goal(goal_name):
                raise ValueError("A goal with that name already exists.")
            savings_manager.save_or_update_goal(goal_name, positive_amount(target.get()), 0)

        def save():
            if self.attempt(save_goal, parent=window):
                window.destroy()
                if on_saved:
                    on_saved()
                else:
                    self.goals()

        self.dialog_buttons(body, window, save, "Create goal")
        first.focus_set()

    def charts(self):
        self.page("Charts", "Explore your expenses by category or month.")
        selector = tk.Frame(self.content, bg=BG)
        selector.pack(fill="x", pady=(0, 11))
        for name in ("Spending by category", "Monthly trend"):
            self.button(selector, name, lambda option=name: self.select_chart(option),
                        name == self.chart_kind).pack(side="left", padx=(0, 8))
        card = self.panel(self.content)
        card.pack(fill="both", expand=True)
        column = 5 if self.chart_kind == "Spending by category" else 3
        totals = analytics.get_expense_totals(column)
        if not totals:
            self.label(card, "Add an expense to see your spending here.", 12, color=MUTED).pack(pady=32)
            return

        try:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure
            from matplotlib.ticker import StrMethodFormatter
        except ImportError:
            self.label(card, "Install Matplotlib in the Python environment running this app.",
                       11, color=MUTED).pack(pady=25)
            return

        figure = Figure(figsize=(7, 4), dpi=100, layout="constrained")
        axis = figure.add_subplot(111)
        labels = sorted(totals)
        amounts = []
        for label in labels:
            amounts.append(float(totals[label]))
        if column == 5:
            colors = ["#22664b", "#55a17d", "#92bea0", "#c1a66b", "#527987", "#a86549"]
            wedges, _ = axis.pie(amounts, colors=colors, startangle=90,
                                 wedgeprops={"width": 0.45, "edgecolor": WHITE})
            legend = []
            for label in labels:
                legend.append(f"{label}   {money(totals[label])}")
            axis.legend(wedges, legend, loc="center left", bbox_to_anchor=(0.98, 0.5),
                        frameon=False, fontsize=9)
            axis.text(0, 0, money(sum(totals.values())), ha="center", va="center",
                      color=INK, fontsize=13, weight="bold")
        else:
            axis.bar(labels, amounts, color=ACCENT, width=0.55)
            axis.set_ylabel("Expenses")
            axis.yaxis.set_major_formatter(StrMethodFormatter("₹{x:,.0f}"))
            axis.tick_params(axis="x", labelrotation=25)
            axis.grid(axis="y", alpha=0.25)
            axis.set_axisbelow(True)
            axis.spines[["top", "right"]].set_visible(False)
        canvas = FigureCanvasTkAgg(figure, master=card)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=14, pady=14)
        canvas.draw()

    def select_chart(self, kind):
        self.chart_kind = kind
        self.charts()

    def export(self):
        def save_export():
            result = capture_output(analytics.export_transactions_csv)
            messagebox.showinfo("CSV exported", result, parent=self.root)

        self.attempt(save_export)


def reset_data(root, app):
    if messagebox.askyesno("Reset tracker", "Delete all transactions, goals, and the monthly budget?",
                           icon="warning", parent=root):
        def clear():
            database.clear_all_transactions()
            savings_manager.clear_all_goals()
            database.set_budget(0)

        if app.attempt(clear):
            app.overview()


def main():
    root = tk.Tk()
    try:
        database.init_files()
        app = TrackerUI(root)
    except (OSError, ValueError, InvalidOperation) as error:
        messagebox.showerror("Financial Tracker", str(error), parent=root)
        root.destroy()
        return

    menu = tk.Menu(root)
    file_menu = tk.Menu(menu, tearoff=False)
    file_menu.add_command(label="Export transactions", command=app.export)
    file_menu.add_separator()
    file_menu.add_command(label="Reset tracker data…", command=lambda: reset_data(root, app))
    file_menu.add_command(label="Exit", command=root.destroy)
    menu.add_cascade(label="File", menu=file_menu)
    root.configure(menu=menu)
    root.mainloop()


if __name__ == "__main__":
    main()
