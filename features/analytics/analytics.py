import questionary
from rich.console import Console
from rich.table import Table
from collections import defaultdict
from datetime import datetime
from rich.panel import Panel

console = Console()

def load_transactions():
    """Loads all transactions from the file."""
    try:
        with open("database/transactions.txt", "r") as f:
            # Added strip() to handle potential empty lines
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
        pass # It's okay if no budgets are set
    return budgets_data

def spending_analysis():
    """
    Analyzes and displays spending patterns for the current month.
    """
    transactions = load_transactions()
    if not transactions:
        console.print("[yellow]No transactions found.[/yellow]")
        return

    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    spending_by_category = defaultdict(int)
    total_spent = 0
    for t in transactions:
        # Ensure transaction has the correct number of fields
        if len(t) != 5:
            continue
        date, type, category, _, amount = t
        if date.startswith(current_month) and type == 'expense':
            try:
                amount_paisa = int(amount)
                spending_by_category[category] += amount_paisa
                total_spent += amount_paisa
            except ValueError:
                # Silently ignore transactions with invalid amount
                continue

    if not spending_by_category:
        console.print("[yellow]No expenses found for the current month.[/yellow]")
        return

    console.print("\n[bold cyan]--- Spending Analysis (Current Month) ---[/bold cyan]")
    
    # ASCII Pie Chart
    console.print("\n[bold]Spending by Category:[/bold]")
    max_len_category = max(len(cat) for cat in spending_by_category.keys()) if spending_by_category else 0
    for category, amount in sorted(spending_by_category.items(), key=lambda item: item[1], reverse=True):
        percentage = (amount / total_spent) * 100 if total_spent > 0 else 0
        bar = '█' * int(percentage / 2)
        console.print(f"{category.ljust(max_len_category)} | {bar} {percentage:.1f}%")

    # Top 3 Spending Categories
    console.print("\n[bold]Top 3 Spending Categories:[/bold]")
    top_3 = sorted(spending_by_category.items(), key=lambda item: item[1], reverse=True)[:3]
    for i, (category, amount) in enumerate(top_3):
        console.print(f"{i+1}. {category}: {amount/100:.2f}")

    # Average Daily Expense (Burn Rate)
    days_in_month = today.day
    average_daily_expense = (total_spent / days_in_month) / 100 if days_in_month > 0 else 0
    console.print(f"\n[bold]Average Daily Expense (Burn Rate):[/bold] {average_daily_expense:.2f}")


def income_analysis():
    """
    Analyzes and displays income patterns for the current month.
    """
    transactions = load_transactions()
    if not transactions:
        console.print("[yellow]No transactions found.[/yellow]")
        return

    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    income_by_source = defaultdict(int)
    total_income = 0
    for t in transactions:
        if len(t) != 5:
            continue
        date, type, source, _, amount = t
        if date.startswith(current_month) and type == 'income':
            try:
                amount_paisa = int(amount)
                income_by_source[source] += amount_paisa
                total_income += amount_paisa
            except ValueError:
                continue

    if not income_by_source:
        console.print("[yellow]No income found for the current month.[/yellow]")
        return

    console.print("\n[bold cyan]--- Income Analysis (Current Month) ---[/bold cyan]")

    # Income by Source
    table = Table(title="Income by Source")
    table.add_column("Source", style="cyan")
    table.add_column("Amount", justify="right", style="green")

    for source, amount in sorted(income_by_source.items(), key=lambda item: item[1], reverse=True):
        table.add_row(source, f"{amount/100:.2f}")
    
    console.print(table)
    console.print(f"\n[bold]Total Income this month:[/bold] [green]{total_income/100:.2f}[/green]")

def savings_analysis():
    """
    Analyzes and displays savings for the current month.
    """
    transactions = load_transactions()
    if not transactions:
        console.print("[yellow]No transactions found.[/yellow]")
        return

    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    total_income = 0
    total_expenses = 0
    for t in transactions:
        if len(t) != 5:
            continue
        date, type, _, _, amount = t
        if date.startswith(current_month):
            try:
                amount_paisa = int(amount)
                if type == 'income':
                    total_income += amount_paisa
                elif type == 'expense':
                    total_expenses += amount_paisa
            except ValueError:
                continue
    
    savings = total_income - total_expenses
    savings_rate = (savings / total_income) * 100 if total_income > 0 else 0

    console.print("\n[bold cyan]--- Savings Analysis (Current Month) ---[/bold cyan]")
    console.print(f"Total Income: [green]{total_income/100:.2f}[/green]")
    console.print(f"Total Expenses: [red]{total_expenses/100:.2f}[/red]")
    
    savings_color = "green" if savings >= 0 else "red"
    console.print(f"Monthly Savings: [{savings_color}]{savings/100:.2f}[/{savings_color}]")
    
    rate_color = "green" if savings_rate >= 20 else "yellow" if savings_rate > 0 else "red"
    console.print(f"Savings Rate: [{rate_color}]{savings_rate:.2f}%[/{rate_color}]")

def financial_health_score():
    """
    Calculates and displays a financial health score based on savings,
    budget adherence, and income vs. expenses.
    """
    transactions = load_transactions()
    budgets = load_budgets()
    
    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    total_income = 0
    total_expenses = 0
    expenses_by_category = defaultdict(int)

    for t in transactions:
        if len(t) != 5:
            continue
        date, type, category, _, amount = t
        if date.startswith(current_month):
            try:
                amount_paisa = int(amount)
                if type == 'income':
                    total_income += amount_paisa
                elif type == 'expense':
                    total_expenses += amount_paisa
                    expenses_by_category[category] += amount_paisa
            except ValueError:
                continue

    # 1. Savings Rate Score (40 points)
    savings = total_income - total_expenses
    savings_rate = (savings / total_income) * 100 if total_income > 0 else 0
    # Score is proportional up to a 25% savings rate
    savings_score = max(0, min(40, (savings_rate / 25) * 40))

    # 2. Budget Adherence Score (30 points)
    total_budget = sum(budgets.values())
    total_spent_on_budgeted_categories = sum(expenses_by_category.get(cat, 0) for cat in budgets)
    
    budget_adherence_score = 0
    if total_budget > 0:
        utilization = (total_spent_on_budgeted_categories / total_budget) * 100
        # Lose points faster after 100% utilization
        if utilization <= 100:
            budget_adherence_score = 30 * (1 - (utilization / 100))
        else:
            budget_adherence_score = 0
    else:
        # No budget set, can't score. Give a neutral score or 0.
        budget_adherence_score = 15 # Neutral score if no budget is set

    # 3. Income vs. Expenses Score (30 points)
    income_vs_expense_ratio = total_income / total_expenses if total_expenses > 0 else 2 # Handle no expenses case
    # Score based on being above 1.0 (e.g. 1.5 ratio is good)
    iv_score = max(0, min(30, (income_vs_expense_ratio - 1) * 30))

    # Final Score
    total_score = savings_score + budget_adherence_score + iv_score
    total_score = max(0, min(100, int(total_score)))

    # Interpretation
    if total_score >= 80:
        interpretation = "[bold green]Excellent! Your finances are in great shape.[/bold green]"
    elif total_score >= 60:
        interpretation = "[bold yellow]Good. You're on the right track, but there's room to improve.[/bold yellow]"
    elif total_score >= 40:
        interpretation = "[bold orange3]Fair. It's time to review your spending and savings habits.[/bold orange3]"
    else:
        interpretation = "[bold red]Needs Improvement. Take action now to improve your financial health.[/bold red]"

    console.print("\n[bold cyan]--- Financial Health Score ---[/bold cyan]")
    console.print(f"Overall Score: [bold {'green' if total_score >= 80 else 'yellow' if total_score >= 60 else 'red'}]{total_score}/100[/]")
    console.print(interpretation)
    
    console.print("\n[bold]Breakdown:[/bold]")
    console.print(f"- Savings Rate Score: {savings_score:.0f}/40")
    console.print(f"- Budget Adherence Score: {budget_adherence_score:.0f}/30")
    console.print(f"- Income vs. Expenses Score: {iv_score:.0f}/30")

    # Recommendations
    console.print("\n[bold]Recommendations:[/bold]")
    if savings_score < 30:
        console.print("- Try to increase your savings rate. A good goal is 20% of your income.")
    if budget_adherence_score < 20:
        console.print("- Review your budgets. You are overspending in some categories.")
    if iv_score < 20:
        console.print("- Your expenses are high compared to your income. Look for ways to cut costs.")
    if total_score >= 80:
        console.print("- Keep up the great work!")

def comprehensive_report():
    """
    Generates a comprehensive financial report for the current month.
    """
    transactions = load_transactions()
    budgets = load_budgets()

    today = datetime.now()
    current_month = today.strftime('%Y-%m')

    # --- Data Calculation ---
    total_income = 0
    total_expenses = 0
    spending_by_category = defaultdict(int)
    income_by_source = defaultdict(int)

    for t in transactions:
        if len(t) != 5: continue
        date, type, category_or_source, _, amount_str = t
        if not date.startswith(current_month): continue
        try:
            amount_paisa = int(amount_str)
            if type == 'income':
                total_income += amount_paisa
                income_by_source[category_or_source] += amount_paisa
            elif type == 'expense':
                total_expenses += amount_paisa
                spending_by_category[category_or_source] += amount_paisa
        except ValueError:
            continue

    savings = total_income - total_expenses
    savings_rate = (savings / total_income) * 100 if total_income > 0 else 0
    
    # --- Presentation ---
    console.print(Panel(
        f"[bold green]Total Income: {total_income/100:.2f}[/bold green]\n"
        f"[bold red]Total Expenses: {total_expenses/100:.2f}[/bold red]\n"
        f"[bold {'green' if savings >= 0 else 'red'}]Savings: {savings/100:.2f}[/bold {'green' if savings >= 0 else 'red'}]\n"
        f"Savings Rate: {savings_rate:.2f}%",
        title=f"Comprehensive Report - {current_month}",
        expand=False
    ))

    # Spending Breakdown
    if spending_by_category:
        spend_table = Table(title="Spending by Category", show_lines=True)
        spend_table.add_column("Category", style="cyan")
        spend_table.add_column("Amount", style="red", justify="right")
        spend_table.add_column("% of Total", style="yellow", justify="right")
        for cat, amount in sorted(spending_by_category.items(), key=lambda x: x[1], reverse=True):
            percentage = (amount / total_expenses) * 100 if total_expenses > 0 else 0
            spend_table.add_row(cat, f"{amount/100:.2f}", f"{percentage:.1f}%")
        console.print(spend_table)
    else:
        console.print("[yellow]No spending data for this month.[/yellow]")

    # Income Breakdown
    if income_by_source:
        income_table = Table(title="Income by Source", show_lines=True)
        income_table.add_column("Source", style="cyan")
        income_table.add_column("Amount", style="green", justify="right")
        for src, amount in sorted(income_by_source.items(), key=lambda x: x[1], reverse=True):
            income_table.add_row(src, f"{amount/100:.2f}")
        console.print(income_table)
    else:
        console.print("[yellow]No income data for this month.[/yellow]")
    
    # Financial Health Score (Mini Version)
    financial_health_score()


def handle_analytics():
    """
    Provides a menu for the user to choose which financial analysis to view.
    """
    while True:
        choice = questionary.select(
            "Analytics Menu:",
            choices=[
                "Comprehensive Report",
                "Spending Analysis",
                "Income Analysis",
                "Savings Analysis",
                "Financial Health Score",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Comprehensive Report":
            comprehensive_report()
        elif choice == "Spending Analysis":
            spending_analysis()
        elif choice == "Income Analysis":
            income_analysis()
        elif choice == "Savings Analysis":
            savings_analysis()
        elif choice == "Financial Health Score":
            financial_health_score()
        elif choice == "Back to Main Menu" or choice is None:
            break

if __name__ == "__main__":
    handle_analytics()
