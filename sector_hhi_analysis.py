
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Day_3_Submission" / "data"
OUTPUT_DIR = BASE_DIR / "Day_4_Submission"

OUTPUT_DIR.mkdir(exist_ok=True)

# Load datasets
holdings = pd.read_csv(DATA_DIR / "09_portfolio_holdings.csv")
funds = pd.read_csv(DATA_DIR / "01_fund_master.csv")

# Clean data
holdings["weight_pct"] = pd.to_numeric(
    holdings["weight_pct"], errors="coerce"
)
holdings["portfolio_date"] = pd.to_datetime(
    holdings["portfolio_date"], errors="coerce"
)

holdings = holdings.dropna(
    subset=["amfi_code", "weight_pct", "portfolio_date"]
)

# Keep only the latest portfolio snapshot for each fund
latest_dates = holdings.groupby("amfi_code")["portfolio_date"].transform("max")
holdings = holdings[holdings["portfolio_date"] == latest_dates].copy()

# Keep equity funds only
funds["category"] = funds["category"].astype(str)
equity_funds = funds[
    funds["category"].str.contains("equity", case=False, na=False)
].copy()

# Match portfolio holdings with equity fund details
data = holdings.merge(
    equity_funds[["amfi_code", "scheme_name", "category"]],
    on="amfi_code",
    how="inner"
)

# Handle missing sector names
data["sector"] = data["sector"].fillna("Unknown")

# Combine stock weights belonging to the same sector
sector_weights = (
    data.groupby(
        ["amfi_code", "scheme_name", "sector"],
        as_index=False
    )["weight_pct"].sum()
)

results = []

# Calculate HHI for each fund
for (amfi_code, scheme_name), group in sector_weights.groupby(
    ["amfi_code", "scheme_name"]
):
    total_weight = group["weight_pct"].sum()

    if total_weight <= 0:
        continue

    # Normalize sector weights to decimal proportions
    sector_proportions = group["weight_pct"] / total_weight

    # HHI = sum of squared sector proportions
    hhi_fraction = (sector_proportions ** 2).sum()
    hhi_points = hhi_fraction * 10000

    top_sector_index = group["weight_pct"].idxmax()
    top_sector = group.loc[top_sector_index, "sector"]
    top_sector_weight = (
        group.loc[top_sector_index, "weight_pct"] / total_weight
    ) * 100

    results.append({
        "amfi_code": amfi_code,
        "scheme_name": scheme_name,
        "sector_count": len(group),
        "total_weight_pct": round(total_weight, 2),
        "top_sector": top_sector,
        "top_sector_weight_pct": round(top_sector_weight, 2),
        "hhi_fraction": round(hhi_fraction, 6),
        "hhi_points": round(hhi_points, 2)
    })

# Create and rank report
report = pd.DataFrame(results)

report = report.sort_values(
    "hhi_points", ascending=False
).reset_index(drop=True)

report.insert(0, "rank", range(1, len(report) + 1))

# Save report
output_file = OUTPUT_DIR / "sector_hhi_report.csv"
report.to_csv(output_file, index=False)

# Display results
print("=" * 65)
print("SECTOR HHI CONCENTRATION ANALYSIS")
print("=" * 65)

print(f"\nEquity funds analysed: {len(report)}")

print("\nMost concentrated equity funds:")
print(
    report[
        ["scheme_name", "sector_count", "top_sector",
         "top_sector_weight_pct", "hhi_points"]
    ].head(10).to_string(index=False)
)

print("\nLeast concentrated equity funds:")
print(
    report[
        ["scheme_name", "sector_count", "top_sector",
         "top_sector_weight_pct", "hhi_points"]
    ].tail(5).to_string(index=False)
)

print("\nReport saved successfully:")
print(output_file)
