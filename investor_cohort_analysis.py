
import pandas as pd
from pathlib import Path

# Paths
DATA_DIR = Path("Day_3_Submission/data")
OUTPUT_DIR = Path("Day_4_Submission")
OUTPUT_DIR.mkdir(exist_ok=True)

# Load datasets
transactions = pd.read_csv(
    DATA_DIR / "08_investor_transactions.csv"
)

funds = pd.read_csv(
    DATA_DIR / "01_fund_master.csv"
)

# Prepare transaction data
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"],
    errors="coerce"
)

transactions["amount_inr"] = pd.to_numeric(
    transactions["amount_inr"],
    errors="coerce"
)

transactions = transactions.dropna(
    subset=["investor_id", "transaction_date", "amount_inr"]
)

# Determine each investor's first transaction year
first_transactions = (
    transactions.groupby("investor_id")["transaction_date"]
    .min()
    .reset_index()
)

first_transactions["cohort_year"] = (
    first_transactions["transaction_date"].dt.year
)

# Attach cohort year to every transaction
transactions = transactions.merge(
    first_transactions[["investor_id", "cohort_year"]],
    on="investor_id",
    how="left"
)

# Investment transactions only
investments = transactions[
    transactions["transaction_type"].isin(["SIP", "Lumpsum"])
].copy()

# Calculate cohort-level investor count
cohort_investors = (
    first_transactions.groupby("cohort_year")["investor_id"]
    .nunique()
    .rename("investor_count")
)

# Average SIP transaction amount by cohort
sip_transactions = transactions[
    transactions["transaction_type"] == "SIP"
]

avg_sip = (
    sip_transactions.groupby("cohort_year")["amount_inr"]
    .mean()
    .rename("avg_sip_amount_inr")
)

# Total invested = SIP + Lumpsum
total_invested = (
    investments.groupby("cohort_year")["amount_inr"]
    .sum()
    .rename("total_invested_inr")
)

# Count SIP and Lumpsum transactions
investment_count = (
    investments.groupby("cohort_year")
    .size()
    .rename("investment_transactions")
)

# Find most preferred fund by purchase frequency
fund_details = funds[
    ["amfi_code", "scheme_name"]
].drop_duplicates("amfi_code")

investment_funds = investments.merge(
    fund_details,
    on="amfi_code",
    how="left"
)

fund_counts = (
    investment_funds.groupby(
        ["cohort_year", "amfi_code", "scheme_name"]
    )
    .size()
    .reset_index(name="transaction_count")
)

# Select the most frequently purchased fund per cohort
top_funds = (
    fund_counts.sort_values(
        ["cohort_year", "transaction_count"],
        ascending=[True, False]
    )
    .drop_duplicates("cohort_year")
    .set_index("cohort_year")
)

top_fund_names = top_funds["scheme_name"].rename(
    "top_fund_preference"
)

top_fund_counts = top_funds["transaction_count"].rename(
    "top_fund_transaction_count"
)

# Combine cohort metrics
cohort_report = pd.concat(
    [
        cohort_investors,
        avg_sip,
        total_invested,
        investment_count,
        top_fund_names,
        top_fund_counts
    ],
    axis=1
).reset_index()

# Fill missing numerical values
cohort_report["avg_sip_amount_inr"] = (
    cohort_report["avg_sip_amount_inr"].fillna(0)
)

cohort_report["total_invested_inr"] = (
    cohort_report["total_invested_inr"].fillna(0)
)

cohort_report["investment_transactions"] = (
    cohort_report["investment_transactions"].fillna(0).astype(int)
)

# Save report
output_file = OUTPUT_DIR / "investor_cohort_report.csv"

cohort_report.to_csv(output_file, index=False)

# Display results
print("\n" + "=" * 65)
print("INVESTOR COHORT ANALYSIS")
print("=" * 65)

print("\nCohort Report:")
print(cohort_report.to_string(index=False))

print("\nHighest Investing Cohort:")

highest = cohort_report.loc[
    cohort_report["total_invested_inr"].idxmax()
]

print("Cohort Year:", highest["cohort_year"])
print("Total Invested:", round(highest["total_invested_inr"], 2))

print("\nReport saved successfully:")
print(output_file.resolve())
