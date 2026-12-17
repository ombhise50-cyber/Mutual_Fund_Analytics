
import pandas as pd
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent
RAW_FOLDER = PROJECT_FOLDER / "data" / "raw"

print("Looking inside:", RAW_FOLDER)

# Find all CSV files automatically
csv_files = list(RAW_FOLDER.glob("*.csv"))

print("CSV files found:", len(csv_files))

if len(csv_files) == 0:
    print("No CSV files found. Please check the raw folder.")
else:
    for file_path in sorted(csv_files):

        print("\n" + "=" * 60)
        print("DATASET:", file_path.name)
        print("=" * 60)

        try:
            df = pd.read_csv(file_path)

            print("Shape:", df.shape)
            print("\nColumns:")
            print(df.columns.tolist())

            print("\nData Types:")
            print(df.dtypes)

            print("\nFirst 5 Rows:")
            print(df.head())

        except Exception as e:
            print("Error:", e)

print("\nDATA INGESTION COMPLETED!")

