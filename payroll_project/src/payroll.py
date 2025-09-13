# src/payroll.py
from db import get_conn
import uuid
import datetime

# Simple tax function (you can replace with country-specific rules)
def calculate_tax(gross):
    if gross <= 10000:
        return gross * 0.05
    elif gross <= 30000:
        return 500 + (gross - 10000) * 0.10
    else:
        return 2500 + (gross - 30000) * 0.15

def create_payrun(employee_id, period_start, period_end, hours_worked=None, allowances=0.0, other_deductions=0.0):
    conn = get_conn()
    cur = conn.cursor()

    emp = cur.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,)).fetchone()
    if not emp:
        raise ValueError("Employee not found")

    pay_type = emp["pay_type"]
    if pay_type == "monthly":
        base = emp["monthly_salary"] or 0.0
    elif pay_type == "hourly":
        if hours_worked is None:
            raise ValueError("hours_worked required for hourly employees")
        base = (emp["hourly_rate"] or 0.0) * float(hours_worked)
    else:
        base = 0.0

    gross = float(base) + float(allowances)
    tax = calculate_tax(gross)
    total_deductions = tax + float(other_deductions)
    net_pay = gross - total_deductions

    payrun_id = f"PR{datetime.date.today().strftime('%Y%m')}-{employee_id}-{uuid.uuid4().hex[:6]}"

    # Save to DB
    cur.execute("""
      INSERT INTO payruns (payrun_id, employee_id, period_start, period_end, gross_pay, total_deductions, net_pay)
      VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (payrun_id, employee_id, period_start, period_end, gross, total_deductions, net_pay))

    # Save deductions
    cur.execute("INSERT INTO deductions (payrun_id, type, amount, description) VALUES (?, ?, ?, ?)",
                (payrun_id, "tax", tax, "Income Tax"))
    if other_deductions:
        cur.execute("INSERT INTO deductions (payrun_id, type, amount, description) VALUES (?, ?, ?, ?)",
                    (payrun_id, "other", other_deductions, "Other Deductions"))

    conn.commit()
    conn.close()

    return {
        "payrun_id": payrun_id,
        "employee_id": employee_id,
        "gross": gross,
        "tax": tax,
        "other_deductions": other_deductions,
        "net": net_pay
    }

def list_payruns():
    conn = get_conn()
    cur = conn.cursor()
    rows = cur.execute("SELECT * FROM payruns ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
