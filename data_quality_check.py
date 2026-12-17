
import pandas as pd
from pathlib import Path

# Project paths
PROJECT_FOLDER = Path(__file__).parent
RAW_FOLDER = PROJECT_FOLDER / "data" / "raw"
REPORT_FOLDER = PROJECT_FOLDER / "reports"

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

# Load datasets
funds = pd.read_csv(RAW_FOLDER / "01_fund_master.csv")
nav = pd.read_csv(RAW_FOLDER / "02_nav_history.csv")

print("=" * 60)
print("MUTUAL FUND DATA QUALITY CHECK")
print("=" * 60)

# 1. Understand fund master
print("\n1. UNIQUE FUND HOUSES")
print(funds["fund_house"].dropna().unique())

print("\n2. UNIQUE CATEGORIES")
print(funds["category"].dropna().unique())

print("\n3. UNIQUE SUB-CATEGORIES")
print(funds["sub_category"].dropna().unique())

print("\n4. UNIQUE RISK GRADES")
print(funds["risk_category"].dropna().unique())

# 2. Validate AMFI codes
fund_codes = set(funds["amfi_code"].dropna())
nav_codes = set(nav["amfi_code"].dropna())

missing_codes = sorted(fund_codes - nav_codes)
matched_codes = sorted(fund_codes & nav_codes)

print("\n5. AMFI CODE VALIDATION")
print("Unique codes in fund master:", len(fund_codes))
print("Codes found in NAV history:", len(matched_codes))
print("Codes missing from NAV history:", len(missing_codes))

if missing_codes:
    print("\nMissing AMFI codes:")
    print(missing_codes)
else:
    print("\nAll fund master AMFI codes exist in NAV history!")

# 3. Additional basic quality checks
print("\n6. BASIC DATA QUALITY")
print("Duplicate AMFI codes in fund master:",
      funds["amfi_code"].duplicated().sum())

print("Missing fund master values:", funds.isnull().sum().sum())
print("Missing NAV values:", nav.isnull().sum().sum())

# 4. Save report
report = [
    "MUTUAL FUND DATA QUALITY REPORT",
    "=" * 40,
    f"Fund master records: {len(funds)}",
    f"NAV history records: {len(nav)}",
    f"Unique fund master codes: {len(fund_codes)}",
    f"Matched AMFI codes: {len(matched_codes)}",
    f"Missing AMFI codes: {len(missing_codes)}",
    f"Duplicate fund master codes: {funds['amfi_code'].duplicated().sum()}",
    f"Missing fund master values: {funds.isnull().sum().sum()}",
    f"Missing NAV values: {nav.isnull().sum().sum()}",
    f"Missing code list: {missing_codes}"
]

report_text = "\n".join(report)

report_path = REPORT_FOLDER / "data_quality_report.txt"
report_path.write_text(report_text, encoding="utf-8")

print("\nReport saved to:", report_path)
print("\nDATA QUALITY CHECK COMPLETED!")
