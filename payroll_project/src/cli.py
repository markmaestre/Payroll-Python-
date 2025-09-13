# src/cli.py
from db import init_db, get_conn
from payroll import create_payrun, list_payruns
import csv, os

def add_employee(employee_id, first_name, last_name, pay_type, monthly_salary=None, hourly_rate=None, email=None, bank_account=None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO employees(employee_id, first_name, last_name, email, bank_account, pay_type, monthly_salary, hourly_rate)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (employee_id, first_name, last_name, email, bank_account, pay_type, monthly_salary, hourly_rate))
    conn.commit()
    conn.close()

def export_payruns_csv(filepath="data/payruns_export.csv"):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    rows = list_payruns()
    if not rows:
        print("No payruns to export.")
        return
    keys = rows[0].keys()
    with open(filepath, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)
    print("Exported to", filepath)

def main_demo():
    init_db()

    # Add demo employees
    add_employee("E001", "Juan", "Dela Cruz", "monthly", monthly_salary=30000, email="juan@example.com", bank_account="123-456-789")
    add_employee("E002", "Maria", "Santos", "hourly", hourly_rate=150, email="maria@example.com", bank_account="987-654-321")

    # Create payroll runs
    pr1 = create_payrun("E001", "2025-09-01", "2025-09-30", allowances=2000.0, other_deductions=500.0)
    pr2 = create_payrun("E002", "2025-09-01", "2025-09-30", hours_worked=160, allowances=0, other_deductions=0)

    print("Created payruns:")
    print(pr1)
    print(pr2)

    # Export to CSV
    export_payruns_csv()

if __name__ == "__main__":
    main_demo()
