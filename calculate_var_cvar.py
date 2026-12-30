
import pandas as pd
from pathlib import Path

# File paths
DATA_DIR = Path("Day_3_Submission/data")
OUTPUT_DIR = Path("Day_4_Submission")

OUTPUT_DIR.mkdir(exist_ok=True)

# Load datasets
nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
funds = pd.read_csv(DATA_DIR / "01_fund_master.csv")

# Clean and prepare NAV data
nav["date"] = pd.to_datetime(nav["date"])
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav[nav["nav"] > 0]

nav = nav.sort_values(["amfi_code", "date"])

# Calculate daily returns separately for each scheme
nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"]
    .pct_change(fill_method=None)
)

nav = nav.dropna(subset=["daily_return"])

# Calculate VaR and CVaR for each scheme
results = []

for amfi_code, group in nav.groupby("amfi_code"):

    returns = group["daily_return"].dropna()

    if len(returns) == 0:
        continue

    # Historical 95% VaR = 5th percentile
    var_95 = returns.quantile(0.05)

    # CVaR = mean returns at or below VaR
    tail_returns = returns[returns <= var_95]
    cvar_95 = tail_returns.mean()

    results.append({
        "amfi_code": amfi_code,
        "observations": len(returns),
        "VaR_95_pct": var_95 * 100,
        "CVaR_95_pct": cvar_95 * 100,
        "first_date": group["date"].min().date(),
        "last_date": group["date"].max().date()
    })

# Convert results to DataFrame
risk_report = pd.DataFrame(results)

# Attach fund names and categories
fund_details = funds[
    ["amfi_code", "scheme_name", "category", "sub_category",
     "plan", "risk_category"]
].drop_duplicates(subset=["amfi_code"])

risk_report = fund_details.merge(
    risk_report,
    on="amfi_code",
    how="left"
)

# Sort by highest downside risk (most negative CVaR)
risk_report = risk_report.sort_values(
    "CVaR_95_pct",
    ascending=True,
    na_position="last"
)

# Save report
output_file = OUTPUT_DIR / "var_cvar_report.csv"
risk_report.to_csv(output_file, index=False)

# Display results
print("\n" + "=" * 60)
print("HISTORICAL VaR AND CVaR ANALYSIS")
print("=" * 60)

print("Total schemes:", len(risk_report))
print("Schemes with valid risk calculations:",
      risk_report["CVaR_95_pct"].notna().sum())

print("\nHighest downside risk (CVaR):")
print(
    risk_report[
        ["scheme_name", "VaR_95_pct", "CVaR_95_pct"]
    ].head(10).to_string(index=False)
)

print("\nReport saved successfully:")
print(output_file.resolve())
