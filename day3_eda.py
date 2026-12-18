
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"
CHART_DIR = BASE_DIR / "reports" / "eda_charts"
REPORT_DIR = BASE_DIR / "reports"

CHART_DIR.mkdir(parents=True, exist_ok=True)

report = []

def load_csv(filename):
    return pd.read_csv(DATA_DIR / filename, low_memory=False)

def save_chart(filename, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=150)
    plt.close()
    print("Chart saved:", filename)

print("=" * 60)
print("DAY 3 - MUTUAL FUND EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# 1. Fund master analysis
funds = load_csv("01_fund_master.csv")

report.append("MUTUAL FUND EDA REPORT")
report.append("=" * 50)
report.append(f"Total schemes: {len(funds)}")
report.append(f"Fund houses: {funds['fund_house'].nunique()}")
report.append(f"Categories: {funds['category'].nunique()}")
report.append(f"Sub-categories: {funds['sub_category'].nunique()}")
report.append("")

# Chart 1: Schemes by category
funds["category"].value_counts().plot(kind="bar")
plt.xlabel("Category")
plt.ylabel("Number of schemes")
save_chart("01_fund_categories.png", "Mutual Fund Schemes by Category")

# Chart 2: Risk distribution
funds["risk_category"].value_counts().plot(kind="bar")
plt.xlabel("Risk category")
plt.ylabel("Number of schemes")
plt.xticks(rotation=30, ha="right")
save_chart("02_risk_distribution.png", "Mutual Fund Risk Distribution")

# 2. AUM analysis
aum = load_csv("03_aum_by_fund_house.csv")
aum["date"] = pd.to_datetime(aum["date"], errors="coerce")
aum = aum.dropna(subset=["date"])

latest_date = aum["date"].max()
latest_aum = aum[aum["date"] == latest_date]
top_houses = latest_aum.nlargest(5, "aum_crore")

top_houses.plot(
    x="fund_house",
    y="aum_crore",
    kind="bar",
    legend=False
)
plt.xlabel("Fund house")
plt.ylabel("AUM (crore)")
plt.xticks(rotation=30, ha="right")
save_chart("03_top_fund_houses_aum.png", "Top 5 Fund Houses by Latest AUM")

report.append(f"Latest AUM reporting date: {latest_date.date()}")
report.append("Top fund houses by latest AUM:")
report.append(top_houses[["fund_house", "aum_crore"]].to_string(index=False))
report.append("")

# 3. SIP inflow analysis
sip = load_csv("04_monthly_sip_inflows.csv")
sip["month"] = pd.to_datetime(sip["month"], errors="coerce")
sip = sip.dropna(subset=["month"]).sort_values("month")

plt.figure()
plt.plot(sip["month"], sip["sip_inflow_crore"], marker="o")
plt.xlabel("Month")
plt.ylabel("SIP inflow (crore)")
plt.xticks(rotation=45)
save_chart("04_sip_inflow_trend.png", "Monthly SIP Inflow Trend")

report.append(
    f"Average monthly SIP inflow: "
    f"{sip['sip_inflow_crore'].mean():.2f} crore"
)
report.append("")

# 4. Category-wise inflows
category = load_csv("05_category_inflows.csv")

category_totals = (
    category.groupby("category")["net_inflow_crore"]
    .sum()
    .sort_values(ascending=False)
)

category_totals.plot(kind="bar")
plt.xlabel("Category")
plt.ylabel("Total net inflow (crore)")
plt.xticks(rotation=30, ha="right")
save_chart("05_category_inflows.png", "Total Net Inflows by Category")

report.append("Category-wise total net inflows:")
report.append(category_totals.to_string())
report.append("")

# 5. Investor folio analysis
folios = load_csv("06_industry_folio_count.csv")
folios["month"] = pd.to_datetime(folios["month"], errors="coerce")
folios = folios.dropna(subset=["month"]).sort_values("month")

plt.figure()
plt.plot(folios["month"], folios["total_folios_crore"], marker="o")
plt.xlabel("Month")
plt.ylabel("Folios (crore)")
plt.xticks(rotation=45)
save_chart("06_folio_growth.png", "Mutual Fund Folio Growth")

# 6. Scheme performance
performance = load_csv("07_scheme_performance.csv")
top_performers = performance.nlargest(10, "return_3yr_pct")

top_performers.plot(
    x="scheme_name",
    y="return_3yr_pct",
    kind="bar",
    legend=False
)
plt.xlabel("Scheme")
plt.ylabel("3-year return (%)")
plt.xticks(rotation=75, ha="right")
save_chart("07_top_scheme_returns.png", "Top 10 Schemes by 3-Year Return")

report.append("Top 10 schemes by 3-year return:")
report.append(
    top_performers[["scheme_name", "return_3yr_pct"]].to_string(index=False)
)
report.append("")

# 7. Investor transaction analysis
transactions = load_csv("08_investor_transactions.csv")

transaction_counts = transactions["transaction_type"].value_counts()

transaction_counts.plot(kind="bar")
plt.xlabel("Transaction type")
plt.ylabel("Number of transactions")
plt.xticks(rotation=30, ha="right")
save_chart("08_transaction_types.png", "Investor Transaction Types")

report.append(f"Total investor transactions: {len(transactions)}")
report.append("Transaction types:")
report.append(transaction_counts.to_string())
report.append("")

# 8. Portfolio sector exposure
holdings = load_csv("09_portfolio_holdings.csv")

sector_weights = (
    holdings.groupby("sector")["weight_pct"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

sector_weights.plot(kind="bar")
plt.xlabel("Sector")
plt.ylabel("Combined holding weight (%)")
plt.xticks(rotation=35, ha="right")
save_chart("09_sector_exposure.png", "Top 10 Sectors by Combined Holding Weight")

# 9. NAV trend for one scheme
nav = load_csv("02_nav_history.csv")
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav = nav.dropna(subset=["date", "nav"])

first_code = funds["amfi_code"].iloc[0]
scheme_nav = nav[nav["amfi_code"] == first_code].sort_values("date")

if not scheme_nav.empty:
    plt.figure()
    plt.plot(scheme_nav["date"], scheme_nav["nav"])
    plt.xlabel("Date")
    plt.ylabel("NAV")
    save_chart("10_sample_nav_trend.png", "NAV Trend for One Mutual Fund Scheme")

# 10. Benchmark index analysis
benchmark = load_csv("10_benchmark_indices.csv")
benchmark["date"] = pd.to_datetime(benchmark["date"], errors="coerce")
benchmark = benchmark.dropna(subset=["date", "close_value"])

benchmark_pivot = benchmark.pivot_table(
    index="date",
    columns="index_name",
    values="close_value",
    aggfunc="mean"
).sort_index()

# Normalize each index to 100 at its first available value
normalized = benchmark_pivot.apply(
    lambda column: column / column.dropna().iloc[0] * 100
    if not column.dropna().empty else column
)

plt.figure()
normalized.plot(ax=plt.gca())
plt.xlabel("Date")
plt.ylabel("Index value (first value = 100)")
save_chart("11_benchmark_trends.png", "Normalized Benchmark Index Trends")

# Save written report
report_path = REPORT_DIR / "day3_eda_report.txt"
report_path.write_text("\n".join(report), encoding="utf-8")

print("\n" + "=" * 60)
print("DAY 3 EDA COMPLETED")
print("Charts folder:", CHART_DIR)
print("EDA report:", report_path)
print("Total charts created: 11 (if sample NAV data is available)")
print("=" * 60)

