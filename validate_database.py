
import sqlite3

DB = "Day_2_Submission/bluestock_mf.db"

conn = sqlite3.connect(DB)
cursor = conn.cursor()

print("\n========== PRIMARY KEY CHECK ==========")

tables = [
    "dim_fund",
    "dim_date",
    "fact_nav",
    "fact_transactions",
    "fact_performance",
    "fact_aum"
]

for table in tables:
    cursor.execute(f'PRAGMA table_info("{table}")')
    columns = cursor.fetchall()

    primary_keys = [
        col[1] for col in columns if col[5] > 0
    ]

    print(f"{table}: {primary_keys or 'NO PRIMARY KEY'}")

print("\n========== FOREIGN KEY CHECK ==========")

cursor.execute("PRAGMA foreign_key_check")
fk_errors = cursor.fetchall()

print("Foreign key errors:", len(fk_errors))
for error in fk_errors[:10]:
    print(error)

print("\n========== DUPLICATE CHECKS ==========")

checks = {
    "Duplicate fund codes":
        """SELECT COUNT(*) - COUNT(DISTINCT amfi_code)
           FROM dim_fund""",

    "Duplicate date keys":
        """SELECT COUNT(*) - COUNT(DISTINCT date_key)
           FROM dim_date""",

    "Duplicate NAV fund-date":
        """SELECT COUNT(*) FROM (
           SELECT amfi_code, date_key
           FROM fact_nav
           GROUP BY amfi_code, date_key
           HAVING COUNT(*) > 1)""",

    "Duplicate transaction IDs":
        """SELECT COUNT(*) - COUNT(DISTINCT transaction_id)
           FROM fact_transactions""",

    "Duplicate performance fund codes":
        """SELECT COUNT(*) - COUNT(DISTINCT amfi_code)
           FROM fact_performance""",

    "Duplicate AUM fund-house dates":
        """SELECT COUNT(*) FROM (
           SELECT fund_house, date_key
           FROM fact_aum
           GROUP BY fund_house, date_key
           HAVING COUNT(*) > 1)"""
}

for name, query in checks.items():
    cursor.execute(query)
    print(f"{name}: {cursor.fetchone()[0]}")

print("\n========== FOREIGN KEY ORPHANS ==========")

orphan_checks = {
    "NAV invalid fund":
        """SELECT COUNT(*) FROM fact_nav n
           LEFT JOIN dim_fund f ON n.amfi_code=f.amfi_code
           WHERE f.amfi_code IS NULL""",

    "NAV invalid date":
        """SELECT COUNT(*) FROM fact_nav n
           LEFT JOIN dim_date d ON n.date_key=d.date_key
           WHERE d.date_key IS NULL""",

    "Transactions invalid fund":
        """SELECT COUNT(*) FROM fact_transactions t
           LEFT JOIN dim_fund f ON t.amfi_code=f.amfi_code
           WHERE f.amfi_code IS NULL""",

    "Transactions invalid date":
        """SELECT COUNT(*) FROM fact_transactions t
           LEFT JOIN dim_date d ON t.date_key=d.date_key
           WHERE d.date_key IS NULL"""
}

for name, query in orphan_checks.items():
    cursor.execute(query)
    print(f"{name}: {cursor.fetchone()[0]}")

conn.close()

print("\nDatabase validation finished.")
