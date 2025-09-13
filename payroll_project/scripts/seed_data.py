# scripts/seed_data.py
from db import init_db
from cli import add_employee

def seed():
    init_db()
    add_employee("E003", "Pedro", "Lopez", "monthly", monthly_salary=25000, email="pedro@example.com", bank_account="111-222-333")
    add_employee("E004", "Ana", "Reyes", "hourly", hourly_rate=200, email="ana@example.com", bank_account="444-555-666")
    print("Seeded demo employees.")

if __name__ == "__main__":
    seed()
