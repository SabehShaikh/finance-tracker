import questionary
from rich.console import Console
from rich.table import Table
from datetime import datetime, timedelta

console = Console()

def add_expense():
    """Adds an expense transaction."""
    try:
        amount_str = questionary.text("Enter expense amount:").ask()
        if not amount_str or float(amount_str) <= 0:
            console.print("[red]Invalid amount. Please enter a positive number.[/red]")
            return
        amount = int(float(amount_str) * 100)  # Store as cents

        category = questionary.select(
            "Select expense category:",
            choices=["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]
        ).ask()

        description = questionary.text("Enter a brief description:").ask()

        date_str = questionary.text(
            "Enter date (YYYY-MM-DD) or press Enter for today:",
            default=datetime.now().strftime('%Y-%m-%d')
        ).ask()
        # Basic validation for date format
        datetime.strptime(date_str, '%Y-%m-%d')

        with open("database/transactions.txt", "a") as f:
            f.write(f"{date_str},expense,{category},{description},{amount}\n")
        
        console.print("[green]Expense added successfully![/green]")

    except (ValueError, TypeError):
        console.print("[red]Invalid input. Please try again.[/red]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")


def add_income():
    """Adds an income transaction."""
    try:
        amount_str = questionary.text("Enter income amount:").ask()
        if not amount_str or float(amount_str) <= 0:
            console.print("[red]Invalid amount. Please enter a positive number.[/red]")
            return
        amount = int(float(amount_str) * 100)  # Store as cents

        source = questionary.select(
            "Select income source:",
            choices=["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]
        ).ask()

        description = questionary.text("Enter a brief description:").ask()

        date_str = questionary.text(
            "Enter date (YYYY-MM-DD) or press Enter for today:",
            default=datetime.now().strftime('%Y-%m-%d')
        ).ask()
        # Basic validation for date format
        datetime.strptime(date_str, '%Y-%m-%d')

        with open("database/transactions.txt", "a") as f:
            f.write(f"{date_str},income,{source},{description},{amount}\n")
        
        console.print("[green]Income added successfully![/green]")

    except (ValueError, TypeError):
        console.print("[red]Invalid input. Please try again.[/red]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")


def list_transactions():
    """Lists all transactions with optional filtering."""
    try:
        with open("database/transactions.txt", "r") as f:
            transactions = [line.strip().split(',') for line in f.readlines()]

        filter_choice = questionary.select(
            "Filter transactions by:",
            choices=["All", "Last 7 days", "Expenses only", "Income only"]
        ).ask()

        today = datetime.now()
        
        if filter_choice == "Last 7 days":
            seven_days_ago = today - timedelta(days=7)
            transactions = [t for t in transactions if datetime.strptime(t[0], '%Y-%m-%d') >= seven_days_ago]
        elif filter_choice == "Expenses only":
            transactions = [t for t in transactions if t[1] == "expense"]
        elif filter_choice == "Income only":
            transactions = [t for t in transactions if t[1] == "income"]

        # Sort by date, newest first
        transactions.sort(key=lambda t: t[0], reverse=True)

        table = Table(title="Transactions")
        table.add_column("Date", style="cyan")
        table.add_column("Type", style="magenta")
        table.add_column("Category/Source", style="yellow")
        table.add_column("Description", style="blue")
        table.add_column("Amount", justify="right", style="green")

        for t in transactions:
            date, type, category, description, amount = t
            amount_display = f"{int(amount)/100:.2f}"
            style = "red" if type == "expense" else "green"
            table.add_row(date, type, category, description, f"[{style}]{amount_display}[/]")
        
        console.print(table)

    except FileNotFoundError:
        console.print("[yellow]No transactions found.[/yellow]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")


def show_balance():
    """Calculates and displays the balance for the current month."""
    try:
        with open("database/transactions.txt", "r") as f:
            transactions = [line.strip().split(',') for line in f.readlines()]

        today = datetime.now()
        current_month = today.strftime('%Y-%m')

        total_income = 0
        total_expenses = 0

        for t in transactions:
            date, type, _, _, amount = t
            if date.startswith(current_month):
                if type == "income":
                    total_income += int(amount)
                elif type == "expense":
                    total_expenses += int(amount)
        
        balance = total_income - total_expenses
        
        balance_style = "green" if balance >= 0 else "red"

        console.print(f"Total Income: [green]{total_income/100:.2f}[/green]")
        console.print(f"Total Expenses: [red]{total_expenses/100:.2f}[/red]")
        console.print(f"Balance: [{balance_style}]{balance/100:.2f}[/{balance_style}]")

    except FileNotFoundError:
        console.print("[yellow]No transactions found.[/yellow]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")


def handle_transactions():
    """Handles all transaction-related operations."""
    while True:
        choice = questionary.select(
            "Transaction Menu:",
            choices=["Add Income", "Add Expense", "List Transactions", "Show Balance", "Back to Main Menu"]
        ).ask()

        if choice == "Add Income":
            add_income()
        elif choice == "Add Expense":
            add_expense()
        elif choice == "List Transactions":
            list_transactions()
        elif choice == "Show Balance":
            show_balance()
        elif choice == "Back to Main Menu":
            break
        else:
            console.print("[red]Invalid choice. Please try again.[/red]")


if __name__ == "__main__":
    handle_transactions()

