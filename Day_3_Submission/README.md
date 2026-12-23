# Mutual Fund Analytics – Exploratory Data Analysis

## Contents
- `EDA_Analysis.ipynb` – end-to-end EDA notebook.
- `data/` – the 10 source CSV datasets supplied for the task.
- `charts/` – 21 exported PNG visualizations.
- `10_key_eda_findings.txt` – ten data-derived findings.
- `requirements.txt` – Python dependencies.

## Run
1. Open this folder in VS Code.
2. Install dependencies: `pip install -r requirements.txt`
3. Open `EDA_Analysis.ipynb` and select a Python kernel.
4. Run all cells.

The notebook reads CSV files from `data/` and writes chart files to `charts/`.

## Data notes
- The NAV dataset contains 40 scheme codes and 46,000 daily observations.
- Investor demographics and geographic charts are based on transaction records. SIP-specific charts filter `transaction_type == "SIP"`.
- The category-inflow dataset covers the dates present in the supplied file; the notebook does not fabricate missing months.
- Sector allocation aggregates the supplied holding weights across records; it is an aggregate of the provided rows, not a normalized single-portfolio allocation.
