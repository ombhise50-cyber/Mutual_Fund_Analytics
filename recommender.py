
import pandas as pd
from pathlib import Path

# Dataset path
DATA_FILE = Path(
    "Day_3_Submission/data/07_scheme_performance.csv"
)

# Load fund performance data
df = pd.read_csv(DATA_FILE)

# Clean required columns
df["risk_grade"] = (
    df["risk_grade"]
    .astype(str)
    .str.strip()
    .str.title()
)

df["sharpe_ratio"] = pd.to_numeric(
    df["sharpe_ratio"],
    errors="coerce"
)

# Remove records without required information
df = df.dropna(
    subset=["risk_grade", "sharpe_ratio", "scheme_name"]
)

# Remove duplicate schemes
df = df.drop_duplicates(subset=["amfi_code"])

# Available risk appetites
risk_options = ["Low", "Moderate", "High"]

print("\n" + "=" * 60)
print("MUTUAL FUND RECOMMENDER")
print("=" * 60)

print("\nAvailable Risk Appetites:")
for option in risk_options:
    print("-", option)

# User input
risk_appetite = input(
    "\nEnter your risk appetite (Low/Moderate/High): "
).strip().title()

if risk_appetite not in risk_options:
    print("\nInvalid risk appetite. Please enter Low, Moderate or High.")

else:

    # Filter funds by risk grade
    recommendations = df[
        df["risk_grade"] == risk_appetite
    ].copy()

    if recommendations.empty:

        print("\nNo funds found for this risk category.")

        print(
            "Available risk grades:",
            sorted(df["risk_grade"].unique())
        )

    else:

        # Rank by highest Sharpe ratio
        recommendations = recommendations.sort_values(
            "sharpe_ratio",
            ascending=False
        )

        # Select top 3 funds
        top_3 = recommendations.head(3).copy()

        top_3.insert(
            0,
            "rank",
            range(1, len(top_3) + 1)
        )

        # Display recommendation table
        print("\nRisk Appetite:", risk_appetite)

        print("\nTOP FUND RECOMMENDATIONS")

        columns = [
            "rank",
            "scheme_name",
            "risk_grade",
            "sharpe_ratio",
            "sortino_ratio",
            "return_3yr_pct"
        ]

        print(
            top_3[columns].to_string(
                index=False,
                formatters={
                    "sharpe_ratio": "{:.3f}".format,
                    "sortino_ratio": "{:.3f}".format,
                    "return_3yr_pct": "{:.2f}%".format
                }
            )
        )

        print("\nTotal eligible funds:", len(recommendations))
        print("Recommendations generated:", len(top_3))
