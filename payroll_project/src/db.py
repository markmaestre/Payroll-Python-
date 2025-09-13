# src/db.py
import sqlite3
from pathlib import Path

# Path to payroll.db in the project root
DB_PATH = Path(__file__).resolve().parents[1] / "payroll.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    # Employees table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        employee_id TEXT PRIMARY KEY,
        first_name TEXT,
        last_name TEXT,
        email TEXT,
        bank_account TEXT,
        pay_type TEXT, -- 'monthly' or 'hourly'
        monthly_salary REAL,
        hourly_rate REAL,
        active INTEGER DEFAULT 1
    )
    """)

    # Payruns table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS payruns (
        payrun_id TEXT PRIMARY KEY,
        employee_id TEXT,
        period_start TEXT,
        period_end TEXT,
        gross_pay REAL,
        total_deductions REAL,
        net_pay REAL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(employee_id) REFERENCES employees(employee_id)
    )
    """)

    # Deductions table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS deductions (
        deduction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        payrun_id TEXT,
        type TEXT,
        amount REAL,
        description TEXT,
        FOREIGN KEY(payrun_id) REFERENCES payruns(payrun_id)
    )
    """)

    conn.commit()
    conn.close()
