import questionary
from rich.console import Console
from rich.panel import Panel
from datetime import datetime, date
from collections import defaultdict
import calendar
import random

console = Console()

def load_transactions():
    """Loads all transactions from the file."""
    try:
        with open("database/transactions.txt", "r") as f:
            lines = [line.strip() for line in f if line.strip()]
            transactions = [line.split(',') for line in lines]
        return transactions
    except FileNotFoundError:
        return []

def load_budgets():
    """Loads all budgets from the file."""
    budgets_data = {}
    try:
        with open("database/budgets.txt", "r") as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) == 2:
                    category, amount_paisa = parts
                    budgets_data[category] = int(amount_paisa)
    except FileNotFoundError:
        pass
    return budgets_data

def generate_recommendations():
    """
    Generates a list of financial recommendations based on user's data.
    """
    transactions = load_transactions()
    budgets = load_budgets()
    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    recommendations = []

    # Recommendation 1: No budgets set
    if not budgets:
        recommendations.append("[bold yellow]Set Budgets:[/bold yellow] You don't have any budgets set. Setting budgets for categories like Food, Shopping, and Transport can help you control your spending.")
    
    # --- Calculations for other recommendations ---
    total_income = 0
    total_expenses = 0
    expenses_by_category = defaultdict(int)
    for t in transactions:
        if len(t) == 5 and t[0].startswith(current_month):
            try:
                if t[1] == 'income':
                    total_income += int(t[4])
                elif t[1] == 'expense':
                    amount = int(t[4])
                    total_expenses += amount
                    expenses_by_category[t[2]] += amount
            except ValueError:
                continue

    # Recommendation 2: Low Savings Rate
    if total_income > 0:
        savings_rate = ((total_income - total_expenses) / total_income) * 100
        if savings_rate < 10:
            recommendations.append(f"[bold yellow]Low Savings Rate ({savings_rate:.1f}%):[/bold yellow] Your savings rate is low. Aim to save at least 20% of your income. Consider the 50/30/20 rule (50% needs, 30% wants, 20% savings).")

    # Recommendation 3: Overspending Categories
    if budgets:
        for category, budget_amount in budgets.items():
            spent_amount = expenses_by_category.get(category, 0)
            if spent_amount > budget_amount:
                overspend_percent = ((spent_amount - budget_amount) / budget_amount) * 100
                recommendations.append(f"[bold red]Overspending in {category}:[/bold red] You have overspent your budget for {category} by {overspend_percent:.0f}%. Review your spending in this area.")

    if not recommendations:
        recommendations.append("[bold green]Good Job![/bold green] You are managing your finances well. Keep it up!")

    return recommendations

def generate_alerts():
    """
    Generates a list of alerts based on spending patterns and budgets.
    """
    transactions = load_transactions()
    budgets = load_budgets()
    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    alerts = []

    # --- Calculations ---
    total_income = 0
    expenses_by_category = defaultdict(int)
    large_transactions = []
    
    for t in transactions:
        if len(t) == 5 and t[0].startswith(current_month):
            try:
                if t[1] == 'income':
                    total_income += int(t[4])
                elif t[1] == 'expense':
                    amount = int(t[4])
                    expenses_by_category[t[2]] += amount
                    large_transactions.append((t[2], amount)) # Store potential large transactions
            except ValueError:
                continue

    # Alert 1: Budget Warnings
    if budgets:
        for category, budget_amount in budgets.items():
            spent_amount = expenses_by_category.get(category, 0)
            utilization = (spent_amount / budget_amount) * 100 if budget_amount > 0 else 0
            if utilization > 100:
                 alerts.append(f"[bold red]Budget Exceeded:[/bold red] You have exceeded your budget for {category}!")
            elif utilization >= 80:
                alerts.append(f"[bold yellow]Budget Warning:[/bold yellow] You have used {utilization:.0f}% of your budget for {category}.")

    # Alert 2: Large Transaction Alerts
    if total_income > 0:
        large_transaction_threshold = total_income * 0.20 # 20% of monthly income
        for category, amount in large_transactions:
            if amount > large_transaction_threshold:
                alerts.append(f"[bold orange3]Large Transaction:[/bold orange3] A transaction of {amount/100:.2f} in {category} is unusually large.")

    if not alerts:
        alerts.append("[bold green]No immediate alerts. Keep up the good work![/bold green]")

    return alerts

def daily_financial_check():
    """
    Shows a smart analysis of today's financial activities.
    """
    transactions = load_transactions()
    budgets = load_budgets()
    
    today_str = datetime.now().strftime('%Y-%m-%d')
    today = datetime.now()
    
    # --- Calculations ---
    todays_spending = 0
    for t in transactions:
        if len(t) == 5 and t[0] == today_str and t[1] == 'expense':
            try:
                todays_spending += int(t[4])
            except ValueError:
                continue

    total_monthly_budget = sum(budgets.values())
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    daily_budget = total_monthly_budget / days_in_month if total_monthly_budget > 0 else 0
    remaining_daily_budget = daily_budget - todays_spending

    # --- Alerts & Tips ---
    alerts = generate_alerts()
    recommendations = generate_recommendations()
    tip_of_the_day = random.choice(recommendations) if recommendations else "Keep track of your finances daily!"


    # --- Display ---
    check_panel_content = (
        f"Today's Spending: [red]{todays_spending / 100:.2f}[/red]\n"
        f"Daily Budget: [green]{daily_budget / 100:.2f}[/green]\n"
        f"Remaining: [{'green' if remaining_daily_budget >= 0 else 'red'}]{remaining_daily_budget / 100:.2f}[/]\n\n"
        f"⚠️  [bold]Alerts:[/bold]\n"
    )
    # Show only the top 1-2 alerts for the daily check
    for alert in alerts[:2]:
        check_panel_content += f"• {alert}\n"
    
    check_panel_content += f"\n💡 [bold]Tip of the Day:[/bold]\n{tip_of_the_day}"

    console.print(Panel(
        check_panel_content,
        title=f"📊 Daily Financial Check ({today.strftime('%b %d, %Y')})",
        expand=False
    ))

def show_recommendations():
    """
    Displays a list of all generated smart recommendations.
    """
    console.print("\n[bold cyan]--- Smart Recommendations ---[/bold cyan]")
    recommendations = generate_recommendations()
    for i, rec in enumerate(recommendations):
        console.print(f"{i+1}. {rec}")

def show_alerts():
    """
    Displays a list of all active alerts.
    """
    console.print("\n[bold cyan]--- Active Alerts ---[/bold cyan]")
    alerts = generate_alerts()
    for i, alert in enumerate(alerts):
        console.print(f"{i+1}. {alert}")

def savings_opportunities():
    """
    Analyzes spending and suggests potential savings opportunities.
    """
    transactions = load_transactions()
    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    expenses_by_category = defaultdict(int)
    for t in transactions:
        if len(t) == 5 and t[0].startswith(current_month) and t[1] == 'expense':
            try:
                expenses_by_category[t[2]] += int(t[4])
            except ValueError:
                continue

    if not expenses_by_category:
        console.print("[yellow]No spending data for this month to analyze.[/yellow]")
        return
    
    console.print("\n[bold cyan]--- Savings Opportunities ---[/bold cyan]")
    
    sorted_spending = sorted(expenses_by_category.items(), key=lambda item: item[1], reverse=True)
    
    console.print("\n[bold]Top Spending Categories this Month:[/bold]")
    for i, (cat, amount) in enumerate(sorted_spending[:3]):
        console.print(f"{i+1}. {cat}: {amount/100:.2f}")

    console.print("\n[bold]What-if Scenarios:[/bold]")
    if sorted_spending:
        top_cat, top_amount = sorted_spending[0]
        reduction_amount = top_amount * 0.10 # 10% reduction
        console.print(f"- If you reduce spending in [bold]{top_cat}[/bold] by 10%, you could save [bold green]{reduction_amount/100:.2f}[/bold green] per month.")

    if len(sorted_spending) > 1:
        second_cat, second_amount = sorted_spending[1]
        reduction_amount = second_amount * 0.15 # 15% reduction
        console.print(f"- If you reduce spending in [bold]{second_cat}[/bold] by 15%, you could save [bold green]{reduction_amount/100:.2f}[/bold green] per month.")


def handle_smart_assistant():
    """
    Handles all smart assistant features.
    """
    while True:
        choice = questionary.select(
            "Smart Assistant Menu:",
            choices=[
                "Daily Financial Check",
                "Smart Recommendations",
                "View Alerts",
                "Savings Opportunities",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Daily Financial Check":
            daily_financial_check()
        elif choice == "Smart Recommendations":
            show_recommendations()
        elif choice == "View Alerts":
            show_alerts()
        elif choice == "Savings Opportunities":
            savings_opportunities()
        elif choice == "Back to Main Menu" or choice is None:
            break

if __name__ == '__main__':
    handle_smart_assistant()