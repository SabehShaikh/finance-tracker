import questionary
from rich.console import Console

from features.transactions.transactions import handle_transactions
from features.budgets.budgets import handle_budgets
from features.analytics.analytics import handle_analytics
from features.smart_assistant.smart_assistant import handle_smart_assistant
from features.data_management.data_management import handle_data_management

console = Console()

def main():
    """
    The main function of the Personal Finance Tracker application.
    It displays the main menu and handles user input.
    """
    console.print("[bold green]Welcome to the Personal Finance Tracker![/bold green]")
    
    while True:
        choice = questionary.select(
            "What would you like to do?",
            choices=[
                "Manage Transactions",
                "Manage Budgets",
                "View Analytics",
                "Smart Assistant",
                "Data Management",
                "Exit",
            ],
        ).ask()

        if choice == "Manage Transactions":
            handle_transactions()
        elif choice == "Manage Budgets":
            handle_budgets()
        elif choice == "View Analytics":
            handle_analytics()
        elif choice == "Smart Assistant":
            handle_smart_assistant()
        elif choice == "Data Management":
            handle_data_management()
        elif choice == "Exit":
            console.print("[bold green]Goodbye![/bold green]")
            break
        else:
            # This case handles Ctrl+C to exit the selection
            console.print("[bold red]Exiting.[/bold red]")
            break

if __name__ == "__main__":
    main()