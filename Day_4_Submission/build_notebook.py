
import json
from pathlib import Path

folder = Path(__file__).resolve().parent

cells = []

def markdown(text):
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": text.splitlines(keepends=True)
    })

def code(text):
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True)
    })

markdown("""# Advanced Analytics + Risk Metrics
## Mutual Fund Analytics Project

This notebook presents advanced risk analytics, rolling performance,
investor cohort analysis, SIP continuity, fund recommendations,
and sector concentration across mutual fund schemes.
""")

markdown("""## 1. Historical VaR and CVaR

Historical VaR is calculated using the 5th percentile of daily returns.
CVaR is the mean return at or below the VaR threshold.

## 2. Rolling 90-Day Sharpe Ratio

The rolling Sharpe ratio uses a 90-day rolling mean divided by
rolling standard deviation, annualized using the square root of 252.

## 3. Investor Cohort Analysis

Investors are grouped by the year of their first recorded transaction.
Metrics include average SIP amount, total invested and top fund preference.

## 4. SIP Continuity

Investors with at least six SIP transactions are evaluated using
the average gap between recorded SIP transaction dates.
A gap above 35 days is flagged as potentially at risk.

## 5. Risk-Based Fund Recommendation

The top three funds are selected by Sharpe ratio within each risk grade:
Low, Moderate and High.

## 6. Sector HHI Concentration

Sector weights are aggregated and normalized for each equity fund.
HHI is the sum of squared sector proportions.
Higher HHI indicates greater sector concentration.
""")

code("""import pandas as pd
from pathlib import Path
from IPython.display import Image, display

BASE = Path.cwd()

if not (BASE / "var_cvar_report.csv").exists():
    BASE = BASE / "Day_4_Submission"

print("Notebook folder:", BASE)
""")

markdown("## 7. Historical VaR and CVaR Results")

code("""var_report = pd.read_csv(BASE / "var_cvar_report.csv")
display(var_report.sort_values("CVaR_95_pct").head(10))
""")

markdown("## 8. Investor Cohort Results")

code("""cohort_report = pd.read_csv(BASE / "investor_cohort_report.csv")
display(cohort_report)
""")

markdown("## 9. SIP Continuity Results")

code("""sip_report = pd.read_csv(BASE / "sip_continuity_report.csv")
display(sip_report.head(10))
print("Total investors analysed:", len(sip_report))
print("Potentially at-risk investors:",
      (sip_report["sip_status"] == "At-Risk").sum())
""")

markdown("## 10. Sector HHI Results")

code("""hhi_report = pd.read_csv(BASE / "sector_hhi_report.csv")
display(hhi_report.head(10))
print("Equity funds analysed:", len(hhi_report))
""")

markdown("## 11. Rolling 90-Day Sharpe Chart")

code("""chart_path = BASE / "rolling_sharpe_chart.png"
display(Image(filename=str(chart_path)))
""")

markdown("""## 12. Five Advanced Insights

1. **Downside risk:** Small-cap schemes showed the greatest historical
downside risk. ABSL Small Cap Fund - Regular - Growth recorded a
CVaR of approximately -3.25%.

2. **Investor cohorts:** The 2024 cohort contained 4,803 investors
and approximately ₹225.81 crore in recorded investments.
The 2025 cohort had a shorter observation period, so cumulative totals
are not directly comparable.

3. **SIP continuity:** Of 1,362 investors with at least six SIP
transactions, 1,334 (97.94%) had an average recorded transaction
gap above 35 days. These are potential at-risk investors,
not confirmed SIP defaults.

4. **Sector concentration:** Axis Bluechip Fund - Regular - Growth
had the highest sector HHI at 2,968.28 points, with 48.69% of
its recorded sector allocation in IT. UTI Mid Cap Fund had
the lowest HHI at 1,240.70 points.

5. **Risk-based recommendations:** The recommender generated
three recommendations for each risk appetite:
Low (6 eligible funds), Moderate (16 eligible funds),
and High (8 eligible funds).

## Conclusion

The analysis combines historical risk measurement, rolling
risk-adjusted returns, investor behaviour, recommendation logic
and portfolio concentration to provide a broader view of mutual
fund performance and investor activity.

**Methodology note:** Results are based on the supplied datasets
and their available observation periods.
""")

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

output = folder / "Advanced_Analytics.ipynb"

with open(output, "w", encoding="utf-8") as file:
    json.dump(notebook, file, indent=2, ensure_ascii=False)

print("Notebook created successfully:")
print(output)
print("Total notebook cells:", len(cells))
