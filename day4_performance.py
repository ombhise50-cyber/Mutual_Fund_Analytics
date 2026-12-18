
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = DATA_DIR / "performance"
CHART_DIR = BASE_DIR / "reports" / "performance_charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Load datasets
nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
funds = pd.read_csv(DATA_DIR / "01_fund_master.csv")
benchmarks = pd.read_csv(DATA_DIR / "10_benchmark_indices.csv")

# Convert dates and numeric columns
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

benchmarks["date"] = pd.to_datetime(benchmarks["date"], errors="coerce")
benchmarks["close_value"] = pd.to_numeric(
    benchmarks["close_value"], errors="coerce"
)

# Remove invalid rows and sort
nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav[nav["nav"] > 0]
nav = nav.sort_values(["amfi_code", "date"])

benchmarks = benchmarks.dropna(
    subset=["date", "index_name", "close_value"]
)
benchmarks = benchmarks[benchmarks["close_value"] > 0]

print("NAV dataset:", nav.shape)
print("Fund master:", funds.shape)
print("Benchmark dataset:", benchmarks.shape)
print("\nDatasets loaded successfully!")

# STEP 3: Calculate daily returns

nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"].pct_change()
)

# Remove rows where daily return cannot be calculated
returns = nav.dropna(subset=["daily_return"]).copy()

# Save calculated returns
returns.to_csv(
    OUTPUT_DIR / "returns_computed.csv",
    index=False
)

print("\nDAILY RETURNS CALCULATED!")
print("Total return records:", len(returns))
print("\nSample results:")
print(
    returns[
        ["amfi_code", "date", "nav", "daily_return"]
    ].head(10)
)

# STEP 4: Calculate CAGR for 1, 3 and 5 years

cagr_results = []

for code, group in nav.groupby("amfi_code"):

    group = group.sort_values("date")

    latest_date = group["date"].max()
    latest_nav = group.iloc[-1]["nav"]

    for years in [1, 3, 5]:

        target_date = latest_date - pd.DateOffset(years=years)

        previous_data = group[group["date"] <= target_date]

        if previous_data.empty:
            cagr = np.nan
        else:
            starting_nav = previous_data.iloc[-1]["nav"]
            starting_date = previous_data.iloc[-1]["date"]

            actual_years = (
                (latest_date - starting_date).days / 365.25
            )

            cagr = (
                (latest_nav / starting_nav) ** (1 / actual_years) - 1
            ) * 100

        cagr_results.append({
            "amfi_code": code,
            "period_years": years,
            "CAGR_pct": cagr
        })

cagr_report = pd.DataFrame(cagr_results)

# Add fund names
cagr_report = cagr_report.merge(
    funds[["amfi_code", "scheme_name", "fund_house"]],
    on="amfi_code",
    how="left"
)

cagr_report.to_csv(
    OUTPUT_DIR / "cagr_report.csv",
    index=False
)

print("\nCAGR CALCULATION COMPLETED!")
print(cagr_report.head(12).to_string(index=False))

print("\nAvailable CAGR calculations:")
print(cagr_report.groupby("period_years")["CAGR_pct"].count())

# STEP 5: Calculate Sharpe Ratio

risk_free_rate = 0.065
trading_days = 252

sharpe_results = []

for code, group in returns.groupby("amfi_code"):

    daily_returns = group["daily_return"].dropna()

    annual_return = daily_returns.mean() * trading_days
    annual_volatility = daily_returns.std() * np.sqrt(trading_days)

    if annual_volatility == 0 or np.isnan(annual_volatility):
        sharpe = np.nan
    else:
        sharpe = (
            (annual_return - risk_free_rate)
            / annual_volatility
        )

    sharpe_results.append({
        "amfi_code": code,
        "annual_return_pct": annual_return * 100,
        "annual_volatility_pct": annual_volatility * 100,
        "sharpe_ratio": sharpe
    })

sharpe_report = pd.DataFrame(sharpe_results)

sharpe_report = sharpe_report.merge(
    funds[["amfi_code", "scheme_name", "fund_house"]],
    on="amfi_code",
    how="left"
)

sharpe_report.to_csv(
    OUTPUT_DIR / "sharpe_values.csv",
    index=False
)

print("\nSHARPE RATIO CALCULATION COMPLETED!")
print(sharpe_report.head(10).to_string(index=False))
# STEP 6: Calculate Sortino Ratio

risk_free_rate = 0.065
trading_days = 252

sortino_results = []

for code, group in returns.groupby("amfi_code"):

    daily_returns = group["daily_return"].dropna()

    # Select only negative return days
    negative_returns = daily_returns[daily_returns < 0]

    # Annualized average return
    annual_return = daily_returns.mean() * trading_days

    # Annualized downside deviation
    downside_deviation = (
        negative_returns.std() * np.sqrt(trading_days)
    )

    if downside_deviation == 0 or np.isnan(downside_deviation):
        sortino = np.nan
    else:
        sortino = (
            annual_return - risk_free_rate
        ) / downside_deviation

    sortino_results.append({
        "amfi_code": code,
        "annual_return_pct": annual_return * 100,
        "downside_deviation_pct": downside_deviation * 100,
        "sortino_ratio": sortino
    })

sortino_report = pd.DataFrame(sortino_results)

# Add fund names
sortino_report = sortino_report.merge(
    funds[["amfi_code", "scheme_name", "fund_house"]],
    on="amfi_code",
    how="left"
)

# Save results
sortino_report.to_csv(
    OUTPUT_DIR / "sortino_values.csv",
    index=False
)

print("\nSORTINO RATIO CALCULATION COMPLETED!")
print(sortino_report.head(10).to_string(index=False))
# STEP 7: Check available benchmark indices

print("\nAVAILABLE BENCHMARK INDICES:")
print(benchmarks["index_name"].unique())
# STEP 8: Calculate Alpha and Beta against NIFTY100

alpha_beta_results = []

# Prepare NIFTY100 benchmark returns
nifty100 = benchmarks[
    benchmarks["index_name"] == "NIFTY100"
].copy()

nifty100 = nifty100.sort_values("date")

nifty100["benchmark_return"] = (
    nifty100["close_value"].pct_change()
)

nifty100 = nifty100.dropna(
    subset=["benchmark_return"]
)

for code, group in returns.groupby("amfi_code"):

    # Select fund date and return
    fund_returns = group[
        ["date", "daily_return"]
    ].copy()

    # Match fund returns with NIFTY100 dates
    merged = pd.merge(
        fund_returns,
        nifty100[["date", "benchmark_return"]],
        on="date",
        how="inner"
    ).dropna()

    if len(merged) < 30:
        alpha = np.nan
        beta = np.nan
    else:
        regression = linregress(
            merged["benchmark_return"],
            merged["daily_return"]
        )

        beta = regression.slope

        # Annualized alpha
        alpha = regression.intercept * 252 * 100

    alpha_beta_results.append({
        "amfi_code": code,
        "alpha_pct": alpha,
        "beta": beta,
        "observations": len(merged)
    })

alpha_beta_report = pd.DataFrame(alpha_beta_results)

# Add fund names
alpha_beta_report = alpha_beta_report.merge(
    funds[["amfi_code", "scheme_name", "fund_house"]],
    on="amfi_code",
    how="left"
)

# Save results
alpha_beta_report.to_csv(
    OUTPUT_DIR / "alpha_beta.csv",
    index=False
)

print("\nALPHA AND BETA CALCULATION COMPLETED!")
print(alpha_beta_report.head(10).to_string(index=False))
# STEP 9: Verify benchmark and fund return alignment

print("\nNIFTY100 RETURN CHECK:")
print(nifty100["benchmark_return"].describe())

print("\nFUND RETURN CHECK:")
print(returns["daily_return"].describe())

print("\nCORRELATION CHECK:")
print(
    merged[
        ["daily_return", "benchmark_return"]
    ].corr()
)

print("\nSAMPLE ALIGNED DATA:")
print(merged.head(10).to_string(index=False))

# STEP 9: Calculate Maximum Drawdown

drawdown_results = []

for code, group in nav.groupby("amfi_code"):

    group = group.sort_values("date")

    rolling_max = group["nav"].cummax()
    drawdown = (group["nav"] / rolling_max) - 1

    max_drawdown = drawdown.min() * 100

    drawdown_results.append({
        "amfi_code": code,
        "max_drawdown_pct": max_drawdown
    })

drawdown_report = pd.DataFrame(drawdown_results)

drawdown_report = drawdown_report.merge(
    funds[["amfi_code", "scheme_name", "fund_house"]],
    on="amfi_code",
    how="left"
)

drawdown_report.to_csv(
    OUTPUT_DIR / "max_drawdown.csv",
    index=False
)

print("\nMAXIMUM DRAWDOWN COMPLETED!")
print(drawdown_report.head(10).to_string(index=False))

# STEP 10: Create Fund Scorecard (0-100)

# Get 3-year CAGR
cagr_3yr = cagr_report[
    cagr_report["period_years"] == 3
][["amfi_code", "CAGR_pct"]].copy()

cagr_3yr = cagr_3yr.rename(
    columns={"CAGR_pct": "cagr_3yr_pct"}
)

# Combine all performance metrics
scorecard = funds[
    ["amfi_code", "scheme_name", "fund_house", "expense_ratio_pct"]
].copy()

scorecard = scorecard.merge(cagr_3yr, on="amfi_code", how="left")
scorecard = scorecard.merge(
    sharpe_report[["amfi_code", "sharpe_ratio"]],
    on="amfi_code", how="left"
)
scorecard = scorecard.merge(
    alpha_beta_report[["amfi_code", "alpha_pct", "beta"]],
    on="amfi_code", how="left"
)
scorecard = scorecard.merge(
    drawdown_report[["amfi_code", "max_drawdown_pct"]],
    on="amfi_code", how="left"
)

# Calculate individual rankings (higher score = better)
scorecard["return_score"] = (
    scorecard["cagr_3yr_pct"].rank(pct=True) * 100
)

scorecard["sharpe_score"] = (
    scorecard["sharpe_ratio"].rank(pct=True) * 100
)

scorecard["alpha_score"] = (
    scorecard["alpha_pct"].rank(pct=True) * 100
)

scorecard["expense_score"] = (
    scorecard["expense_ratio_pct"].rank(
        pct=True, ascending=False
    ) * 100
)

scorecard["drawdown_score"] = (
    scorecard["max_drawdown_pct"].rank(pct=True) * 100
)

# Weighted final score
scorecard["final_score"] = (
    scorecard["return_score"] * 0.30
    + scorecard["sharpe_score"] * 0.25
    + scorecard["alpha_score"] * 0.20
    + scorecard["expense_score"] * 0.15
    + scorecard["drawdown_score"] * 0.10
)

scorecard["rank"] = (
    scorecard["final_score"]
    .rank(ascending=False, method="min")
    .astype(int)
)

scorecard = scorecard.sort_values("rank")

# Save final scorecard
scorecard.to_csv(
    OUTPUT_DIR / "fund_scorecard.csv",
    index=False
)

print("\nFUND SCORECARD COMPLETED!")
print(
    scorecard[
        ["rank", "scheme_name", "final_score"]
    ].head(10).to_string(index=False)
)

# STEP 11: Benchmark Comparison Chart - Top 5 Funds

import matplotlib.pyplot as plt

# Select top 5 funds
top5_codes = scorecard.head(5)["amfi_code"].tolist()

# Get latest NAV date and last 3 years
latest_date = nav["date"].max()
start_date = latest_date - pd.DateOffset(years=3)

# Prepare NAV data
top5_nav = nav[
    (nav["amfi_code"].isin(top5_codes))
    & (nav["date"] >= start_date)
].copy()

# Normalize fund NAV to 100
top5_nav["normalized_nav"] = (
    top5_nav.groupby("amfi_code")["nav"]
    .transform(lambda x: x / x.iloc[0] * 100)
)

plt.figure(figsize=(12, 7))

for code, group in top5_nav.groupby("amfi_code"):

    fund_name = funds.loc[
        funds["amfi_code"] == code, "scheme_name"
    ].iloc[0]

    plt.plot(
        group["date"],
        group["normalized_nav"],
        label=fund_name
    )

# Add NIFTY50 and NIFTY100
for index_name in ["NIFTY50", "NIFTY100"]:

    index_data = benchmarks[
        (benchmarks["index_name"] == index_name)
        & (benchmarks["date"] >= start_date)
    ].sort_values("date").copy()

    if not index_data.empty:

        index_data["normalized_value"] = (
            index_data["close_value"]
            / index_data["close_value"].iloc[0] * 100
        )

        plt.plot(
            index_data["date"],
            index_data["normalized_value"],
            linestyle="--",
            label=index_name
        )

plt.title("Top 5 Mutual Funds vs NIFTY50 and NIFTY100")
plt.xlabel("Date")
plt.ylabel("Growth of 100 (Normalized)")
plt.legend(fontsize=8)
plt.grid(True)
plt.tight_layout()

plt.savefig(
    CHART_DIR / "benchmark_comparison.png",
    dpi=300
)

plt.close()

print("\nBENCHMARK COMPARISON CHART COMPLETED!")
print("Saved: reports/performance_charts/benchmark_comparison.png")
