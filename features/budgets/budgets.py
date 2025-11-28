import questionary
import questionary
from rich.console import Console
from rich.table import Table
from datetime import datetime
from collections import defaultdict

console = Console()

# Define expense categories to be used for budgets
BUDGET_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]

def _generate_progress_bar(percentage, width=20):
    """Generates a text-based progress bar."""
    filled_blocks = int(width * percentage / 100)
    empty_blocks = width - filled_blocks
    
    # Determine color based on percentage
    if percentage >= 100:
        color = "red"
    elif percentage >= 70:
        color = "yellow"
    else:
        color = "green"
        
    return f"[{color}]█[/][{color}]" * filled_blocks + " " * empty_blocks


def add_budget():
    """Adds a monthly budget for a specific category."""
    try:
        category = questionary.select(
            "Select a category for the budget:",
            choices=BUDGET_CATEGORIES
        ).ask()

        if category is None: # User cancelled selection
            console.print("[red]Budget creation cancelled.[/red]")
            return

        amount_str = questionary.text(f"Enter monthly budget amount for {category}:").ask()
        if not amount_str:
            console.print("[red]Budget amount cannot be empty. Budget creation cancelled.[/red]")
            return
        
        try:
            amount_float = float(amount_str)
            if amount_float <= 0:
                console.print("[red]Invalid amount. Please enter a positive number.[/red]")
                return
            amount_paisa = int(amount_float * 100) # Store as paisa/cents
        except ValueError:
            console.print("[red]Invalid amount. Please enter a numeric value.[/red]")
            return

        # Check if budget for this category already exists for the current month/year
        # For simplicity, we'll overwrite if it exists for now. More sophisticated
        # handling (e.g., specific month budgets) can be added later.
        
        # Read existing budgets
        budgets = []
        try:
            with open("database/budgets.txt", "r") as f:
                for line in f:
                    budgets.append(line.strip())
        except FileNotFoundError:
            pass # File will be created if it doesn't exist

        # Remove old budget for this category if it exists
        updated_budgets = [b for b in budgets if not b.startswith(f"{category},")]
        
        # Add new budget
        updated_budgets.append(f"{category},{amount_paisa}")

        with open("database/budgets.txt", "w") as f:
            for budget_line in updated_budgets:
                f.write(f"{budget_line}\n")
        
        console.print(f"[green]Budget for {category} set to {amount_float:.2f} successfully![/green]")

    except Exception as e:
        console.print(f"[red]An error occurred while adding budget: {e}[/red]")


def view_budgets():
    """Displays current month's budget vs. actual spending."""
    try:
        # 1. Read Budgets
        budgets_data = {}
        try:
            with open("database/budgets.txt", "r") as f:
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) == 2:
                        category, amount_paisa = parts
                        budgets_data[category] = int(amount_paisa)
        except FileNotFoundError:
            console.print("[yellow]No budgets set yet.[/yellow]")
            return
        
        if not budgets_data:
            console.print("[yellow]No budgets set yet.[/yellow]")
            return

        # 2. Read Transactions and Calculate Spent Amounts (Current Month)
        spent_data = defaultdict(int)
        current_month_year = datetime.now().strftime('%Y-%m')

        try:
            with open("database/transactions.txt", "r") as f:
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) == 5:
                        date_str, type, category, _, amount_paisa = parts
                        if type == "expense" and date_str.startswith(current_month_year):
                            spent_data[category] += int(amount_paisa)
        except FileNotFoundError:
            pass # No transactions yet, spent_data will remain empty
        
        # 3. Prepare Rich Table
        table = Table(title=f"Monthly Budgets ({current_month_year})", show_lines=True)
        table.add_column("Category", style="cyan", justify="left")
        table.add_column("Budget", style="magenta", justify="right")
        table.add_column("Spent", style="red", justify="right")
        table.add_column("Remaining", style="green", justify="right")
        table.add_column("Utilization", style="blue", justify="left")
        table.add_column("Status", style="bold", justify="center")

        total_budget_paisa = 0
        total_spent_paisa = 0
        over_budget_categories = []

        for category in BUDGET_CATEGORIES: # Iterate through defined categories to ensure order
            budget_paisa = budgets_data.get(category, 0)
            spent_paisa = spent_data.get(category, 0)

            if budget_paisa == 0 and spent_paisa == 0:
                continue # Skip categories with no budget and no spending

            total_budget_paisa += budget_paisa
            total_spent_paisa += spent_paisa

            remaining_paisa = budget_paisa - spent_paisa
            
            # Calculate Utilization
            if budget_paisa > 0:
                utilization_percentage = (spent_paisa / budget_paisa) * 100
                progress_bar_str = _generate_progress_bar(utilization_percentage)
            else:
                utilization_percentage = 0 if spent_paisa == 0 else (spent_paisa / 1) * 100 if spent_paisa > 0 else 0 # If no budget, but spent, consider it over
                progress_bar_str = _generate_progress_bar(utilization_percentage if spent_paisa > 0 else 0)


            # Determine Status and Color
            status_text = ""
            status_color = "white"
            if budget_paisa > 0:
                if utilization_percentage >= 100:
                    status_text = "OVER"
                    status_color = "bold red"
                    over_budget_categories.append(category)
                elif utilization_percentage >= 70:
                    status_text = "WARNING"
                    status_color = "bold yellow"
                else:
                    status_text = "OK"
                    status_color = "bold green"
            elif spent_paisa > 0: # No budget, but spent money
                status_text = "SPENT (NO BUDGET)"
                status_color = "bold red"
                over_budget_categories.append(category)
            else: # No budget, no spending
                status_text = "N/A"
                status_color = "dim white"


            budget_display = f"{budget_paisa / 100:.2f}"
            spent_display = f"{spent_paisa / 100:.2f}"
            remaining_display = f"{remaining_paisa / 100:.2f}"
            
            # Color remaining amount
            if remaining_paisa < 0:
                remaining_display = f"[red]{remaining_display}[/red]"
            elif remaining_paisa == 0:
                remaining_display = f"[yellow]{remaining_display}[/yellow]"
            else:
                remaining_display = f"[green]{remaining_display}[/green]"


            table.add_row(
                category,
                budget_display,
                spent_display,
                remaining_display,
                f"{progress_bar_str} {utilization_percentage:.1f}%",
                f"[{status_color}]{status_text}[/{status_color}]"
            )
        
        console.print(table)

        # Overall Summary
        console.print("\n[bold]--- Overall Monthly Budget Summary ---[/bold]")
        console.print(f"Total Budgeted: [magenta]{total_budget_paisa / 100:.2f}[/magenta]")
        console.print(f"Total Spent: [red]{total_spent_paisa / 100:.2f}[/red]")
        
        overall_remaining_paisa = total_budget_paisa - total_spent_paisa
        overall_remaining_color = "green" if overall_remaining_paisa >= 0 else "red"
        console.print(f"Total Remaining: [{overall_remaining_color}]{overall_remaining_paisa / 100:.2f}[/{overall_remaining_color}]")

        if total_budget_paisa > 0:
            overall_utilization = (total_spent_paisa / total_budget_paisa) * 100
            console.print(f"Overall Utilization: {overall_utilization:.1f}%")
        else:
            console.print("Overall Utilization: N/A (No total budget set)")

        # Recommendations
        if over_budget_categories:
            console.print("\n[bold red]Categories over budget:[/bold red]")
            for cat in over_budget_categories:
                console.print(f"- [red]{cat}[/red]")
            console.print("[yellow]Consider adjusting your spending in these categories or revising your budget.[/yellow]")

    except Exception as e:
        console.print(f"[red]An error occurred while viewing budgets: {e}[/red]")


def handle_budgets():
    """Handles all budget-related operations."""
    while True:
        choice = questionary.select(
            "Budget Menu:",
            choices=["Set Budget", "View Budgets", "Back to Main Menu"]
        ).ask()

        if choice == "Set Budget":
            add_budget()
        elif choice == "View Budgets":
            view_budgets() # Call the new view_budgets function
        elif choice == "Back to Main Menu":
            break
        else:
            # This case handles Ctrl+C to exit the selection
            console.print("[red]Exiting budget menu.[/red]")
            break

if __name__ == "__main__":
    handle_budgets()



