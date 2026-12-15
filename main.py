import csv


def loading_transactions(filename):
    """Load transactions from the CSV file and return them as a list of dictionaries."""
    transactions_list = []
    skipped_count = 0
    required_columns = ["transaction_id", "customer_id", "amount", "country", "status"]
    try:
        with open(filename, "r") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                print("Error: CSV file is empty or malformed.")
                return None

            for col in required_columns:
                if col not in reader.fieldnames:
                    print(f"Error: Column '{col}' is missing from the CSV file.")
                    return None

            for row in reader:
                if None in row.values():
                    print(
                        f"Warning: Transaction {row.get('transaction_id', 'Unknown')} contains missing values. Record skipped."
                    )
                    skipped_count += 1
                    continue
                try:
                    row["amount"] = float(row["amount"])
                    transactions_list.append(row)
                except (ValueError, TypeError):
                    print(
                        f"Warning: Transaction {row['transaction_id']} contains an invalid amount: '{row['amount']}'. Record skipped."
                    )
                    skipped_count += 1

    except FileNotFoundError:
        print(f"Error: File not found: {filename}")
        return None
    except PermissionError:
        print(f"Error: Permission denied when trying to read the file: {filename}")
        return None
    except OSError as e:
        print(f"Error: An OS error occurred while reading {filename}: {e}")
        return None
    else:
        total_records = len(transactions_list) + skipped_count

        print("-" * 30)
        print("DATA LOADING SUMMARY")
        print("-" * 30)
        print(f"Records successfully loaded: {len(transactions_list)}")
        print(f"Records Skipped: {skipped_count}")
        print(f"Total Records Processed: {total_records}")
    return transactions_list


def validate_transactions(transactions):
    """Validate transactions and return a list of valid transactions."""
    valid_transactions = []
    for transaction in transactions:
        if (
            (transaction["customer_id"].strip() != "")
            and (transaction["transaction_id"].strip() != "")
            and (transaction["amount"] >= 0)
            and (transaction["country"].strip() != "")
            and (
                transaction["status"].strip().lower() == "completed"
                or transaction["status"].strip().lower() == "declined"
            )
        ):
            valid_transactions.append(transaction)
    return valid_transactions


def filter_completed_transactions(transactions):
    """Filter transactions to include only those with status 'completed'."""
    completed_transactions = []
    for transaction in transactions:
        if transaction["status"].strip().lower() == "completed":
            completed_transactions.append(transaction)
    return completed_transactions


def find_duplicate_transactions(transactions):
    """Find duplicate transactions based on transaction_id."""
    seen = []
    duplicate_list = []
    for transaction in transactions:
        transaction_id = transaction["transaction_id"].strip()
        if transaction_id == "":
            continue

        if transaction_id in seen:
            duplicate_list.append(transaction)
        else:
            seen.append(transaction_id)
    return duplicate_list


def analyze_transactions(transactions):
    """Organize records that need to be reviewed"""
    review_list = []
    seen_list = []
    for transaction in transactions:
        reasons = []
        status = transaction["status"].strip().lower()
        if status == "declined":
            reasons.append("Transaction is declined")
        elif status == "pending":
            reasons.append("Transaction is pending")
        elif status == "":
            reasons.append("Transaction status is missing")
        elif status != "completed":
            reasons.append("Unrecognized transaction status")

        if transaction["amount"] <= 0:
            reasons.append("Transaction amount is not positive")
        if transaction["customer_id"].strip() == "":
            reasons.append("Customer ID is missing")
        if transaction["country"].strip() == "":
            reasons.append("Country is missing")
        transaction_id = transaction["transaction_id"].strip()
        if transaction_id == "":
            reasons.append("Transaction ID is missing")
        elif transaction_id in seen_list:
            reasons.append("Duplicate transaction ID")
        else:
            seen_list.append(transaction_id)

        if len(reasons) > 0:
            flagged_transaction = transaction.copy()
            flagged_transaction["reasons"] = reasons
            review_list.append(flagged_transaction)
    return review_list


def generate_summary_report(transactions):
    """Calculate total number of transactions, total amount, average amount,
    number of valid and invalid transactions, and number of duplicate transactions."""
    total_transactions = len(transactions)
    total_amount = sum(transaction["amount"] for transaction in transactions)
    average_amount = total_amount / total_transactions if total_transactions > 0 else 0

    valid_transactions = validate_transactions(transactions)
    valid_count = len(valid_transactions)
    invalid_count = len(transactions) - valid_count
    duplicate_count = len(find_duplicate_transactions(transactions))
    completed_count = len(filter_completed_transactions(valid_transactions))
    declined_count = valid_count - completed_count
    review_count = len(analyze_transactions(transactions))
    review_percentage = (
        (review_count / total_transactions) * 100 if total_transactions > 0 else 0
    )

    summary_report = {
        "total_transactions": total_transactions,
        "total_amount": total_amount,
        "average_amount": average_amount,
        "valid_count": valid_count,
        "invalid_count": invalid_count,
        "duplicate_count": duplicate_count,
        "completed_count": completed_count,
        "declined_count": declined_count,
        "review_count": review_count,
        "review_percentage": review_percentage,
    }
    return summary_report


def export_review_transactions_to_csv(transactions, filename):
    """Export transactions requiring review to a CSV file."""
    fieldnames = [
        "transaction_id",
        "customer_id",
        "amount",
        "status",
        "country",
        "reasons",
    ]
    try:
        with open(filename, "w", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for transaction in transactions:
                copied_transaction = transaction.copy()
                copied_transaction["reasons"] = "; ".join(copied_transaction["reasons"])
                copied_transaction["amount"] = f"{copied_transaction['amount']:.2f}"
                writer.writerow(copied_transaction)
    except PermissionError:
        print(f"Error: Permission denied when trying to write to {filename}.")
        return
    except OSError as e:
        print(f"Error: An OS error occurred while writing to {filename}: {e}")
        return
    else:
        print("Review report exported successfully!")
        print(f"Filename: {filename}")
        print(f"Total records exported: {len(transactions)}")


def display_menu():
    """Display the main menu options."""
    print("=" * 30)
    print("E-COMMERCE FRAUD ANALYZER")
    print("=" * 30)
    print("1. View Transactions Summary")
    print("2. View Flagged Transactions")
    print("3. Search for a Transaction")
    print("4. View Duplicate Transactions")
    print("5. Export Review Report")
    print("6. Exit")
    print("=" * 30)


def display_summary_report(summary_report):
    """Display the summary report of transactions."""
    print("-" * 30)
    print("TRANSACTION SUMMARY REPORT")
    print("-" * 30)
    print(f"Total Transactions: {summary_report['total_transactions']}")
    print(f"Total Amount: ${summary_report['total_amount']:.2f}")
    print(f"Average Amount: ${summary_report['average_amount']:.2f}")
    print(f"Valid Records: {summary_report['valid_count']}")
    print(f"Invalid Records: {summary_report['invalid_count']}")
    print(f"Duplicate Records: {summary_report['duplicate_count']}")
    print(f"Completed Records: {summary_report['completed_count']}")
    print(f"Declined Records: {summary_report['declined_count']}")
    print(f"Records Flagged for Review: {summary_report['review_count']}")
    print(
        f"Percentage of Records Flagged for Review: {summary_report['review_percentage']:.2f}%"
    )


def display_review_transactions(review_transactions):
    """Display transactions that require review."""
    if len(review_transactions) == 0:
        print("No transactions require review.")
    else:
        print()
        print("-" * 30)
        print("TRANSACTIONS REQUIRING REVIEW")
        print("-" * 30)

        for transaction in review_transactions:
            display_transaction_details(transaction)


def display_transaction_details(transaction):
    """Display the details of a single transaction."""
    print(f"Transaction ID: {transaction['transaction_id'].strip()}")
    print(f"Customer ID: {transaction['customer_id'].strip()}")
    print(f"Transaction Amount: ${transaction['amount']:.2f}")
    print(f"Country: {transaction['country'].strip()}")
    print(f"Transaction Status: {transaction['status'].strip()}")
    if "reasons" in transaction:
        print("Review Reasons:")
        for reason in transaction["reasons"]:
            print(f"- {reason}")
    print()


def display_search_results(search_results, transaction_id):
    """Display the search results for transactions."""
    if search_results:
        print("=" * 30)
        print("TRANSACTION SEARCH RESULTS")
        print("=" * 30)
        print(f"Records found: {len(search_results)}")
        print()
        for transaction in search_results:
            display_transaction_details(transaction)
    else:
        print(f"No transactions found with Transaction ID: {transaction_id}")


def display_duplicate_transactions(duplicate_transactions):
    """Display the duplicate transactions."""
    if len(duplicate_transactions) == 0:
        print("No duplicate transactions found.")
    else:
        print("=" * 30)
        print("DUPLICATE TRANSACTIONS FOUND")
        print("=" * 30)
        print(f"Records found: {len(duplicate_transactions)}")
        print()
        for transaction in duplicate_transactions:
            display_transaction_details(transaction)

        print(f"Total Duplicate Records: {len(duplicate_transactions)}")


def search_transaction(transactions, transaction_id):
    """Search for transactions matching the given transaction ID."""
    matching_transactions = []
    transaction_id = transaction_id.upper().strip()
    for transaction in transactions:
        if transaction["transaction_id"].upper().strip() == transaction_id:
            matching_transactions.append(transaction)
    return matching_transactions


def main():
    """Main function to execute the transaction processing and reporting."""
    transactions_list = loading_transactions("transactions.csv")
    if transactions_list is None:
        print("Unable to load transactions. Program terminated.")
        return
    review_transactions = analyze_transactions(transactions_list)
    summary_report = generate_summary_report(transactions_list)

    while True:
        display_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            display_summary_report(summary_report)

        elif choice == "2":
            display_review_transactions(review_transactions)

        elif choice == "3":
            user_transaction_id = input(
                "Enter the Transaction ID to search for: "
            ).strip()
            if user_transaction_id == "":
                print("Please enter a valid Transaction ID.")
                continue
            search_results = search_transaction(transactions_list, user_transaction_id)
            display_search_results(search_results, user_transaction_id)

        elif choice == "4":
            duplicate_transactions = find_duplicate_transactions(transactions_list)
            display_duplicate_transactions(duplicate_transactions)

        elif choice == "5":
            # Call the CSV export function here
            export_review_transactions_to_csv(review_transactions, "review_report.csv")

        elif choice == "6":
            print("Thank you for using the E-Commerce Fraud Analyzer. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()
