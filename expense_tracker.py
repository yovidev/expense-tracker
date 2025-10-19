import json
import os
import argparse
import datetime
import csv
from typing import List, Dict, Optional

# Constants
DATA_FILE = 'expenses.json'
CATEGORIES = ['food', 'transport', 'entertainment', 'bills', 'shopping', 'health', 'other']


class ExpenseTracker:
    def __init__(self, data_file: str = DATA_FILE):
        self.data_file = data_file
        self.expenses = self.load_expenses()

    def load_expenses(self) -> List[Dict]:
        """Load expenses from JSON file"""
        try:
            if not os.path.exists(self.data_file):
                return []
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading expenses: {e}")
            return []

    def save_expenses(self) -> bool:
        """Save expenses to JSON file"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.expenses, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error saving expenses: {e}")
            return False

    def generate_id(self) -> int:
        """Generate a unique ID for new expense"""
        if not self.expenses:
            return 1
        return max(expense['id'] for expense in self.expenses) + 1

    def validate_amount(self, amount: float) -> bool:
        """Validate expense amount"""
        return amount > 0

    def validate_date(self, date_str: str) -> bool:
        """Validate date format (YYYY-MM-DD)"""
        try:
            datetime.datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    def validate_category(self, category: str) -> bool:
        """Validate expense category"""
        return category in CATEGORIES

    def add_expense(self, description: str, amount: float, category: str = 'other', date: str = None) -> bool:
        """Add a new expense"""
        try:
            # Validate inputs
            if not description.strip():
                print("Error: Description cannot be empty")
                return False

            if not self.validate_amount(amount):
                print("Error: Amount must be positive")
                return False

            if not self.validate_category(category):
                print(f"Error: Invalid category. Available categories: {', '.join(CATEGORIES)}")
                return False

            # Set date to today if not provided
            if date is None:
                date = str(datetime.date.today())
            elif not self.validate_date(date):
                print("Error: Invalid date format. Use YYYY-MM-DD")
                return False

            # Create new expense
            new_expense = {
                'id': self.generate_id(),
                'date': date,
                'description': description.strip(),
                'amount': float(amount),
                'category': category
            }

            # Add to expenses and save
            self.expenses.append(new_expense)
            if self.save_expenses():
                print(f"Expense added successfully (ID: {new_expense['id']})")
                return True
            else:
                # Rollback if save fails
                self.expenses.pop()
                print("Error: Failed to save expense")
                return False

        except Exception as e:
            print(f"Error adding expense: {e}")
            return False

    def list_expenses(self, category: str = None, month: int = None) -> None:
        """List all expenses, optionally filtered by category or month"""
        if not self.expenses:
            print("No expenses found")
            return

        filtered_expenses = self.expenses

        # Apply filters
        if category:
            if not self.validate_category(category):
                print(f"Error: Invalid category. Available categories: {', '.join(CATEGORIES)}")
                return
            filtered_expenses = [exp for exp in filtered_expenses if exp['category'] == category]

        if month:
            if month < 1 or month > 12:
                print("Error: Month must be between 1 and 12")
                return
            filtered_expenses = [
                exp for exp in filtered_expenses
                if int(exp['date'].split('-')[1]) == month
            ]

        if not filtered_expenses:
            print("No expenses match the specified criteria")
            return

        # Display expenses in table format
        print("\n" + "=" * 80)
        print(f"{'ID':<4} {'Date':<12} {'Description':<20} {'Amount':<10} {'Category':<12}")
        print("=" * 80)

        total = 0
        for expense in filtered_expenses:
            print(f"{expense['id']:<4} {expense['date']:<12} {expense['description']:<20} "
                  f"${expense['amount']:<9.2f} {expense['category']:<12}")
            total += expense['amount']

        print("=" * 80)
        print(f"Total: ${total:.2f}")
        print(f"Number of expenses: {len(filtered_expenses)}")

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID"""
        try:
            original_count = len(self.expenses)
            self.expenses = [exp for exp in self.expenses if exp['id'] != expense_id]

            if len(self.expenses) == original_count:
                print(f"Error: Expense with ID {expense_id} not found")
                return False

            if self.save_expenses():
                print("Expense deleted successfully")
                return True
            else:
                # Restore expenses if save fails
                self.expenses = self.load_expenses()
                print("Error: Failed to delete expense")
                return False

        except Exception as e:
            print(f"Error deleting expense: {e}")
            return False

    def update_expense(self, expense_id: int, description: str = None, amount: float = None,
                       category: str = None, date: str = None) -> bool:
        """Update an existing expense"""
        try:
            # Find expense
            expense_to_update = None
            for expense in self.expenses:
                if expense['id'] == expense_id:
                    expense_to_update = expense
                    break

            if not expense_to_update:
                print(f"Error: Expense with ID {expense_id} not found")
                return False

            # Update fields if provided
            if description is not None:
                if not description.strip():
                    print("Error: Description cannot be empty")
                    return False
                expense_to_update['description'] = description.strip()

            if amount is not None:
                if not self.validate_amount(amount):
                    print("Error: Amount must be positive")
                    return False
                expense_to_update['amount'] = float(amount)

            if category is not None:
                if not self.validate_category(category):
                    print(f"Error: Invalid category. Available categories: {', '.join(CATEGORIES)}")
                    return False
                expense_to_update['category'] = category

            if date is not None:
                if not self.validate_date(date):
                    print("Error: Invalid date format. Use YYYY-MM-DD")
                    return False
                expense_to_update['date'] = date

            if self.save_expenses():
                print(f"Expense {expense_id} updated successfully")
                return True
            else:
                print("Error: Failed to update expense")
                return False

        except Exception as e:
            print(f"Error updating expense: {e}")
            return False

    def show_summary(self, month: int = None) -> None:
        """Show summary of expenses, optionally for a specific month"""
        if not self.expenses:
            print("No expenses found")
            return

        expenses_to_summarize = self.expenses

        if month:
            if month < 1 or month > 12:
                print("Error: Month must be between 1 and 12")
                return
            expenses_to_summarize = [
                exp for exp in self.expenses
                if int(exp['date'].split('-')[1]) == month
            ]
            month_name = datetime.date(1900, month, 1).strftime('%B')

        if not expenses_to_summarize:
            if month:
                print(f"No expenses found for {month_name}")
            else:
                print("No expenses found")
            return

        total = sum(exp['amount'] for exp in expenses_to_summarize)

        if month:
            print(f"\nSummary for {month_name}:")
            print(f"Total expenses: ${total:.2f}")
            print(f"Number of expenses: {len(expenses_to_summarize)}")

            # Show breakdown by category for monthly summary
            category_totals = {}
            for expense in expenses_to_summarize:
                category = expense['category']
                category_totals[category] = category_totals.get(category, 0) + expense['amount']

            print("\nBreakdown by category:")
            for category, amount in category_totals.items():
                percentage = (amount / total) * 100 if total > 0 else 0
                print(f"  {category}: ${amount:.2f} ({percentage:.1f}%)")
        else:
            print(f"\nTotal expenses: ${total:.2f}")
            print(f"Number of expenses: {len(expenses_to_summarize)}")

    def export_to_csv(self, filename: str = "expenses_export.csv") -> bool:
        """Export expenses to CSV file"""
        try:
            if not self.expenses:
                print("No expenses to export")
                return False

            with open(filename, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['id', 'date', 'description', 'amount', 'category']
                writer = csv.DictWriter(f, fieldnames=fieldnames)

                writer.writeheader()
                for expense in self.expenses:
                    writer.writerow(expense)

            print(f"Expenses exported successfully to {filename}")
            return True

        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False

    def show_categories(self) -> None:
        """Show available categories"""
        print("\nAvailable categories:")
        for category in CATEGORIES:
            print(f"  - {category}")

    def get_expense_by_id(self, expense_id: int) -> Optional[Dict]:
        """Get expense by ID (helper function)"""
        for expense in self.expenses:
            if expense['id'] == expense_id:
                return expense
        return None


def setup_argparse() -> argparse.ArgumentParser:
    """Set up command line argument parser"""
    parser = argparse.ArgumentParser(
        description='Expense Tracker CLI - Manage your personal finances',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  expense-tracker add --description "Lunch" --amount 20 --category food
  expense-tracker list
  expense-tracker summary --month 8
  expense-tracker update --id 1 --amount 25
  expense-tracker delete --id 1
  expense-tracker export --filename my_expenses.csv
        '''
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new expense')
    add_parser.add_argument('--description', '-d', required=True, help='Expense description')
    add_parser.add_argument('--amount', '-a', type=float, required=True, help='Expense amount')
    add_parser.add_argument('--category', '-c', default='other', help='Expense category')
    add_parser.add_argument('--date', default=None, help='Date (YYYY-MM-DD), defaults to today')

    # List command
    list_parser = subparsers.add_parser('list', help='List all expenses')
    list_parser.add_argument('--category', '-c', help='Filter by category')
    list_parser.add_argument('--month', '-m', type=int, help='Filter by month (1-12)')

    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete an expense')
    delete_parser.add_argument('--id', '-i', type=int, required=True, help='Expense ID to delete')

    # Update command
    update_parser = subparsers.add_parser('update', help='Update an expense')
    update_parser.add_argument('--id', '-i', type=int, required=True, help='Expense ID to update')
    update_parser.add_argument('--description', '-d', help='New description')
    update_parser.add_argument('--amount', '-a', type=float, help='New amount')
    update_parser.add_argument('--category', '-c', help='New category')
    update_parser.add_argument('--date', help='New date (YYYY-MM-DD)')

    # Summary command
    summary_parser = subparsers.add_parser('summary', help='Show expenses summary')
    summary_parser.add_argument('--month', '-m', type=int, help='Month number (1-12)')

    # Export command
    export_parser = subparsers.add_parser('export', help='Export expenses to CSV')
    export_parser.add_argument('--filename', '-f', default='expenses_export.csv', help='Output filename')

    # Categories command
    subparsers.add_parser('categories', help='Show available categories')

    return parser


def main():
    """Main function"""
    parser = setup_argparse()
    args = parser.parse_args()

    # Initialize expense tracker
    tracker = ExpenseTracker()

    try:
        if args.command == 'add':
            tracker.add_expense(
                description=args.description,
                amount=args.amount,
                category=args.category,
                date=args.date
            )

        elif args.command == 'list':
            tracker.list_expenses(category=args.category, month=args.month)

        elif args.command == 'delete':
            tracker.delete_expense(args.id)

        elif args.command == 'update':
            tracker.update_expense(
                expense_id=args.id,
                description=args.description,
                amount=args.amount,
                category=args.category,
                date=args.date
            )

        elif args.command == 'summary':
            tracker.show_summary(month=args.month)

        elif args.command == 'export':
            tracker.export_to_csv(args.filename)

        elif args.command == 'categories':
            tracker.show_categories()

        else:
            parser.print_help()

    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == '__main__':
    main()