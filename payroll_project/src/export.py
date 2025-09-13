# src/export.py
from db import get_conn
import csv, os

def export_employees_csv(path="data/employees_export.csv"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = get_conn()
    rows = conn.execute("SELECT * FROM employees").fetchall()
    conn.close()
    if not rows:
        print("No employees found.")
        return
    keys = rows[0].keys()
    with open(path, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for r in rows:
            writer.writerow(dict(r))
    print("Exported employees to", path)

if __name__ == "__main__":
    export_employees_csv()
