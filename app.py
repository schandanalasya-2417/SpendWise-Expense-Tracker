import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "spendwise.db"

st.set_page_config(page_title="SpendWise", page_icon="💰", layout="wide")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            txn_date TEXT NOT NULL,
            txn_type TEXT NOT NULL CHECK(txn_type IN ('Income', 'Expense')),
            category TEXT NOT NULL,
            description TEXT,
            amount REAL NOT NULL CHECK(amount > 0)
        )
    """)
    return conn


def add_transaction(txn_date, txn_type, category, description, amount):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO transactions
               (txn_date, txn_type, category, description, amount)
               VALUES (?, ?, ?, ?, ?)""",
            (txn_date.isoformat(), txn_type, category, description, float(amount)),
        )


def load_transactions():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT id, txn_date AS Date, txn_type AS Type, category AS Category, "
            "description AS Description, amount AS Amount "
            "FROM transactions ORDER BY txn_date DESC, id DESC",
            conn,
        )


def delete_all_transactions():
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions")


st.title("💰 SpendWise")
st.write("Smart Expense Tracker & Budget Planner")
st.caption("Track income, manage expenses, and monitor your monthly budget.")

with st.sidebar:
    st.header("Monthly budget")
    budget = st.number_input("Set your budget (₹)", min_value=0.0, value=10000.0, step=500.0)
    st.caption("Your transactions are saved locally in a SQLite database.")

st.subheader("Add a transaction")
with st.form("add_transaction", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        txn_type = st.selectbox("Transaction type", ["Expense", "Income"])
        amount = st.number_input("Amount (₹)", min_value=1.0, value=100.0, step=50.0)
    with c2:
        categories = (
            ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Other"]
            if txn_type == "Expense"
            else ["Salary", "Allowance", "Gift", "Other income"]
        )
        category = st.selectbox("Category", categories)
        txn_date = st.date_input("Date", value=date.today())
    with c3:
        description = st.text_input("Description", placeholder="e.g. Lunch or monthly salary")
    save = st.form_submit_button("Save transaction", type="primary")
    if save:
        add_transaction(txn_date, txn_type, category, description.strip(), amount)
        st.success("Transaction saved successfully.")
        st.rerun()

df = load_transactions()
if df.empty:
    income = expenses = 0.0
else:
    income = float(df.loc[df["Type"] == "Income", "Amount"].sum())
    expenses = float(df.loc[df["Type"] == "Expense", "Amount"].sum())

balance = income - expenses
remaining = budget - expenses

st.subheader("Financial overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total income", f"₹{income:,.2f}")
m2.metric("Total expenses", f"₹{expenses:,.2f}")
m3.metric("Balance", f"₹{balance:,.2f}")
m4.metric("Budget remaining", f"₹{remaining:,.2f}")

if budget > 0:
    used = expenses / budget
    st.write("Monthly budget usage")
    st.progress(min(used, 1.0))
    st.caption(f"{used * 100:.1f}% of the entered budget used.")
    if used > 1:
        st.warning("Expenses are above the budget.")

st.subheader("Transaction history")
if df.empty:
    st.info("No transactions yet. Add your first transaction above.")
else:
    display_df = df.drop(columns=["id"]).copy()
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    csv_bytes = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download transactions (CSV)",
        data=csv_bytes,
        file_name="spendwise_transactions.csv",
        mime="text/csv",
    )

    expenses_df = df[df["Type"] == "Expense"]
    if not expenses_df.empty:
        st.subheader("Expense insights")
        category_totals = expenses_df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
        st.bar_chart(category_totals)
    else:
        st.info("Add an expense to see category-wise spending insights.")

    with st.expander("Danger zone"):
        st.warning("This permanently deletes all transactions stored in this local project database.")
        confirm = st.checkbox("I understand; delete all transactions")
        if st.button("Delete all transactions", disabled=not confirm):
            delete_all_transactions()
            st.success("All transactions deleted.")
            st.rerun()

st.divider()
st.caption("SpendWise is an educational project, not a banking or financial-advice service.")
