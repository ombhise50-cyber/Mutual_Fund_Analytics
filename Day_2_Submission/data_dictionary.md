# Data Dictionary — Bluestock Mutual Fund Analytics

Source: the 10 numbered CSV files supplied in the internship ZIP. Dates are stored in ISO `YYYY-MM-DD` format. NAV history also incorporates the six supplied live-NAV files.

## Cleaned source datasets
### `01_fund_master.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | integer | Amfi code. Source: `01_fund_master.csv`. |
| `fund_house` | text | Fund house. Source: `01_fund_master.csv`. |
| `scheme_name` | text | Scheme name. Source: `01_fund_master.csv`. |
| `category` | text | Category. Source: `01_fund_master.csv`. |
| `sub_category` | text | Sub category. Source: `01_fund_master.csv`. |
| `plan` | text | Plan. Source: `01_fund_master.csv`. |
| `launch_date` | datetime | Launch date. Source: `01_fund_master.csv`. |
| `benchmark` | text | Benchmark. Source: `01_fund_master.csv`. |
| `expense_ratio_pct` | numeric | Expense ratio pct. Source: `01_fund_master.csv`. |
| `exit_load_pct` | numeric | Exit load pct. Source: `01_fund_master.csv`. |
| `min_sip_amount` | integer | Min sip amount. Source: `01_fund_master.csv`. |
| `min_lumpsum_amount` | integer | Min lumpsum amount. Source: `01_fund_master.csv`. |
| `fund_manager` | text | Fund manager. Source: `01_fund_master.csv`. |
| `risk_category` | text | Risk category. Source: `01_fund_master.csv`. |
| `sebi_category_code` | text | Sebi category code. Source: `01_fund_master.csv`. |

### `02_nav_history.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | integer | Amfi code. Source: `02_nav_history.csv`. |
| `date` | datetime | Date. Source: `02_nav_history.csv`. |
| `nav` | numeric | Nav. Source: `02_nav_history.csv`. |

### `03_aum_by_fund_house.csv`

| Column | Data type | Business definition |
|---|---|---|
| `date` | datetime | Date. Source: `03_aum_by_fund_house.csv`. |
| `fund_house` | text | Fund house. Source: `03_aum_by_fund_house.csv`. |
| `aum_lakh_crore` | numeric | Aum lakh crore. Source: `03_aum_by_fund_house.csv`. |
| `aum_crore` | integer | Aum crore. Source: `03_aum_by_fund_house.csv`. |
| `num_schemes` | integer | Num schemes. Source: `03_aum_by_fund_house.csv`. |

### `04_monthly_sip_inflows.csv`

| Column | Data type | Business definition |
|---|---|---|
| `month` | datetime | Month. Source: `04_monthly_sip_inflows.csv`. |
| `sip_inflow_crore` | integer | Sip inflow crore. Source: `04_monthly_sip_inflows.csv`. |
| `active_sip_accounts_crore` | numeric | Active sip accounts crore. Source: `04_monthly_sip_inflows.csv`. |
| `new_sip_accounts_lakh` | numeric | New sip accounts lakh. Source: `04_monthly_sip_inflows.csv`. |
| `sip_aum_lakh_crore` | numeric | Sip aum lakh crore. Source: `04_monthly_sip_inflows.csv`. |
| `yoy_growth_pct` | numeric | Yoy growth pct. Source: `04_monthly_sip_inflows.csv`. |

### `05_category_inflows.csv`

| Column | Data type | Business definition |
|---|---|---|
| `month` | datetime | Month. Source: `05_category_inflows.csv`. |
| `category` | text | Category. Source: `05_category_inflows.csv`. |
| `net_inflow_crore` | numeric | Net inflow crore. Source: `05_category_inflows.csv`. |

### `06_industry_folio_count.csv`

| Column | Data type | Business definition |
|---|---|---|
| `month` | datetime | Month. Source: `06_industry_folio_count.csv`. |
| `total_folios_crore` | numeric | Total folios crore. Source: `06_industry_folio_count.csv`. |
| `equity_folios_crore` | numeric | Equity folios crore. Source: `06_industry_folio_count.csv`. |
| `debt_folios_crore` | numeric | Debt folios crore. Source: `06_industry_folio_count.csv`. |
| `hybrid_folios_crore` | numeric | Hybrid folios crore. Source: `06_industry_folio_count.csv`. |
| `others_folios_crore` | numeric | Others folios crore. Source: `06_industry_folio_count.csv`. |

### `07_scheme_performance.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | integer | Amfi code. Source: `07_scheme_performance.csv`. |
| `scheme_name` | text | Scheme name. Source: `07_scheme_performance.csv`. |
| `fund_house` | text | Fund house. Source: `07_scheme_performance.csv`. |
| `category` | text | Category. Source: `07_scheme_performance.csv`. |
| `plan` | text | Plan. Source: `07_scheme_performance.csv`. |
| `return_1yr_pct` | numeric | Return 1yr pct. Source: `07_scheme_performance.csv`. |
| `return_3yr_pct` | numeric | Return 3yr pct. Source: `07_scheme_performance.csv`. |
| `return_5yr_pct` | numeric | Return 5yr pct. Source: `07_scheme_performance.csv`. |
| `benchmark_3yr_pct` | numeric | Benchmark 3yr pct. Source: `07_scheme_performance.csv`. |
| `alpha` | numeric | Alpha. Source: `07_scheme_performance.csv`. |
| `beta` | numeric | Beta. Source: `07_scheme_performance.csv`. |
| `sharpe_ratio` | numeric | Sharpe ratio. Source: `07_scheme_performance.csv`. |
| `sortino_ratio` | numeric | Sortino ratio. Source: `07_scheme_performance.csv`. |
| `std_dev_ann_pct` | numeric | Std dev ann pct. Source: `07_scheme_performance.csv`. |
| `max_drawdown_pct` | numeric | Max drawdown pct. Source: `07_scheme_performance.csv`. |
| `aum_crore` | integer | Aum crore. Source: `07_scheme_performance.csv`. |
| `expense_ratio_pct` | numeric | Expense ratio pct. Source: `07_scheme_performance.csv`. |
| `morningstar_rating` | integer | Morningstar rating. Source: `07_scheme_performance.csv`. |
| `risk_grade` | text | Risk grade. Source: `07_scheme_performance.csv`. |
| `expense_ratio_flag` | numeric | Expense ratio flag. Source: `07_scheme_performance.csv`. |
| `return_anomaly_flag` | numeric | Return anomaly flag. Source: `07_scheme_performance.csv`. |

### `08_investor_transactions.csv`

| Column | Data type | Business definition |
|---|---|---|
| `investor_id` | text | Investor id. Source: `08_investor_transactions.csv`. |
| `transaction_date` | datetime | Transaction date. Source: `08_investor_transactions.csv`. |
| `amfi_code` | integer | Amfi code. Source: `08_investor_transactions.csv`. |
| `transaction_type` | text | Transaction type. Source: `08_investor_transactions.csv`. |
| `amount_inr` | numeric | Amount inr. Source: `08_investor_transactions.csv`. |
| `state` | text | State. Source: `08_investor_transactions.csv`. |
| `city` | text | City. Source: `08_investor_transactions.csv`. |
| `city_tier` | text | City tier. Source: `08_investor_transactions.csv`. |
| `age_group` | text | Age group. Source: `08_investor_transactions.csv`. |
| `gender` | text | Gender. Source: `08_investor_transactions.csv`. |
| `annual_income_lakh` | numeric | Annual income lakh. Source: `08_investor_transactions.csv`. |
| `payment_mode` | text | Payment mode. Source: `08_investor_transactions.csv`. |
| `kyc_status` | text | Kyc status. Source: `08_investor_transactions.csv`. |

### `09_portfolio_holdings.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | integer | Amfi code. Source: `09_portfolio_holdings.csv`. |
| `stock_symbol` | text | Stock symbol. Source: `09_portfolio_holdings.csv`. |
| `stock_name` | text | Stock name. Source: `09_portfolio_holdings.csv`. |
| `sector` | text | Sector. Source: `09_portfolio_holdings.csv`. |
| `weight_pct` | numeric | Weight pct. Source: `09_portfolio_holdings.csv`. |
| `market_value_cr` | numeric | Market value cr. Source: `09_portfolio_holdings.csv`. |
| `current_price_inr` | numeric | Current price inr. Source: `09_portfolio_holdings.csv`. |
| `portfolio_date` | datetime | Portfolio date. Source: `09_portfolio_holdings.csv`. |

### `10_benchmark_indices.csv`

| Column | Data type | Business definition |
|---|---|---|
| `date` | datetime | Date. Source: `10_benchmark_indices.csv`. |
| `index_name` | text | Index name. Source: `10_benchmark_indices.csv`. |
| `close_value` | numeric | Close value. Source: `10_benchmark_indices.csv`. |

## SQLite tables

| Table | Grain / purpose | Keys |
|---|---|---|
| `dim_fund` | One row per AMFI scheme | PK `amfi_code` |
| `dim_date` | One row per calendar date | PK `date_key` |
| `fact_nav` | One scheme per date NAV | PK `(amfi_code,date_key)`; FKs to fund/date |
| `fact_transactions` | One investor transaction | PK `transaction_id`; FKs to fund/date |
| `fact_performance` | One performance record per scheme | PK/FK `amfi_code` |
| `fact_aum` | One fund house per reporting date | PK `(date_key,fund_house)`; FK to date |

## Data quality notes
- NAV rows are deduplicated by `(amfi_code,date)`; invalid/non-positive NAV values are treated as missing. Daily calendar gaps are forward-filled within each scheme.
- Transaction types are standardized to `SIP`, `Lumpsum`, or `Redemption`; unrecognized values are excluded after validation.
- KYC values outside the observed supported set are labelled `Unknown`.
- Scheme performance return metrics are cast to numeric. `return_anomaly_flag` flags absolute 1-, 3-, or 5-year returns above 100%; `expense_ratio_flag` flags values outside 0.1–2.5%.
- AUM-by-fund-house is sourced from `03_aum_by_fund_house.csv`; scheme-level AUM is sourced from `07_scheme_performance.csv`.