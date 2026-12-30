
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "processed" / "etl_output.db"
RAW = ROOT / "data" / "raw"

conn = sqlite3.connect(DB)

print("\nDATABASE INTEGRITY")
print("SQLite:", conn.execute("PRAGMA integrity_check").fetchone()[0])
print("Foreign key errors:", len(
    conn.execute("PRAGMA foreign_key_check").fetchall()
))

print("\nSTAR SCHEMA ROW COUNTS")

tables = [
    "dim_fund",
    "dim_date",
    "fact_nav",
    "fact_transactions",
    "fact_performance",
    "fact_aum"
]

for table in tables:
    count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]
    print(f"{table}: {count:,}")

print("\nLIVE NAV INTEGRATION")

for path in sorted(RAW.glob("*_live_nav.csv")):
    df = pd.read_csv(path)

    df["scheme_code"] = pd.to_numeric(
        df["scheme_code"], errors="coerce"
    )

    df["parsed_date"] = pd.to_datetime(
        df["date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    codes = df["scheme_code"].dropna().unique()

    if len(codes) != 1:
        print(path.name, "ERROR: Unexpected scheme codes")
        continue

    code = int(codes[0])

    result = conn.execute(
        """
        SELECT COUNT(*), MIN(date_key), MAX(date_key)
        FROM fact_nav
        WHERE amfi_code = ?
        """,
        (code,)
    ).fetchone()

    fund = conn.execute(
        "SELECT scheme_name FROM dim_fund WHERE amfi_code = ?",
        (code,)
    ).fetchone()

    print(f"\n{path.name}")
    print("Scheme code:", code)
    print("Fund in dimension:", fund[0] if fund else "NOT FOUND")
    print("Source rows:", len(df))
    print("Invalid source dates:", df["parsed_date"].isna().sum())
    print("Database NAV rows:", result[0])
    print("Database date range:", result[1], "to", result[2])

print("\nNAV QUALITY CHECK")

print(
    "Invalid NAV values:",
    conn.execute(
        "SELECT COUNT(*) FROM fact_nav WHERE nav <= 0 OR nav IS NULL"
    ).fetchone()[0]
)

conn.close()
print("\nVALIDATION FINISHED")
