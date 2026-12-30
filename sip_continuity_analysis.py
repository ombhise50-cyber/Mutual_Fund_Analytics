
import pandas as pd
from pathlib import Path

# Paths
DATA_DIR = Path("Day_3_Submission/data")
OUTPUT_DIR = Path("Day_4_Submission")
OUTPUT_DIR.mkdir(exist_ok=True)

# Load transactions
df = pd.read_csv(
    DATA_DIR / "08_investor_transactions.csv"
)

# Prepare data
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    errors="coerce"
)

# Keep only valid SIP transactions
sip = df[
    df["transaction_type"].str.upper() == "SIP"
].dropna(
    subset=["investor_id", "transaction_date"]
).copy()

# Count SIP transactions per investor
sip_counts = (
    sip.groupby("investor_id")
    .size()
    .rename("sip_transaction_count")
)

# Select investors with at least 6 SIP transactions
eligible_ids = sip_counts[
    sip_counts >= 6
].index

eligible_sips = sip[
    sip["investor_id"].isin(eligible_ids)
]

# Use unique SIP dates to calculate gaps
sip_dates = (
    eligible_sips[
        ["investor_id", "transaction_date"]
    ]
    .drop_duplicates()
    .sort_values(["investor_id", "transaction_date"])
)

# Calculate gaps between consecutive SIP dates
sip_dates["gap_days"] = (
    sip_dates.groupby("investor_id")["transaction_date"]
    .diff()
    .dt.days
)

# Calculate average gap per investor
investor_gaps = (
    sip_dates.groupby("investor_id")
    .agg(
        avg_gap_days=("gap_days", "mean"),
        first_sip_date=("transaction_date", "min"),
        last_sip_date=("transaction_date", "max"),
        unique_sip_dates=("transaction_date", "nunique")
    )
    .reset_index()
)

# Attach total SIP transaction counts
investor_gaps = investor_gaps.merge(
    sip_counts.reset_index(),
    on="investor_id",
    how="left"
)

# Classify investor continuity
investor_gaps["sip_status"] = investor_gaps[
    "avg_gap_days"
].apply(
    lambda x: "At-Risk" if x > 35 else "Regular"
)

# Sort at-risk investors first
investor_gaps = investor_gaps.sort_values(
    "avg_gap_days",
    ascending=False
)

# Save investor-level report
output_file = OUTPUT_DIR / "sip_continuity_report.csv"

investor_gaps.to_csv(output_file, index=False)

# Summary statistics
total_eligible = len(investor_gaps)

at_risk = (
    investor_gaps["sip_status"] == "At-Risk"
).sum()

regular = (
    investor_gaps["sip_status"] == "Regular"
).sum()

at_risk_rate = (
    at_risk / total_eligible * 100
    if total_eligible > 0 else 0
)

continuity_rate = (
    regular / total_eligible * 100
    if total_eligible > 0 else 0
)

print("\n" + "=" * 60)
print("SIP CONTINUITY ANALYSIS")
print("=" * 60)

print("\nTotal SIP transactions:", len(sip))
print("Unique SIP investors:", sip["investor_id"].nunique())
print("Investors with 6+ SIP transactions:", total_eligible)

print("\nAt-Risk investors:", at_risk)
print("Regular investors:", regular)

print(f"\nAt-Risk rate: {at_risk_rate:.2f}%")
print(f"Regular continuity rate: {continuity_rate:.2f}%")

print("\nTop 10 At-Risk Investors:")

print(
    investor_gaps[
        investor_gaps["sip_status"] == "At-Risk"
    ][
        ["investor_id", "sip_transaction_count", "avg_gap_days"]
    ].head(10).to_string(index=False)
)

print("\nReport saved successfully:")
print(output_file.resolve())
