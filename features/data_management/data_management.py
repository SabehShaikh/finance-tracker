import os
import csv
import json
import shutil
import questionary
from datetime import datetime
from rich.console import Console
from collections import defaultdict

console = Console()

EXPORT_DIR = "exports"
BACKUP_DIR = "backups"
DATA_DIR = "database"
TRANSACTIONS_FILE = os.path.join(DATA_DIR, "transactions.txt")
BUDGETS_FILE = os.path.join(DATA_DIR, "budgets.txt")


def _get_transactions(month_filter=None):
    """Loads transactions, optionally filtering by month."""
    try:
        with open(TRANSACTIONS_FILE, "r") as f:
            lines = [line.strip() for line in f if line.strip()]
            transactions = [line.split(',') for line in lines]
        
        if month_filter:
            return [t for t in transactions if len(t) == 5 and t[0].startswith(month_filter)]
        return [t for t in transactions if len(t) == 5]
    except FileNotFoundError:
        return []

def _get_budgets():
    """Loads all budgets."""
    budgets_data = {}
    try:
        with open(BUDGETS_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) == 2:
                    category, amount_paisa = parts
                    budgets_data[category] = int(amount_paisa)
    except FileNotFoundError:
        pass
    return budgets_data

# --- Export Functions ---

def export_transactions_csv():
    """Exports all transactions to a CSV file."""
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(EXPORT_DIR, f"transactions_{timestamp}.csv")

        transactions = _get_transactions()
        if not transactions:
            console.print("[yellow]No transactions to export.[/yellow]")
            return

        with open(filename, "w", newline="") as f_out:
            writer = csv.writer(f_out)
            writer.writerow(["Date", "Type", "Category/Source", "Description", "Amount"])
            for t in transactions:
                # Assuming amount is the last element
                t[-1] = f"{int(t[-1]) / 100:.2f}"
                writer.writerow(t)

        console.print(f"[green]Successfully exported transactions to {filename}[/green]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")

def export_transactions_json():
    """Exports all transactions to a JSON file."""
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(EXPORT_DIR, f"transactions_{timestamp}.json")

        transactions = _get_transactions()
        if not transactions:
            console.print("[yellow]No transactions to export.[/yellow]")
            return

        data_out = [
            {"Date": t[0], "Type": t[1], "Category/Source": t[2], "Description": t[3], "Amount": int(t[4])}
            for t in transactions
        ]

        with open(filename, "w") as f_out:
            json.dump(data_out, f_out, indent=4)

        console.print(f"[green]Successfully exported transactions to {filename}[/green]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")


def export_budgets_csv():
    """Exports all budgets to a CSV file."""
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(EXPORT_DIR, f"budgets_{timestamp}.csv")

        budgets = _get_budgets()
        if not budgets:
            console.print("[yellow]No budgets to export.[/yellow]")
            return

        with open(filename, "w", newline="") as f_out:
            writer = csv.writer(f_out)
            writer.writerow(["Category", "Budget"])
            for category, amount_paisa in budgets.items():
                writer.writerow([category, f"{amount_paisa / 100:.2f}"])

        console.print(f"[green]Successfully exported budgets to {filename}[/green]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")

def export_budgets_json():
    """Exports all budgets to a JSON file."""
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(EXPORT_DIR, f"budgets_{timestamp}.json")

        budgets = _get_budgets()
        if not budgets:
            console.print("[yellow]No budgets to export.[/yellow]")
            return

        data_out = [{"Category": category, "Budget": amount_paisa} for category, amount_paisa in budgets.items()]

        with open(filename, "w") as f_out:
            json.dump(data_out, f_out, indent=4)

        console.print(f"[green]Successfully exported budgets to {filename}[/green]")
    except Exception as e:
        console.print(f"[red]An error occurred: {e}[/red]")



# --- Import Functions ---

def import_transactions_csv():
    """Imports transactions from a user-specified CSV file."""
    try:
        filepath = questionary.text("Enter the path to the CSV file to import:").ask()
        if not filepath or not os.path.exists(filepath):
            console.print(f"[red]File not found at '{filepath}'[/red]")
            return

        with open(filepath, "r", newline="") as f_in:
            reader = csv.reader(f_in)
            header = next(reader)
            expected_header = ["Date", "Type", "Category/Source", "Description", "Amount"]
            if header != expected_header:
                console.print(f"[red]Invalid CSV header. Expected {expected_header}, but found {header}.[/red]")
                return
            
            new_transactions = list(reader)

        existing_transactions_str = {",".join(t) for t in _get_transactions()}
        
        transactions_to_add = []
        duplicate_count = 0
        
        for row in new_transactions:
            try:
                # Convert amount to cents for consistent storage
                amount_in_cents = int(float(row[4]) * 100)
                # Reconstruct the transaction string as it would be in the file
                transaction_str_parts = row[:4] + [str(amount_in_cents)]
                transaction_str = ",".join(transaction_str_parts)

                if transaction_str in existing_transactions_str:
                    duplicate_count += 1
                else:
                    transactions_to_add.append(transaction_str)
            except (ValueError, IndexError):
                console.print(f"[yellow]Skipping invalid row: {row}[/yellow]")
                continue
        
        console.print(f"Found {len(new_transactions)} transactions in the file.")
        console.print(f"  - {len(transactions_to_add)} are new.")
        console.print(f"  - {duplicate_count} were duplicates.")

        if not transactions_to_add:
            console.print("[yellow]No new transactions to import.[/yellow]")
            return

        if questionary.confirm(f"Do you want to import {len(transactions_to_add)} new transactions?").ask():
            with open(TRANSACTIONS_FILE, "a", newline="") as f:
                for t_str in transactions_to_add:
                    f.write(t_str + "\n")
            console.print(f"[green]Successfully imported {len(transactions_to_add)} transactions.[/green]")
        else:
            console.print("[yellow]Import cancelled.[/yellow]")

    except FileNotFoundError:
        console.print("[red]Import file not found.[/red]")
    except Exception as e:
        console.print(f"[red]An error occurred during import: {e}[/red]")


# --- Backup and Restore ---


def backup_data():
    """Creates a compressed backup of the data directory."""
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename_base = os.path.join(BACKUP_DIR, f"backup_{timestamp}")

        shutil.make_archive(backup_filename_base, 'zip', DATA_DIR)
        
        console.print(f"[green]Successfully created backup: {backup_filename_base}.zip[/green]")

        # Clean up old backups
        backups = sorted(
            [os.path.join(BACKUP_DIR, f) for f in os.listdir(BACKUP_DIR) if f.endswith('.zip')],
            key=os.path.getmtime,
            reverse=True
        )
        if len(backups) > 10:
            for old_backup in backups[10:]:
                os.remove(old_backup)
                console.print(f"[yellow]Removed old backup: {old_backup}[/yellow]")

    except Exception as e:
        console.print(f"[red]An error occurred during backup: {e}[/red]")

def restore_data():
    """Restores data from a selected backup."""
    try:
        if not os.path.exists(BACKUP_DIR) or not any(f.endswith('.zip') for f in os.listdir(BACKUP_DIR)):
            console.print("[red]No backups found.[/red]")
            return

        backups = sorted(
            [f for f in os.listdir(BACKUP_DIR) if f.endswith('.zip')],
            key=lambda f: os.path.getmtime(os.path.join(BACKUP_DIR, f)),
            reverse=True
        )

        chosen_backup = questionary.select("Choose a backup to restore:", choices=backups).ask()
        if not chosen_backup:
            return

        if questionary.confirm("This will overwrite current data. Are you sure?", default=False).ask():
            backup_path = os.path.join(BACKUP_DIR, chosen_backup)
            if os.path.exists(DATA_DIR):
                shutil.rmtree(DATA_DIR)
            os.makedirs(DATA_DIR, exist_ok=True)
            
            shutil.unpack_archive(backup_path, DATA_DIR, 'zip')
            console.print(f"[green]Successfully restored data from {chosen_backup}[/green]")
        else:
            console.print("[yellow]Restore cancelled.[/yellow]")

    except Exception as e:
        console.print(f"[red]An error occurred during restore: {e}[/red]")


# --- Data Validation ---

def validate_data():
    """Checks data files for structural integrity and valid values."""
    console.print("[cyan]Starting data validation...[/cyan]")
    error_count = 0

    # Validate transactions
    try:
        with open(TRANSACTIONS_FILE, "r") as f:
            for i, line in enumerate(f, 1):
                parts = line.strip().split(',')
                if len(parts) != 5:
                    console.print(f"[red]Error in {TRANSACTIONS_FILE} line {i}: Expected 5 columns, found {len(parts)}[/red]")
                    error_count += 1
                    continue
                try:
                    datetime.strptime(parts[0], '%Y-%m-%d')
                except ValueError:
                    console.print(f"[red]Error in {TRANSACTIONS_FILE} line {i}: Invalid date format '{parts[0]}'[/red]")
                    error_count += 1
                try:
                    int(parts[4])
                except ValueError:
                    console.print(f"[red]Error in {TRANSACTIONS_FILE} line {i}: Invalid amount '{parts[4]}'[/red]")
                    error_count += 1
    except FileNotFoundError:
        console.print(f"[yellow]'{TRANSACTIONS_FILE}' not found. Skipping.[/yellow]")

    # Validate budgets
    try:
        with open(BUDGETS_FILE, "r") as f:
            for i, line in enumerate(f, 1):
                parts = line.strip().split(',')
                if len(parts) != 2:
                    console.print(f"[red]Error in {BUDGETS_FILE} line {i}: Expected 2 columns, found {len(parts)}[/red]")
                    error_count += 1
                    continue
                try:
                    int(parts[1])
                except ValueError:
                    console.print(f"[red]Error in {BUDGETS_FILE} line {i}: Invalid budget amount '{parts[1]}'[/red]")
                    error_count += 1
    except FileNotFoundError:
        console.print(f"[yellow]'{BUDGETS_FILE}' not found. Skipping.[/yellow]")

    if error_count == 0:
        console.print("[green]Data validation complete. No errors found.[/green]")
    else:
        console.print(f"\n[red]Validation complete. Found {error_count} errors.[/red]")


    if error_count == 0:
        console.print("[green]Data validation complete. No errors found.[/green]")
    else:
        console.print(f"\n[red]Validation complete. Found {error_count} errors.[/red]")


# --- Analytics Data Collection for Monthly Report ---

def _calculate_monthly_analytics(month_filter=None):
    """
    Gathers comprehensive financial data for a given month (defaults to current month).
    Returns a dictionary containing summary, spending, income, savings, and health score data.
    """
    transactions = _get_transactions(month_filter)
    budgets = _get_budgets()

    today = datetime.now()
    if not month_filter:
        month_filter = today.strftime('%Y-%m')

    total_income = 0
    total_expenses = 0
    spending_by_category = defaultdict(int)
    income_by_source = defaultdict(int)

    for t in transactions:
        # Assuming transaction format: [date, type, category/source, description, amount]
        if len(t) != 5:
            continue
        date, type, category_or_source, description, amount_str = t
        
        # Ensure the amount is a valid integer before processing
        try:
            amount_paisa = int(amount_str)
        except ValueError:
            continue # Skip transactions with invalid amount

        if type == 'income':
            total_income += amount_paisa
            income_by_source[category_or_source] += amount_paisa
        elif type == 'expense':
            total_expenses += amount_paisa
            spending_by_category[category_or_source] += amount_paisa
    
    # Calculate Savings
    savings = total_income - total_expenses
    savings_rate = (savings / total_income) * 100 if total_income > 0 else 0

    # Calculate Financial Health Score components
    # 1. Savings Rate Score (40 points)
    savings_score = max(0, min(40, (savings_rate / 25) * 40)) # Max 25% savings rate for full points

    # 2. Budget Adherence Score (30 points)
    total_budget = sum(budgets.values())
    total_spent_on_budgeted_categories = sum(spending_by_category.get(cat, 0) for cat in budgets)
    
    budget_adherence_score = 0
    if total_budget > 0:
        utilization = (total_spent_on_budgeted_categories / total_budget) * 100
        if utilization <= 100:
            budget_adherence_score = 30 * (1 - (utilization / 100))
        else:
            budget_adherence_score = 0
    else:
        budget_adherence_score = 15 # Neutral score if no budget is set

    # 3. Income vs. Expenses Score (30 points)
    income_vs_expense_ratio = total_income / total_expenses if total_expenses > 0 else (1 if total_income > 0 else 0)
    iv_score = max(0, min(30, (income_vs_expense_ratio - 1) * 30)) # Score based on being above 1.0

    total_health_score = int(max(0, min(100, savings_score + budget_adherence_score + iv_score)))

    # Prepare recommendations
    recommendations = []
    if savings_score < 30:
        recommendations.append("Try to increase your savings rate. A good goal is 20% of your income.")
    if budget_adherence_score < 20:
        recommendations.append("Review your budgets. You might be overspending in some categories.")
    if iv_score < 20:
        recommendations.append("Your expenses are high compared to your income. Look for ways to cut costs.")
    if total_health_score >= 80:
        recommendations.append("Keep up the great financial work!")


    report_data = {
        "report_month": month_filter,
        "summary": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": savings,
            "savings_rate": savings_rate
        },
        "income_breakdown": {
            source: amount for source, amount in income_by_source.items()
        },
        "spending_breakdown": {
            category: amount for category, amount in spending_by_category.items()
        },
        "budget_adherence": {
            "budgets_set": budgets,
            "spent_on_budgeted_categories": total_spent_on_budgeted_categories,
            "total_budget": total_budget,
            "budget_utilization": (total_spent_on_budgeted_categories / total_budget) * 100 if total_budget > 0 else 0
        },
        "financial_health_score": {
            "overall_score": total_health_score,
            "breakdown": {
                "savings_rate_score": savings_score,
                "budget_adherence_score": budget_adherence_score,
                "income_vs_expenses_score": iv_score
            },
            "recommendations": recommendations
        },
        "all_transactions": [
            {"date": t[0], "type": t[1], "category_source": t[2], "description": t[3], "amount": int(t[4])}
            for t in transactions
        ]
    }
    return report_data

def export_monthly_report_json():
    """Exports a comprehensive monthly financial report to a JSON file."""
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(EXPORT_DIR, f"monthly_report_{timestamp}.json")

        report_data = _calculate_monthly_analytics()

        with open(filename, "w") as f_out:
            json.dump(report_data, f_out, indent=4)

        console.print(f"[green]Successfully exported monthly report to {filename}[/green]")
    except Exception as e:
        console.print(f"[red]An error occurred during report export: {e}[/red]")


# --- Main Handler ---

def handle_data_management():
    """Main menu for data management features."""
    while True:
        choice = questionary.select(
            "Data Management:",
            choices=[
                "Export Transactions (CSV)",
                "Export Transactions (JSON)",
                "Export Budgets (CSV)",
                "Export Budgets (JSON)",
                "Export Monthly Report (JSON)",
                "Import Transactions (CSV)",
                "Backup Data",
                "Restore Data",
                "Validate Data",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Export Transactions (CSV)":
            export_transactions_csv()
        elif choice == "Export Transactions (JSON)":
            export_transactions_json()
        elif choice == "Export Budgets (CSV)":
            export_budgets_csv()
        elif choice == "Export Budgets (JSON)":
            export_budgets_json()
        elif choice == "Export Monthly Report (JSON)":
            export_monthly_report_json()
        elif choice == "Import Transactions (CSV)":
            import_transactions_csv()
        elif choice == "Backup Data":
            backup_data()
        elif choice == "Restore Data":
            restore_data()
        elif choice == "Validate Data":
            validate_data()
        elif choice == "Back to Main Menu" or choice is None:
            break