
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Paths
DATA_DIR = Path("Day_3_Submission/data")
OUTPUT_DIR = Path("Day_4_Submission")
OUTPUT_DIR.mkdir(exist_ok=True)

# Load datasets
nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
performance = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")

# Select 5 largest funds by AUM
top_funds = (
    performance
    .dropna(subset=["aum_crore"])
    .sort_values("aum_crore", ascending=False)
    .drop_duplicates(subset=["amfi_code"])
    .head(5)
)

# Prepare NAV data
nav["date"] = pd.to_datetime(nav["date"])
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav[nav["nav"] > 0]
nav = nav.sort_values(["amfi_code", "date"])

# Calculate daily returns
nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"]
    .pct_change(fill_method=None)
)

# Calculate rolling Sharpe ratios
plt.figure(figsize=(14, 7))

funds_plotted = 0

for _, fund in top_funds.iterrows():

    code = fund["amfi_code"]
    name = fund["scheme_name"]

    fund_data = nav[nav["amfi_code"] == code].copy()

    fund_data = fund_data.dropna(subset=["daily_return"])

    # Require 90 valid daily observations
    rolling_mean = fund_data["daily_return"].rolling(
        window=90, min_periods=90
    ).mean()

    rolling_std = fund_data["daily_return"].rolling(
        window=90, min_periods=90
    ).std()

    # Avoid division by zero
    rolling_sharpe = (
        rolling_mean / rolling_std.replace(0, np.nan)
    ) * np.sqrt(252)

    if rolling_sharpe.notna().any():
        plt.plot(
            fund_data["date"],
            rolling_sharpe,
            label=name,
            linewidth=1.5
        )
        funds_plotted += 1

# Chart formatting
plt.axhline(y=0, linestyle="--", linewidth=1)

plt.title(
    "Rolling 90-Day Annualised Sharpe Ratio - Top 5 Funds",
    fontsize=14
)
plt.xlabel("Date")
plt.ylabel("Annualised Sharpe Ratio")

plt.legend(
    loc="best",
    fontsize=8
)

plt.grid(True, alpha=0.3)
plt.tight_layout()

# Save chart
output_file = OUTPUT_DIR / "rolling_sharpe_chart.png"

plt.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# Display summary
print("\n" + "=" * 60)
print("ROLLING 90-DAY SHARPE ANALYSIS")
print("=" * 60)

print("\nSelected 5 funds by AUM:")

print(
    top_funds[
        ["scheme_name", "aum_crore"]
    ].to_string(index=False)
)

print("\nFunds plotted:", funds_plotted)

print("\nChart saved successfully:")
print(output_file.resolve())
