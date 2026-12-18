
import pandas as pd
import sqlite3
import re
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

database_path = PROCESSED_DIR / "mutual_fund_analytics.db"
report_path = REPORT_DIR / "day2_cleaning_report.txt"

report_lines = []
total_files = 0

print("=" * 55)
print("MUTUAL FUND DATA CLEANING - DAY 2")
print("=" * 55)

# Connect to SQLite database
connection = sqlite3.connect(database_path)

for file_path in sorted(RAW_DIR.glob("*.csv")):
    try:
        df = pd.read_csv(file_path, low_memory=False)

        original_rows = len(df)
        original_columns = len(df.columns)

        # Standardize column names
        df.columns = [
            re.sub(r"[^a-zA-Z0-9]+", "_", str(col).strip()).strip("_").lower()
            for col in df.columns
        ]

        # Remove completely empty rows and columns
        df = df.dropna(how="all")
        df = df.dropna(axis=1, how="all")

        # Remove duplicate records
        duplicates = int(df.duplicated().sum())
        df = df.drop_duplicates()

        # Remove extra spaces from text values
        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = df[col].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )

        # Convert columns containing date in their name
        for col in df.columns:
            if "date" in col:
                df[col] = pd.to_datetime(df[col], errors="coerce")

        # Save cleaned CSV
        output_file = PROCESSED_DIR / file_path.name
        df.to_csv(output_file, index=False)

        # Create SQLite table
        table_name = re.sub(r"[^a-zA-Z0-9_]", "_", file_path.stem).lower()
        df.to_sql(table_name, connection, if_exists="replace", index=False)

        missing_values = int(df.isna().sum().sum())

        report_lines.append(
            f"File: {file_path.name}\n"
            f"Original rows: {original_rows}\n"
            f"Cleaned rows: {len(df)}\n"
            f"Original columns: {original_columns}\n"
            f"Cleaned columns: {len(df.columns)}\n"
            f"Duplicate rows removed: {duplicates}\n"
            f"Missing values remaining: {missing_values}\n"
            f"SQLite table: {table_name}\n"
            f"{'-' * 45}\n"
        )

        total_files += 1
        print(f"Processed: {file_path.name} | Rows: {len(df)}")

    except Exception as error:
        report_lines.append(
            f"ERROR in {file_path.name}: {error}\n"
        )
        print(f"ERROR: {file_path.name}: {error}")

connection.close()

report_lines.insert(
    0,
    f"DAY 2 DATA CLEANING REPORT\n"
    f"Total CSV files processed: {total_files}\n"
    f"Database: {database_path.name}\n"
    f"{'=' * 45}\n\n"
)

report_path.write_text("\n".join(report_lines), encoding="utf-8")

print("\n" + "=" * 55)
print(f"TOTAL FILES PROCESSED: {total_files}")
print(f"CLEANED DATA: {PROCESSED_DIR}")
print(f"SQLITE DATABASE: {database_path}")
print(f"CLEANING REPORT: {report_path}")
print("DAY 2 CLEANING COMPLETED!")
print("=" * 55)
