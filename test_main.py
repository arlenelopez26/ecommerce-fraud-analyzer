import os
import tempfile
import unittest
import csv


from main import (
    analyze_transactions,
    export_review_transactions_to_csv,
    filter_completed_transactions,
    find_duplicate_transactions,
    generate_summary_report,
    loading_transactions,
    search_transaction,
    validate_transactions,
)


class TestFraudAnalyzer(unittest.TestCase):
    """Test the functionality of the E-commerce Fraud Analyzer."""

    def setUp(self):
        """Create reusable transaction data before each test."""
        self.transactions = [
            {
                "transaction_id": "T6001",
                "customer_id": "C001",
                "amount": 100.00,
                "country": "US",
                "status": "Completed",
            },
            {
                "transaction_id": "T6002",
                "customer_id": "C002",
                "amount": 250.00,
                "country": "CA",
                "status": "Completed",
            },
            {
                "transaction_id": "T6001",
                "customer_id": "C001",
                "amount": 100.00,
                "country": "US",
                "status": "Completed",
            },
            {
                "transaction_id": "T6003",
                "customer_id": "C003",
                "amount": 0.00,
                "country": "US",
                "status": "Declined",
            },
            {
                "transaction_id": "T6004",
                "customer_id": "C004",
                "amount": -50.00,
                "country": "US",
                "status": "Completed",
            },
            {
                "transaction_id": "T6005",
                "customer_id": "",
                "amount": 75.00,
                "country": "US",
                "status": "Completed",
            },
        ]

    def test_validate_transactions(self):
        """Verify that only valid transactions are returned."""
        result = validate_transactions(self.transactions)
        self.assertEqual(len(result), 4)

    def test_find_duplicate_transactions(self):
        """Verify that duplicate transactions are correctly identified."""
        duplicated = find_duplicate_transactions(self.transactions)
        self.assertEqual(len(duplicated), 1)
        self.assertEqual(duplicated[0]["transaction_id"], "T6001")

    def test_analyze_declined_reason(self):
        """Verify that the declined transactions contain the correct reason for review."""
        transaction = self.transactions[3]
        result = analyze_transactions([transaction])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["transaction_id"], "T6003")
        self.assertIn("Transaction is declined", result[0]["reasons"])

    def test_generate_summary_report(self):
        """Verify that the summary report contains accurate statistics."""
        summary = generate_summary_report(self.transactions)
        self.assertEqual(summary["total_transactions"], 6)
        self.assertAlmostEqual(summary["total_amount"], 475.00, places=2)
        self.assertAlmostEqual(summary["average_amount"], 79.17, places=2)
        self.assertEqual(summary["valid_count"], 4)
        self.assertEqual(summary["invalid_count"], 2)
        self.assertEqual(summary["duplicate_count"], 1)
        self.assertEqual(summary["completed_count"], 3)
        self.assertEqual(summary["declined_count"], 1)
        self.assertEqual(summary["review_count"], 4)
        self.assertAlmostEqual(summary["review_percentage"], 66.67, places=2)

    def test_generate_empty_summary(self):
        """Verify that an empty data set produces a zero-value summary."""
        summary = generate_summary_report([])
        self.assertEqual(summary["total_transactions"], 0)
        self.assertAlmostEqual(summary["total_amount"], 0.00, places=2)
        self.assertAlmostEqual(summary["average_amount"], 0.00, places=2)
        self.assertEqual(summary["valid_count"], 0)
        self.assertEqual(summary["invalid_count"], 0)
        self.assertEqual(summary["duplicate_count"], 0)
        self.assertEqual(summary["completed_count"], 0)
        self.assertEqual(summary["declined_count"], 0)
        self.assertEqual(summary["review_count"], 0)
        self.assertAlmostEqual(summary["review_percentage"], 0.00, places=2)

    def test_search_single_transaction(self):
        """Verify that searching for an existing ID returns the correct record."""
        results = search_transaction(self.transactions, "T6002")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["transaction_id"], "T6002")
        self.assertAlmostEqual(results[0]["amount"], 250.00, places=2)

    def test_search_duplicate_transactions(self):
        """Verify that searching for a duplicate ID returns all matching records."""
        results = search_transaction(self.transactions, "T6001")
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["transaction_id"], "T6001")
        self.assertEqual(results[1]["transaction_id"], "T6001")

    def test_load_valid_csv(self):
        """Verify that transaction records are correctly loaded."""
        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_transactions.csv")
            with open(filename, "w", newline="") as file:
                file.write(
                    "transaction_id,customer_id,amount,country,status\n"
                    "T7001,C001,100.00,US,Completed\n"
                    "T7002,C002,250.00,CA,Completed\n"
                )

            result = loading_transactions(filename)

            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]["transaction_id"], "T7001")
            self.assertAlmostEqual(result[0]["amount"], 100.00, places=2)
            self.assertIsInstance(result[0]["amount"], float)

    def test_load_missing_file(self):
        """Verify that a missing CSV file is handled correctly."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "missing.csv")

            result = loading_transactions(filename)

            self.assertIsNone(result)

    def test_load_empty_file(self):
        """Verify that an empty CSV file is handled correctly."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "empty.csv")

            with open(filename, "w"):
                pass

            result = loading_transactions(filename)

            self.assertIsNone(result)

    def test_load_header_only(self):
        """Verify that a header-only CSV file returns an empty list."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "header_only.csv")

            with open(filename, "w") as file:
                file.write("transaction_id,customer_id,amount,country,status\n")

            result = loading_transactions(filename)

            self.assertEqual(result, [])

    def test_load_missing_column(self):
        """Verify that a CSV file with a missing column is handled correctly."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "missing_column.csv")

            with open(filename, "w") as file:
                file.write(
                    "transaction_id,customer_id,country,status\n"
                    "T7001,C001,US,Completed\n"
                    "T7002,C002,CA,Completed\n"
                )

            result = loading_transactions(filename)

            self.assertIsNone(result)

    def test_load_invalid_amount(self):
        """Verify that records with invalid amounts are skipped."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "invalid_amount.csv")

            with open(filename, "w") as file:
                file.write(
                    "transaction_id,customer_id,amount,country,status\n"
                    "T7001,C001,100.00,US,Completed\n"
                    "T7002,C002,abc,CA,Completed\n"
                    "T7003,C003,250.00,US,Completed\n"
                    "T7004,C004,,US,Completed\n"
                )

            result = loading_transactions(filename)

            self.assertEqual(len(result), 2)

            self.assertEqual(result[0]["transaction_id"], "T7001")
            self.assertEqual(result[1]["transaction_id"], "T7003")

    def test_load_incomplete_row(self):
        """Verify that incomplete transaction records are skipped."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "incomplete_row.csv")

            # Create a CSV file containing complete and incomplete rows
            with open(filename, "w") as file:
                file.write(
                    "transaction_id,customer_id,amount,country,status\n"
                    "T7001,C001,100.00,US,Completed\n"
                    "T7002,C002\n"
                    "T7003,C003,250.00,CA,Completed\n"
                    "T7004,C004,75.00,US\n"
                )

            # Call loading_transactions()
            result = loading_transactions(filename)

            # Verify that exactly two records were loaded
            self.assertEqual(len(result), 2)

            # Verify that the first transaction ID is T7001
            self.assertEqual(result[0]["transaction_id"], "T7001")

            # Verify that the second transaction ID is T7003
            self.assertEqual(result[1]["transaction_id"], "T7003")

    def test_load_amount_conversion(self):
        """Verify that transaction amounts are correctly converted to floats."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "amount_conversion.csv")

            with open(filename, "w") as file:
                file.write(
                    "transaction_id,customer_id,amount,country,status\n"
                    "T7001,C001,100,US,Completed\n"
                    "T7002,C002,250.75,CA,Completed\n"
                    "T7003,C003,0.00,US,Declined\n"
                    "T7004,C004,-50.25,UK,Completed\n"
                )

            result = loading_transactions(filename)

            self.assertEqual(len(result), 4)

            for transaction in result:
                self.assertIsInstance(transaction["amount"], float)

            self.assertAlmostEqual(result[0]["amount"], 100.00, places=2)
            self.assertAlmostEqual(result[1]["amount"], 250.75, places=2)
            self.assertAlmostEqual(result[2]["amount"], 0.00, places=2)
            self.assertAlmostEqual(result[3]["amount"], -50.25, places=2)

    def test_export_creates_file(self):
        """Verify that exporting transactions creates a CSV file."""

        review_transactions = analyze_transactions(self.transactions)

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_review_report.csv")

            export_review_transactions_to_csv(review_transactions, filename)

            self.assertTrue(os.path.exists(filename))

    def test_export_record_count(self):
        """Verify that all flagged transaction records are exported."""

        review_transactions = analyze_transactions(self.transactions)

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_review_report.csv")

            export_review_transactions_to_csv(review_transactions, filename)

            with open(filename, "r") as file:
                reader = csv.DictReader(file)
                exported_records = list(reader)

            self.assertEqual(len(exported_records), 4)

    def test_export_headers(self):
        """Verify that the exported CSV contains the correct column headers."""

        # Generate the flagged transactions
        review_transactions = analyze_transactions(self.transactions)

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_review_report.csv")

            export_review_transactions_to_csv(review_transactions, filename)

            with open(filename, "r") as file:
                reader = csv.DictReader(file)
                headers = reader.fieldnames

            expected_headers = [
                "transaction_id",
                "customer_id",
                "amount",
                "status",
                "country",
                "reasons",
            ]

            self.assertEqual(headers, expected_headers)

    def test_export_amount_format(self):
        """Verify that exported amounts contain two decimal places."""

        # Generate the flagged transactions
        review_transactions = analyze_transactions(self.transactions)

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_review_report.csv")

            # Export the flagged transactions
            export_review_transactions_to_csv(review_transactions, filename)

            # Open and read the exported CSV file
            with open(filename, "r") as file:
                reader = csv.DictReader(file)
                exported_records = list(reader)

            self.assertEqual(len(exported_records), 4)

            self.assertEqual(exported_records[0]["amount"], "100.00")

            self.assertEqual(exported_records[1]["amount"], "0.00")

            self.assertEqual(exported_records[2]["amount"], "-50.00")

            self.assertEqual(exported_records[3]["amount"], "75.00")

    def test_export_review_reasons(self):
        """Verify that review reasons are correctly formatted and exported."""

        review_transactions = analyze_transactions(self.transactions)

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_review_report.csv")

            export_review_transactions_to_csv(review_transactions, filename)

            with open(filename, "r") as file:
                reader = csv.DictReader(file)
                exported_records = list(reader)

            self.assertEqual(len(exported_records), 4)

            self.assertEqual(exported_records[0]["reasons"], "Duplicate transaction ID")

            self.assertEqual(
                exported_records[1]["reasons"],
                "Transaction is declined; Transaction amount is not positive",
            )

            self.assertEqual(
                exported_records[2]["reasons"], "Transaction amount is not positive"
            )

            self.assertEqual(exported_records[3]["reasons"], "Customer ID is missing")

    def test_export_empty_list(self):
        """Verify that exporting an empty list creates a header-only CSV file."""

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_review_report.csv")

            export_review_transactions_to_csv([], filename)

            self.assertTrue(os.path.exists(filename))

            with open(filename, "r") as file:
                reader = csv.DictReader(file)
                headers = reader.fieldnames
                exported_records = list(reader)

            expected_headers = [
                "transaction_id",
                "customer_id",
                "amount",
                "status",
                "country",
                "reasons",
            ]

            self.assertEqual(headers, expected_headers)

            self.assertEqual(exported_records, [])

    def test_export_original_data_unchanged(self):
        """Verify that exporting does not modify the original transaction data."""

        review_transactions = analyze_transactions(self.transactions)

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "test_review_report.csv")

            export_review_transactions_to_csv(review_transactions, filename)

            for transaction in review_transactions:
                self.assertIsInstance(transaction["amount"], float)
                self.assertIsInstance(transaction["reasons"], list)

            self.assertAlmostEqual(review_transactions[0]["amount"], 100.00, places=2)

            self.assertAlmostEqual(review_transactions[1]["amount"], 0.00, places=2)

            self.assertAlmostEqual(review_transactions[2]["amount"], -50.00, places=2)

            self.assertAlmostEqual(review_transactions[3]["amount"], 75.00, places=2)

            self.assertEqual(
                review_transactions[0]["reasons"], ["Duplicate transaction ID"]
            )

            self.assertEqual(
                review_transactions[1]["reasons"],
                ["Transaction is declined", "Transaction amount is not positive"],
            )

            self.assertEqual(
                review_transactions[2]["reasons"],
                ["Transaction amount is not positive"],
            )

            self.assertEqual(
                review_transactions[3]["reasons"], ["Customer ID is missing"]
            )

    def test_export_invalid_path(self):
        """Verify that exporting to an invalid path is handled correctly."""

        # Generate the flagged transactions
        review_transactions = analyze_transactions(self.transactions)

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create an invalid file path
            filename = os.path.join(
                temp_dir, "nonexistent_folder", "test_review_report.csv"
            )

            # Attempt to export the flagged transactions
            export_review_transactions_to_csv(review_transactions, filename)

            # Verify that the CSV file was not created
            self.assertFalse(os.path.exists(filename))


if __name__ == "__main__":
    unittest.main()
