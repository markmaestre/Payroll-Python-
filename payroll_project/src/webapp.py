import sqlite3
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
import os

app = Flask(__name__)

DB_NAME = "payroll.db"

# ------------------- DB SETUP -------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Employees table
    c.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT,
            bank_account TEXT,
            pay_type TEXT NOT NULL,  -- monthly or hourly
            monthly_salary REAL,
            hourly_rate REAL
        )
    """)

    # Payruns table - drop and recreate to ensure correct schema
    c.execute("DROP TABLE IF EXISTS payruns")
    c.execute("""
        CREATE TABLE payruns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT,
            gross_pay REAL,
            pay_date TEXT,
            FOREIGN KEY(employee_id) REFERENCES employees(employee_id)
        )
    """)

    conn.commit()
    conn.close()


def get_conn():
    return sqlite3.connect(DB_NAME)


# ------------------- ROUTES -------------------
@app.route("/")
def home():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM employees")
    employees = c.fetchall()
    conn.close()
    return render_template("index.html", employees=employees)


@app.route("/add_employee", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        employee_id = request.form.get("employee_id")
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        pay_type = request.form.get("pay_type")
        monthly_salary = request.form.get("monthly_salary") or None
        hourly_rate = request.form.get("hourly_rate") or None
        email = request.form.get("email")
        bank_account = request.form.get("bank_account")

        conn = get_conn()
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO employees
            (employee_id, first_name, last_name, email, bank_account, pay_type, monthly_salary, hourly_rate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (employee_id, first_name, last_name, email, bank_account, pay_type, monthly_salary, hourly_rate))
        conn.commit()
        conn.close()

        return redirect(url_for("home"))
    return render_template("add_employee.html")


@app.route("/generate_payrun/<employee_id>")
def generate_payrun(employee_id):
    conn = get_conn()
    c = conn.cursor()

    # Get employee details
    c.execute("SELECT monthly_salary, hourly_rate, pay_type FROM employees WHERE employee_id=?", (employee_id,))
    emp = c.fetchone()

    if not emp:
        conn.close()
        return "Employee not found!"

    monthly_salary, hourly_rate, pay_type = emp

    # Simple gross pay calculation
    if pay_type == "monthly" and monthly_salary:
        gross_pay = monthly_salary
    elif pay_type == "hourly" and hourly_rate:
        gross_pay = hourly_rate * 160  # assume 160 hrs/month
    else:
        gross_pay = 0

    # Insert into payruns with current date
    current_date = datetime.now().strftime("%Y-%m-%d")
    c.execute("INSERT INTO payruns (employee_id, gross_pay, pay_date) VALUES (?, ?, ?)",
              (employee_id, gross_pay, current_date))
    conn.commit()
    conn.close()

    return redirect(url_for("payruns"))


@app.route("/payruns")
def payruns():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT p.id, e.employee_id, e.first_name, e.last_name, p.gross_pay, p.pay_date 
        FROM payruns p 
        JOIN employees e ON p.employee_id = e.employee_id 
        ORDER BY p.pay_date DESC
    """)
    payruns = c.fetchall()
    conn.close()
    return render_template("payruns.html", payruns=payruns)


@app.route("/delete_employee/<employee_id>")
def delete_employee(employee_id):
    conn = get_conn()
    c = conn.cursor()
    
    # First delete related payruns to maintain referential integrity
    c.execute("DELETE FROM payruns WHERE employee_id=?", (employee_id,))
    
    # Then delete the employee
    c.execute("DELETE FROM employees WHERE employee_id=?", (employee_id,))
    
    conn.commit()
    conn.close()
    return redirect(url_for("home"))


# ------------------- MAIN -------------------
if __name__ == "__main__":
    # Delete old database file to ensure clean start
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print("Old database deleted. Creating new database with correct schema...")
    
    init_db()
    app.run(debug=True)