import sqlite3
import logging
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS AND LOGGING
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
DB_PATH = OUTPUT_DIR / "etl_output.db"
REPORT_PATH = OUTPUT_DIR / "etl_validation_report.txt"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 2. DATABASE SCHEMA
# --------------------------------------------------

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE dim_fund (
    amfi_code INTEGER PRIMARY KEY,
    fund_house TEXT,
    scheme_name TEXT NOT NULL,
    category TEXT,
    sub_category TEXT,
    plan TEXT,
    launch_date TEXT,
    benchmark TEXT,
    expense_ratio_pct REAL,
    exit_load_pct REAL,
    risk_category TEXT
);

CREATE TABLE dim_date (
    date_key TEXT PRIMARY KEY,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    month_name TEXT,
    day INTEGER,
    day_of_week INTEGER
);

CREATE TABLE fact_nav (
    amfi_code INTEGER NOT NULL,
    date_key TEXT NOT NULL,
    nav REAL NOT NULL CHECK(nav > 0),
    PRIMARY KEY(amfi_code, date_key),
    FOREIGN KEY(amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY(date_key) REFERENCES dim_date(date_key)
);

CREATE TABLE fact_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id TEXT,
    amfi_code INTEGER NOT NULL,
    date_key TEXT NOT NULL,
    transaction_type TEXT NOT NULL
        CHECK(transaction_type IN ('SIP','Lumpsum','Redemption')),
    amount_inr REAL NOT NULL CHECK(amount_inr > 0),
    state TEXT,
    city TEXT,
    city_tier TEXT,
    age_group TEXT,
    gender TEXT,
    payment_mode TEXT,
    kyc_status TEXT,
    FOREIGN KEY(amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY(date_key) REFERENCES dim_date(date_key)
);

CREATE TABLE fact_performance (
    amfi_code INTEGER PRIMARY KEY,
    return_1yr_pct REAL,
    return_3yr_pct REAL,
    return_5yr_pct REAL,
    benchmark_3yr_pct REAL,
    alpha REAL,
    beta REAL,
    sharpe_ratio REAL,
    sortino_ratio REAL,
    std_dev_ann_pct REAL,
    max_drawdown_pct REAL,
    aum_crore REAL,
    expense_ratio_pct REAL,
    morningstar_rating INTEGER,
    risk_grade TEXT,
    expense_ratio_flag INTEGER,
    return_anomaly_flag INTEGER,
    FOREIGN KEY(amfi_code) REFERENCES dim_fund(amfi_code)
);

CREATE TABLE fact_aum (
    date_key TEXT NOT NULL,
    fund_house TEXT NOT NULL,
    aum_lakh_crore REAL,
    aum_crore REAL,
    num_schemes INTEGER,
    PRIMARY KEY(date_key, fund_house),
    FOREIGN KEY(date_key) REFERENCES dim_date(date_key)
);
"""


# --------------------------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------------------------

def read_csv(filename):
    path = RAW_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing source file: {path}")

    df = pd.read_csv(path)
    logger.info("Loaded %s: %s rows", filename, len(df))
    return df


def normalize_date(series):
    values = series.astype("string").str.strip()

    dates = pd.Series(
        pd.NaT,
        index=series.index,
        dtype="datetime64[ns]"
    )

    iso_mask = values.str.match(
        r"^\d{4}-\d{2}-\d{2}$",
        na=False
    )

    dates.loc[iso_mask] = pd.to_datetime(
        values.loc[iso_mask],
        format="%Y-%m-%d",
        errors="coerce"
    )

    dates.loc[~iso_mask] = pd.to_datetime(
        values.loc[~iso_mask],
        format="%d-%m-%Y",
        errors="coerce"
    )

    return dates.dt.strftime("%Y-%m-%d")

def validate_columns(df, required, filename):
    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(
            f"{filename} is missing columns: {sorted(missing)}"
        )


def clean_numeric(df, columns):
    for col in columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


# --------------------------------------------------
# 4. LOAD SOURCE DATA
# --------------------------------------------------

def load_sources():

    files = {
        "fund": "01_fund_master.csv",
        "nav": "02_nav_history.csv",
        "aum": "03_aum_by_fund_house.csv",
        "sip": "04_monthly_sip_inflows.csv",
        "category": "05_category_inflows.csv",
        "folios": "06_industry_folio_count.csv",
        "performance": "07_scheme_performance.csv",
        "transactions": "08_investor_transactions.csv",
        "holdings": "09_portfolio_holdings.csv",
        "benchmark": "10_benchmark_indices.csv",
    }

    return {
        key: read_csv(filename)
        for key, filename in files.items()
    }


# --------------------------------------------------
# 5. TRANSFORM SOURCE DATA
# --------------------------------------------------

def transform_data(data):

    fund = data["fund"].copy()
    nav = data["nav"].copy()
    aum = data["aum"].copy()
    performance = data["performance"].copy()
    transactions = data["transactions"].copy()
    benchmark = data["benchmark"].copy()

    validate_columns(
        fund,
        ["amfi_code", "fund_house", "scheme_name", "category"],
        "01_fund_master.csv"
    )

    validate_columns(
        nav, ["amfi_code", "date", "nav"],
        "02_nav_history.csv"
    )

    validate_columns(
        transactions,
        ["investor_id", "transaction_date", "amfi_code",
         "transaction_type", "amount_inr"],
        "08_investor_transactions.csv"
    )

    # Fund dimension
    fund["amfi_code"] = pd.to_numeric(
        fund["amfi_code"], errors="coerce"
    )
    fund = fund.dropna(subset=["amfi_code"])
    fund["amfi_code"] = fund["amfi_code"].astype(int)
    fund = fund.drop_duplicates("amfi_code")

    fund_columns = [
        "amfi_code", "fund_house", "scheme_name", "category",
        "sub_category", "plan", "launch_date", "benchmark",
        "expense_ratio_pct", "exit_load_pct", "risk_category"
    ]

    dim_fund = fund[fund_columns].copy()

    # NAV history
    nav["amfi_code"] = pd.to_numeric(
        nav["amfi_code"], errors="coerce"
    )
    nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
    nav["date_key"] = normalize_date(nav["date"])

    nav = nav.dropna(
        subset=["amfi_code", "date_key", "nav"]
    )
    nav = nav[nav["nav"] > 0]
    nav["amfi_code"] = nav["amfi_code"].astype(int)

    # Add available live NAV observations
    live_frames = []

    for path in sorted(RAW_DIR.glob("*_live_nav.csv")):
        live = pd.read_csv(path)

        validate_columns(
            live,
            ["date", "nav", "scheme_code"],
            path.name
        )

        live["amfi_code"] = pd.to_numeric(
            live["scheme_code"], errors="coerce"
        )
        live["nav"] = pd.to_numeric(live["nav"], errors="coerce")
        live["date_key"] = normalize_date(live["date"])

        live = live.dropna(
            subset=["amfi_code", "nav", "date_key"]
        )
        live = live[live["nav"] > 0]
        live["amfi_code"] = live["amfi_code"].astype(int)

        live_frames.append(
            live[["amfi_code", "date_key", "nav"]]
        )

    if live_frames:
        nav = pd.concat(
            [nav[["amfi_code", "date_key", "nav"]]]
            + live_frames,
            ignore_index=True
        )

    valid_codes = set(dim_fund["amfi_code"])

    unknown_nav = ~nav["amfi_code"].isin(valid_codes)
    if unknown_nav.any():
        logger.warning(
            "Skipped %s NAV rows with unknown fund codes",
            int(unknown_nav.sum())
        )

    nav = nav[nav["amfi_code"].isin(valid_codes)]
    nav = nav.drop_duplicates(
        ["amfi_code", "date_key"], keep="last"
    )

    fact_nav = nav[["amfi_code", "date_key", "nav"]].copy()

    # Transactions
    transactions["amfi_code"] = pd.to_numeric(
        transactions["amfi_code"], errors="coerce"
    )
    transactions["amount_inr"] = pd.to_numeric(
        transactions["amount_inr"], errors="coerce"
    )
    transactions["date_key"] = normalize_date(
        transactions["transaction_date"]
    )

    transactions = transactions.dropna(
        subset=[
            "investor_id", "amfi_code", "amount_inr",
            "date_key", "transaction_type"
        ]
    )

    transactions["amfi_code"] = transactions[
        "amfi_code"
    ].astype(int)

    transactions["transaction_type"] = (
        transactions["transaction_type"].astype(str).str.strip()
    )

    transactions = transactions[
        transactions["transaction_type"].isin(
            ["SIP", "Lumpsum", "Redemption"]
        )
    ]

    transactions = transactions[
        (transactions["amount_inr"] > 0)
        & transactions["amfi_code"].isin(valid_codes)
    ]

    fact_transactions = transactions[
        [
            "investor_id", "amfi_code", "date_key",
            "transaction_type", "amount_inr", "state",
            "city", "city_tier", "age_group", "gender",
            "payment_mode", "kyc_status"
        ]
    ].copy()

    # Performance
    performance["amfi_code"] = pd.to_numeric(
        performance["amfi_code"], errors="coerce"
    )

    performance = performance.dropna(subset=["amfi_code"])
    performance["amfi_code"] = performance[
        "amfi_code"
    ].astype(int)

    performance = performance[
        performance["amfi_code"].isin(valid_codes)
    ].drop_duplicates("amfi_code")

    # Convert fields used in the screening flags to numeric values
    performance["expense_ratio_pct"] = pd.to_numeric(
        performance["expense_ratio_pct"], errors="coerce"
    )
    performance["return_3yr_pct"] = pd.to_numeric(
        performance["return_3yr_pct"], errors="coerce"
    )

    # Expense ratio flag: 1 when expense ratio is greater than 1%
    performance["expense_ratio_flag"] = (
        performance["expense_ratio_pct"] > 1.0
    ).astype(int)

    # Category-wise 3-year return anomaly flag using the 1.5 x IQR rule
    category_q1 = performance.groupby("category")[
        "return_3yr_pct"
    ].transform(lambda values: values.quantile(0.25))

    category_q3 = performance.groupby("category")[
        "return_3yr_pct"
    ].transform(lambda values: values.quantile(0.75))

    category_iqr = category_q3 - category_q1
    lower_limit = category_q1 - (1.5 * category_iqr)
    upper_limit = category_q3 + (1.5 * category_iqr)

    performance["return_anomaly_flag"] = (
        (performance["return_3yr_pct"] < lower_limit)
        | (performance["return_3yr_pct"] > upper_limit)
    ).astype(int)

    performance_columns = [
        "amfi_code",
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating",
        "risk_grade",
        "expense_ratio_flag",
        "return_anomaly_flag"
    ]

    fact_performance = performance[
        performance_columns
    ].copy()

    # AUM
    aum["date_key"] = normalize_date(aum["date"])

    aum = aum.dropna(
        subset=["date_key", "fund_house"]
    )

    fact_aum = aum[
        [
            "date_key", "fund_house", "aum_lakh_crore",
            "aum_crore", "num_schemes"
        ]
    ].drop_duplicates(
        ["date_key", "fund_house"], keep="last"
    ).copy()

    # Date dimension: all dates referenced by fact tables
    all_dates = pd.concat(
        [
            fact_nav["date_key"],
            fact_transactions["date_key"],
            fact_aum["date_key"],
            normalize_date(benchmark["date"])
        ],
        ignore_index=True
    ).dropna().drop_duplicates()

    parsed_dates = pd.to_datetime(all_dates)

    dim_date = pd.DataFrame({
        "date_key": parsed_dates.dt.strftime("%Y-%m-%d"),
        "year": parsed_dates.dt.year,
        "quarter": parsed_dates.dt.quarter,
        "month": parsed_dates.dt.month,
        "month_name": parsed_dates.dt.month_name(),
        "day": parsed_dates.dt.day,
        "day_of_week": parsed_dates.dt.day_of_week
    }).drop_duplicates("date_key")

    return {
        "dim_fund": dim_fund,
        "dim_date": dim_date,
        "fact_nav": fact_nav,
        "fact_transactions": fact_transactions,
        "fact_performance": fact_performance,
        "fact_aum": fact_aum
    }


# --------------------------------------------------
# 6. BUILD DATABASE AND LOAD DATA
# --------------------------------------------------

def build_database(data, transformed):

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        conn.executescript(SCHEMA)

        # Load dimensions first
        for table in ["dim_fund", "dim_date"]:
            transformed[table].to_sql(
                table, conn, if_exists="append", index=False
            )
            logger.info(
                "Loaded %s: %s rows",
                table, len(transformed[table])
            )

        # Then load fact tables
        for table in [
            "fact_nav", "fact_transactions",
            "fact_performance", "fact_aum"
        ]:
            transformed[table].to_sql(
                table, conn, if_exists="append", index=False
            )
            logger.info(
                "Loaded %s: %s rows",
                table, len(transformed[table])
            )

        # Preserve all original source datasets as staging tables
        for key, df in data.items():
            table_name = "src_" + key
            df.to_sql(
                table_name, conn, if_exists="replace", index=False
            )
            logger.info(
                "Loaded staging table %s: %s rows",
                table_name, len(df)
            )

        # Preserve live NAV source files as separate staging tables
        for path in sorted(RAW_DIR.glob("*_live_nav.csv")):
            live = pd.read_csv(path)
            table_name = "src_live_" + path.stem.replace(
                "_live_nav", ""
            ).lower()

            live.to_sql(
                table_name, conn, if_exists="replace", index=False
            )

        conn.commit()

        foreign_key_errors = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if foreign_key_errors:
            raise RuntimeError(
                f"Foreign key errors found: {foreign_key_errors[:10]}"
            )

        return conn

    except Exception:
        conn.rollback()
        raise


# --------------------------------------------------
# 7. VALIDATION REPORT
# --------------------------------------------------

def create_report(conn, transformed):

    tables = [
        "dim_fund", "dim_date", "fact_nav",
        "fact_transactions", "fact_performance", "fact_aum"
    ]

    lines = [
        "MUTUAL FUND ANALYTICS - ETL VALIDATION REPORT",
        "=" * 55,
        f"Database: {DB_PATH}",
        ""
    ]

    for table in tables:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        lines.append(f"{table}: {count} rows")

    fk_errors = conn.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    lines.extend([
        "",
        f"Foreign key errors: {len(fk_errors)}",
        f"ETL status: {'PASSED' if not fk_errors else 'FAILED'}",
        "",
        "Source staging tables were also created.",
        "NAV observations were not forward-filled."
    ])

    REPORT_PATH.write_text(
        "\n".join(lines), encoding="utf-8"
    )

    print("\n".join(lines))


# --------------------------------------------------
# 8. MAIN EXECUTION
# --------------------------------------------------

def main():

    logger.info("Starting Mutual Fund ETL pipeline")

    data = load_sources()
    transformed = transform_data(data)

    conn = build_database(data, transformed)

    try:
        create_report(conn, transformed)
    finally:
        conn.close()

    logger.info("ETL pipeline completed successfully")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception("ETL pipeline failed")
        raise
