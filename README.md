# SpendWise – Smart Expense Tracker & Budget Planner

A Python + Streamlit application for recording income and expenses, setting a budget, viewing category-wise expense insights, and exporting transaction history.

## Features
- Record income and expenses with date, category, amount, and description.
- Store transactions persistently in a local SQLite database (`spendwise.db`).
- View total income, expenses, balance, and budget remaining.
- View category-wise expense chart.
- Export transaction history to CSV.
- Delete saved transactions with an explicit confirmation.

## Requirements
- Python 3.9+
- pip

## Run on your computer
1. Extract this project folder.
2. Open a terminal in the extracted folder.
3. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

5. Streamlit will show a local URL (usually `http://localhost:8501`). Open it in your browser.

## Data storage
Transactions are saved in `spendwise.db` in the project folder. Keep this file if you want to retain your local transaction data. Do not upload a database containing private financial information to a public repository.

## GitHub upload
Upload `app.py`, `README.md`, `requirements.txt`, and `.gitignore`. Do not upload `spendwise.db` if it contains personal data.

## Project status
This is a runnable educational starter project. Run it locally and test adding, viewing, exporting, and deleting sample transactions before describing it as completed on a resume.
