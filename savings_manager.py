import os
import random
from decimal import Decimal

from database import FOLDER, clear_goal_records, get_goal_records, write_goal_records

TIPS_FILE = os.path.join(FOLDER, "tips.txt")


def find_goal(name):
    for goal in get_goal_records():
        if goal[0].casefold() == name.casefold():
            return goal
    return None


def save_or_update_goal(name, target_amount, added_savings):
    goals = get_goal_records()
    for goal in goals:
        if goal[0].casefold() == name.casefold():
            saved_amount = Decimal(goal[2]) + Decimal(str(added_savings))
            if saved_amount < 0:
                raise ValueError("A goal's saved amount cannot go below zero.")
            goal[2] = f"{saved_amount:.2f}"
            write_goal_records(goals)
            return

    if target_amount <= 0 or added_savings < 0:
        raise ValueError("A new goal needs a positive target and non-negative savings.")
    goals.append([name, f"{target_amount:.2f}", f"{added_savings:.2f}"])
    write_goal_records(goals)


def show_goals_progress():
    goals = get_goal_records()
    if not goals:
        print("No savings goals yet.")
        return

    for name, target, saved in goals:
        target_amount = Decimal(target)
        saved_amount = Decimal(saved)
        percentage = saved_amount / target_amount * 100
        filled = min(20, int(percentage / 5))
        bar = "#" * filled + "-" * (20 - filled)
        print(f"{name}: ₹{saved_amount:,.2f} / ₹{target_amount:,.2f}")
        print(f"[{bar}] {percentage:.1f}%")


def clear_all_goals():
    clear_goal_records()


def get_random_tip():
    tips = []
    try:
        with open(TIPS_FILE, encoding="utf-8-sig") as file:
            for line in file:
                tip = line.strip()
                if tip:
                    tips.append(tip)
    except FileNotFoundError:
        pass

    if tips:
        return random.choice(tips)
    return "Review your spending at the end of each week."