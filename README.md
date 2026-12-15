# E-Commerce Fraud Analyzer

## Project Overview

The E-Commerce Fraud Analyzer is a Python-based application designed to analyze e-commerce transaction records and identify potentially suspicious activity using a set of transaction review rules. The application processes transaction data from CSV files, validates records, identifies duplicate transactions, generates summary statistics, and exports transactions that require further review.

I developed this project to apply the programming concepts I learned while pursuing my bachelor's degree in Computer Science and to gain hands-on experience in data analysis, fraud prevention, software development, and automated testing.

## Features

- Import and process transaction data from CSV files.
- Validate transaction records for missing or invalid information.
- Identify duplicate transaction IDs.
- Flag transactions that require further investigation.
- Provide detailed reasons for flagged transactions.
- Calculate transaction statistics and review percentages.
- Search for transactions using case-insensitive transaction IDs.
- Export flagged transactions to a CSV report.
- Provide an interactive command-line menu.
- Handle missing files, invalid data, incomplete records, and file-related errors.

## Transaction Review Rules

The application flags transactions based on the following conditions:

- Duplicate transaction IDs
- Declined transactions
- Pending transactions
- Missing or unrecognized transaction statuses
- Zero or negative transaction amounts
- Missing transaction IDs
- Missing customer IDs
- Missing country information

A transaction may contain multiple review reasons. Flagged transactions are identified for further investigation rather than automatically classified as fraudulent.

## Technologies Used

- **Python 3** — Application development and transaction analysis
- **CSV** — Transaction data storage and report generation
- **unittest** — Automated unit testing
- **tempfile** — Temporary files and directories for testing
- **Visual Studio Code** — Development environment
- **Git and GitHub** — Version control and project management

## Project Structure

    ecommerce-fraud-analyzer/
    ├── main.py
    ├── test_main.py
    ├── transactions.csv
    ├── testing_exception_handling.csv
    ├── .gitignore
    └── README.md

| File                           | Description                                                                                      |
| ------------------------------ | ------------------------------------------------------------------------------------------------ |
| main.py                        | Main application containing transaction processing, analysis, reporting, and menu functionality. |
| test_main.py                   | Automated unit tests that verify application functionality and error handling.                   |
| transactions.csv               | Fictional sample transaction dataset.                                                            |
| testing_exception_handling.csv | Sample dataset used to test exception handling.                                                  |
| .gitignore                     | Excludes generated reports, cache files, and local development files from version control.       |
| README.md                      | Project documentation and usage instructions.                                                    |

## Getting Started

### Requirements

- Python 3

The application uses Python's standard library and does not require any additional third-party packages.

### Running the Application

1. Download or clone this repository.
2. Open the project folder in a terminal.
3. Run the following command:

   python3 main.py

### Application Menu

    1. View transaction summary
    2. View flagged transactions
    3. Search for a transaction
    4. View duplicate transactions
    5. Export review report
    6. Exit

Select an option by entering its corresponding number.

## Sample Transaction Data

The application processes CSV files containing the following fields:

| Transaction ID | Customer ID |  Amount | Country | Status    |
| -------------- | ----------- | ------: | ------- | --------- |
| T1001          | C001        |   45.99 | US      | Completed |
| T1002          | C002        | 1250.00 | US      | Completed |
| T1005          | C004        |   25.00 | US      | Completed |
| T1005          | C004        |   25.00 | US      | Completed |
| T1007          | C006        |    0.00 | US      | Declined  |

All transaction data used in this project is fictional and intended for educational and testing purposes.

## Report Generation

Users can export flagged transactions by selecting option 5 from the application menu.

The application generates a file named `review_report.csv`, which contains transaction details and the reasons each transaction was flagged for review.

## Automated Unit Testing

The project currently includes 23 automated unit tests using Python's `unittest` framework.

The tests cover:

- Transaction validation
- Duplicate transaction detection
- Transaction analysis
- Summary report calculations
- Transaction searching
- CSV file loading
- CSV report exporting
- Exception handling
- Data integrity

To run the automated test suite, enter:

    python3 -m unittest test_main -v

### Current Test Results

| Metric      | Result |
| ----------- | -----: |
| Total tests |     23 |
| Passed      |     23 |
| Failed      |      0 |
| Pass rate   |   100% |

## Skills Demonstrated

Through the development of this project, I gained practical experience in:

- Python programming
- Data processing and analysis
- Transaction screening
- Data validation
- Exception handling
- Functional decomposition
- Automated unit testing
- Debugging and problem-solving
- Technical documentation
- Version control

## Project Limitations

This application uses predefined rules to identify transactions that may need further investigation. It does not use machine learning, real-time transaction monitoring, or external fraud detection services.

The project is intended as an educational demonstration of transaction analysis and software development rather than a production-ready fraud prevention system.

## Future Improvements

- Reorganize the application into specialized Python modules.
- Expand automated unit test coverage.
- Implement additional transaction risk indicators.
- Integrate Pandas for advanced data analysis.
- Create data visualizations using Matplotlib.
- Develop an interactive dashboard using Streamlit.
- Implement database integration for transaction storage.

## Author

**Arlene Lopez**

Computer Science undergraduate student with interests in software development, cybersecurity, and data analysis.

This project is part of my personal programming portfolio and reflects my ongoing commitment to developing practical technical skills through hands-on projects.
